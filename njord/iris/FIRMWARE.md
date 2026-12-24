<div align="center">

# Iris and Huginn: the firmware

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Iris](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**One firmware for both boxes**, on Zephyr in Nordic's nRF Connect SDK, with NIC-SDK's boot log and
`core/proto`'s portable C beneath — the tag as `nic_cmd` computes it, the packet and the
acknowledgement of [`../LINK.md`](../LINK.md).

## 1 The ways out

**The board finds out by itself what is joined to it, and nobody sets it:**

- **The 485 pair, always.** It listens there from its start as a ModBus slave. The first good frame
  makes it Iris: the Wi-Fi and Ethernet stay off. Any ModBus master may read the windows of §3, a
  Palatine or a control system.
- **30 s with no byte on the pair make it Huginn:** Ethernet's supply comes on. With a cable in, the
  data go that way and the Wi-Fi stays off; with none, Ethernet's supply goes off again and the
  Wi-Fi it is set to is joined, or its own set-up page opened where none is set.
- **It goes on listening on the pair**, so a station that wakes later takes it back: the first good
  frame closes the set-up page. A network that is set stays joined. A
  cable plugged in later is looked for at the next start.
- **USB, whenever a computer is on it:** a serial port that gives each record as a line of text.

What the receiver does with the radios is the same in every case. **The button inside** opens the
set-up page again.

## 2 Iris — the receiver

- **Listening:** both radios receive; A is retuned in each slot to that unit's spreading factor, B
  stays on channel B (`../LINK.md` §1); between slots the processor sleeps, woken by a radio's
  `DIO1` or a ModBus frame.
- **A packet:** the tag checked under the unit's key, the counter against the last (a replay
  refused, a duplicate dropped), the record copied into the unit's window, the acknowledgement sent
  with the time to the unit's next wake, in steps of 10 ms, and any setting waiting in the window.
- **Palatine's read:** a window's age register is computed at the read — the time since arrival plus
  the unit's own age — so the record's time is Palatine's stamp less it.

## 3 The register map

The house map and the house block (`../../core/blocks/modbus.md`), and Iris's own:

| register | name | |
|---|---|---|
| `0x0000` | `VALUE` ro | units heard in the last ten minutes |
| `0x0002` | `STATUS` ro | the house bits |
| `0x0004`+ | Iris's own ro | packets received, refused by the tag, met in the air |
| `0x0080`–`0x0088` | the key register, wo | a unit's number, then its 16 B key in eight registers, the first byte high; taken only as one write of all nine, stored before the write is answered; never read back |
| `0x0090` | `BOOT_ASK` rw | the boot record wanted (§5): the high byte the unit, 0 the board itself; the low byte the record, 0 the newest to 63 |
| `0x0091` | `BOOT_STATE` ro | 0 none asked · 1 waiting for the unit's two packets · 2 the record asked lies below · 3 no such record, or its CRC failed |
| `0x0092`–`0x00B1` | the boot record, ro | NIC-SDK's 64 B in 32 registers, the record's bytes in their order on the wire |
| `0x00C0`–`0x00FF` | `BLOCKS` rw | **which sensor each block window holds**, windows 0–63: an Arke's number in the high byte, the sensor's address on that Arke in the low, 0 free; written by the head at commissioning, persisted |
| `0x0100 + 16·n` | **unit n's window**, n 1–255 | below |
| `0x1100 + 16·w` | **an Arke block's window**, w its place in `BLOCKS` | below |
| `0xFF00`+ | the house block | |

**A unit's window:**

| reg | high byte | low byte |
|---|---|---|
| 0 | the unit's number | kind and flags |
| 1 | counter | |
| 2 | age at the read, in the link's own steps (`../LINK.md` §3) | |
| 3–7 | the values as they flew — Ratatoskr: T 2 m · RH 2 m · T 5 cm · RH 5 cm · pressure; Arke, from its own block: the UTC second, two registers · the box's T · RH · pressure | |
| 8 | the cell, mV | |
| 9 | the cell's temperature | 0 |
| 10 | RSSI, dBm | SNR |
| 11–12 | a setting waiting: id · value (rw) | |
| 13 | the unit's link: band · SF (rw) | |
| 14 | Imber's tip count, where fitted | |
| 15 | spare | |

**An Arke block's window:** 0 the sensor's name, Arke's number in the high byte and the sensor's
address in the low · 1 the counter · 2 the age · 3–14 the block's registers, at most twelve; a
longer run of a sensor is two blocks and has two windows, in the packet's order. Arke's flags stand
in its own window.

**The addresses behind an Arke are its own.** Each Arke's arms number their sensors as if there were
no other, so two Arkes with the same sensors never meet, and none takes a number from the station's
arms; `BLOCKS` is where the pair becomes a window. A block whose pair `BLOCKS` does not hold is
acknowledged, dropped and counted.

**Palatine reads a window as one run**, at most fifteen registers, a block of 30 B in its payload;
which unit it is comes from register 0, since every window has the same length. **Each window is one
entry of Palatine's roster** — address `0x20`, the window's start, fifteen registers, every 300 s,
on an ungated arm, the radio listening between polls — and the roster holds 64 entries for all four
arms (`../../palatine/FIRMWARE.md` §6): **on a full weather base an Iris carries some fifty units**,
not the 255 its numbers allow; more is a second Palatine. A window read again before its unit's next
packet gives the same counter, and **the head keeps a field record once per counter**.

## 4 Keys and settings

A unit's key comes from the handset at the station wrapped under the station's K0
(`../../core/PROTOCOL.md` §6); the head unwraps it and writes it through the tunnel into Iris's key
register — never in clear on any air. A setting written by the head into a window's registers
through the tunnel rides the next acknowledgement; the unit's next packet says it applied it, and
Iris clears the registers. A link setting is on trial (`LINK.md` §6).

## 5 The start and the boot log

**The start;** a step not taken stays not reached:

| # | step | what is done |
|---|---|---|
| 1 | `clock` | the module's 32.768 kHz crystal running, the beat on it |
| 2 | `settings` | the set read from the RRAM: the address, the network, the units and their keys |
| 3 | `climate` | the `SHT45` answers |
| 4 | `baro` | the `BMP585` answers |
| 5 | `radio_a` | the SX1262 reset, `BUSY` low, its crystal's supply set on `DIO3` — 1.8 V, which has to stay 0.2 V under the rail — its channel set |
| 6 | `radio_b` | the same |
| 7 | `bus` | a good frame on the 485 pair within 30 s; else `timeout`, and the next two steps |
| 8 | `ethernet` | the `W5500` answers and its link is up; `absent` with no cable |
| 9 | `wifi` | the set network joined, or its own page open |

A step that fails is written with its result — `absent`, `wrong`, `timeout`, `error` — and the start
goes on with what answered.

**The boot log is NIC-SDK's** (`BOOTLOG.md` there): a record of 64 B a start, the last 64 starts
kept through power-off, the same record and the same line of text as every unit's. The board gives
its names:

| the record's field | the board's |
|---|---|
| the reset's flags | the processor's `RESETREAS`, its bits in their order (nRF54LM20A datasheet v1.0, 5.8.11.1): `pin`, `watchdog0`, `watchdog1`, `ctrlap_soft`, `ctrlap_hard`, `ctrlap_pin`, `soft`, `lockup`, `system_off`, `lpcomp`, `debug`, `grtc`, `nfc`, `tamper`, `vbus`; none is a power-on |
| the firmware | `VERSION`'s two bytes and 0 |
| the steps | the nine above |
| its own byte | the way out: `bus`, `ethernet`, `wifi`, `page` |
| the fatal reason | Zephyr's: `cpu_exception`, `spurious_irq`, `stack_chk_fail`, `kernel_oops`, `kernel_panic`; its address the stacked PC |
| the end | `fault`, `watchdog`, `restart` — asked — and `unknown`, the power gone |
| not filled | the power chip's cause, there being none; the cell; UTC; the commit; the temperature; the image's bits |

**In the processor's own RRAM**, in the store the settings lie in (Zephyr's NVS), a record an entry,
its place the start's number modulo 64. It is written once the store is up and again after each
step, so a start that hangs shows the step it hung in, `timeout`, written by the start after it. A
run's end is written into its own record: at once when the run ends in order, else by the next start
from the fault handler's words in RAM or from the reset's cause. After a power cut nothing is left
and the end stays not known. A record whose CRC-32 fails is left out.

**It is read** through the boot window (§3): `BOOT_ASK` written, `BOOT_STATE` read, then the 32
registers in three runs of at most thirteen (`../../core/PROTOCOL.md` §9) — the board's own records
at once, a field unit's after that unit's next wake, Iris placing setting 255 into its window
([`../LINK.md`](../LINK.md) §6). The same log is read over the USB socket, and Huginn shows it on
its page. An
Arke in the field gives its own records through the link, as every field unit. **Open with the
station's:** what the head does with a record it has read.

## 6 Huginn — with no station

- **It is set on its own page**, on its own WPA2 access point, open only while no network is set and
  no station speaks, or at the button: the network, the server, the units' keys and their slots.
- **Each record is posted to the server** it is set to, in the field unit's format, with the time
  from NTP; the page on the home network shows each unit's latest. What stands behind the server is
  the user's, so the same box serves any system that takes a post.
- **No network for a while:** the records wait in the RAM, the oldest dropped first.

## 7 Its own firmware

**Over the USB socket, never over the air:** MCUboot listens 3 s at each start for a new image,
signed; an image that will not start leaves it listening. The settings and the keys stay.
