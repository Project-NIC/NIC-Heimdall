/* The card's data path without its hardware, as bifrost/FIRMWARE.md §6–§8 describe it: the slot
 * check, the circular buffer per unit — a frame written when it arrives, read at its own period
 * plus the card's delay, as the frame or as a FILLER with its reason — the segment table, the
 * PORTS frame, and an Argus's tiling of four sondes under one NUMBER. The firmware gives it the
 * arrival times and the periods; the timers, DMA and USARTs stay the firmware's. */
#ifndef NIC_CARD_H
#define NIC_CARD_H

#include <stddef.h>
#include <stdint.h>

#include "nic_proto.h"

#define NIC_BIFROST_DELAY 96u
#define NIC_ARGUS_DELAY   16u
#define NIC_CARD_DEPTH    192u  /* the same in both roles: a frame stays depth − delay after it has
                                   left, and RESEND is answered from there */

enum nic_filler {               /* a FILLER's reason, payload byte 0 */
    NIC_FILL_MISSING = 1,       /* silent in its slot */
    NIC_FILL_EMPTY = 2,         /* the slot heard, no data */
    NIC_FILL_CORRUPT = 3,       /* two CRC misses */
    NIC_FILL_SLIPPED = 4,       /* the unix.0 · frame check failed */
    NIC_FILL_UNLABELLED = 5     /* the card has no second */
};

/* The slot's window: round start + (slot − 1) × width, ± two guard bytes, in the firmware's
 * ticks. 1 inside. */
int nic_slot_inside(uint32_t arrival, uint32_t round_start, uint8_t slot, uint32_t width,
                    uint32_t byte_time);

/* One period's place in a unit's buffer. */
typedef struct {
    uint32_t period;            /* second · rows + frame, its low 32 bits: the period it belongs to */
    uint8_t state;              /* see nic_card.c */
    uint8_t buf[NIC_TRUNK_LEN]; /* the node's frame lands 3 B in, as the DMA lays it */
} nic_cell;

typedef struct {
    nic_cell *cells;
    uint16_t depth, delay, rows;
    uint8_t addr, slot;         /* the unit's, from the port table */
    uint8_t wrong;              /* frames in a row in the wrong place */
} nic_unitbuf;

void nic_unitbuf_init(nic_unitbuf *u, nic_cell *cells, uint16_t depth, uint16_t delay,
                      uint16_t rows, uint8_t addr, uint8_t slot);

enum nic_arrival {
    NIC_STORED = 0,
    NIC_ASK_RESEND,             /* the first CRC miss: ask RESEND frame · unix.0 once */
    NIC_GIVEN_UP,               /* the second: the period leaves as a FILLER, arrived corrupt */
    NIC_WRONG,                  /* a whole frame in the wrong place or slot: dropped, counted */
        NIC_LADDER,                 /* the third such in a row: the unit goes on the ladder */
    NIC_PASS                    /* a whole frame of a kind that is no sample: straight up, see below */
};

/* A period is second · rows + frame, in 64 bits: a Unix second times 128 does not fit in 32.
 *
 * A spur frame of `len` at buf + 3 for `period` — the period the slot's time says, or the one a
  * RESEND asked for. `inside` is the slot check's verdict on its arrival. The buffer holds samples
 * and an Argus's FILLERs, kinds 0 and 3: a frame of any other kind stands beside its unit's sample and never in its place, so it
 * leaves the buffer untouched and the firmware sends it up at once (nic_card_pass). */
enum nic_arrival nic_unitbuf_arrive(nic_unitbuf *u, uint64_t period, const uint8_t *frame,
                                    size_t len, int inside);
/* The frame of a unit's fourth frame-time: a reply, a report. Its CRC, its unit and its slot checked;
 * NIC_PASS with `out` the trunk frame, stamped with the second its unix.0 names nearest `period`,
 * NIC_WRONG for anything else — a CRC miss there is not asked for again: the asker times out. */
enum nic_arrival nic_card_pass(const nic_unitbuf *u, uint64_t period, const uint8_t *frame,
                               size_t len, uint8_t out[NIC_TRUNK_LEN]);
/* The slot was heard but held no data frame (a CONTROL, junk). */
void nic_unitbuf_heard(nic_unitbuf *u, uint64_t period);
/* What leaves at period `now`: the frame of now − delay, stamped with its second, or a FILLER.
 * `labelled` 0 while the card has no second: every period leaves unlabelled. */
void nic_unitbuf_release(nic_unitbuf *u, uint64_t now, int labelled, uint8_t out[NIC_TRUNK_LEN]);
/* RESEND frame · unix.0 from above, during period `now`: the same frame once more, byte for byte
 * what release gave. 0 when `out` holds it, -1 when the buffer no longer does or it has not left. */
int nic_unitbuf_repeat(nic_unitbuf *u, uint64_t now, uint8_t frame, uint8_t unix0, int labelled,
                       uint8_t out[NIC_TRUNK_LEN]);

/* ------------------------------------------------------------------ the card's own frames */

typedef struct {
    uint8_t addr, port, rung, status;   /* status: 0 running · 1 unranged · 2 ladder · 3 dead ·
                                           4 unknown board · 5 port faulted */
} nic_seg_row;

#define NIC_CARD_UNITS 16u              /* a card's rows in either role, two frames */

/* kind 4: eight rows of four bytes, port order then slot order, zeros for an empty row. `half` 1
 * is rows 1–8, 2 rows 9–16; a Bifrost's frame says which in its `slot` byte,
 * both back to back; an Argus sends half 1 under its first NUMBER and half 2 under its second. */
void nic_segment_table(const nic_seg_row *rows, unsigned half, uint8_t out[NIC_PAYLOAD]);

/* kind 7, the card's map: five sockets' VBUS and CURRENT raw (up first), the leak watch of down
 * ports 1–4, the card's temperature in 0.01 °C, two reserve. */
void nic_ports_payload(const uint16_t vbus[5], const uint16_t current[5], const uint16_t leak[4],
                       int16_t temp, uint8_t out[NIC_PAYLOAD]);

/* ------------------------------------------------------------------ an Argus's tiling */

typedef struct {
    uint8_t payload[NIC_PAYLOAD];
    uint8_t present;            /* bit per position */
    uint8_t flags;              /* the OR of the sondes' ALARM, SUPPLY, FAULT */
    uint8_t worst;              /* the most severe state code */
} nic_tile;

void nic_tile_init(nic_tile *t);
/* A sonde's 8 B payload and its status at its position 0..3. */
void nic_tile_place(nic_tile *t, unsigned pos, uint8_t status, const uint8_t payload[NIC_MINI_PAYLOAD]);
/* The NUMBER's status: the flags OR'd, the most severe code, a seated position with no frame as
 * SENSOR. `seated` the positions the segment table fills. */
uint8_t nic_tile_status(const nic_tile *t, uint8_t seated);

/* ------------------------------------------------------------------ ranging (§4, step 8) */

/* A round trip measured as 2 × route + K in ticks of 2²⁷, K the unit's CCR plus three ticks of
 * the silicon's own: the route. */
int32_t nic_route_of(uint32_t measured, uint32_t ccr);
int32_t nic_median3(int32_t a, int32_t b, int32_t c);

typedef struct {
    int32_t route, candidate;
    uint8_t have, pending, unranged;
    uint32_t outliers, changes;
} nic_ranger;

enum nic_range_action {
    NIC_RANGE_KEEP = 0,     /* within 2 ticks of the stored route: nothing */
    NIC_RANGE_WRITE,        /* write ROUTE to the unit, persist it, report it */
    NIC_RANGE_AGAIN,        /* over 128 ticks off: range again at once before writing anything */
    NIC_RANGE_LOST          /* no return: the last route kept, the unit UNRANGED */
};

/* A median measurement, or `ok` 0 when no return came within the window. */
enum nic_range_action nic_range_update(nic_ranger *r, int ok, int32_t route);

/* ------------------------------------------------------------------ the ladder (§11) */

enum nic_ladder_step { NIC_L_OK = 0, NIC_L_WAIT, NIC_L_OFF, NIC_L_REJOIN, NIC_L_DEAD };

enum nic_ladder_action {
    NIC_LA_NONE = 0,
    NIC_LA_POWER_OFF,       /* the port's feed off — the table re-sent, the slot's status 5 */
    NIC_LA_POWER_ON,
    NIC_LA_DEAD             /* a standing filler, the table with the slot's status 3 */
};

typedef struct {
    uint8_t step, attempts;
    uint32_t since;         /* ms */
} nic_ladder;

#define NIC_LADDER_OFF_MS   1000u
#define NIC_LADDER_WAIT_MS  4000u   /* steps 2 and 4: a rejoin — a wrong rung and a TICK fit in it */
#define NIC_LADDER_TRIES    3u

/* Step 1: the unit marked faulty — silent, slipped, three slot failures, two CRC misses. */
void nic_ladder_fault(nic_ladder *l, uint32_t now);
/* A whole frame from the unit in its place: the ladder left. */
void nic_ladder_alive(nic_ladder *l);
/* Called as time passes, `now` in ms. */
enum nic_ladder_action nic_ladder_tick(nic_ladder *l, uint32_t now);

#endif
