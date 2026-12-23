/* The head's hourly map on a PC: a Jansky and a Marconi heard for two hours and a half, fed as the
 * archive's 8 s segments, the map's own records written to an MLF file and read back. Every cell
 * of both hours against the same figures counted here; a station's row; the strokes counted and
 * the strongest sent, each on its own second; a persistent source once a minute; a text, a state
 * and a sounder's result as they came; a jump sent within its minute and a steady band silent; a
 * band gone and told so; a record past its minute dropped; a repair inside it taken; the seconds
 * of the series never going back; the flush. `test_map FILE` leaves the file for the archive's
 * Python, which reads the same maps from it (../../archive/ref/tests/test_map.py). */
#include "../nic_map.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int fails;
#define CHECK(x) do { if (!(x)) { fails++; fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, #x); } } while (0)

#define T0 1790856000u             /* a whole hour */
#define SECONDS (2 * 3600 + 1800)
#define JANSKY 0xE1
#define MARCONI 0x41

static nic_map m;
static mlf_writer w;
static hnrc_field layout[HNRC_MAX_LAYOUT];
static size_t nl;
static uint32_t newest, went_back;
static size_t biggest, segments;

static int out(void *ctx, uint8_t addr, const hnrc_record *recs, size_t n)
{
    (void)ctx;
    CHECK(addr == NIC_MAP_ADDR && n > 0);
    size_t raw = hnrc_raw_length(recs, n);
    if (raw > biggest) biggest = raw;
    for (size_t i = 0; i < n; i++) {
        if (recs[i].second < newest) went_back++;
        else newest = recs[i].second;
    }
    segments++;
    return hmlf_writer_segment(&w, recs, n);
}

/* ------------------------------------------------------------------ what is heard */

typedef struct { uint32_t n, sum; uint8_t lo, hi; } cell;
static cell want[2][NIC_MAP_ROWS][180];
static uint32_t strokes[180], sources[180];
static uint16_t loudest[180];

static uint8_t pay[4096][32];
static hnrc_record recs[4096];
static size_t nrecs;

static uint8_t *frame(uint32_t second, uint8_t f)
{
    uint8_t *p = pay[nrecs];
    memset(p, 0, 32);
    recs[nrecs++] = (hnrc_record){second, f, NIC_DATA, 0, 0, 32, p};
    return p;
}

static void level_record(uint8_t *p, uint8_t code, uint32_t freq, uint16_t level)
{
    p[0] = code;
    p[1] = (uint8_t)freq; p[2] = (uint8_t)(freq >> 8); p[3] = (uint8_t)(freq >> 16);
    p[4] = (uint8_t)level; p[5] = (uint8_t)(level >> 8);
}

static void heard(int unit, unsigned row, uint32_t second, uint8_t v)
{
    cell *x = &want[unit][row][(second - T0) / 60];
    if (!x->n || v < x->lo) x->lo = v;
    if (!x->n || v > x->hi) x->hi = v;
    x->sum += v;
    x->n++;
}

static uint32_t rnd_ = 1;
static uint32_t rnd(uint32_t n) { rnd_ = rnd_ * 1664525u + 1013904223u; return (rnd_ >> 8) % n; }

/* carriers: one in band 5 whose level jumps in minute 20, one in band 9 that ends in minute 30,
 * a named station in band 19, one in band 100; strokes; a power line's arc */
static void jansky(uint32_t s)
{
    unsigned mn = (s - T0) / 60;
    static const uint32_t F[4] = {5u << 17 | 77, 9u << 17 | 5, 2480000u, 100u << 17};
    uint8_t *p = frame(s, 0);
    for (int i = 0; i < 4; i++) {
        uint16_t lv = (uint16_t)(i == 0 ? (mn < 20 ? 8000 : 9600) + rnd(8) : 10000u + 32u * (unsigned)i);
        if (i == 1 && mn >= 30) continue;
        level_record(p + 8 * i, 105, F[i], lv);
        heard(0, F[i] >> 17, s, nic_map_level(lv));
        if (i == 2) heard(0, NIC_MAP_BANDS, s, nic_map_level(lv));
    }
    p = frame(s, 1);
    for (int i = 0; i < 4; i++) {                    /* 240 strokes a minute in the first hour */
        if (mn >= 60) break;
        uint16_t amp = (uint16_t)(1 + rnd(12000));
        level_record(p + 8 * i, i == 3 ? 255 : 1, 1000 + s % 7, (uint16_t)(amp | (i & 1 ? 0x8000 : 0)));
        strokes[mn]++;
        if (amp > loudest[mn]) loudest[mn] = amp;
    }
    if (s % 2) {
        level_record(frame(s, 2) + 8, 25, 1000, (uint16_t)(5000 + s % 60));
        sources[mn]++;
    }
}

/* the spectrum in 147 lines, a station named and one not, a text, a state, a sounder's result */
static void marconi(uint32_t s)
{
    unsigned mn = (s - T0) / 60;
    if (s % 5 == 0)                                  /* a fifth of the lines is enough for a test */
        for (unsigned i = 0; i < 147; i++) {
            uint8_t *p = frame(s, (uint8_t)(i % 128));
            uint32_t f = i * 28u * 4096u;
            level_record(p, 148, f, 0);
            for (unsigned k = 0; k < 28; k++) {
                unsigned part = i * 28 + k;
                uint8_t v = (uint8_t)(part % 97 == 0 ? 0 : 40 + part / 64 + rnd(6));
                p[4 + k] = v;
                if (part < 4096) heard(1, part / 32, s, v ? v : 1);
            }
        }
    uint8_t *p = frame(s, 3);
    uint16_t lv = (uint16_t)(9000 + rnd(200));
    level_record(p, 107, 2497999 + s % 3, lv);
    heard(1, NIC_MAP_BANDS, s, nic_map_level(lv));
    level_record(p + 8, 107, 3000000, 12000);
    if (s % 60 == 7) memcpy(frame(s, 4), "\x91\x01\x02\x03" "RWM 2026-12-23 14:05\0\0\0\0\0\0\0", 32);
    if (s % 60 == 11 && mn % 5 == 0) level_record(frame(s, 5) + 16, 122, 3, 14250);
    if (s % 60 == 12) level_record(frame(s, 6) + 24, 108, 2500000, 0x0408);
}

/* ------------------------------------------------------------------ */

int main(int argc, char **argv)
{
    CHECK(nic_map_level(16383) == 255 && nic_map_level(16383 - 32) == 254 && nic_map_level(0) == 1
          && nic_map_level(16383 - 32 * 254) == 1);
    nic_map_init(&m, out, 0);
    CHECK(!nic_map_add(&m, JANSKY, 5) && !nic_map_add(&m, MARCONI, 4) && nic_map_add(&m, 0xE5, 1) == -1);
    CHECK(!nic_map_station(&m, JANSKY, 2480010, 32) && !nic_map_station(&m, MARCONI, 2498000, 2));
    CHECK(nic_map_station(&m, 0x52, 1, 1) == -1);

    static const uint8_t bare[1];                    /* a header with no section */
    hmlf_header h = {NIC_MAP_ADDR, 0, T0, 0x123456, 2, 0, bare, 0};
    CHECK(!hmlf_writer_open(&w, &h));
    mlf_sections none = {0};
    CHECK(!hmlf_nrc_layout(&none, layout, &nl));

    /* 8 s segments, each unit's handed over when it is full; second by second the tick */
    for (uint32_t s = T0; s < T0 + SECONDS; s += 8) {
        for (int unit = 0; unit < 2; unit++) {
            nrecs = 0;
            for (uint32_t k = s; k < s + 8 && k < T0 + SECONDS; k++)
                if (unit) marconi(k); else jansky(k);
            nic_map_records(&m, (uint8_t)(unit ? MARCONI + 3 : JANSKY + 2), recs, nrecs);
        }
        if (s == T0 + 600) {                         /* past its minute · a repair inside it */
            nrecs = 0;
            level_record(frame(T0 + 60, 0), 105, 5u << 17, 16000);
            nic_map_records(&m, JANSKY, recs, nrecs);
            CHECK(m.late == 1);
            nrecs = 0;
            level_record(frame(s - 1, 0), 105, 70u << 17, 9000);
            heard(0, 70, s - 1, nic_map_level(9000));
            nic_map_records(&m, JANSKY, recs, nrecs);
            CHECK(m.late == 1);
        }
        for (uint32_t k = s; k < s + 8; k++)
            nic_map_tick(&m, k + 1);
    }
    nic_map_flush(&m);
    CHECK(!went_back && !m.failed && !m.full && m.late == 1 && biggest <= NIC_MAP_SEGMENT);

    /* the file read back */
    mlf_reader r;
    CHECK(!mlf_reader_open(&r, w.image, w.size));
    static uint8_t seen[2][NIC_MAP_ROWS][3];
    static unsigned nvalue[2][NIC_MAP_ROWS], nstroke[180], nsource[180], ntext, nresult, nstate;
    static unsigned jump, jump_minute, gone, gone_minute, steady;
    static uint16_t top[180];
    size_t maps = 0;
    for (size_t i = 0; i < r.entries; i++) {
        uint8_t *buf;
        mlf_object o;
        hnrc_record *rec;
        size_t k;
        CHECK(!mlf_reader_object(&r, i, &buf, &o));
        CHECK(!hmlf_segment_records(&o, layout, nl, &rec, &k));
        for (size_t j = 0; j < k; j++) {
            const uint8_t *d = rec[j].data + 2;
            unsigned mn = (rec[j].second - T0) / 60;
            int unit = d[0] == MARCONI;
            CHECK(rec[j].form == 1 && (unit || d[0] == JANSKY) && rec[j].second % 60 == 59);
            if (rec[j].data[0] == NIC_MAP_ROW) {
                unsigned row = d[2] + (d[1] ? NIC_MAP_BANDS : 0u), hour = mn / 60;
                CHECK(rec[j].length == 2 + NIC_MAP_ROW_LEN && mn % 60 == 59 && hour < 3);
                CHECK(d[7] == 3 && d[8] == 60 && d[9] == 60 && d[3] == (d[1] ? 0 : 17));
                uint32_t f = (uint32_t)d[4] | (uint32_t)d[5] << 8 | (uint32_t)d[6] << 16;
                CHECK(f == (d[1] ? (unit ? 2498000u : 2480010u) : (uint32_t)row << 17));
                CHECK(!seen[unit][row][hour]);
                seen[unit][row][hour] = 1;
                maps++;
                for (unsigned c = 0; c < 60; c++) {
                    const cell *x = &want[unit][row][60 * hour + c];
                    CHECK(d[12 + c] == x->lo && d[132 + c] == x->hi
                          && d[72 + c] == (x->n ? (x->sum + x->n / 2) / x->n : 0));
                }
            } else if (rec[j].data[0] == NIC_MAP_VALUE) {
                unsigned row = d[2] + (d[1] ? NIC_MAP_BANDS : 0u);
                nvalue[unit][row]++;
                if (!unit && row == 5 && mn) { jump++; jump_minute = mn; }
                if (!unit && row == 9 && mn) { gone += d[3] == 0; gone_minute = mn; }
                if (!unit && row == 100 && mn) steady++;
            } else if (rec[j].data[0] == NIC_MAP_COUNT) {
                for (unsigned c = 0; c < 60; c++)
                    CHECK((unsigned)(d[4 + 2 * c] | d[5 + 2 * c] << 8)
                          == (d[1] ? sources : strokes)[mn - 59 + c]);
            } else {
                const uint8_t *p = d + 2;
                uint32_t at = rec[j].second - d[1];
                CHECK(rec[j].data[0] == NIC_MAP_RECORD);
                if (p[0] == 1 || p[0] == 255) {
                    uint16_t a = (uint16_t)((p[4] | p[5] << 8) & 0x3FFF);
                    nstroke[mn]++;
                    if (a > top[mn]) top[mn] = a;
                    CHECK(rec[j].frame == 1 && (uint32_t)(p[1] | p[2] << 8) == 1000 + at % 7);
                } else if (p[0] == 25) {
                    nsource[mn]++;
                    CHECK(at % 60 == 59 && (p[4] | p[5] << 8) == 5059);
                } else if (p[0] == 145) {
                    ntext++;
                    CHECK(at % 60 == 7 && rec[j].length == 36 && !memcmp(p + 4, "RWM 2026", 8));
                } else if (p[0] == 122) {
                    nresult++;
                    CHECK(at % 60 == 11);
                } else {
                    nstate++;
                    CHECK(p[0] == 108 && at % 60 == 12);
                }
            }
        }
        hnrc_free(rec);
        free(buf);
    }
    for (int unit = 0; unit < 2; unit++)             /* every row heard was sent, and no other */
        for (unsigned row = 0; row < NIC_MAP_ROWS; row++)
            for (unsigned hour = 0; hour < 3; hour++) {
                int any = 0;
                for (unsigned c = 0; c < 60; c++) any |= want[unit][row][60 * hour + c].n != 0;
                CHECK(any == seen[unit][row][hour]);
            }
    for (unsigned mn = 0; mn < 150; mn++) {
        CHECK(nstroke[mn] == (mn < 60 ? NIC_MAP_STROKES : 0) && top[mn] == loudest[mn]);
        CHECK(nsource[mn] == 1);
    }
    CHECK(ntext == 150 && nstate == 150 && nresult == 30);
    CHECK(jump == 1 && jump_minute == 20);
    CHECK(gone == 1 && gone_minute == 31);           /* the second empty minute */
    CHECK(steady == 0);
    unsigned values = 0;
    for (unsigned row = 0; row < NIC_MAP_BANDS; row++) values += nvalue[1][row];
    CHECK(values < 128 + 150);                       /* noise alone: under one value a minute */

    size_t bytes = w.end;
    if (argc > 1) {
        FILE *f = fopen(argv[1], "wb");
        CHECK(f && fwrite(w.image, 1, w.size, f) == w.size);
        if (f) fclose(f);
    }
    mlf_writer_close(&w);
    if (fails) {
        printf("test_map: %d FAILED\n", fails);
        return 1;
    }
    printf("test_map: all passed (%zu rows, %zu segments, %zu bytes in the file for 2.5 h of both; "
           "nic_map %zu bytes)\n", maps, segments, bytes, sizeof m);
    return 0;
}
