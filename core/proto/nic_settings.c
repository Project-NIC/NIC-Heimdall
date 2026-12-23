/* The settings of Jansky and Marconi — see nic_settings.h. */
#include "nic_settings.h"

#include <string.h>

/* number · lowest · highest · as delivered */
static const nic_setting JANSKY[] = {
    {1, 0, 1, 0},           /* the range */
    {16, 0, 1, 1},          /* strokes */
    {17, 0, 1, 1},          /* arcs, corona, discharges */
    {18, 0, 1, 1},          /* interference */
    {19, 0, 1, 1},          /* unknown impulses */
    {20, 2, 20, 4},         /* an impulse over the background, times */
    {21, 2, 20, 4},         /* a source over the background, times */
    {22, 20, 250, 33},      /* a source's lowest rate, Hz */
    {23, 1, 4, 4},          /* a source sent, times a second */
    {24, 4, 126, 4},        /* the strips' middles, 4 kHz */
    {25, 4, 126, 64},
    {26, 4, 126, 126},
    {32, 0, 255, 0}, {33, 0, 255, 0},      /* eight notches, 16 bits, 8 Hz */
    {34, 0, 255, 0}, {35, 0, 255, 0},
    {36, 0, 255, 0}, {37, 0, 255, 0},
    {38, 0, 255, 0}, {39, 0, 255, 0},
    {40, 0, 255, 0}, {41, 0, 255, 0},
    {42, 0, 255, 0}, {43, 0, 255, 0},
    {44, 0, 255, 0}, {45, 0, 255, 0},
    {46, 0, 255, 0}, {47, 0, 255, 0},
    {64, 0, 1, 1},          /* stations */
    {65, 1, 128, 128},      /* the most of them, 8 */
    {66, 1, 60, 1},         /* sent every … s */
    {67, 0, 1, 1},          /* the phase */
    {80, 0, 2, 1},          /* the search */
    {81, 6, 40, 12},        /* over its surroundings, dB */
    {82, 1, 250, 30},       /* out after … days */
    {83, 1, 128, 1},        /* the band searched, 4 kHz */
    {84, 1, 128, 128},
    {96, 0, 1, 1},          /* time stations */
    {97, 0, 1, 1},          /* the second on TIME OUT */
    {98, 0, 1, 1},          /* weather and warnings */
    {99, 0, 1, 1},          /* SAQ */
    {112, 1, 2, 2},         /* cores */
    {113, 4, 14, 14},       /* the highest clock, 100 MHz */
};
static const uint8_t JANSKY_ORDER[][2] = {{24, 25}, {25, 26}, {83, 84}};

static const nic_setting MARCONI[] = {
    {1, 0, 2, 0},           /* the gain of S2 */
    {2, 0, 250, 90},        /* the loops' diameter, cm, less 50 */
    {3, 0, 179, 0},         /* loop A's plane, degrees from north */
    {4, 1, 3, 3},           /* the loops in use */
    {64, 0, 1, 1},          /* stations */
    {65, 1, 128, 128},      /* the most of them, 8 */
    {66, 1, 60, 1},         /* sent every … s */
    {67, 0, 1, 1},          /* the shift */
    {80, 0, 2, 1},          /* the search */
    {81, 6, 40, 12},        /* over its surroundings, dB */
    {82, 1, 250, 30},       /* out after … days */
    {83, 4, 235, 4},        /* the band searched, 128 kHz */
    {84, 4, 235, 235},
    {96, 0, 1, 1},          /* time stations */
    {98, 0, 1, 1},          /* weather and warnings, NAVTEX */
    {99, 0, 1, 1},          /* the beacons */
    {100, 0, 1, 1},         /* WSPR */
    {112, 1, 4, 4},         /* cores, A72 */
    {113, 4, 16, 16},       /* the highest clock, 100 MHz */
    {114, 1, 4, 4},         /* cores, A53 */
    {115, 1, 2, 2},         /* how many times the coarse look takes a sample */
    {128, 0, 1, 1},         /* the spectrum */
    {129, 1, 60, 1},        /* sent every … s */
    {136, 0, 10, 10},       /* the main stations */
    {137, 0, 1, 1},         /* their direction */
    {144, 0, 10, 10},       /* the noise, strips */
    {145, 1, 60, 5},        /* each every … minutes */
    {160, 0, 2, 2},         /* sounders */
    {161, 0, 1, 1},         /* the traces' points */
    {162, 6, 30, 10},       /* a sweep over its surroundings, dB */
};
static const uint8_t MARCONI_ORDER[][2] = {{83, 84}};

#define COUNT(a) (sizeof (a) / sizeof (a)[0])
const nic_settings_def nic_settings_jansky = {JANSKY, COUNT(JANSKY), JANSKY_ORDER, COUNT(JANSKY_ORDER)};
const nic_settings_def nic_settings_marconi = {MARCONI, COUNT(MARCONI), MARCONI_ORDER, COUNT(MARCONI_ORDER)};

static const nic_setting *row(const nic_settings_def *d, unsigned nr)
{
    for (size_t i = 0; i < d->n; i++)
        if (d->rows[i].nr == nr)
            return &d->rows[i];
    return 0;
}

void nic_settings_fresh(const nic_settings_def *d, uint8_t v[NIC_SETTINGS])
{
    memset(v, 0, NIC_SETTINGS);
    for (size_t i = 0; i < d->n; i++)
        v[d->rows[i].nr] = d->rows[i].fresh;
}

void nic_settings_reset(const nic_settings_def *d, uint8_t v[NIC_SETTINGS])
{
    for (size_t i = 0; i < d->n; i++)
        if (d->rows[i].nr > NIC_SETTINGS_SITE)
            v[d->rows[i].nr] = d->rows[i].fresh;
}

int nic_settings_write(const nic_settings_def *d, uint8_t v[NIC_SETTINGS], unsigned page,
                       const uint8_t in[NIC_SETTINGS_PAGE])
{
    uint8_t t[NIC_SETTINGS];
    int changed = 0;
    if (page >= NIC_SETTINGS / NIC_SETTINGS_PAGE)
        return -1;
    memcpy(t, v, sizeof t);
    for (unsigned i = 0; i < NIC_SETTINGS_PAGE; i++) {
        unsigned nr = page * NIC_SETTINGS_PAGE + i;
        const nic_setting *r = row(d, nr);
        if (r ? in[i] < r->lo || in[i] > r->hi : in[i] != 0)
            return -1;
        changed |= in[i] != v[nr];
        t[nr] = in[i];
    }
    for (size_t i = 0; i < d->norder; i++)
        if (t[d->order[i][0]] > t[d->order[i][1]])
            return -1;
    memcpy(v, t, sizeof t);
    return changed;
}

int nic_settings_keep(const nic_settings_io *io, const uint8_t v[NIC_SETTINGS], unsigned page)
{
    for (unsigned half = 0; half < 2; half++) {
        uint8_t c[12] = {0};
        memcpy(c, v + page * NIC_SETTINGS_PAGE + 8 * half, 8);
        if (io->put(io->ctx, (uint16_t)(NIC_SETTINGS_CELL + 2 * page + half), c))
            return -1;
    }
    return 0;
}

int nic_settings_read(const nic_settings_def *d, const nic_settings_io *io, uint8_t v[NIC_SETTINGS])
{
    uint8_t fresh[NIC_SETTINGS];
    int bad = 0;
    nic_settings_fresh(d, fresh);
    memcpy(v, fresh, sizeof fresh);
    for (unsigned h = 0; h < NIC_SETTINGS / 8; h++) {
        uint8_t c[12];
        int used = 0, wrong = 0;
        for (unsigned i = 0; i < 8; i++)
            used |= row(d, 8 * h + i) != 0;
        if (!used)
            continue;                              /* half a page with nothing in it */
        if (io->get(io->ctx, (uint16_t)(NIC_SETTINGS_CELL + h), c)) {
            bad++;
            continue;
        }
        for (unsigned i = 0; i < 8; i++) {
            const nic_setting *r = row(d, 8 * h + i);
            if (r && c[i] >= r->lo && c[i] <= r->hi)
                v[8 * h + i] = c[i];
            else if (r || c[i])
                wrong = 1;
        }
        bad += wrong;
    }
    for (size_t i = 0; i < d->norder; i++)
        if (v[d->order[i][0]] > v[d->order[i][1]])
            for (size_t k = 0; k < d->norder; k++) {      /* the pairs together: they may share one */
                v[d->order[k][0]] = fresh[d->order[k][0]];
                v[d->order[k][1]] = fresh[d->order[k][1]];
            }
    return bad;
}
