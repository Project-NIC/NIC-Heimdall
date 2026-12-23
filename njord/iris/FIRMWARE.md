<div align="center">

# Iris and Arke: the firmware

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Iris](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**One firmware, two roles**, on the MODs' engine (`nic-mod`) with the radio added and `core/proto`'s
portable C beneath — the tag as `nic_cmd` computes it, the packet and the acknowledgement of
[`../LINK.md`](../LINK.md). Arke's own part is in [`arke/FIRMWARE.md`](arke/FIRMWARE.md).

## 1 The role

At the first start the board switches its output on, waits for the current to settle and reads the
eFuse's `ILM`: **current out is Arke, none is Iris.** The role is kept, with the address and the
settings, until a magnet held on the reset reed clears it; the start after finds it again. It is
written into the boot log with how it was found. An Arke whose arm has died stays Arke and reports
that its arm draws nothing.

## 2 Iris — the receiver

- **Listening:** the radio receives, retuned in each unit's slot to that unit's band and spreading
  factor; between slots the H523 sleeps in Stop, woken by the radio's `DIO1` or a ModBus frame.
- **A packet:** the tag checked under the unit's key, the counter against the last (a replay
  refused, a duplicate dropped), the record copied into the unit's window, the acknowledgement sent
  with the milliseconds to the unit's next wake and any setting waiting in the window.
- **Palatine's read:** a window's age register is computed at the read — the time since arrival plus
  the unit's own age — so the record's time is Palatine's stamp less it.

## 3 The register map

The house map and the house block (`../../core/blocks/modbus.md`), and Iris's own:

| register | name | |
|---|---|---|
| `0x0000` | `VALUE` ro | units heard in the last ten minutes |
| `0x0002` | `STATUS` ro | the house bits |
| `0x0004`+ | Iris's own ro | packets received, refused by the tag, met in the air |
| `0x0080` | the key register, wo | a unit's number and its 16 B key, written by the head after unwrapping it; never read back |
| `0x0090` | `BOOT_ASK` rw | the boot record wanted (§5): the high byte the unit, 0 the board itself; the low byte the record, 0 the newest to 63 |
| `0x0091` | `BOOT_STATE` ro | 0 none asked · 1 waiting for the unit's two packets · 2 the record asked lies below · 3 no such record, or its CRC failed |
| `0x0092`–`0x00B1` | the boot record, ro | NIC-SDK's 64 B in 32 registers, the record's bytes in their order on the wire |
| `0x0100 + 16·n` | **unit n's window**, n 1–255 | below |
| `0x1100 + 16·a` | **an Arke block's window**, a its sensor's station-unique address | below |
| `0xFF00`+ | the house block | |

**A unit's window:**

| reg | high byte | low byte |
|---|---|---|
| 0 | the unit's number | kind and flags |
| 1 | counter | |
| 2 | age at the read, 0.1 s | |
| 3–7 | the values as they flew — Ratatoskr: T 2 m · RH 2 m · T 5 cm · RH 5 cm · pressure | |
| 8 | the cell, mV | |
| 9 | the cell's temperature | 0 |
| 10 | RSSI, dBm | SNR |
| 11–12 | a setting waiting: id · value (rw) | |
| 13 | the unit's link: band · SF (rw) | |
| 14 | Imber's tip count, where fitted | |
| 15 | spare | |

**An Arke block's window:** 0 Arke's number and flags · 1 the counter · 2 the age · 3–14 the block's
registers, at most twelve; a longer run of a sensor is read in two.

**Palatine reads a window as one run**, at most fifteen registers, a block of 30 B in its payload;
which unit it is comes from register 0, since every window has the same length. **Each window is one
entry of Palatine's roster** — address `0x20`, the window's start, fifteen registers, every 600 s,
on an ungated arm, the radio listening between polls — and the roster holds 64 entries for all four
arms (`../../palatine/FIRMWARE.md` §6): **on a full weather base an Iris carries some fifty units**,
not the 255 its numbers allow; more is a second Palatine. A window read again before its unit's next
packet gives the same counter, and **the head keeps a field record once per counter**.

## 4 Keys and settings

A unit's key comes from the handset at the station wrapped under the station's K0; the head unwraps
it and writes it through the tunnel into Iris's key register — never in clear on any air. A setting
written by the head into a window's registers through the tunnel rides the next acknowledgement; the
unit's next packet says it applied it, and Iris clears the registers. A link setting is on trial
(`LINK.md` §6).

## 5 The start and the boot log

**The start,** one firmware in both roles; a step the role does not take stays not reached:

| # | step | what is done |
|---|---|---|
| 1 | `clock` | the 32.768 kHz crystal running, the beat on it |
| 2 | `cells` | the set read from the flash: the role, the address, the settings |
| 3 | `role` | kept, or found by the eFuse's current (§1) |
| 4 | `climate` | the `SHT45` answers on `I2C1` |
| 5 | `baro` | the `BMP585` answers |
| 6 | `radio` | the SX1262 reset, `BUSY` low, its crystal's supply set on `DIO3` — 1.8 V, which has to stay 0.2 V under the rail — and `DIO2` given to the RF switch, its band and spreading factor set |
| 7 | `slave` | Iris: the slave on the input pair, type 8, listening |
| 8 | `gnss` | Arke: the receiver answers on `USART3`; the fix is the day's, not the start's |
| 9 | `pack` | Arke: the BMS and the MPPT answer on the input pair |
| 10 | `arm` | Arke: the arm fed and every slave read once |
| 11 | `first_packet` | Arke: its first packet acknowledged, the slot taken |

A step that fails is written with its result — `absent`, `wrong`, `timeout`, `error` — and the start
goes on with what answered.

**The boot log is NIC-SDK's** (`BOOTLOG.md` there): a record of 64 B a start, the last 64 starts
kept through power-off, the same record and the same line of text as every unit's. The board gives
its names:

| the record's field | the board's |
|---|---|
| the reset's flags | `RCC_RSR`'s PINRSTF, BORRSTF, SFTRSTF, IWDGRSTF, WWDGRSTF and LPWRRSTF, bits 26–31 (ST's `stm32h523xx.h`), as bits 0–5: `pin`, `bor`, `soft`, `iwdg`, `wwdg`, `low_power` |
| the firmware | `VERSION`'s two bytes and 0 |
| the steps | the eleven above |
| its own two bytes | `role`: `iris`, `arke`; `found`: `kept`, `current` — how the role was found (§1) |
| the fatal reason | the core's fault: `hard`, `memmanage`, `bus`, `usage`; its address the stacked PC |
| the end | `fault`, `watchdog`, `restart` — asked, or the role's reset by the reed — and `unknown`, the power gone |
| not filled | the power chip's cause, there being none; the cell; UTC, which the flash would have to take later; the commit; the temperature; the image's bits |

**In the flash,** two sectors of 8 KB set apart for it beside the cells' (ST's `stm32h523xx.h`; a
quad-word, 16 B, is one program operation and is written once — ST's `stm32h5xx_hal_flash.h`). A
start takes five quad-words, 80 B:

| quad-word | written | holds |
|---|---|---|
| 1–4 | as the start ends | the record's 64 B, its CRC-32 good, its end not known |
| 5 | when the run ends in order, else by the next start | **the close**, in a cell's form (`../../core/PROTOCOL.md` §7): the start's number, low 16 bits; the end, the fatal reason, the two own bytes, the fault's address, the run's length in s — 12 B; a CRC-16 |

- 102 starts fill a sector; the other is then erased and taken, so the last 64 are always there.
- **While a start runs its record lies in sixteen of the 32 backup registers** (ST's header), which
  a reset leaves and the power's loss clears: a start the watchdog or a fault cut is written by the
  next start from there, the step it stopped in `timeout`. A start the power cut leaves no record
  and takes no number.
- **The run's note** — a fault's reason and address from its handler, the run's length each minute —
  waits in the backup registers too, and the next start writes the close from it. No note: the power
  went, and no close is written.
- **Read out,** the close is put into the record's own places and the CRC-32 made again, so what
  leaves the board is NIC-SDK's record whole; a record whose CRC fails is left out.

**It is read** through the boot window (§3): `BOOT_ASK` written, `BOOT_STATE` read, then the 32
registers in three runs of at most thirteen (`../../core/PROTOCOL.md` §9) — the board's own records
at once, a field unit's after that unit's next wake, Iris placing setting 255 into its window
([`../LINK.md`](../LINK.md) §6). The same registers answer the USB adapter on the input pair. An
Arke in the field gives its own records through the link, as every field unit. **Open with the
station's:** what the head does with a record it has read.
