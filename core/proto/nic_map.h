/* The head's hourly map of the two wide receivers, Jansky and Marconi, as ../archive/MLF.md (*The
 * hourly map*) and ../../mayak/FIRMWARE.md §6 fix it: a unit's records, read by their codes from
 * the segments the archive is given, make for each band and each named station the least, the mean
 * and the highest level of every minute; a value that moved by more than its usual scatter leaves
 * by itself, and so do the strongest strokes and the texts and results no map shows.
 *
 * What comes out is ordinary records of the series of address NIC_MAP_ADDR, blocks of
 * `module · length · data`, handed over as segments as the ingest hands a unit's; the archive, the
 * uplink and the rules know nothing special of them. Every record carries the last second of its
 * minute, a map that of its hour, so the series' seconds never go back. */
#ifndef NIC_MAP_H
#define NIC_MAP_H

#include <stddef.h>
#include <stdint.h>

#include "nic_proto.h"
#include "hnrc.h"
#include "hmlf.h"

#define NIC_MAP_ADDR      0x01u    /* the head's products, beside its event log 0x00 */
#define NIC_MAP_UNITS     4u
#define NIC_MAP_BANDS     128u     /* each 2^17 steps of the unit's own frequency */
#define NIC_MAP_STATIONS  32u      /* named by the settings, a unit */
#define NIC_MAP_ROWS      (NIC_MAP_BANDS + NIC_MAP_STATIONS)
#define NIC_MAP_COLUMNS   60u
#define NIC_MAP_WAIT      15u      /* s past a minute's end: the spool's 8 and a repair's */
#define NIC_MAP_STROKES   32u      /* the strongest of a minute sent one by one */
#define NIC_MAP_SOURCES   16u      /* persistent sources, the strongest record of each code */
#define NIC_MAP_COPIES    256u     /* a minute's texts and results */
#define NIC_MAP_SEGMENT   16384u

enum { NIC_MAP_ROW = 1, NIC_MAP_VALUE, NIC_MAP_COUNT, NIC_MAP_RECORD };     /* the module */
enum { NIC_MAP_BAND = 0, NIC_MAP_STATION };                                /* what a row is */

#define NIC_MAP_ROW_HEAD  12u
#define NIC_MAP_ROW_LEN   (NIC_MAP_ROW_HEAD + 3u * NIC_MAP_COLUMNS)
#define NIC_MAP_VALUE_LEN 8u
#define NIC_MAP_COUNT_LEN (4u + 2u * NIC_MAP_COLUMNS)

typedef struct {
    uint8_t sec, frame, status, len, data[NIC_PAYLOAD];
} nic_map_copy;

typedef struct {
    uint32_t n, sum;
    uint8_t lo, hi;
} nic_map_cell;

typedef struct {
    uint32_t minute;
    uint8_t open, any;
    nic_map_cell cell[NIC_MAP_ROWS];
    uint32_t strokes, others;
    nic_map_copy stroke[NIC_MAP_STROKES], source[NIC_MAP_SOURCES], copy[NIC_MAP_COPIES];
    uint16_t nstroke, nsource, ncopy;
} nic_map_minute;

typedef struct {
    uint8_t last, prev;            /* the value sent last · the last minute's */
    uint8_t silent;                /* empty minutes on end */
    uint16_t scatter;              /* the mean step from minute to minute, 2^-8 of a level step */
} nic_map_track;

typedef struct {
    uint8_t addr, slots;           /* the unit's first address and its slots */
    uint8_t nstations;
    uint32_t freq[NIC_MAP_STATIONS];
    uint8_t reach[NIC_MAP_STATIONS];
    nic_map_minute m[2];
    uint32_t closed;               /* the last minute closed */
    uint8_t have_closed;
    uint32_t hour;
    uint8_t hour_open;
    uint8_t cells[NIC_MAP_ROWS][3][NIC_MAP_COLUMNS];
    uint16_t counts[2][NIC_MAP_COLUMNS];
    nic_map_track track[NIC_MAP_ROWS];
} nic_map_unit;

typedef int (*nic_map_out)(void *ctx, uint8_t addr, const hnrc_record *recs, size_t n);

typedef struct {
    nic_map_unit u[NIC_MAP_UNITS];
    uint8_t n;
    nic_map_out out;
    void *ctx;
    uint32_t late, full, failed;   /* records past their minute · copies past the bound · segments */
    uint8_t bytes[NIC_MAP_SEGMENT];
    hnrc_record recs[NIC_MAP_SEGMENT / 16u];
    size_t nrecs, used, raw;
} nic_map;

void nic_map_init(nic_map *m, nic_map_out out, void *ctx);
/* A unit by its first address and its count of slots. */
int nic_map_add(nic_map *m, uint8_t addr, uint8_t slots);
/* A station that gets a row of its own: its frequency and how far from it still counts, both in
 * the unit's steps. */
int nic_map_station(nic_map *m, uint8_t addr, uint32_t freq, uint8_t reach);
/* A segment's records as the archive is given them; those of other units are passed over. */
void nic_map_records(nic_map *m, uint8_t addr, const hnrc_record *recs, size_t n);
/* Once a second: the minutes that ended NIC_MAP_WAIT ago closed, and the hours with them. */
void nic_map_tick(nic_map *m, uint32_t second);
/* The 12 V lost: every minute and hour as it stands. */
void nic_map_flush(nic_map *m);

/* A level of the station's scale (1–16383, 2^-6 dB) as a map's byte: 0.5 dB a step, 255 the top,
 * 1 the bottom and all under it; 0 is kept for *nothing measured*. */
uint8_t nic_map_level(uint16_t level);

#endif
