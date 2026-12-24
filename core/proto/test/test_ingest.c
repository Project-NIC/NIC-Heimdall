/* The head's ingest on a PC: three units a second for twenty seconds through the buckets, the
 * close, the rules and the spool into MLF files, read back — holes filled, a late frame repaired
 * into a later segment, every segment within 16 kB and 8 s, each rule keeping what it says. */
#include "../nic_ingest.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int fails;
#define CHECK(x) do { if (!(x)) { fails++; fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, #x); } } while (0)

static mlf_writer w[256];
static int maxspan, maxbytes;

static int segment(void *ctx, uint8_t addr, const hnrc_record *recs, size_t n)
{
    (void)ctx;
    uint32_t lo = recs[0].second, hi = recs[0].second;
    int bytes = 0;
    for (size_t i = 0; i < n; i++) {
        if (recs[i].second < lo) lo = recs[i].second;
        if (recs[i].second > hi) hi = recs[i].second;
        bytes += 9 + recs[i].length;
    }
    if ((int)(hi - lo) > maxspan && recs[0].kind != NIC_STREAM) maxspan = (int)(hi - lo);
    if (bytes > maxbytes) maxbytes = bytes;
    return hmlf_writer_segment(&w[addr], recs, n);
}

static struct { uint8_t addr, frame, unix0; } asks[256];
static unsigned nasks;

static void ask(void *ctx, uint8_t addr, uint8_t frame, uint8_t unix0)
{
    (void)ctx;
    if (nasks < 256) {
        asks[nasks].addr = addr;
        asks[nasks].frame = frame;
        asks[nasks].unix0 = unix0;
    }
    nasks++;
}

static int noted(void *ctx, uint8_t addr, const hnrc_record *recs, size_t n)
{
    (void)ctx; (void)addr; (void)recs; (void)n;
    return 0;
}

static int send_kind(nic_ingest *g, uint32_t sec, uint8_t frame, uint8_t addr, uint8_t kind,
                     const uint8_t *pl)
{
    uint8_t t[48];
    nic_header h = {(uint8_t)sec, frame, addr, 1, kind, 0};
    nic_data_build(&h, pl, 32, t + 3);
    CHECK(!nic_trunk_complete(t, sec));
    return nic_ingest_frame(g, t);
}

static void send(nic_ingest *g, uint32_t sec, uint8_t frame, uint8_t addr, const uint8_t *pl)
{
    send_kind(g, sec, frame, addr, NIC_DATA, pl);
}

/* a frame lost on the trunk is asked for once and the repeat lands in its place */
static void resend(void)
{
    static nic_ingest g;
    const uint32_t T = 1790856000u;
    uint8_t pl[32] = {7};
    nic_ingest_unit q = {0x52, 128, 0, {HMLF_ALL, 0, 0, 0, {0}}};
    nic_ingest_init(&g, noted, NULL);
    g.ask = ask;
    CHECK(!nic_ingest_add(&g, &q));
    for (unsigned k = 0; k < 3 * 128; k++) {
        uint32_t s = T + k / 128;
        uint8_t f = (uint8_t)(k % 128);
        if (k == 40 || k == 127 || k == 128 || (k >= 200 && k < 240))
            continue;                          /* one, two across the second, a stall of forty */
        send(&g, s, f, 0x52, pl);
        if (k == 41) {
            CHECK(nasks == 1 && asks[0].addr == 0x52 && asks[0].frame == 40 && asks[0].unix0 == (uint8_t)T);
            send(&g, T, 40, 0x52, pl);         /* the repeat */
            CHECK(nasks == 1);
        }
        if (k == 129) {
            CHECK(nasks == 3 && asks[1].frame == 127 && asks[1].unix0 == (uint8_t)T
                  && asks[2].frame == 0 && asks[2].unix0 == (uint8_t)(T + 1));
            send(&g, T, 127, 0x52, pl);        /* 128's repeat is lost as well: a hole, asked once */
        }
        if (f == 127 && k > 128)
            nic_ingest_close(&g, s - 1);
    }
    nic_ingest_close(&g, T + 2);
    CHECK(nasks == 3 && g.asked == 3);         /* the stall is not asked for */
    CHECK(g.holes == 1 + 40 && g.repaired == 0 && g.dropped == 0);
}

static void open_file(uint8_t addr, uint8_t type)
{
    uint8_t sec[8 + 11] = {HMLF_UNIT, 0, 0, 0, 11, 0, 0, 0, 1, type, 1, 1, 1, 128, 0, 0, 0, 0, 0};
    hmlf_header h = {addr, 0, 1790856000u, 0x123456, 0, 0, sec, sizeof sec};
    CHECK(!hmlf_writer_open(&w[addr], &h));
}


/* every record an address's file holds, in the order written */
static size_t read_back(uint8_t addr, hnrc_record *out, uint8_t *pool)
{
    mlf_reader r;
    size_t n = 0, used = 0;
    CHECK(!mlf_reader_open(&r, w[addr].image, w[addr].size));
    mlf_sections force = {0}, hs;
    mlf_sections_parse(r.h.sections, r.h.sections_len, &hs);
    mlf_sections_apply(&force, &hs);
    for (size_t i = 0; i < r.entries; i++) {
        uint8_t *buf;
        mlf_object o;
        hnrc_field lay[HNRC_MAX_LAYOUT];
        size_t nl, k;
        hnrc_record *recs;
        CHECK(!mlf_reader_object(&r, i, &buf, &o));
        CHECK(!hmlf_nrc_layout(&force, lay, &nl));
        CHECK(!hmlf_segment_records(&o, lay, nl, &recs, &k));
        for (size_t j = 0; j < k; j++) {
            out[n] = recs[j];
            memcpy(pool + used, recs[j].data, recs[j].length);
            out[n++].data = pool + used;
            used += recs[j].length;
        }
        hnrc_free(recs);
        free(buf);
    }
    mlf_sections_free(&force);
    return n;
}

static hnrc_record seen[1024];
static uint8_t first_byte[1024];
static size_t nseen;

static int remembered(void *ctx, uint8_t addr, const hnrc_record *recs, size_t n)
{
    (void)ctx; (void)addr;
    for (size_t i = 0; i < n && nseen < 1024; i++, nseen++) {
        seen[nseen] = recs[i];
        first_byte[nseen] = recs[i].data[0];
    }
    return 0;
}

/* a report of the number a sample bears comes 96 frames ahead of it: no gap, no place taken */
static void reports(void)
{
    static nic_ingest g;
    const uint32_t T = 1790856000u;
    uint8_t pl[32] = {7}, rep[32] = {0x66};
    nic_ingest_unit q = {0x52, 128, 0, {HMLF_ALL, 0, 0, 0, {0}}};
    nic_ingest_init(&g, remembered, NULL);
    g.ask = ask;
    nasks = 0;
    CHECK(!nic_ingest_add(&g, &q));
    for (unsigned k = 0; k < 3 * 128; k++) {
        send(&g, T + k / 128, (uint8_t)(k % 128), 0x52, pl);
        if (k == 60) {
            CHECK(send_kind(&g, T + 1, 28, 0x52, NIC_REPORT, rep) == NIC_IN_APART);
            CHECK(send_kind(&g, T + 1, 29, 0x52, NIC_REGISTER, rep) == NIC_IN_APART);
            CHECK(send_kind(&g, T + 1, 29, 0x21, NIC_PORTS, rep) == NIC_IN_APART);
        }
        if (k % 128 == 127 && k > 128)
            nic_ingest_close(&g, T + k / 128 - 1);
    }
    nic_ingest_close(&g, T + 2);
    nic_ingest_flush(&g);
    CHECK(nasks == 0 && g.holes == 0 && g.dropped == 0 && g.repaired == 0);
    CHECK(nseen == 3 * 128 + 1);
    unsigned both = 0;
    for (size_t i = 0; i < nseen; i++)
        if (seen[i].second == T + 1 && seen[i].frame == 28)
            both |= seen[i].kind == NIC_REPORT && first_byte[i] == 0x66 ? 2u
                    : seen[i].kind == NIC_DATA && first_byte[i] == 7 ? 1u : 4u;
    CHECK(both == 3);
}

int main(void)
{
    static nic_ingest g;
    static hnrc_record recs[8192];
    static uint8_t pool[8192 * 32];
    const uint32_t T0 = 1790856000u;
    nic_ingest_init(&g, segment, NULL);
    nic_ingest_unit quake = {0x52, 128, 0, {HMLF_ALL, 0, 0, 0, {0}}};
    nic_ingest_unit pal = {0x61, 128, 1, {HMLF_CHANGE, 0, 3600, 0, {0}}};
    nic_ingest_unit tesla = {0x71, 128, 0, {HMLF_NONZERO, 0, 60, 0, {0}}};
    CHECK(!nic_ingest_add(&g, &quake) && !nic_ingest_add(&g, &pal) && !nic_ingest_add(&g, &tesla));
    CHECK(nic_ingest_add(&g, &quake) == -1);
    open_file(0x52, 5);
    open_file(0x61, 6);
    open_file(0x71, 7);
    uint8_t late[32];
    for (uint32_t s = 0; s < 20; s++) {
        for (unsigned f = 0; f < 128; f++) {
            uint8_t q[32], p[32] = {0}, z[32] = {0};
            for (int k = 0; k < 32; k++)
                q[k] = (uint8_t)(s * 7 + f * 3 + k);
            if (s == 3 && f >= 10 && f <= 12) {             /* three frames never arrive in time */
                if (f == 11)
                    memcpy(late, q, 32);
            } else {
                send(&g, T0 + s, (uint8_t)f, 0x52, q);
            }
            uint8_t blk[] = {3, 4, 1, 2, 3, 4, 5, 2, (uint8_t)(s / 5), 9, 0};
            memcpy(p, blk, sizeof blk);
            send(&g, T0 + s, (uint8_t)f, 0x61, p);
            if (s == 7 && f <= 20)
                z[0] = (uint8_t)(f + 1);
            send(&g, T0 + s, (uint8_t)f, 0x71, z);
        }
        if (s >= 1)
            nic_ingest_close(&g, T0 + s - 1);               /* once the next second is in */
        if (s == 5)
            send(&g, T0 + 3, 11, 0x52, late);               /* a repair after its second closed */
    }
    nic_ingest_close(&g, T0 + 19);
    nic_ingest_flush(&g);
    CHECK(g.holes == 3 && g.repaired == 1 && g.dropped == 0);
    /* Quake: every frame of twenty seconds, two holes as FILLERs, the repair in a later segment */
    size_t n = read_back(0x52, recs, pool);
    CHECK(n == 20 * 128 + 1);
    int fillers = 0, repair = -1;
    for (size_t i = 0; i < n; i++) {
        if (recs[i].kind == NIC_FILLER) {
            fillers++;
            CHECK(recs[i].data[0] == 2 && recs[i].second == T0 + 3);
        }
        if (recs[i].second == T0 + 3 && recs[i].frame == 11 && recs[i].kind == NIC_DATA) {
            repair = (int)i;
            CHECK(!memcmp(recs[i].data, late, 32));
        }
    }
    CHECK(fillers == 3 && repair == 5 * 128);             /* right behind second 4, its own second 3 */
    CHECK(maxbytes <= (int)NIC_SPOOL_BYTES && maxspan <= (int)NIC_SPOOL_SECONDS);
    /* Palatine under CHANGE per block: the two blocks once, then module 5 at each change */
    n = read_back(0x61, recs, pool);
    CHECK(n == 2 + 3);
    CHECK(recs[0].form == 1 && recs[0].data[0] == 3 && recs[1].data[0] == 5);
    for (size_t i = 2; i < n; i++)
        CHECK(recs[i].data[0] == 5 && recs[i].second == T0 + 5 * i - 5);
    /* Tesla under NONZERO: the first frame, then the burst */
    n = read_back(0x71, recs, pool);
    CHECK(n == 1 + 21 && recs[0].second == T0 && recs[1].second == T0 + 7 && recs[21].frame == 20);
            resend();
    reports();
    if (fails) {
        printf("%d checks failed\n", fails);
        return 1;
    }
    printf("the head's ingest: every check passed (%u segments)\n", g.segments);
    return 0;
}
