<div align="center">

# Jansky: the board

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Jansky](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**One board**: the light board's three-rod front end and its `ADS127L14` converter, an
STM32H523VET6 that keeps the time, and MYIR's module `MYC-YM62X` with TI's AM6252, on which Linux
computes. The analogue half is the light board's, part for part, and its values and their
calculation are in [`../tesla/HARDWARE.md`](../tesla/HARDWARE.md). This page carries what is
Jansky's own: the clock, the way of the samples into the module, the two processors, the rails, the
sockets and the pins.

**The module's pads are given here by the names of the AM6252's signals.** Their numbers on the
module and their voltages are from MYIR's *MYC-YM62X Pin List*, Ver 1.0, one list for the AM6252 and
the AM6254.

---

## 1. What is on the board

```
 rods X Y Z ──▶ front end, range relay ──▶ ADS127L14 ── DCLK, FSYNC, DOUT0..2 ──▶ ┌──────────────┐
                        ▲                    ▲   ▲                                │  MYC-YM62X   │
                        │ GAIN               │   │ CLKIN 2²⁵                      │  AM6252      │
                        │             SPI4   │   │                                │  Linux       │
                   ┌────┴────────────────────┴───┴───┐ ── MARK, time marks ─────▶ │  McASP1      │
 NB IN ◀─ U25/U26 ─│            STM32H523            │ ◀─ SPI0, the results ───── │              │
 TIME OUT ◀────────│                                 │ ── UART0, the console ──── │              │
 PWR IN ◀─ U27 ────│                                 │ ── M_EN ─▶ U29, 5 V ─────▶ └──────────────┘
                   └─────────────────────────────────┘
```

| taken from the light board as it is | where |
|---|---|
| the rods, the windings and their shields | [§0.1](../tesla/HARDWARE.md#01-the-antenna--wound-once-then-left-alone) |
| the three channels, S1 and S2, their protection and every value in them | [§0.2](../tesla/HARDWARE.md#02-one-channel--three-identical-copies-and-a-fourth-converter-channel-spare), [§2](../tesla/HARDWARE.md#2-one-channel--the-signal-chain) |
| the range relays and their driver `U16` | [§2](../tesla/HARDWARE.md#the-range--a-latching-relay-at-s1) |
| the converter `U9`, its analogue pins, its straps, its reference `U10` | [§4](../tesla/HARDWARE.md#4-ads127l14--the-adc) |
| the 5.4 V, the three 5.0 V regulators and their filters | [§6](../tesla/HARDWARE.md#6-rails--what-this-board-needs-downstream-of-the-connector) |
| the four thermometers | [§7](../tesla/HARDWARE.md#7-temperature--four-ntcs-read-ratiometrically-by-the-h7a3) |

## 2. The clock

| | |
|---|---|
| comes in | `CLK` of `NB IN`, **2²² = 4.194304 MHz**, through `U25` onto PH0, HSE bypass; the pin takes 4–50 MHz with a digital level from 0.7 `VDD` (DS14540 Rev 3, Table 38) |
| PLL1 | **M 1, N 128, no fraction → VCO 2²⁹ = 536.9 MHz** — input 2–16 MHz, VCO 128–560 MHz (Table 46) |
| the core | **P 4 → 2²⁷ = 134.2 MHz** at VOS1, which carries 200 MHz (Table 19) |
| the converter | **Q 16 → 2²⁵ = 33.554432 MHz on MCO1, PA8**, prescaler 1, through 33 Ω to `CLKIN` |
| the pin's speed | at 1.71–2 V a pin at speed 11 gives 60 MHz into 30 pF (Table 61, HSLV off): 1.8× over |
| the jitter | cycle to cycle ±15 ps at a VCO of 560 MHz, long term ±0.2 % at a 2 MHz input and ±0.8 % at 16, typical (Table 46) — the light board's own numbers, so what the converter bears is its calculation ([*Clock jitter*](../tesla/HARDWARE.md#clock-jitter--the-datasheets-number-and-what-this-boards-clock-costs)) |

The sample rate is 2²⁵ / 32 = **2²⁰ = 1 048 576 a second**, as on the light board. **The clock is
the H523's and not the module's:** the module runs on its own 25 MHz crystal (SPRSP58D, Table
6-22), and a restart of Linux would stop the converter.

## 3. The samples into the module

**The converter sends them straight into the module's `MCASP1`,** a serial audio port with four data
lines. The converter gives the bit clock and the frame, and the port only listens. No part stands
between them, and the H523 does not touch a sample.

| line | from | to the module | what it is |
|---|---|---|---|
| `DCLK` | `U9` pin 14, 33 Ω | `MCASP1_ACLKX`, pad 136 | 2²⁵; the data change on its falling edge and are read on the rising one |
| `FSYNC` | `U9` pin 15, 33 Ω | `MCASP1_AFSX`, pad 142 | one period a sample, 32 bits; the second branch, with 33 Ω of its own, goes to PB10 |
| `DOUT0` | `U9` pin 6, 33 Ω | `MCASP1_AXR0`, pad 133 | rod X |
| `DOUT1` | `U9` pin 7, 33 Ω | `MCASP1_AXR1`, pad 141 | rod Y |
| `DOUT2` | `U9` pin 8, 33 Ω | `MCASP1_AXR2`, pad 130 | rod Z |
| `MARK` | PE9 of the H523, 33 Ω | `MCASP1_AXR3`, pad 131 | the time marks, §4 |

**The word is 32 bits**, an 8-bit header and 24 bits of data, the first bit the highest. The port
runs in burst mode, one slot on each frame sync (SPRUIV7D, §12.1.1.4.9.1).

**The port receives by its transmit clock pins.** With `ASYNC` at 0 the receiver runs on `ACLKX` and
`AFSX`, its clock the inverse of the transmitter's (§12.1.1.4.2.4). The two halves then need the
same bits in a frame, the same source of the frame sync and the same width of it, and both in burst
mode; nothing is transmitted. The port's receive pins share their pads with `AXR2` and `AXR3`.

**The timing closes** with the port's clock taken from outside. The converter puts its data out at
most 7 ns after the falling edge and may let go 2 ns before the next one (SBASAM0B, the
switching characteristics); half a period is 14.9 ns.

| at the module's pads | there is | the port wants (SPRSP58D, Table 6-74) |
|---|---|---|
| the clock's period | 29.8 ns | ≥ 20 ns |
| setup before the rising edge | 14.9 − 7 = 7.9 ns | ≥ 4 ns |
| hold after it | 14.9 − 2 = 12.9 ns | ≥ 1.6 ns |

**The six lines are matched to 0.5 ns, 7 cm**, and run on an inner layer between two ground planes.
A level translator is not put into them: with a delay of 0.5–6 ns a line at 1.8 V on both sides
(SCES875C, §5.11) and no skew given, 7.9 ns of setup could fall to 2.4.

**These pads stand at 1.8 V,** as the converter's `IOVDD` wants, which takes 1.65–1.95 V and nothing
else. They are the module's `OSPI0` pads, brought out for a flash of the user's own; almost all the
others, `MCASP0` among them, are at 3.3 V. **That nothing on the module hangs on them waits on
MYIR.**

## 4. The time marks

**A timer of the H523 writes the time in beside the samples.** `TIM1` puts pulses on PE9 and the
port stores them as a fourth word next to the three rods, with no program between.

| the mark | how often | its length | `CCR1` |
|---|---|---|---|
| plain | 1024 a second | 2 samples | 128 |
| the start of a round | 128 a second | 4 samples | 256 |
| the start of a second | 1 a second | 8 samples | 512 |

- `TIM1` counts at 2²⁶, its prescaler 2 from 2²⁷, 64 counts a sample. Its period is 65 536 counts,
  1024 samples. The length comes from a table by DMA.
- **The edge falls in the middle of a word**, 32 counts after `FSYNC`. `TIM2` captures `FSYNC` on
  PB10, so the H523 knows where a sample starts on its own timebase, to a tick of 2⁻²⁷ s.
- **An event's time is its count of samples from the mark.** Which second it was, the H523 says over
  SPI.
- The marks do not make the time finer. They show a lost sample within a millisecond, and after a
  restart the module finds the round within 8 ms and the second within one.

The track is short and stays far from the inputs. **On the finished board:** the spectrum with the
marks on and off; if lines 1024 Hz apart stand out of the noise, the program goes down to the 128
round marks a second.

## 5. The module

**`MYC-YM6252-8E1D-140-I`:** AM6252, 2 × Cortex-A53 to 1.4 GHz, 1 GB DDR4, 8 GB eMMC, −40…+85 °C, 43
× 45 mm, 164 castellated pads and 58 more under it. The supply is sized so that the four-core
AM6254, which has the same pads, can stand in its place.

### Its lines to the H523

| line | H523 | module | direction | what it does |
|---|---|---|---|---|
| `M_CS` · `M_SCK` · `M_MOSI` · `M_MISO` | PA4 · PA5 · PA7 · PA6, `SPI1`, the slave | `SPI0_CS0` L50 · `SPI0_CLK` L51 · `SPI0_D0` L52 · `SPI0_D1` L45, the master | both, `U31` | the module hands over its records and fetches the time and the settings |
| `M_RDY` | PC4 | `GPIO1_16`, L44 | to the module, `U31` | high while the H523 has room for a block |
| `M_UP` | PC5 | `RESETSTATz`, L18 | to the H523, `U25` | high once the AM6252 is out of reset, low in every reset and with no power |
| `CON_TX` · `CON_RX` | PD5 · PD6, `USART2` | `UART0_RXD` 125 · `UART0_TXD` 126 | both, `U31` | Linux's console and the boot loader's |
| `M_OE` | PD7 | — | | low opens `U31` |
| `M_EN` · `M_PG` | PB0 · PB1 | — | | its 5 V on, and the 5 V good; both at `U29` |

**These pads stand at 3.3 V and the H523 at 1.8, so a translator stands between them:** `U31`, the
same `SN74AXC8T245` as on the sockets, its A side at 1.8 V and its B side at the board's 3.3 V.

| `U31` | lines | `DIR` |
|---|---|---|
| channels 1–4, from the module | `M_CS`, `M_SCK`, `M_MOSI`, `CON_RX` | `DIR1` to ground |
| channels 5–8, to the module | `M_MISO`, `M_RDY`, `CON_TX`, one free, its input to ground | `DIR2` to 1.8 V |

**`M_OE` holds it closed while the module is off:** 100 kΩ to the 1.8 V, so its outputs float from
the first moment and no unfed pad gets a voltage. The four lines from the module have 100 kΩ to
ground on both its sides. `M_UP` goes through the free channel of `U25`, which is always open.

**The SPI runs at 12.5 MHz at the most, mode 0.** The bus takes 640 frames of 32 B a second, 20 kB,
and the link carries 1.5 MB, 76 times as much.

| at 12.5 MHz, half a period of 40 ns, `U31` at most 5 ns a way (SCES875C, §5.11) | there is | wanted |
|---|---|---|
| the H523's data at the module | 40 − 4 − 12 − 5 = 19 ns | setup ≥ 2.8 ns (SPRSP58D, Table 6-77) |
| how long it holds them | ≥ 6.5 ns | ≥ 3 ns |
| the module's data at the H523 | 40 − 2.5 − 3.5 = 34 ns | setup ≥ 2 ns (DS14540 Rev 3, Table 109) |

The H523's 12 ns stand for 1.71–2.7 V at VOS0; at VOS1 the sheet gives no figure, and there are 16
ns to spare.

### How it is started and stopped

**The AM6252's pads must see no voltage while their supply is off.** Only a few of its pins allow
it, and none of these lines is among them (SPRSP58D, §6.1, the fail-safe pins). So the H523
decides the order, and resistors hold everything down until it does.

| step | on | off |
|---|---|---|
| 1 | the H523 runs; `M_OE` high, `MARK` low, `RESET` low, `CLKIN` stopped, `IOV_EN` low | `M_OE` high, `MARK` low, `CLKIN` stops |
| 2 | `M_EN` high: the module gets its 5 V | `IOV_EN` low; 10 ms for `IOVDD` to empty |
| 3 | `M_UP` high: the module's pads have their voltage; `M_OE` low | `M_EN` low |
| 4 | `IOV_EN` high: the converter's `IOVDD` comes up through `U30` | 1 s with no 5 V before the next start |
| 5 | `CLKIN` runs, `RESET` is let go, the converter is set up, `START` | |

If `M_UP` or `M_PG` falls by itself, the H523's interrupt takes steps 1 and 2 of the right column at
once.

**No resistor pulls `M_CS` or `CON_RX` up:** 100 kΩ holds each at ground, so an unfed module gets no
voltage by them. After `M_UP` the H523 waits until Linux or the boot loader has raised the line, and
only then opens the SPI or the console; when `M_UP` falls it closes both.

**A stopped Linux:** the bus and the time go on, the H523 sends an empty frame, and when no record
comes it takes the 5 V away and gives it back. No reset line is needed beside that, and one that
works by the supply cannot hang.

### What else the module needs

- **The boot straps,** sixteen resistors of 10 kΩ to ground or to the module's own 3.3 V, pad L43,
  never to the board's: `BOOTMODE[15:0]` = `0000 0100 0100 1011`, which is the 25 MHz crystal, the
  eMMC's boot partition first and `USB0` as the reserve (SPRUIV7D, Tables 5-2 to 5-5). An empty eMMC
  so takes its first load over USB by itself. **A two-pole switch** swaps the levels of bits 3 and
  4, and it is USB first. `USB0` is on a four-pin header beside the module.

| `BOOTMODE` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pad | 118 | 110 | 111 | 114 | 104 | L37 | L38 | L36 | 115 | 113 | 112 | 116 | 96 | 103 | 108 | 102 |
| level | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

- **Waits on MYIR:** that L43 is an output, and whether the module pulls any of these pads itself.
  Bit 9 says the voltage of the core for a start from USB, 0 for 0.85 V; the module's is asked too.
- **A soldered frame with a lid** around the module and its converter, on the ground plane, against
  the memory's and the processor's noise in the rods' band.
- **The heat:** the lid touches the processor through a soft pad and goes to the enclosure's wall.
  Whether +85 °C needs more waits on MYIR.

**On the finished board:** the noise of the three channels with the module off, idle and fully
loaded, the winding replaced by its own `L` and `R`. It passes when no line of the module stands
more than 3 dB out of the floor.

## 6. Rails

| rail | made by | from | feeds | switched |
|---|---|---|---|---|
| **5.4 V** | `U23` `TPS629206`, the light board's | 12 V | the three 5.0 V regulators | never |
| **5.0 V** ×3 | `U11`–`U13` `LP2985-5.0`, the light board's | 5.4 V | the converter's `AVDD1` and `U10` · the front ends | never |
| **1.8 V** | `U22` `TPS629206`, forced PWM at 1 MHz, `MODE/S-CONF` 22 kΩ, 300 kΩ / 150 kΩ, `C_FF` 120 pF | 12 V | the whole H523 · the converter's `AVDD2` · `U30` · the 1.8 V side of `U25`–`U27` and `U31` | never |
| **`IOVDD`** | `U30` `TPS22917`, then the 2.2 µH `L2` into 10 µF + 100 nF and the bead into 100 nF | 1.8 V | the converter's `IOVDD` | **by `IOV_EN`**, §5 |
| **3.3 V** | `U24` `TPS629206`, the light board's | 12 V | the 3.3 V side of `U25`–`U27` and `U31` · the relays' driver · `NB IN`, `TIME OUT`, `PWR IN` | never |
| **5 V of the module** | `U29` `TPS62903`, forced PWM at 2.5 MHz | 12 V, through a filter | the module alone | **by `M_EN`**, §5 |

**The H523 at 1.8 V.** Its `VDD` goes from 1.71 V (DS14540 Rev 3, Table 19) and its ADC from 1.62 V
(Table 89). The rail's low corner with the load's step is 1.752 V, 42 mV above that floor
([*Rails*](../tesla/HARDWARE.md#6-rails--what-this-board-needs-downstream-of-the-connector)). The
option bit `BORH_EN` stays 0: the lowest brown-out level with it set, 2.10 V, would hold the chip in
reset for ever (Table 23). `VDDA` and `VREF+` are one node, and `VDDUSB` and `VBAT` are tied to
`VDD`.

**The switch `U30`** takes 1–5.5 V and has 120 mΩ at 1.8 V, 0.6 mV at the converter's 5 mA; `ON` is
high from 1.0 V. `QOD` goes to `VOUT`, so its 150 Ω empties the 12 µF behind it to a hundredth in
some 8 ms. `CT` is 1 nF (SLVSDW8B). The converter allows its supplies in any order (SBASAM0B, *Power
Supply Recommendations*).

### The module's 5 V

**3 A of converter for a load MYIR gives as "5V/1A"**, so the AM6254 fits too.

| position | value | reason (SLVSES3A) |
|---|---|---|
| `EN` | `M_EN`, 100 kΩ to ground | on from 1.03 V at the most, so the H523's 1.8 V does it; the pin's own pull-down helps |
| `MODE/S-CONF` | **to `VIN`**, at the input capacitor | external divider, 2.5 MHz, forced PWM, **and the output emptied when off** (Table 7-1), which makes a restart a real one |
| the divider | **220 kΩ / 30 kΩ, 1 % → 5.00 V** | 0.6 V × (1 + 220/30) |
| `L7` | **2.2 µH, Coilcraft `XGL4020-222ME`**, 6.2 A | the sheet's own part (Table 8-4); the ripple at 14.7 V in is 0.75 A with the inductor 20 % down, and the limit of 5.5 A stays under the 6.2 A |
| `C_OUT` · `C_IN` | 3× 10 µF 50 V 1206 + 100 nF · 10 µF 50 V 1206 + 100 nF | the sheet's 22 µF and 10 µF |
| `SS/TR` | 10 nF | 2.4 ms of start, against the current into the module's own capacitors |
| `PG` | `M_PG`, 100 kΩ to 1.8 V | |

The on-time is 136 ns at 14.7 V in, against 50 ns at the least.

**The filter in its feed** keeps the module's changing current off the 12 V, which feeds the front
end too: `L8` 2.2 µH, the same part, then the 10 µF of `C_IN` and beside it 3× 10 µF in series with
0.47 Ω, which takes the ringing out. The capacitors count at 60 % of their value at 12 V. Together
it is **−15 dB at 100 kHz, −33 dB at 300 kHz and −42 dB at 500 kHz**, a rise of 4 dB at 20 kHz, and
nothing below 5 kHz; there the converter's own regulation of the 5.4 V does the work.

### What the board draws

At the sheets' maxima, all at once.

| rail | what it carries | worst |
|---|---|---|
| **1.8 V** | the H523 57 mA (VOS1, 150 MHz, everything on, TJ 105 °C; DS14540 Rev 3, Table 26) · `IOVDD` 5 · `AVDD2` 21 · its pins and pulls 5, reckoned | **88 mA, 0.16 W** — 15 % of `U22` |
| **5.4 V** | the three 5.0 V regulators | **60 mA, 0.32 W** |
| **3.3 V** | a communication board, 125 mA on glass at the most · the power board's ammeter 20 · the translators 1 mA · the relays 165 mA for 20 ms | **146 mA, 0.48 W; 311 mA in the pulse** |
| **5 V** | the module, MYIR's figure | **1 A, 5 W** — a third of `U29` |
| **the 12 V** | the small converters at 80 %, `U29` at 88 %, both assumed | **6.9 W, 0.57 A** |

**The unit's supply gives at least 8 W at 12 V;** a 6 W one does not do. With Linux computing and
no graphics the whole unit is reckoned at 2–2.5 W; the module's own draw waits on MYIR.

## 7. The converter's settings port

`SPI4` on four neighbouring pins, PE11–PE14, mode 1, 2.1 MHz, used at the start and to read the
status.

| line | H523 | `U9` |
|---|---|---|
| `ADC_CS` · `ADC_SCK` · `ADC_MOSI` · `ADC_MISO` | PE11 · PE12 · PE14 · PE13 | `CS` 55 · `SCLK` 56 · `SDI` 1 · `SDO` 2 |
| `START` · `RESET` | PE10 · PE15 | 53 · 52 |
| `ERROR` | PE7 | 5, open drain, its own 100 kΩ to `IOVDD` |
| `CLKIN` | PA8 | 16 |

What is written into it and how `ERROR` is read are the light board's
([§4](../tesla/HARDWARE.md#4-ads127l14--the-adc)).

## 8. The sockets

**Connectors: `NB IN` · `PWR IN` · `TIME OUT` · `ROD X` · `ROD Y` · `ROD Z` · `12V`.** They are the
light board's, pin for pin, with its translators, pulls and straps ([*The Galvani
sockets*](../tesla/HARDWARE.md#the-galvani-sockets--nb-in-pwr-in-time-out-and-the-12-v-terminals));
the pins of the processor behind them are these. A measuring unit stands outside, so every socket
is a unit-end one and no processor pin switches anything on it.

| part | `DIR1` · `DIR2` | lines | unused |
|---|---|---|---|
| **`U25`** `SN74AXC8T245`, inbound, 3.3 → 1.8 V | both to ground | `NB IN`: `CLK`, `RXD`, `RXD_ECHO`, `SD` · `PWR IN`: `ALERT` · `TIME OUT`: `RXD`, `SD` · the module's `RESETSTATz`, §5 | none |
| **`U26`** the same, outbound, 1.8 → 3.3 V | `DIR1` to the 1.8 V, `DIR2` to ground | `NB IN`: `TXD`, `DE` · `TIME OUT`: `TXD`, `DE`, `CLK/PPS` · `GAIN_SET`, `GAIN_RST` | one, to ground |
| **`U27`** `TCA9800` | — | `PWR IN`: `SDA`, `SCL`; side A to the socket, `VCCA` and `EN` on the 3.3 V, 4.7 kΩ to 3.3 V; side B to the processor, `VCCB` on the 1.8 V, **no pull-up on it** | — |

| pin | `NB IN` | `TIME OUT` | pin | `PWR IN` |
|---|---|---|---|---|
| 1 | `CLK/PPS` → PH0 | `CLK/PPS` ← PA15, 33 Ω | 1 | `ENABLE`, not connected |
| 2 | `GND` | `GND` | 2 | `GND` |
| 3 | `TXD` ← PB6 | `TXD` ← PC6 | 3 | `ID` → PC1, 10 kΩ 1 % to `VREF+` |
| 4 | `RXD` → PB7 and PB3 | `RXD` → PC7 | 4 | `SDA` — PB9 |
| 5 | `ID` → PC0, 10 kΩ 1 % to `VREF+` | `ID` → PC2, the same | 5 | `A_SEL`, to ground: 0x40 |
| 6 | `ID_RET`, not connected | `ID_RET`, not connected | 6 | `SCL` — PB8 |
| 7 | `RXD_ECHO` → PD9 | `RXD_ECHO`, not connected | 7 | `ALERT` → PC8, high = alarm |
| 8 | `DE` ← PE2 | `DE` ← PE5 | 8 | `3.3 V` |
| 9 | `B_DIR`, to ground | `B_DIR`, to 3.3 V | | |
| 10 | `LINE_EN`, 10 kΩ to 3.3 V | `LINE_EN`, 10 kΩ to 3.3 V | | |
| 11 | `SD` → PE4 | `SD` → PE6 | | |
| 12 | `3.3 V` | `3.3 V` | | |

**`TIME OUT` carries the time read from the longwave stations** to Kronos: the second on channel B
and the NMEA sentence on channel A.

## 9. The processor — pins, timers, clock tree

**STM32H523VET6, LQFP100, the whole of it at 1.8 V.** The pin numbers and functions are DS14540
Rev 3, Tables 13, 14 and 15. Every signal is 1.8 V logic.

### Pins

| pin | port | signal on the board | AF / function | dir | note |
|---|---|---|---|---|---|
| 1 | PE2 | `DE` | GPIO | out | through `U26` to `NB IN`; 100 kΩ to ground |
| 2 | PE3 | — | | | free |
| 3 | PE4 | `SD` | GPIO | in | through `U25`; the optical no-light of `NB IN` |
| 4 | PE5 | `DE_T` | GPIO | out | through `U26` to `TIME OUT`; 100 kΩ to ground |
| 5 | PE6 | `SD_T` | GPIO | in | through `U25`; the optical no-light of `TIME OUT` |
| 6 | VBAT | 1.8 V | | | tied to `VDD` |
| 7 | PC13 | — | | | free |
| 8 | PC14 | — | | | free |
| 9 | PC15 | — | | | free |
| 10 | VSS | | | | |
| 11 | VDD | 1.8 V | | | 100 nF at the pin |
| 12 | PH0 | `CLK_IN` | `OSC_IN`, bypass | in | the wire clock 2²² from `NB IN`, through `U25` |
| 13 | PH1 | — | | | unconnected in bypass mode |
| 14 | NRST | reset | | | 100 nF, no pull beyond the internal |
| 15 | PC0 | `ID_D` | `ADC12_INP10` | in | `NB IN` |
| 16 | PC1 | `ID_P` | `ADC12_INP11` | in | `PWR IN` |
| 17 | PC2 | `ID_T` | `ADC12_INP12` | in | `TIME OUT` |
| 18 | PC3 | — | | | free |
| 19 | VSSA | | | | |
| 20 | VREF− | | | | |
| 21 | VREF+ | `VDDA` | | | strapped to it |
| 22 | VDDA | 1.8 V | | | through the shielded 2.2 µH `L1`, 10 µF + 100 nF at the pins |
| 23 | PA0 | `NTC_X` | `ADC12_INP0` | in | the rod X thermometer |
| 24 | PA1 | `NTC_Y` | `ADC12_INP1` | in | the rod Y thermometer |
| 25 | PA2 | `NTC_Z` | `ADC12_INP14` | in | the rod Z thermometer |
| 26 | PA3 | `NTC_B` | `ADC12_INP15` | in | the board's own thermometer |
| 27 | VSS | | | | |
| 28 | VDD | 1.8 V | | | 100 nF at the pin |
| 29 | PA4 | `M_CS` | `SPI1_NSS` | in | from the module's `SPI0_CS0` through `U31` |
| 30 | PA5 | `M_SCK` | `SPI1_SCK` | in | from the module's `SPI0_CLK` through `U31` |
| 31 | PA6 | `M_MISO` | `SPI1_MISO` | out | to the module's `SPI0_D1` through `U31`, 33 Ω |
| 32 | PA7 | `M_MOSI` | `SPI1_MOSI` | in | from the module's `SPI0_D0` through `U31` |
| 33 | PC4 | `M_RDY` | GPIO | out | to the module through `U31`, 33 Ω: high while there is room for a block |
| 34 | PC5 | `M_UP` | GPIO, EXTI5 | in | the module's `RESETSTATz` through `U25`; 100 kΩ to ground at the module, so an absent one reads low |
| 35 | PB0 | `M_EN` | GPIO | out | `EN` of the module's converter `U29`; 100 kΩ to ground |
| 36 | PB1 | `M_PG` | GPIO, EXTI1 | in | `PG` of `U29`, open drain; 100 kΩ to 1.8 V |
| 37 | PB2 | — | | | free |
| 38 | PE7 | `ERROR` | GPIO, EXTI7 | in | the converter's `ERROR`, falling edge; its own 100 kΩ pull-up |
| 39 | PE8 | `IOV_EN` | GPIO | out | `ON` of `U30`, the converter's `IOVDD`; 100 kΩ to ground |
| 40 | PE9 | `MARK` | `TIM1_CH1` | out | the time marks, 33 Ω, to `MCASP1_AXR3`; 100 kΩ to ground |
| 41 | PE10 | `START` | GPIO | out | the converter's `START`; 100 kΩ to ground |
| 42 | PE11 | `ADC_CS` | `SPI4_NSS` | out | the converter's `CS`; 100 kΩ to `IOVDD` |
| 43 | PE12 | `ADC_SCK` | `SPI4_SCK` | out | the converter's `SCLK`, 33 Ω |
| 44 | PE13 | `ADC_MISO` | `SPI4_MISO` | in | the converter's `SDO`; 100 kΩ to ground |
| 45 | PE14 | `ADC_MOSI` | `SPI4_MOSI` | out | the converter's `SDI`, 33 Ω |
| 46 | PE15 | `RESET` | GPIO | out | the converter's `RESET`; 100 kΩ to ground, held in reset until told otherwise |
| 47 | PB10 | `FSYNC_C` | `TIM2_CH3` capture | in | the converter's `FSYNC`, a branch of its own behind 33 Ω: a sample's start on the timebase |
| 48 | VCAP | the internal LDO | | | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % |
| 49 | VSS | | | | |
| 50 | VDD | 1.8 V | | | 100 nF at the pin |
| 51 | PB12 | — | | | free |
| 52 | PB13 | — | | | free |
| 53 | PB14 | — | | | free |
| 54 | PB15 | — | | | free |
| 55 | PD8 | — | | | free |
| 56 | PD9 | `RXD_ECHO` | `USART3_RX` | in | through `U25`; the check of the board's own transmission |
| 57 | PD10 | `GAIN_SET` | GPIO | out | the range relays closed, one 20 ms pulse, through `U26`; 100 kΩ to ground |
| 58 | PD11 | `GAIN_RST` | GPIO | out | the range relays opened, the same |
| 59 | PD12 | — | | | free |
| 60 | PD13 | — | | | free |
| 61 | PD14 | — | | | free |
| 62 | PD15 | — | | | free |
| 63 | PC6 | `TXD_T` | `USART6_TX` / `TIM3_CH1` | out | through `U26` to `TIME OUT`, and the ranging return; 10 kΩ to 1.8 V |
| 64 | PC7 | `RXD_T` | `USART6_RX` / `TIM3_CH2` | in | through `U25`; Kronos's heartbeat and the ranging edge |
| 65 | PC8 | `ALERT` | GPIO, EXTI8 | in | through `U25` from `PWR IN`, high = alarm |
| 66 | PC9 | — | | | free |
| 67 | PA8 | `CLKIN` | `MCO1` ← PLL1_Q, prescaler 1 | out | **2²⁵ = 33.554432 MHz** to the converter's `CLKIN`, 33 Ω |
| 68 | PA9 | — | | | free |
| 69 | PA10 | — | | | free |
| 70 | PA11 | — | | | free |
| 71 | PA12 | — | | | free |
| 72 | PA13 | `SWDIO` | SWD | i/o |  |
| 73 | VDDUSB | 1.8 V | | | tied to `VDD`, USB unused |
| 74 | VSS | | | | |
| 75 | VDD | 1.8 V | | | 100 nF at the pin |
| 76 | PA14 | `SWCLK` | SWD | in |  |
| 77 | PA15 | `PPS_T` | `TIM2_CH1` compare | out | through `U26` and 33 Ω to `TIME OUT`'s `CLK/PPS`; 10 kΩ to ground, against the pull-up `JTDI` has from reset |
| 78 | PC10 | — | | | free |
| 79 | PC11 | — | | | free |
| 80 | PC12 | — | | | free |
| 81 | PD0 | — | | | free |
| 82 | PD1 | — | | | free |
| 83 | PD2 | — | | | free |
| 84 | PD3 | — | | | free |
| 85 | PD4 | `LED` | GPIO | out | the status LED, fitted — 1 kΩ from the 3.3 V, the pin open-drain (`../core/HARDWARE.md`) |
| 86 | PD5 | `CON_TX` | `USART2_TX` | out | to the module's `UART0_RXD` through `U31`, 33 Ω |
| 87 | PD6 | `CON_RX` | `USART2_RX` | in | from the module's `UART0_TXD` through `U31` |
| 88 | PD7 | `M_OE` | GPIO | out | `OE` of `U31`, low opens it; 100 kΩ to 1.8 V |
| 89 | PB3 | `RXD` | `TIM2_CH2` capture | in | the same net as PB7: the start edge of the card's frame |
| 90 | PB4 | — | | | free |
| 91 | PB5 | — | | | free |
| 92 | PB6 | `TXD` | `USART1_TX` / `TIM4_CH1` | out | through `U26` to `NB IN`, and the ranging return; 10 kΩ to 1.8 V |
| 93 | PB7 | `RXD` | `USART1_RX` / `TIM4_CH2` | in | through `U25`; the pins switch to TIM4 for the ranging instant |
| 94 | BOOT0 | 10 kΩ to ground | | |  |
| 95 | PB8 | `SCL` | `I2C1_SCL` | i/o | through `U27` to `PWR IN`; no pull-up on this side |
| 96 | PB9 | `SDA` | `I2C1_SDA` | i/o | the same |
| 97 | PE0 | — | | | free |
| 98 | VCAP | the internal LDO | | | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % |
| 99 | VSS | | | | |
| 100 | VDD | 1.8 V | | | 100 nF at the pin |

**49 GPIO used, 30 free, `PH1` unconnected** (PE3 · PC13 · PC14 · PC15 · PC3 · PB2 · PB12 · PB13 ·
PB14 · PB15 · PD8 · PD12 · PD13 · PD14 · PD15 · PC9 · PA9 · PA10 · PA11 · PA12 · PC10 · PC11 · PC12
· PD0 · PD1 · PD2 · PD3 · PB4 · PB5 · PE0).

### Timers

| timer | bits | kernel | pins | job |
|---|---|---|---|---|
| **TIM1** | 16 | 2²⁶ | CH1 → PE9 | the time marks, §4: a period of 65 536, the length from a table by DMA |
| **TIM2** | 32 | 2²⁷ | CH1 → PA15 · CH2 ← PB3 · CH3 ← PB10 | the free-running timebase: the card's frame start, the converter's `FSYNC`, and the second out to Kronos |
| **TIM3** | 16 | 2²⁷ | CH1 → PC6 · CH2 ← PC7 | Kronos's ranging: the edge returned after `CCR` ticks |
| **TIM4** | 16 | 2²⁷ | CH1 → PB6 · CH2 ← PB7 | the NodBus ranging, the same way |
| **TIM6** | 16 | 2²⁷ | — | the firmware's housekeeping tick |
| TIM5 · TIM7 · TIM8 · TIM12 · TIM15 · LPTIM1 · LPTIM2 | | | | free |

### Clock tree

| | |
|---|---|
| HSE | 2²², bypass, the wire clock |
| PLL1 | M 1 · N 128 → VCO 2²⁹ · P 4 → **2²⁷** the core, AHB and APB · Q 16 → **2²⁵** |
| MCO1 | PLL1_Q, prescaler 1 → 2²⁵ on PA8, the converter's `CLKIN` |
| `SPI1`, `SPI4` kernel | PLL1_Q, 2²⁵ · HSE, 2²²: `SPI4` has no way to PLL1 (RM0481 Rev 6, §11.8.42). Its clock is half of that, 2.1 MHz |
| the core's scale | VOS1, the internal LDO, 2.2 µF on each `VCAP` |
| the clock gone | the CSS puts the core on the HSI and the node mutes until the clock is back (`FIRMWARE.md` §3); `CLKIN` stops, and the converter with it (`../core/PROTOCOL.md` §7) |

## 10. Placement

- **The rods' terminals and the front ends at one edge, the module and the 12 V at the opposite
  one,** the converter `U9` between them with its digital side to the module.
- **The module and `U29` with its two inductors under one frame** (§5). `DCLK`, `FSYNC`, the three
  data lines and `MARK` go under its edge on an inner layer between ground planes and nowhere else.
- **`CLKIN`** goes from the H523 to `U9` by itself, a ground track on each side.
- **33 Ω at the driver** on every fast line: `CLKIN`, `DCLK`, `FSYNC` twice, `DOUT0`–`DOUT2`,
  `MARK`, both SPIs.
- **The ground** is the light board's: one solid plane, the analogue and the digital joined at one
  point under the converter.
- **The 12 V** comes to a star at its terminals: one branch to the module's filter, one to the small
  converters.

## 11. Parts

What is not here is the light board's ([its
BOM](../tesla/HARDWARE.md#9-reference-bom-jlcpcb-assemblable)): `U1`–`U6`, `U9`–`U13`, `U16`,
`U22`–`U27`, `K1`–`K3`, `D1`–`D3`, the inductors `L1`–`L6`, the two beads, the thermometers, the
rods and the sockets. Its `U15` has no place on this board.

| Ref | Part | Qty |
|---|---|--:|
| U14 | **STM32H523VET6**, LQFP100 — the time, the clock, the bus | 1 |
| U28 | **MYIR `MYC-YM6252-8E1D-140-I`** — AM6252, 1 GB, 8 GB eMMC, −40…+85 °C; a sample some USD 82 | 1 |
| U29 | **`TPS62903`** — 12 V → 5 V for the module, 3 A, forced PWM at 2.5 MHz (§6) | 1 |
| U30 | **`TPS22917`** — the switch of the converter's `IOVDD` (§6) | 1 |
| U31 | **`SN74AXC8T245`** — the module's 3.3 V lines to the H523's 1.8 V (§5), 100 nF at each supply | 1 |
| L7, L8 | **Coilcraft `XGL4020-222ME`**, 2.2 µH, 6.2 A — `U29` and the filter in its feed (§6) | 2 |
| C (module) | 10 µF 50 V 1206 ×7 · 100 nF 50 V 0603 ×2 · 10 nF · 1 nF at `U30` | 11 |
| R (module) | 220 kΩ and 30 kΩ 1 % · 0.47 Ω 1206 · 10 kΩ ×16, the boot straps · 100 kΩ pulls and 33 Ω as in *Pins* and §10 | — |
| the frame | a soldered frame with a lid over the module and `U29`, drawn to the module's 43 × 45 mm (§5) | 1 |
| the service header | four pins: `USB0` and ground, with the two-pole boot switch beside it (§5) | 1 |
