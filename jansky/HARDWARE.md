<div align="center">

# Jansky: the board

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Jansky](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**The light board with a stronger module.** The rods, the three channels, the converter, the H523
with every pin of it, the rails and the sockets are the light board's, part for part, and their
values and calculations are in [`../tesla/HARDWARE.md`](../tesla/HARDWARE.md). This page carries
what is Jansky's own: the module, BeagleBoard's `PocketBeagle 2 Industrial` with TI's AM6254, the
samples' way into it, what the board then draws, and the parts that differ.

**The module's pins are given by the number on its headers and by the name of the AM6254's signal**,
from the table on BeagleBoard's page *Expansion* and from its drawing of the board, v1.0, ball by
ball.

---

## 1. What is on the board

```
 rods X Y Z ─▶ front end, range relay ─▶ ADS127L18 ── DCLK FSYNC DOUT0..2 ─▶ U32 ─▶ ┌──────────────┐
                        ▲                or L14                              ▲      │ PocketBeagle │
                        │ GAIN            ▲   ▲ CLKIN 2²⁵         MARK ──────┘      │ 2 Industrial │
                        │            SPI4 │   │                    │                │              │
                   ┌────┴─────────────────┴───┴────────────────────┴───┐            │ AM6254       │
 NB IN ◀─ U25/U26 ─│                     STM32H523                     │ ◀─ U31 ──▶ │ Linux        │
 TIME OUT ◀────────│                                                   │ ◀─ U25 ─── │ RESET#       │
 PWR IN ◀─ U27 ────│                                                   │ ── U29 ──▶ │ 5 V          │
                   └───────────────────────────────────────────────────┘            └──────────────┘
```

| taken from the light board as it is | where |
|---|---|
| the rods, the windings and their shields | [§0.1](../tesla/HARDWARE.md#01-the-antenna--wound-once-then-left-alone) |
| the three channels, S1 and S2, their protection and every value in them | [§0.2](../tesla/HARDWARE.md#02-one-channel--three-identical-copies), [§2](../tesla/HARDWARE.md#2-one-channel--the-signal-chain) |
| the range relays and their driver `U16` | [§2](../tesla/HARDWARE.md#the-range--a-latching-relay-at-s1) |
| the converter `U9`, an `ADS127L18` with two channels to a rod or an `ADS127L14` in its place, its straps and its reference `U10` | [§4](../tesla/HARDWARE.md#4-the-converter--ads127l14-or-ads127l18) |
| the clock: 2²² off the wire, one PLL, 2²⁵ to the converter, 2²⁵ / 24 = 1 398 101.33 samples a second | [§5](../tesla/HARDWARE.md#5-clock--phase-locked-to-the-network) |
| the rails, the module's 5 V with its filter among them | [§6](../tesla/HARDWARE.md#6-rails--what-this-board-needs-downstream-of-the-connector) |
| the four thermometers | [§7](../tesla/HARDWARE.md#7-temperature--four-ntcs-read-ratiometrically) |
| the sockets `NB IN`, `PWR IN`, `TIME OUT`, the 12 V and their translators `U25`–`U27` | [§8](../tesla/HARDWARE.md#the-galvani-sockets--nb-in-pwr-in-time-out-and-the-12-v-terminals) |
| the H523: its pins, its timers, its clock tree | [*The processor*](../tesla/HARDWARE.md#the-processor--pins-timers-clock-tree) |

**`TIME OUT` carries the time read from the longwave stations** to Kronos: the second on channel B
and the NMEA sentence on channel A.

## 2. The samples into the module

**The converter sends them into the module's `MCASP0`,** a serial audio port with four data lines.
The converter gives the bit clock and the frame, and the port only listens. The converter's lines
are at 1.8 V and the module's at 3.3, so the light board's `U32`, a `TXV0106`, stands between them
([why that part](../tesla/HARDWARE.md#8-from-the-converter-into-the-module)). The H523 does not
touch a sample.

| line | from | through `U32` | at the module | what it is |
|---|---|---|---|---|
| `DCLK` | `U9` pin 14, 33 Ω | A6 → B6, 33 Ω | P2.01, `MCASP0_ACLKX` | 2²⁵; the data change on its falling edge and are read on the rising one |
| `FSYNC` | `U9` pin 15, 33 Ω | A4 → B4, 33 Ω | P1.04, `MCASP0_AFSX` | one period a sample, 24 bits; the second branch, with 33 Ω of its own, goes to PB10 of the H523 |
| `DOUT0` | `U9` pin 6, 33 Ω | A1 → B1, 33 Ω | P1.02, `MCASP0_AXR0` | the first lane; which rod it carries, the converter says ([*One board for both*](../tesla/HARDWARE.md#one-board-for-both)) |
| `DOUT1` | `U9` pin 7, 33 Ω | A2 → B2, 33 Ω | P2.03, `MCASP0_AXR1` | the second |
| `DOUT2` | `U9` pin 8, 33 Ω | A3 → B3, 33 Ω | P1.12, `MCASP0_AXR2` | the third |
| `MARK` | PE9 of the H523, 33 Ω | A5 → B5, 33 Ω | P1.10, `MCASP0_AXR3` | the time marks, §3 |

**The word is 24 bits, all of them data**, the first bit the highest, and the next one follows
without a gap. The port runs in burst mode, one slot on each frame sync (SPRUIV7D, §12.1.1.4.9.1);
a sync is an error only when it comes before the slot is full (§12.1.1.4.15.5). In the memory each
word stands in 32 bits, so a sample is 16 B and a second 22.4 MB.

**The port receives by its transmit clock pins.** With `ASYNC` at 0 the receiver runs on `ACLKX` and
`AFSX`, its clock the inverse of the transmitter's (§12.1.1.4.2.4). The two halves then need the
same bits in a frame, the same source of the frame sync and the same width of it, and both in burst
mode; nothing is transmitted.

**The timing closes** with the port's clock taken from outside. The converter puts its data out at
most 7 ns after the falling edge and may let go 2 ns before the next one (SBASAM0B, the switching
characteristics); half a period is 14.9 ns, and `U32` parts its lines by 1.8 ns at the most
(SCES957A).

| at the module's pins | there is | the port wants (SPRSP58D, Table 6-74) |
|---|---|---|
| the clock's period | 29.8 ns | ≥ 20 ns |
| setup before the rising edge | 14.9 − 7 − 1.8 = 6.1 ns | ≥ 4 ns |
| hold after it | 14.9 − 2 − 1.8 = 11.1 ns | ≥ 1.6 ns |

**The 2.1 ns left of the setup are for the tracks on the module**, whose lengths its maker does not
give; a nanosecond is some 15 cm. So on this board the six lines are matched to 0.2 ns, 3 cm, and
the resistors behind `U32` are all 33 Ω.

**Each of these six pins carries two balls of the AM6254**, P2.29 and P2.31 of the SPI too, and
P1.02 the ADC input of the module's small processor `MSPM0L1105` besides. The second ball stays an
input with no pull and is never given a function.

## 3. The time marks

**They are the light board's** ([*The time marks*](../tesla/HARDWARE.md#the-time-marks)): `TIM1`
puts 1024 pulses a second on PE9, 32 768 bit-clocks apart, longer at the start of a round and
longest at the start of a second.

**Here the port stores them as a fourth word beside the three lanes**, one bit for each bit-clock.
Where the edge stands in that word is its place in time, so the count is the light board's, in
bit-clocks of 2⁻²⁵ s: twenty-four for each sample and the place in the word. From one mark to the
next are 1365 samples and eight bits, so the edge stands in turn in three places, eight bits apart;
any other place says that samples were lost.

## 4. The module

**BeagleBoard's `PocketBeagle 2 Industrial`: TI's AM6254, four Cortex-A53, 1 GB of DDR4, 64 GB of
eMMC, −40…+85 °C, 55 × 35 mm**, some USD 51. It stands on its own two headers, P1 and P2, 2 × 18
pins of 2.54 mm each, and comes off by hand. Its core runs at 0.75 V, so the four cores go to 1.25
GHz (SPRSP58D, Table 6-1).

### Its lines to the H523

| line | H523 | module | direction | what it does |
|---|---|---|---|---|
| `M_CS` · `M_SCK` · `M_MOSI` · `M_MISO` | PA4 · PA5 · PA7 · PA6, `SPI1`, the slave | P2.31 `SPI0_CS0` · P2.29 `SPI0_CLK` · P2.25 `SPI0_D1` · P2.27 `SPI0_D0`, the master | both, `U31` | the module hands over its records and fetches the time and the settings |
| `M_RDY` | PC4 | P2.33, `GPIO0_52` | to the module, `U31` | high while the H523 has room for a block |
| `CON_TX` · `CON_RX` | PD5 · PD6, `USART2` | P1.32 `UART0_RXD` · P1.30 `UART0_TXD` | both, `U31` | Linux's console and the boot loader's, 115 200 Bd |
| `M_UP` | PC5 | P2.26, `RESET#` | to the H523, `U25` | high once the AM6254 is out of reset, low in every reset and with no power |
| `M_EN` · `M_PG` | PB0 · PB1 | — | | its 5 V on, and the 5 V good; both at `U29` |
| the 5 V | — | P1.01, `VIN` | to the module | from `U29` |
| the module's 3.3 V | — | P1.14, P2.23 | from the module | the module's side of `U31` and `U32`, a few milliamperes |
| ground | — | P1.15, P1.16, P1.22 · P2.15, P2.21 | | |

Every other pin of the two headers stays open.

**`U31` and its two directions are the light board's**, and so is the reason nothing has an order:
the module's side of `U31` and `U32` lives on the module's own 3.3 V, and with that gone both hold
their outputs open ([*The module*](../tesla/HARDWARE.md#the-module--cm1)).

**What `M_UP` watches is another line.** BeagleBoard lets no pin be driven before `RESET#` is high,
and that comes later than the 3.3 V. So `M_UP` is `RESET#` itself, which the module's power chip
lets go at the end of its start, with 10 kΩ to the 3.3 V. Until then the H523 keeps the marks,
`START` and its own lines to the module low, and they go low in the interrupt when `M_UP` falls
([§4](../tesla/FIRMWARE.md#4-the-bus--the-units-side) and [§10](../tesla/FIRMWARE.md#10-faults)
there); with `START` low the converter stops its clock and its frame too (SBASAM0B, *START pin*).

**The SPI runs at 12.5 MHz at the most, mode 0**, 192 B both ways each round, 123 µs of its 7.8 ms.

| at 12.5 MHz, half a period of 40 ns, `U31` at most 5 ns a way (SCES875C, §5.11) | there is | wanted |
|---|---|---|
| the H523's data at the module | 40 − 5 − 12 − 5 = 18 ns | setup ≥ 2.8 ns (SPRSP58D, Table 6-77) |
| how long it holds them | ≥ 6.5 ns | ≥ 3 ns |
| the module's data at the H523 | 40 − 2.5 − 3.5 = 34 ns | setup ≥ 2 ns (DS14540 Rev 3, Table 109) |

The H523's 12 ns stand for 1.71–2.7 V at VOS0; at VOS1 the sheet gives no figure, and there are 15
ns to spare.

### How it is started and stopped

**As the light board's**: `M_EN` high gives it 5 V, `M_PG` follows within 10 ms and `M_UP` within a
second at the most, and the first block on the SPI when Linux is up. To stop it the H523 asks it
over the SPI to close its files and then takes the 5 V away. A Linux that hangs is started again by
the same way, a second without the 5 V, which works in every state it can fall into.

**The system lies in the eMMC**, twice (`FIRMWARE.md`, *The module's system*). It gets there first
from a microSD card: BeagleBoard's own card system offers *copy microSD to eMMC* on the debug socket
(its *Quick start*). The card's slot and that socket are on the module's underside, so this is done
before the module is plugged in, and no card stays in it.

**To be tried on the first piece:** that the board starts by itself when the 5 V comes, and from its
eMMC with no card in. The drawing BeagleBoard publishes is that of the version without the eMMC.

### Its heat and its noise

**The box around the module carries its heat.** The chip and its memory take 1.1 W with the four
cores on the memory at 1 GHz (SPRADG1A, §4.3.1.2.3), some 1.3 W at 1.25. By the sheet's 19.3 °C/W in
still air (SPRSP58D, §6.10.1) that is 25 °C over the air, and the chip is allowed 105 °C (§6.5), so
bare it would do to 80 °C inside the enclosure. A soft pad on the chip, which is on the module's
upper side, takes the heat to the lid of the box, and the lid gives it to the enclosure's wall.

**The box is the light board's**, soldered of tinned steel, closed over the module and `U29` with
its two inductors on the ground plane, against the memory's and the processor's noise in the rods'
band.

**On the finished board:** the noise of the three channels with the module off, idle and fully
loaded, the winding replaced by its own `L` and `R`. It passes when no line of the module stands
more than 3 dB out of the floor. With it the port for 24 hours with every mark at its place.

## 5. What the board draws

**7.8 W at 12 V, 0.65 A, with everything at its most at once**: the light board's own 2.1 W with an
`ADS127L18` and glass boards on `NB IN` and `TIME OUT`, and the module's 5 V at 1 A, the supply its
maker asks for, through `U29` (`../tesla/design/rails.py`). `U29` gives 3 A, so it runs at a third.

**The unit's supply gives at least 8 W at 12 V;** a 6 W one does not do. At work and on copper the
unit is reckoned at 3 W: the module at 1.8, which is its chip and memory (§4) with half a watt for
its converters and the eMMC.

## 6. Placement

**As on the light board** ([*Placement*](../tesla/HARDWARE.md#placement)): the rods and the front
ends at one edge, the module, the sockets and the 12 V at the opposite one, the converter between
them. What the other module changes:

- **`U32` stands by the header P1**, where four of its six lines end; the clock and one lane go on
  to P2. All six run on an inner layer between ground planes, matched as in §2.
- **The box is drawn to the module's 55 × 35 mm and `U29`**, its lid touching the chip through the
  pad.
- **Between the board and the module** there is the card's slot and the debug socket of the module's
  underside; nothing tall stands under it.

## 7. Parts

What is not here is the light board's ([its
BOM](../tesla/HARDWARE.md#9-reference-bom-jlcpcb-assemblable)), with its numbers. In the place of
its module, its two sockets and the resistors behind `U32`:

| Ref | Part | Qty |
|---|---|--:|
| U28 | **BeagleBoard `PocketBeagle 2 Industrial`** — AM6254, 1 GB, 64 GB eMMC, −40…+85 °C; some USD 51 | 1 |
| P1, P2 | the module's two sockets, 2.54 mm, 2 × 18 (§4) | 2 |
| R (module) | 33 Ω ×6 behind `U32` (§2) | 6 |
| the box | soldered, of tinned steel, drawn to the module's 55 × 35 mm and `U29`, with a soft heat pad under its lid (§4) | 1 |
