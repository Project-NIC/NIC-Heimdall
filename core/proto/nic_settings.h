/* The settings of Jansky and Marconi, as ../../jansky/FIRMWARE.md §8 and ../../marconi/FIRMWARE.md
 * §8 fix them: one table of 256 values, a byte each, read and written in pages of 16. A number both units have means the same on both. The H523 checks,
 * keeps and hands over the table; the module works by it. A page is taken whole or refused whole.
 * Values 1–15 belong to the site: a reset leaves them. */
#ifndef NIC_SETTINGS_H
#define NIC_SETTINGS_H

#include <stddef.h>
#include <stdint.h>

#define NIC_SETTINGS       256u
#define NIC_SETTINGS_PAGE  16u
#define NIC_SETTINGS_SITE  15u         /* values 1 to 15 */
#define NIC_SETTINGS_CELL  0x0200u     /* the cells' ids: this + 2 × page + half, 8 values each */

typedef struct {
    uint8_t nr, lo, hi, fresh;     /* fresh: as delivered */
} nic_setting;

typedef struct {
    const nic_setting *rows;
    size_t n;
    const uint8_t (*order)[2];         /* pairs of numbers, the first's value never above the second's */
    size_t norder;
} nic_settings_def;

extern const nic_settings_def nic_settings_jansky, nic_settings_marconi;

/* As delivered: everything on. */
void nic_settings_fresh(const nic_settings_def *d, uint8_t v[NIC_SETTINGS]);
/* The same, the site's values left as they are: what HARD_RESET does. */
void nic_settings_reset(const nic_settings_def *d, uint8_t v[NIC_SETTINGS]);
/* A page as written: 1 taken and something changed, 0 nothing changed, -1 refused — a value out of
 * its range, a number not used that is not zero, a pair the wrong way round. */
int nic_settings_write(const nic_settings_def *d, uint8_t v[NIC_SETTINGS], unsigned page,
                       const uint8_t in[NIC_SETTINGS_PAGE]);

/* The cells, through nic_cells_put and nic_cells_get: a page kept, and all read at the start. A
 * cell missing or a value the table does not take reads as delivered; the count of such cells. */
typedef struct {
    int (*put)(void *ctx, uint16_t id, const uint8_t value[12]);
    int (*get)(void *ctx, uint16_t id, uint8_t value[12]);
    void *ctx;
} nic_settings_io;
int nic_settings_keep(const nic_settings_io *io, const uint8_t v[NIC_SETTINGS], unsigned page);
int nic_settings_read(const nic_settings_def *d, const nic_settings_io *io, uint8_t v[NIC_SETTINGS]);

#endif
