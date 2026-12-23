/* The head's hourly map — see nic_map.h. */
#include "nic_map.h"

#include <string.h>

/* the codes of ../../jansky/BUS.md and ../../marconi/BUS.md */
enum {
    C_STROKE_LAST = 16, C_IMPULSE_LAST = 96, C_CARRIER = 105, C_STATION = 107, C_STATE = 108,
    C_RESULT = 122, C_LONG = 145, C_TEXT_LAST = 147, C_LINE = 148, C_LONG_LAST = 176,
    C_UNKNOWN = 255
};

#define LINE_LEVELS 28u
#define LINE_STEP   4096u          /* 8192 Hz in Marconi's steps of 2 Hz */
#define THRESHOLD   2u             /* 1 dB, in a map's steps: the least a value must move */
#define SCATTERS    3u             /* and as many of its usual steps */

static uint32_t get24(const uint8_t *p)
{
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16;
}

static uint16_t get16(const uint8_t *p) { return (uint16_t)(p[0] | p[1] << 8); }

static void put24(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
    p[2] = (uint8_t)(v >> 16);
}

uint8_t nic_map_level(uint16_t level)
{
    if (level > 16383)
        level = 16383;
    unsigned down = (16383u - level) >> 5;
    return down > 254 ? 1 : (uint8_t)(255 - down);
}

void nic_map_init(nic_map *m, nic_map_out out, void *ctx)
{
    memset(m, 0, sizeof *m);
    m->out = out;
    m->ctx = ctx;
}

static nic_map_unit *find(nic_map *m, uint8_t addr)
{
    for (uint8_t i = 0; i < m->n; i++)
        if (addr >= m->u[i].addr && addr - m->u[i].addr < m->u[i].slots)
            return &m->u[i];
    return 0;
}

int nic_map_add(nic_map *m, uint8_t addr, uint8_t slots)
{
    if (m->n == NIC_MAP_UNITS || !slots || addr + slots > 256)
        return -1;
    for (uint8_t i = 0; i < m->n; i++)
        if (addr < m->u[i].addr + m->u[i].slots && m->u[i].addr < addr + slots)
            return -1;
    m->u[m->n].addr = addr;
    m->u[m->n++].slots = slots;
    return 0;
}

int nic_map_station(nic_map *m, uint8_t addr, uint32_t freq, uint8_t reach)
{
    nic_map_unit *u = find(m, addr);
    if (!u || u->nstations == NIC_MAP_STATIONS || freq >> 24)
        return -1;
    u->freq[u->nstations] = freq;
    u->reach[u->nstations++] = reach;
    return 0;
}

/* ------------------------------------------------------------------ what goes out */

static void put_out(nic_map *m)
{
    if (m->nrecs && m->out(m->ctx, NIC_MAP_ADDR, m->recs, m->nrecs))
        m->failed++;
    m->nrecs = m->used = m->raw = 0;
}

/* a block's `len` data bytes, zeroed, for the caller to fill */
static uint8_t *block(nic_map *m, uint32_t second, uint8_t frame, uint8_t status, uint8_t module, uint8_t len)
{
    size_t size = 2u + len;
    if (m->raw + 9 + size > NIC_MAP_SEGMENT || m->nrecs == sizeof m->recs / sizeof m->recs[0])
        put_out(m);
    uint8_t *p = m->bytes + m->used;
    memset(p, 0, size);
    p[0] = module;
    p[1] = len;
    m->recs[m->nrecs++] = (hnrc_record){second, frame, NIC_DATA, status, 1, (uint16_t)size, p};
    m->used += size;
    m->raw += 9 + size;
    return p + 2;
}

static uint32_t row_freq(const nic_map_unit *u, unsigned row)
{
    return row < NIC_MAP_BANDS ? (uint32_t)row << 17 : u->freq[row - NIC_MAP_BANDS];
}

static void emit_copy(nic_map *m, const nic_map_unit *u, uint32_t second, const nic_map_copy *c)
{
    uint8_t *p = block(m, second, c->frame, c->status, NIC_MAP_RECORD, (uint8_t)(2 + c->len));
    p[0] = u->addr;
    p[1] = (uint8_t)(59 - c->sec);
    memcpy(p + 2, c->data, c->len);
}

static void emit_hour(nic_map *m, nic_map_unit *u)
{
    uint32_t second = u->hour * 3600u + 3599u;
    if (!u->hour_open)
        return;
    for (unsigned r = 0; r < NIC_MAP_BANDS + u->nstations; r++) {
        int any = 0;
        for (unsigned c = 0; c < NIC_MAP_COLUMNS; c++)
            any |= u->cells[r][2][c];
        if (!any)
            continue;                                /* a row nothing was heard in is not sent */
        int band = r < NIC_MAP_BANDS;
        uint8_t row = (uint8_t)(band ? r : r - NIC_MAP_BANDS);
        uint8_t *p = block(m, second, row, 0, NIC_MAP_ROW, NIC_MAP_ROW_LEN);
        p[0] = u->addr;
        p[1] = band ? NIC_MAP_BAND : NIC_MAP_STATION;
        p[2] = row;
        p[3] = band ? 17 : 0;
        put24(p + 4, row_freq(u, r));
        p[7] = 3;
        p[8] = NIC_MAP_COLUMNS;
        p[9] = 60;
        memcpy(p + NIC_MAP_ROW_HEAD, u->cells[r], 3 * NIC_MAP_COLUMNS);
    }
    for (unsigned k = 0; k < 2; k++) {
        uint32_t sum = 0;
        for (unsigned c = 0; c < NIC_MAP_COLUMNS; c++)
            sum += u->counts[k][c];
        if (!sum)
            continue;
        uint8_t *p = block(m, second, (uint8_t)k, 0, NIC_MAP_COUNT, NIC_MAP_COUNT_LEN);
        p[0] = u->addr;
        p[1] = (uint8_t)k;
        p[2] = NIC_MAP_COLUMNS;
        p[3] = 60;
        for (unsigned c = 0; c < NIC_MAP_COLUMNS; c++) {
            p[4 + 2 * c] = (uint8_t)u->counts[k][c];
            p[5 + 2 * c] = (uint8_t)(u->counts[k][c] >> 8);
        }
    }
    for (unsigned r = 0; r < NIC_MAP_ROWS; r++)     /* the map told them */
        if (!u->track[r].silent)
            u->track[r].last = u->track[r].prev;
    u->hour_open = 0;
}

/* ------------------------------------------------------------------ a minute */

/* 1 when the minute's value is to leave now */
static int moved(nic_map_track *t, uint8_t v)
{
    if (!v) {                                        /* gone: told after two empty minutes */
        if (t->silent < 2)
            t->silent++;
        if (t->silent < 2 || !t->last)
            return 0;
        t->last = 0;
        return 1;
    }
    unsigned d = v > t->last ? v - t->last : t->last - v;
    unsigned limit = (SCATTERS * t->scatter) >> 8;
    int go = !t->last || d > (limit > THRESHOLD ? limit : THRESHOLD);
    if (t->prev && !t->silent) {
        uint32_t s = (uint32_t)(v > t->prev ? v - t->prev : t->prev - v) << 8;
        uint32_t cap = 4u * t->scatter + 512u;       /* one jump is not scatter */
        if (s > cap)
            s = cap;
        t->scatter = (uint16_t)((15u * t->scatter + s + 8u) / 16u);
    }
    t->prev = v;
    t->silent = 0;
    if (go)
        t->last = v;
    return go;
}

static void close_minute(nic_map *m, nic_map_unit *u, nic_map_minute *a)
{
    uint32_t hour = a->minute / 60, second = a->minute * 60u + 59u;
    unsigned c = a->minute % 60;
    if (u->hour_open && u->hour != hour)
        emit_hour(m, u);
    if (!u->hour_open) {
        memset(u->cells, 0, sizeof u->cells);
        memset(u->counts, 0, sizeof u->counts);
        u->hour = hour;
        u->hour_open = 1;
    }
    for (unsigned r = 0; r < NIC_MAP_BANDS + u->nstations; r++) {
        const nic_map_cell *x = &a->cell[r];
        uint8_t mean = 0;
        if (x->n) {
            mean = (uint8_t)((x->sum + x->n / 2) / x->n);
            u->cells[r][0][c] = x->lo;
            u->cells[r][1][c] = mean;
            u->cells[r][2][c] = x->hi;
        }
        if (moved(&u->track[r], mean)) {
            int band = r < NIC_MAP_BANDS;
            uint8_t row = (uint8_t)(band ? r : r - NIC_MAP_BANDS);
            uint8_t *p = block(m, second, row, 0, NIC_MAP_VALUE, NIC_MAP_VALUE_LEN);
            p[0] = u->addr;
            p[1] = band ? NIC_MAP_BAND : NIC_MAP_STATION;
            p[2] = row;
            p[3] = mean;
            put24(p + 4, row_freq(u, r));
        }
    }
    u->counts[0][c] = (uint16_t)(a->strokes > 65535 ? 65535 : a->strokes);
    u->counts[1][c] = (uint16_t)(a->others > 65535 ? 65535 : a->others);
    for (unsigned i = 0; i < a->nstroke; i++)
        emit_copy(m, u, second, &a->stroke[i]);
    for (unsigned i = 0; i < a->nsource; i++)
        emit_copy(m, u, second, &a->source[i]);
    for (unsigned i = 0; i < a->ncopy; i++)
        emit_copy(m, u, second, &a->copy[i]);
    a->open = 0;
    u->closed = a->minute;
    u->have_closed = 1;
}

/* the open minutes up to `last`, the older first */
static void close_upto(nic_map *m, nic_map_unit *u, uint32_t last)
{
    for (;;) {
        nic_map_minute *a = 0;
        for (int k = 0; k < 2; k++)
            if (u->m[k].open && u->m[k].minute <= last && (!a || u->m[k].minute < a->minute))
                a = &u->m[k];
        if (!a)
            return;
        close_minute(m, u, a);
    }
}

static nic_map_minute *minute_for(nic_map *m, nic_map_unit *u, uint32_t minute)
{
    if (u->have_closed && minute <= u->closed)
        return 0;
    nic_map_minute *a = &u->m[minute & 1];
    if (a->open && a->minute != minute) {
        if (a->minute > minute)
            return 0;
        close_upto(m, u, minute - 2);
    }
    if (!a->open) {
        memset(a, 0, sizeof *a);
        a->minute = minute;
        a->open = 1;
    }
    return a;
}

/* ------------------------------------------------------------------ the records in */

static void sample(nic_map_minute *a, unsigned row, uint8_t v)
{
    nic_map_cell *x = &a->cell[row];
    if (!x->n || v < x->lo) x->lo = v;
    if (!x->n || v > x->hi) x->hi = v;
    x->sum += v;
    x->n++;
}

static void fill(nic_map_copy *c, const hnrc_record *r, const uint8_t *p, uint8_t len)
{
    c->sec = (uint8_t)(r->second % 60);
    c->frame = r->frame;
    c->status = r->status;
    c->len = len;
    memcpy(c->data, p, len);
}

static uint16_t strength(const uint8_t *p) { return get16(p + 4) & 0x3FFF; }

/* the strongest NIC_MAP_STROKES of the minute */
static void stroke(nic_map_minute *a, const hnrc_record *r, const uint8_t *p)
{
    a->strokes++;
    if (a->nstroke < NIC_MAP_STROKES) {
        fill(&a->stroke[a->nstroke++], r, p, 8);
        return;
    }
    unsigned w = 0;
    for (unsigned i = 1; i < NIC_MAP_STROKES; i++)
        if (strength(a->stroke[i].data) < strength(a->stroke[w].data))
            w = i;
    if (strength(p) > strength(a->stroke[w].data))
        fill(&a->stroke[w], r, p, 8);
}

/* a power line's or a machine's: the strongest of each code */
static void source(nic_map *m, nic_map_minute *a, const hnrc_record *r, const uint8_t *p)
{
    a->others++;
    for (unsigned i = 0; i < a->nsource; i++)
        if (a->source[i].data[0] == p[0]) {
            if (strength(p) > strength(a->source[i].data))
                fill(&a->source[i], r, p, 8);
            return;
        }
    if (a->nsource < NIC_MAP_SOURCES)
        fill(&a->source[a->nsource++], r, p, 8);
    else
        m->full++;
}

static void copy(nic_map *m, nic_map_minute *a, const hnrc_record *r, const uint8_t *p, uint8_t len)
{
    if (a->ncopy < NIC_MAP_COPIES)
        fill(&a->copy[a->ncopy++], r, p, len);
    else
        m->full++;
}

static void station(nic_map_unit *u, nic_map_minute *a, const uint8_t *p)
{
    uint32_t f = get24(p + 1);
    for (unsigned i = 0; i < u->nstations; i++)
        if ((f > u->freq[i] ? f - u->freq[i] : u->freq[i] - f) <= u->reach[i])
            sample(a, NIC_MAP_BANDS + i, nic_map_level(get16(p + 4)));
}

static void payload(nic_map *m, nic_map_unit *u, nic_map_minute *a, const hnrc_record *r)
{
    uint8_t code = r->data[0];
    if (code >= C_LONG && code <= C_LONG_LAST) {
        if (code <= C_TEXT_LAST) {
            copy(m, a, r, r->data, NIC_PAYLOAD);
        } else if (code == C_LINE) {
            uint32_t f = get24(r->data + 1);
            for (unsigned i = 0; i < LINE_LEVELS && !(f >> 24); i++, f += LINE_STEP)
                sample(a, f >> 17, r->data[4 + i] ? r->data[4 + i] : 1);
        }
        return;
    }
    for (unsigned at = 0; at < NIC_PAYLOAD; at += 8) {
        const uint8_t *p = r->data + at;
        if (p[0] == 0 || (p[0] >= C_LONG && p[0] <= C_LONG_LAST))
            continue;
        if (p[0] <= C_STROKE_LAST || p[0] == C_UNKNOWN) {
            stroke(a, r, p);
        } else if ((p[0] >= 25 && p[0] <= 56) || (p[0] >= 65 && p[0] <= C_IMPULSE_LAST)) {
            source(m, a, r, p);
        } else if (p[0] == C_CARRIER) {
            sample(a, get24(p + 1) >> 17, nic_map_level(get16(p + 4)));
            station(u, a, p);
        } else if (p[0] == C_STATION) {
            station(u, a, p);
        } else if (p[0] == C_STATE || p[0] == C_RESULT) {
            copy(m, a, r, p, 8);
        }
    }
}

void nic_map_records(nic_map *m, uint8_t addr, const hnrc_record *recs, size_t n)
{
    nic_map_unit *u = find(m, addr);
    if (!u)
        return;
    for (size_t i = 0; i < n; i++) {
        const hnrc_record *r = &recs[i];
        if (r->form || r->kind != NIC_DATA || r->length != NIC_PAYLOAD)
            continue;
        nic_map_minute *a = minute_for(m, u, r->second / 60);
        if (a)
            payload(m, u, a, r);
        else
            m->late++;
    }
}

void nic_map_tick(nic_map *m, uint32_t second)
{
    if (second < 60 + NIC_MAP_WAIT)
        return;
    uint32_t last = (second - NIC_MAP_WAIT) / 60 - 1;             /* the last minute due */
    for (uint8_t i = 0; i < m->n; i++)
        close_upto(m, &m->u[i], last);
    for (uint8_t i = 0; i < m->n; i++)                            /* the hours after every minute */
        if (m->u[i].hour_open && last >= m->u[i].hour * 60 + 59)
            emit_hour(m, &m->u[i]);
    put_out(m);
}

void nic_map_flush(nic_map *m)
{
    for (uint8_t i = 0; i < m->n; i++)
        close_upto(m, &m->u[i], UINT32_MAX);
    for (uint8_t i = 0; i < m->n; i++)
        emit_hour(m, &m->u[i]);
    put_out(m);
}
