/* The head's ingest above its pins, as mayak/FIRMWARE.md §6 describes it: every good trunk frame
 * into its second's bucket, two buckets open; a second closed one second after its end, a slot no
 * frame arrived for made a FILLER, *no data arrived*; each address's frames through its recording
 * rule into its buffer; a buffer a segment at 16 kB or 8 s after its first record, handed to the
 * writer the firmware gives (the MLF writer, on both cards). A frame repaired after its second
  * closed goes into its unit's buffer as a record with an older second, kept. Only samples and their
 * FILLERs, kinds 0 and 3, are numbered and have a place in a second: a frame of another kind stands
 * beside the sample of its number, asks for nothing and takes no place. A frame number passed
 * over is asked for once, by RESEND, of the card, which holds what it sent three quarters of a
 * second more. */
#ifndef NIC_INGEST_H
#define NIC_INGEST_H

#include <stddef.h>
#include <stdint.h>

#include "nic_proto.h"
#include "hnrc.h"
#include "hmlf.h"

#define NIC_INGEST_UNITS   32u      /* the station's ceiling, in any mix over the cards */
#define NIC_INGEST_ROWS    256u
#define NIC_SPOOL_BYTES    16384u
#define NIC_SPOOL_SECONDS  8u
#define NIC_INGEST_REPORTS 64u      /* REPORT and PORTS frames waiting for their second's close */


typedef struct {
    uint8_t addr, rows, blocks;     /* blocks: a ModBus payload, kept per block */
    hmlf_rule rule;
} nic_ingest_unit;

typedef struct {
    uint32_t second;
    uint8_t open;
    uint8_t have[NIC_INGEST_UNITS][NIC_INGEST_ROWS / 8];
    uint8_t head[NIC_INGEST_UNITS][NIC_INGEST_ROWS][2];      /* kind, status */
    uint8_t data[NIC_INGEST_UNITS][NIC_INGEST_ROWS][NIC_PAYLOAD];
} nic_bucket;

typedef struct {
    uint32_t second;
    uint8_t used, unit, frame, kind, status, data[NIC_PAYLOAD];
} nic_report;

typedef struct {
    uint8_t bytes[NIC_SPOOL_BYTES + 512];
    hnrc_record recs[NIC_SPOOL_BYTES / 9 + 16];
    size_t n, used;
    uint32_t first_second;
} nic_spool;

/* RESEND frame · unix.0 for `addr`, to go out on its trunk in a gap */
typedef void (*nic_ask_fn)(void *ctx, uint8_t addr, uint8_t frame, uint8_t unix0);
#define NIC_ASK_MOST       16u      /* a longer gap is a trunk that was down, not a frame lost */

typedef int (*nic_segment_fn)(void *ctx, uint8_t addr, const hnrc_record *recs, size_t n);

typedef struct {
    uint8_t idx[256];                /* address → unit, 0xFF none */
    nic_ingest_unit units[NIC_INGEST_UNITS];
    uint8_t nunits;
    nic_bucket b[2];
    hmlf_selector sel[NIC_INGEST_UNITS];
        nic_spool spool[NIC_INGEST_UNITS];
    nic_report reports[NIC_INGEST_REPORTS];

    nic_segment_fn segment;
        nic_ask_fn ask;                  /* set after init; NULL asks for nothing */
    void *ctx;
    uint64_t next[NIC_INGEST_UNITS]; /* the period due after the newest heard; 0 none yet */
    uint32_t asked;
    uint32_t dropped, repaired, holes, segments;
} nic_ingest;

void nic_ingest_init(nic_ingest *g, nic_segment_fn segment, void *ctx);
int nic_ingest_add(nic_ingest *g, const nic_ingest_unit *u);

enum { NIC_IN_STORED = 0, NIC_IN_REPAIRED, NIC_IN_DROPPED, NIC_IN_APART };
/* A trunk frame as it arrived: its CRC, its address, its second. NIC_IN_APART: a frame of a kind
 * that is no sample, the caller's to dispatch by it (§9) — a card's own among them; a unit's REPORT
 * or PORTS is kept here too, behind its second's samples. */
int nic_ingest_frame(nic_ingest *g, const uint8_t trunk[NIC_TRUNK_LEN]);
/* At one second past the end of `second`: its holes filled, its frames selected and spooled, the
 * buffers whose 8 s are up written. */
void nic_ingest_close(nic_ingest *g, uint32_t second);
/* The 12 V lost: every buffer written now. */
void nic_ingest_flush(nic_ingest *g);

#endif
