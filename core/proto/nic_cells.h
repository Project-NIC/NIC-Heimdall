/* The configuration cells, as core/PROTOCOL.md §7 fixes them: in the MCU's own flash, two 8 KB
 * sectors of 512 cells of 16 B — the H5's quad-word, one program operation each — in turns. Cells
 * are appended to the one in use, the last good cell per id read; when it is full, and once a
 * year, the live set is copied to the other, whose head cell is written last and makes it the one
 * in use. The old sector stands until then, so power lost at any point loses nothing. A cell is
 * id 2 B · value 12 B · CRC-16 2 B; erased flash, all 0xFF, is a free cell. The persisted
 * set carries one check over the whole of it, in a cell of its own. The flash is the firmware's,
 * reached through callbacks. */
#ifndef NIC_CELLS_H
#define NIC_CELLS_H

#include <stddef.h>
#include <stdint.h>

#define NIC_CELL        16u
#define NIC_CELL_VALUE  12u
#define NIC_CELLS       512u         /* a sector's, its head cell the first */
#define NIC_CELL_HEAD   0xFFFDu      /* the head cell: the copy's count 4 · reserved 8 */
#define NIC_CELL_SET    0xFFFEu      /* the set's check: count 1 · reserved 3 · CRC-32 4 · reserved 4 */

/* A cell the flash reports with a double error is a torn one: read gives it back as zeros, which
 * fail the check, and 0. Not 0 is a flash that does not answer, and the cells do not open. */
typedef struct {
    int (*read)(void *ctx, uint32_t offset, uint8_t *b, size_t n);
    int (*program)(void *ctx, uint32_t offset, const uint8_t cell[NIC_CELL]);
    int (*erase)(void *ctx, unsigned sector);      /* 0 or 1; offsets above run over both */
    void *ctx;
} nic_cells_io;

typedef struct {
    nic_cells_io io;
    uint32_t count;                     /* the copy's count, 0 while neither sector is in use */
    uint8_t sector;                     /* the one in use */
    uint16_t next;                      /* its first cell free to append to */
    uint16_t id[NIC_CELLS], at[NIC_CELLS];   /* scratch for a rewrite: the live ids, their cells */
} nic_cells;

/* The sector in use found by its head cell, the append point past every cell written, good or
 * torn. With neither in use the cells are empty, and the first write starts a sector. */
int nic_cells_open(nic_cells *c, const nic_cells_io *io);
/* The last good value of an id: 0 found, -1 none. */
int nic_cells_get(nic_cells *c, uint16_t id, uint8_t value[NIC_CELL_VALUE]);
/* Append; from a full sector the live set moves to the other one first. */
int nic_cells_put(nic_cells *c, uint16_t id, const uint8_t value[NIC_CELL_VALUE]);
/* The live set copied to the other sector — the yearly refresh, and what a full sector does. On
 * a failure the sector in use stays the one in use. */
int nic_cells_rewrite(nic_cells *c);
/* The persisted set: each id's cell, then the check over them all, in the order given. */
int nic_cells_put_set(nic_cells *c, const uint16_t *ids, const uint8_t (*values)[NIC_CELL_VALUE],
                      size_t n);
/* 0 when every id is there and the check over their last values holds; -1 is no set: boot fresh. */
int nic_cells_get_set(nic_cells *c, const uint16_t *ids, uint8_t (*values)[NIC_CELL_VALUE], size_t n);

#endif
