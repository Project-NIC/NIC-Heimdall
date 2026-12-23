<div align="center">

# Ratatoskr: the firmware

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Ratatoskr](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**A firmware of its own on the U535**, `core/proto`'s portable C beneath it: the packet, the tag,
the acknowledgement of [`../LINK.md`](../LINK.md).

## 1 The sleep

**Stop 3 with all 274 KB of SRAM kept, 2.2 µA** (ST DS14217 rev 5), the RTC waking it at the slot
the last acknowledgement gave. The RAM keeps the ring of unacknowledged packets — a day is 144 × 27
B — so no flash is written for it. Asleep the unit draws ~5 µA in all: the U535, the nPM1300's 0.8
µA, the radio's 1.62 µA, the `BMP585`'s 0.55 µA; the probes' branches are off.

## 2 The wake, every ten minutes

1. The two load switches on; the `SHT45`s and the `BMP585` read — milliseconds.
2. The switches off.
3. The packet built and sent in the slot; the acknowledgement awaited; a setting applied if one
   came.
4. Back to Stop 3.

The tips of Imber, where fitted, wake it for microseconds and are counted.

## 3 The heater

**When the humidity has stood over ~90 % for hours** — the grass at night, fog — the `SHT45`'s
polymer takes up water and reads high, a reversible creep; Sensirion's single-shot scheme drives it
out (its creep application note): **0.1 s pulses of the "200 mW" command every 2 s for two minutes**
— the heater's 10 % duty at most (the datasheet, §4.9) — then two minutes to cool to the air. At 2.4
V the "200 mW" command gives ~106 mW at ~44 mA, 73 mA at most, inside the load switch's 100 mA. **It
runs right after a regular read,** so the next read finds the sensor cooled; when the humidity says,
by day or by night, and once at dawn to dry the 5 cm probe of its dew. ~0.07 mAh an event.

## 4 The shelf

Built, charged, programmed: a command puts the nPM1300 into ship mode, 370 nA; the magnet on the
`SHPHLD` reed, or the panel plugged in, wakes it. Held over ten seconds the same reed power-cycles
the part — the hard reset. Stored part-charged.

## 5 The floor

At 2.5 V the cell is empty for this unit: the boot log written, the nPM1300 sent to ship mode, the
panel's `VBUS` the way back.

## 6 Its description

Its place — latitude, longitude, the ground's height, from the handset's GNSS at commissioning or
typed — and its sensors' heights, fixed by the construction, written once into the head's mirror
beside its profile.

## 7 The start and the boot log

**A start is a reset; a wake from Stop 3 is none.** The start's steps:

| # | step | what is done |
|---|---|---|
| 1 | `clock` | the 32.768 kHz crystal running, the RTC on it |
| 2 | `pmic` | the nPM1300 answers on `I2C1`: its `RSTCAUSE` read, the charge's limits written and the charge switched on, the cell read |
| 3 | `cells` | the unit's set read from the flash: its number, its key, its link |
| 4 | `baro` | the `BMP585` answers on `I2C4` |
| 5 | `probe_down` | its switch on, the `SHT45` at 5 cm answers on `I2C2`, the switch off |
| 6 | `probe_up` | the same at 2 m, on `I2C3` |
| 7 | `radio` | the SX1262 reset, `BUSY` low, its crystal's supply set on `DIO3` — 1.8 V, which has to stay 0.2 V under the rail — and `DIO2` given to the RF switch, its band and spreading factor set |
| 8 | `first_packet` | the first packet acknowledged, the slot taken; on LoRaWAN the join |

A step that fails is written with its result — `absent`, `wrong`, `timeout`, `error` — and the unit
goes on with what answered, an absent value flying as `0x8000` (`../LINK.md` §3).

**The boot log is NIC-SDK's** (`BOOTLOG.md` there): a record of 64 B a start, the last 64 starts
kept through power-off, the same record and the same line of text as every unit's. The unit gives
its names:

| the record's field | the unit's |
|---|---|
| the reset's flags | `RCC_CSR`'s OBLRSTF, PINRSTF, BORRSTF, SFTRSTF, IWDGRSTF, WWDGRSTF and LPWRRSTF, bits 25–31 (ST's `stm32u535xx.h`), as bits 0–6: `obl`, `pin`, `bor`, `soft`, `iwdg`, `wwdg`, `low_power` |
| the power chip's cause | the nPM1300's `RSTCAUSE` as read, bits 0–6 (product specification v1.1, 7.8.1.4): `shipmodeexit`, `bootmonitortimeout`, `watchdogtimeout`, `longpresstimeout`, `thermalshutdown`, `vsyslow`, `swreset` |
| the firmware | its version's two bytes and 0 |
| the cell | mV at the start, the nPM1300's reading |
| the steps | the eight above |
| its own byte | `ring`: the packets in the ring not yet acknowledged when the run ended, lost with the RAM |
| the fatal reason | the core's fault: `hard`, `memmanage`, `bus`, `usage`; its address the stacked PC |
| the end | `cell` at the floor (§5) and `command` for the shelf (§4), both written before the ship mode; `fault`, `watchdog`, `restart`; `unknown` after the reed's power cycle (§4) or the cell pulled, the power chip's cause saying which |
| not filled | UTC, the unit having no clock of the day; the commit; the temperature; the image's bits |

**In the flash,** two pages of 8 KB set apart for it (ST's `stm32u535xx.h`; a quad-word, 16 B, is
one program operation and is written once — ST's `stm32u5xx_hal_flash.h`). A start takes five
quad-words, 80 B:

| quad-word | written | holds |
|---|---|---|
| 1–4 | as the start ends | the record's 64 B, its CRC-32 good, its end not known |
| 5 | when the run ends in order, else by the next start | **the close**: the start's number, low 16 bits; the end, the fatal reason, the two own bytes, the fault's address, the run's length in s — 12 B; a CRC-16 |

- 102 starts fill a page; the other is then erased and taken, so the last 64 are always there.
- **While a start runs its record lies in sixteen of the 32 backup registers** (ST's header), which
  a reset leaves and the power's loss clears: a start the watchdog or a fault cut is written by the
  next start from there, the step it stopped in `timeout`. A start the power cut leaves no record
  and takes no number.
- **The run's note** — a fault's reason and address from its handler, the run's length and the
  ring's count at each wake — waits in the backup registers too, and the next start writes the close
  from it. No note: the power went, and no close is written.
- **Read out,** the close is put into the record's own places and the CRC-32 made again, so what
  leaves the unit is NIC-SDK's record whole; a record whose CRC fails is left out.

**It is read through the receiver** ([`../LINK.md`](../LINK.md) §6): setting 255 in an
acknowledgement, the record in two packets at the next wake; after a start the unit's packets say so
in their flags until one is acknowledged. The box has no service connector (`HARDWARE.md` §4).
