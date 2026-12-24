/* The settings of Jansky and Marconi on a PC: every value delivered in its range; a reset that
 * leaves the site's values; a page taken whole or refused whole; the pairs in order; kept in the
 * configuration cells of a simulated sector and read back, a cell lost and one of an older table
 * falling back to what was delivered. `test_settings DIR` holds the tables in the pages under DIR
 * against the program's, number for number. */
#include "../nic_settings.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../nic_cells.h"

static int fails;
#define CHECK(x) do { if (!(x)) { fails++; fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, #x); } } while (0)

static uint8_t flash[2 * NIC_CELLS * NIC_CELL];
static int rd(void *ctx, uint32_t off, uint8_t *b, size_t n) { (void)ctx; memcpy(b, flash + off, n); return 0; }
static int prog(void *ctx, uint32_t off, const uint8_t cell[NIC_CELL]) { (void)ctx; memcpy(flash + off, cell, NIC_CELL); return 0; }
static int er(void *ctx, unsigned s) { (void)ctx; memset(flash + s * sizeof flash / 2, 0xFF, sizeof flash / 2); return 0; }
static nic_cells cells;
static int put(void *ctx, uint16_t id, const uint8_t v[12]) { return nic_cells_put(ctx, id, v); }
static int get(void *ctx, uint16_t id, uint8_t v[12]) { return nic_cells_get(ctx, id, v); }

static void unit(const nic_settings_def *d)
{
    uint8_t v[256], w[256], p[16];
    nic_settings_io io = {put, get, &cells};
    nic_cells_io fio = {rd, prog, er, 0};
    er(0, 0), er(0, 1);
    CHECK(!nic_cells_open(&cells, &fio));

    for (size_t i = 0; i < d->n; i++) {
        CHECK(i == 0 || d->rows[i].nr > d->rows[i - 1].nr);
        CHECK(d->rows[i].nr && d->rows[i].fresh >= d->rows[i].lo && d->rows[i].fresh <= d->rows[i].hi);
    }
    nic_settings_fresh(d, v);
    CHECK(v[0] == 0 && v[65] == 128);
    for (unsigned g = 0; g < 16; g++) {                  /* what was delivered writes back unchanged */
        memcpy(p, v + 16 * g, 16);
        CHECK(nic_settings_write(d, v, g, p) == 0);
    }
    CHECK(nic_settings_write(d, v, 16, p) == -1);
    memcpy(p, v, 16);
    p[1] = 1;
    CHECK(nic_settings_write(d, v, 0, p) == 1 && v[1] == 1);
    v[66] = 10;                                          /* a reset leaves the site's value */
    nic_settings_reset(d, v);
    CHECK(v[1] == 1 && v[66] == 1);
    memcpy(p, v + 64, 16);
    p[1] = 5;
    CHECK(nic_settings_write(d, v, 4, p) == 1 && v[65] == 5);

    memcpy(w, v, 256);                                   /* refused whole */
    p[1] = 9; p[2] = 0;
    CHECK(nic_settings_write(d, v, 4, p) == -1);
    p[2] = 1; p[9] = 1;                                  /* 73, a number not used */
    CHECK(nic_settings_write(d, v, 4, p) == -1);
    memcpy(p, v + 80, 16);
    p[3] = 100; p[4] = 99;                               /* the band's ends the wrong way round */
    CHECK(nic_settings_write(d, v, 5, p) == -1 && !memcmp(v, w, 256));
    p[4] = 100;
    CHECK(nic_settings_write(d, v, 5, p) == 1);

    for (unsigned g = 0; g < 16; g++)                    /* the cells */
        CHECK(!nic_settings_keep(&io, v, g));
    CHECK(!nic_cells_open(&cells, &fio) && !nic_settings_read(d, &io, w) && !memcmp(v, w, 256));
    uint8_t c[12] = {0};
    c[1] = 200;                                          /* 65 of another table */
    CHECK(!put(&cells, NIC_SETTINGS_CELL + 8, c));
    CHECK(nic_settings_read(d, &io, w) == 1 && w[65] == 128 && w[84] == 100);
    er(0, 0), er(0, 1);
    CHECK(!nic_cells_open(&cells, &fio));
    CHECK(nic_settings_read(d, &io, w) > 0);             /* an empty sector: as delivered */
    nic_settings_fresh(d, v);
    CHECK(!memcmp(v, w, 256));
}

/* a page's table: `| nr | value | range | delivered |`, a number or `a–b`, bold or
 * not; the numbers it gives against the program's */
static void page(const char *dir, const char *name, const nic_settings_def *d)
{
    char path[512], line[1024];
    size_t seen = 0;
    int here = 0;
    snprintf(path, sizeof path, "%s/%s/FIRMWARE.md", dir, name);
    FILE *f = fopen(path, "r");
    CHECK(f);
    if (!f) return;
    while (fgets(line, sizeof line, f)) {
        if (!strncmp(line, "## ", 3)) here = strstr(line, "The settings") != 0;
        if (!here) continue;
        char *cell[8], *s = line;
        int n = 0;
        while (n < 8 && (s = strchr(s, '|'))) { *s++ = 0; cell[n++] = s; }
        if (n != 5) continue;
        int nr = atoi(cell[0] + strspn(cell[0], " *"));
        char *dash = strstr(cell[0], "–");
        int last = dash ? atoi(dash + strlen("–")) : nr;
        if (nr <= 0) continue;
        for (int k = nr; k <= last; k++) {
            const nic_setting *r = 0;
            for (size_t i = 0; i < d->n; i++) if (d->rows[i].nr == k) r = &d->rows[i];
            CHECK(r);
            if (!r) { fprintf(stderr, "  %s: %d is not in the program\n", name, k); continue; }
            seen++;
            char *to = strstr(cell[2], "–");
            int ok = atoi(cell[2]) == r->lo && to && atoi(to + strlen("–")) == r->hi
                     && atoi(cell[3]) == r->fresh;
            if (!ok) { fails++; fprintf(stderr, "  %s: %d differs from the program\n", name, k); }
        }
    }
    fclose(f);
    CHECK(seen == d->n);
}

int main(int argc, char **argv)
{
    unit(&nic_settings_jansky);
    unit(&nic_settings_marconi);
    const char *dir = argc > 1 ? argv[1] : 0;
    if (dir) {
        page(dir, "jansky", &nic_settings_jansky);
        page(dir, "marconi", &nic_settings_marconi);
    }
    if (fails) {
        printf("test_settings: %d FAILED\n", fails);
        return 1;
    }
    printf("test_settings: all passed (Jansky %zu values, Marconi %zu%s)\n", nic_settings_jansky.n,
           nic_settings_marconi.n, dir ? ", the pages the same" : "");
    return 0;
}
