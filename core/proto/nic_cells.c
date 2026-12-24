/* The configuration cells; see nic_cells.h. */
#include "nic_cells.h"

#include <string.h>

#include "nic_load.h"
#include "nic_proto.h"

static int erased(const uint8_t *b)
{
    for (unsigned i = 0; i < NIC_CELL; i++)
        if (b[i] != 0xFF)
            return 0;
    return 1;
}

static int good(const uint8_t *b, uint16_t *id)
{
    uint16_t crc = nic_crc16(b, 14);
    if (erased(b) || (uint16_t)(b[14] | b[15] << 8) != crc)
        return 0;
    *id = (uint16_t)(b[0] | b[1] << 8);
    return 1;
}

static int cell_at(nic_cells *c, unsigned sector, uint16_t i, uint8_t b[NIC_CELL])
{
    return c->io.read(c->io.ctx, (sector * NIC_CELLS + i) * NIC_CELL, b, NIC_CELL) ? -1 : 0;
}

static int program(nic_cells *c, unsigned sector, uint16_t i, uint16_t id,
                   const uint8_t value[NIC_CELL_VALUE])
{
    uint8_t b[NIC_CELL];
    b[0] = (uint8_t)id;
    b[1] = (uint8_t)(id >> 8);
    memcpy(b + 2, value, NIC_CELL_VALUE);
    uint16_t crc = nic_crc16(b, 14);
    b[14] = (uint8_t)crc;
    b[15] = (uint8_t)(crc >> 8);
    return c->io.program(c->io.ctx, (sector * NIC_CELLS + i) * NIC_CELL, b) ? -1 : 0;
}

int nic_cells_open(nic_cells *c, const nic_cells_io *io)
{
    uint8_t b[NIC_CELL];
    uint16_t id;
    c->io = *io;
    c->count = 0;
    c->sector = 1;                             /* the first write starts sector 0 */
    c->next = 0;
    for (unsigned s = 0; s < 2; s++) {
        if (cell_at(c, s, 0, b))
            return -1;
        if (!good(b, &id) || id != NIC_CELL_HEAD)
            continue;                          /* a copy cut short, or never begun */
        uint32_t n = (uint32_t)b[2] | (uint32_t)b[3] << 8 | (uint32_t)b[4] << 16 | (uint32_t)b[5] << 24;
        if (n > c->count) {
            c->count = n;
            c->sector = (uint8_t)s;
        }
    }
    for (uint16_t i = 0; c->count && i < NIC_CELLS; i++) {
        if (cell_at(c, c->sector, i, b))
            return -1;
        if (!erased(b))
            c->next = (uint16_t)(i + 1);       /* past every cell written, a torn one too */
    }
    return 0;
}

int nic_cells_get(nic_cells *c, uint16_t id, uint8_t value[NIC_CELL_VALUE])
{
    uint8_t b[NIC_CELL];
    uint16_t k;
    for (uint16_t i = c->next; i-- > 1;) {
        if (cell_at(c, c->sector, i, b))
            return -1;
        if (good(b, &k) && k == id) {
            memcpy(value, b + 2, NIC_CELL_VALUE);
            return 0;
        }
    }
    return -1;
}

int nic_cells_rewrite(nic_cells *c)
{
    uint8_t b[NIC_CELL], head[NIC_CELL_VALUE] = {0};
    unsigned to = c->sector ^ 1u;
    uint32_t count = c->count + 1;
    uint16_t k, live = 0, next = 1;
    for (uint16_t i = c->next; i-- > 1;) {     /* newest first: the first seen of an id is its last */
        if (cell_at(c, c->sector, i, b))
            return -1;
        if (!good(b, &k))
            continue;
        int seen = 0;
        for (uint16_t j = 0; j < live && !seen; j++)
            seen = c->id[j] == k;
        if (!seen) {
            c->id[live] = k;
            c->at[live++] = i;
        }
    }
    if (c->io.erase(c->io.ctx, to))
        return -1;
    for (uint16_t j = live; j-- > 0; next++)   /* copied oldest first, the order kept */
        if (cell_at(c, c->sector, c->at[j], b) || program(c, to, next, c->id[j], b + 2))
            return -1;
    head[0] = (uint8_t)count;
    head[1] = (uint8_t)(count >> 8);
    head[2] = (uint8_t)(count >> 16);
    head[3] = (uint8_t)(count >> 24);
    if (program(c, to, 0, NIC_CELL_HEAD, head))   /* the last: from here on the copy is in use */
        return -1;
    c->count = count;
    c->sector = (uint8_t)to;
    c->next = next;
    return 0;
}

int nic_cells_put(nic_cells *c, uint16_t id, const uint8_t value[NIC_CELL_VALUE])
{
    if (id == 0xFFFF || id == NIC_CELL_HEAD)
        return -1;
    if ((!c->count || c->next >= NIC_CELLS) && (nic_cells_rewrite(c) || c->next >= NIC_CELLS))
        return -1;
    if (program(c, c->sector, c->next, id, value))
        return -1;
    c->next++;
    return 0;
}

static uint32_t set_crc(const uint16_t *ids, const uint8_t (*values)[NIC_CELL_VALUE], size_t n)
{
    uint32_t crc = 0;
    for (size_t i = 0; i < n; i++) {
        uint8_t idb[2] = {(uint8_t)ids[i], (uint8_t)(ids[i] >> 8)};
        crc = nic_crc32(crc, idb, 2);
        crc = nic_crc32(crc, values[i], NIC_CELL_VALUE);
    }
    return crc;
}

int nic_cells_put_set(nic_cells *c, const uint16_t *ids, const uint8_t (*values)[NIC_CELL_VALUE],
                      size_t n)
{
    uint8_t check[NIC_CELL_VALUE] = {0};
    uint32_t crc = set_crc(ids, values, n);
    if (n > 255 || c->next + n + 1 > NIC_CELLS) {   /* the set and its check in one sector */
        if (nic_cells_rewrite(c) || c->next + n + 1 > NIC_CELLS)
            return -1;
    }
    for (size_t i = 0; i < n; i++)
        if (nic_cells_put(c, ids[i], values[i]))
            return -1;
    check[0] = (uint8_t)n;
    check[4] = (uint8_t)crc;
    check[5] = (uint8_t)(crc >> 8);
    check[6] = (uint8_t)(crc >> 16);
    check[7] = (uint8_t)(crc >> 24);
    return nic_cells_put(c, NIC_CELL_SET, check);
}

int nic_cells_get_set(nic_cells *c, const uint16_t *ids, uint8_t (*values)[NIC_CELL_VALUE], size_t n)
{
    uint8_t check[NIC_CELL_VALUE];
    if (nic_cells_get(c, NIC_CELL_SET, check) || check[0] != n)
        return -1;
    for (size_t i = 0; i < n; i++)
        if (nic_cells_get(c, ids[i], values[i]))
            return -1;
    uint32_t crc = (uint32_t)check[4] | (uint32_t)check[5] << 8 | (uint32_t)check[6] << 16
                   | (uint32_t)check[7] << 24;
    return set_crc(ids, (const uint8_t (*)[NIC_CELL_VALUE])values, n) == crc ? 0 : -1;
}
