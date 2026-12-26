<div align="center">

# Ratatoskr: the firmware

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Ratatoskr](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**A firmware of its own**, on Zephyr in Nordic's nRF Connect SDK as Iris's is, with NIC-SDK's
modules for the nPM1300 and the boot log and `core/proto`'s portable C beneath it: the packet, the
tag, the acknowledgement of [`../LINK.md`](../LINK.md).

## 1 The sleep

**System ON idle with all 512 KB of RAM kept, 4.3 µA**, the processor's real-time counter on the
32.768 kHz crystal waking it at the slot the last acknowledgement gave. The RAM keeps the ring of
unacknowledged packets — a day is 144 × 27 B — so the RRAM is not written for it. Asleep the unit
draws ~7 µA in all: the processor, the nPM1300's 0.8 µA, the radio's 1.62 µA, the `BMP585`'s 0.55
µA; the probes' branches are off.

## 2 The wake, every ten minutes

1. The two probes' feeds on (`LED2`, `LED0`), their buses' pins joined with the pads' own pull-ups
   beside the probe's, so a probe that is not plugged in reads as no answer; the `SHT45`s and the
   `BMP585` read — milliseconds; the cell and its thermistor by the nPM1300.
2. The feeds off and the four pins let go, so nothing feeds a dark probe.
3. A charge that the nPM1300's timers have stopped — ten minutes of trickle, seven hours in all — is
   released where the cell's temperature allows it (`HARDWARE.md` §1).
4. The packet built and sent in the slot; the acknowledgement awaited; a setting applied if one
   came. With a packet in the ring, one more wake five minutes later sends it (`../LINK.md` §2).
5. Back to sleep.

The tips of Imber, where fitted, wake it for microseconds and are counted.

## 3 The heater

**When the humidity has stood over ~90 % for hours** — the grass at night, fog — the `SHT45`'s
polymer takes up water and reads high, a reversible creep; Sensirion's single-shot scheme drives it
out (its creep application note): **0.1 s pulses of the "200 mW" command every 2 s for two minutes**
— the heater's 10 % duty at most (the datasheet, §4.9) — then two minutes to cool to the air. At 2.5
V the "200 mW" command gives ~115 mW at ~45 mA, 76 mA at most, inside the LDO's 150 mA; the LDO
holds its 2.5 V under that from a cell above ~3.0 V, and below it the heater rests. **It runs right
after a regular read,** so the next read finds the sensor cooled; when the humidity says, by day or
by night, and once at dawn to dry the 5 cm probe of its dew. ~0.08 mAh an event.

## 4 The shelf

Built, charged, programmed: a command puts the nPM1300 into ship mode, 370 nA; the magnet on the
`SHPHLD` reed, or the panel plugged in, wakes it. Held over ten seconds the same reed power-cycles
the part — the hard reset. Stored part-charged.

## 5 The floor

At 2.7 V the cell is empty for this unit, 0.1 V over the nPM1300's own cut (`HARDWARE.md` §1): the
boot log written, the nPM1300 sent to ship mode, the panel's `VBUS` the way back. It is the way back
after any reset of a cell under 2.9 V too: the cut is at its default again, 2.8 V falling and 2.9 V
rising, and the part does not start under it by the cell alone (PS v1.1, §7.2).

## 6 Its description

Its place — latitude, longitude, the ground's height, from the handset's GNSS at commissioning or
typed — and its sensors' heights, fixed by the construction, written once into the head's mirror
beside its profile.

## 7 The start and the boot log

**A start is a reset; a wake from sleep is none.** The start's steps:

| # | step | what is done |
|---|---|---|
| 1 | `clock` | the 32.768 kHz crystal running, the counter on it |
| 2 | `pmic` | the nPM1300 answers, with every register at its default after a reset of its own: its `RSTCAUSE` read; the `VSYS` threshold set to 2.6 V, `BUCK1` to 2.4 V, `LED0` and `LED2` to the host; the charge's current, its 3.6 V, its thermistor and cold limit, the trickle threshold 2.5 V (`BCHGVTRICKLESEL`) written, a stopped charge released and the charge switched on; the cell read |
| 3 | `settings` | the unit's set read from the RRAM: its number, its key, its link |
| 4 | `baro` | the `BMP585` answers |
| 5 | `probe_down` | its feed on, the `SHT45` at 5 cm answers, the feed off — left off for a day where the start before ended in this step by `vsyslow`: a shorted lead pulls `VSYS` under the cut |
| 6 | `probe_up` | the same at 2 m |
| 7 | `radio` | the SX1262 reset, `BUSY` low, its crystal's supply set on `DIO3` — 1.8 V, which has to stay 0.2 V under the rail —, its band and spreading factor set |
| 8 | `first_packet` | the first packet acknowledged, the slot taken; on LoRaWAN the join |

A step that fails is written with its result — `absent`, `wrong`, `timeout`, `error` — and the unit
goes on with what answered, an absent value flying as `0x8000` (`../LINK.md` §3).

**The boot log is NIC-SDK's** (`BOOTLOG.md` there): a record of 64 B a start, the last 64 starts
kept through power-off, the same record and the same line of text as every unit's. The unit gives
its names:

| the record's field | the unit's |
|---|---|
| the reset's flags | the processor's `RESETREAS`, its bits in their order (nRF54LM20A datasheet v1.0, 5.8.11.1): `pin`, `watchdog0`, `watchdog1`, `ctrlap_soft`, `ctrlap_hard`, `ctrlap_pin`, `soft`, `lockup`, `system_off`, `lpcomp`, `debug`, `grtc`, `nfc`, `tamper`, `vbus`; none is a power-on |
| the power chip's cause | the nPM1300's `RSTCAUSE` as read, bits 0–6 (product specification v1.1, 7.8.1.4): `shipmodeexit`, `bootmonitortimeout`, `watchdogtimeout`, `longpresstimeout`, `thermalshutdown`, `vsyslow`, `swreset` |
| the firmware | its version's two bytes and 0 |
| the cell | mV at the start, the nPM1300's reading |
| the steps | the eight above |
| its own byte | `ring`: the packets in the ring not yet acknowledged when the run ended, carried in RAM through a soft reset, lost by any other |
| the fatal reason | Zephyr's: `cpu_exception`, `spurious_irq`, `stack_chk_fail`, `kernel_oops`, `kernel_panic`; its address the stacked PC |
| the end | `cell` at the floor (§5) and `command` for the shelf (§4), both written before the ship mode; `fault`, `watchdog`, `restart`; `unknown` after the reed's power cycle (§4) or the cell pulled, the power chip's cause saying which |
| not filled | UTC, the unit having no clock of the day; the commit; the temperature; the image's bits |

**In the processor's own RRAM**, in the store the settings lie in (Zephyr's NVS), a record an entry,
its place the start's number modulo 64. It is written once the store is up and again after each
step, so a start that hangs shows the step it hung in, `timeout`, written by the start after it. A
run's end is written into its own record: at once when the run ends in order, else by the next start
from the fault handler's words in RAM or from the reset's cause. After a power cut nothing is left
and the end stays not known. A record whose CRC-32 fails is left out.

**It is read through the receiver** ([`../LINK.md`](../LINK.md) §6): setting 255 in an
acknowledgement, the record in two packets at the next wake; after a start the unit's packets say so
in their flags until one is acknowledged. The box has no service connector (`HARDWARE.md` §4).
