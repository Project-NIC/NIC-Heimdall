<div align="center">

# Arke: the firmware

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Arke](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**A firmware of its own**, on Zephyr in Nordic's nRF Connect SDK as Iris's is, with NIC-SDK's boot
log and `core/proto`'s portable C beneath: the packet, the tag, the acknowledgement of
[`../LINK.md`](../LINK.md). Asleep between its wakes, 4.3 µA with all its RAM.

## 1 The wake, every ten minutes

1. Arm B is fed for as long as the slowest sensor due at this wake needs.
2. Every sensor, bought or a house MOD, measures from power-up; its warm-up is waited out.
3. Arke reads every slave that is due as Palatine would, block by block, and cuts arm B.
4. Arm A's ten minutes are closed: the wind's mean and its highest reading.
5. The BMS and the MPPT read on the pack's pair.
6. Arke's own block — the second, the box's climate and the pressure (`../LINK.md` §3) — and the
   sensors' packed into packets of at most 51 B, seven at the most, sent in Arke's slot,
   acknowledged per part. Seven hold 252 B of blocks; what does not fit waits for the next wake,
   first in its order.

**The wind between the wakes** is read every 10 s on arm A: its speed's mean, its direction's mean
taken as a vector, and the highest speed read, which goes as one register more in its block.

**What is set, and by whom:** each arm **always fed** or **fed for reads**; each sensor its interval
— every wake, or every hour — and its warm-up in seconds. The set is written at commissioning, with
A always fed and B for reads to begin with.

### When the pack weakens

By the BMS's own state of charge, the two limits settings:

| the pack | arm A | arm B |
|---|---|---|
| over 40 % | always fed | for its reads |
| 20–40 % | **fed for its reads as B is**: a minute's wind in ten, without the mean and the gusts | for its reads |
| under 20 % | off | off: Arke sends its own block and its pack's state alone |

Back up each step 10 % higher, so it does not flutter. The packet's weak-cell flag stands from the
first step, so whoever reads the wind knows which it is. A BMS that gives no answer is taken as a
weak pack.

## 2 The clock

**Heimdall's own discipline loop, `core/proto/nic_kronos.c`, on the GNSS's PPS** — a fix a day, the
32.768 kHz crystal between. Arke's records carry their own time in its own block, with Iris or
without it.

## 3 The description

What hangs on Arke is written into the head's mirror from the handset at commissioning, as
Ratatoskr's description is (`../ratatoskr/FIRMWARE.md` §6): each sensor's address on Arke with its
profile, Arke's place — latitude, longitude, the ground's height, from the handset's GNSS or typed —
and its sensors' heights. The radio link carries none of it.

## 4 The start and the boot log

| # | step | what is done |
|---|---|---|
| 1 | `clock` | the module's 32.768 kHz crystal running, the beat on it |
| 2 | `settings` | the set read from the RRAM: its number, its key, its link, its arms |
| 3 | `climate` | the `SHT45` answers |
| 4 | `baro` | the `BMP585` answers |
| 5 | `radio` | the SX1262 reset, `BUSY` low, its crystal's supply set on `DIO3`, 1.8 V, its channel and spreading factor set |
| 6 | `gnss` | the receiver answers; the fix is the day's, not the start's |
| 7 | `pack` | the BMS and the MPPT answer on the pack's pair |
| 8 | `arm_a` | arm A fed, its current read, every slave read once |
| 9 | `arm_b` | the same on arm B |
| 10 | `first_packet` | its first packet acknowledged, the slot taken |

A step that fails is written with its result and the start goes on; an arm that draws nothing is
reported. **The boot log is NIC-SDK's** (`BOOTLOG.md` there), kept and named as Iris's
(`../iris/FIRMWARE.md` §5), with these ten steps and no byte of its own; a record is asked through
the link (`../LINK.md` §6). **Its firmware goes in over the USB socket**, as Iris's
(`../iris/FIRMWARE.md` §7), never over the air.
