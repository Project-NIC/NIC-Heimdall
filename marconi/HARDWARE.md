<div align="center">

# Marconi: the board

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Marconi](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**One board**: two equal front ends, one for each loop, a converter of two channels, an
STM32H523VET6 that keeps the time, and MYIR's module `MYC-LR3576J` with Rockchip's RK3576J, on
which Linux computes. Figures are taken from the parts' sheets or computed from them; where an
amplifier's behaviour is given, it is from the maker's own simulation model.

**The module's pads are given here by the names of the RK3576J's signals.** Their numbers and
voltages are from MYIR's *MYC-LR3576X Pin List*, V1.0.

---

## 1. What is on the board

```
LOOP A ─▶ clamp ─▶ S1 ─▶ filter ─▶ S2 ─▶ ┌────────┐ ── 14 lines, both loops in turn ─▶ ┌───────────┐
                                relays   │ AD9251 │ ── DCOA, which loop it is ───────▶ │MYC-LR3576J│
LOOP B ─▶ clamp ─▶ S1 ─▶ filter ─▶ S2 ─▶ └────────┘                                    │  RK3576J  │
                                             ▲ 2²⁷, halved inside                      │  Linux    │
                                             ├──────── two-gate buffer U7 ── PCLK ───▶ │           │
                                             │ 2²⁷                                     │  camera   │
                   ┌─────────────────────────┴───┐ ── MARK, time marks ──────────────▶ │  input    │
 NB IN ◀─ U25/U26 ─│          STM32H523          │ ── VSYNC, HREF ───────────────────▶ │           │
 PWR IN ◀─ U27 ────│                             │ ◀─ SPI, the results ─────────────── │           │
                   │                             │ ── the console ──────────────────── │           │
                   └─────────────────────────────┘ ── M_EN ─▶ U29, 5 V ──────────────▶ └───────────┘
```

## 2. The loop and its clamp

**A loop is one turn of thick tube with both ends at an amplifier that holds them shorted.** The
current that flows is `I = A·B/L`, the area times the field over the inductance, the same at every
frequency. The board serves three sizes, and nothing on it changes between them. The build is in
[`CONSTRUCTION.md`](CONSTRUCTION.md).

| diameter, one turn of 22 mm copper tube | 1 m | **1.4 m** | 1.8 m |
|---|---|---|---|
| inductance | 2.45 µH | **3.7 µH** | 5.1 µH |
| the converter is full at, with S2 at ×8 · ×4 · ×1, V/m | 0.08 · 0.16 · 0.62 | **0.06 · 0.12 · 0.47** | 0.05 · 0.10 · 0.39 |
| peak current from a 30 kA stroke 100 m away | 9 A | **15 A** | 21 A |
| such a stroke is survived from | 30 m | **50 m** | 70 m |

```
 loop end ──[ 2 Ω ]──┬── IN− of S1
                     ⎓  two ES1D, one each way, about ±1 V
 loop end ──[ 2 Ω ]──┴── IN+ of S1
```

- **Nothing else stands between the loop and S1:** no transformer, no series capacitor, no matching.
  A series part would make a corner that moves with the loop.
- **The clamp is two `ES1D`:** 30 A over a half sine of 8.3 ms (Vishay 88586, 01-Apr-2020), 1.3 V at
  20 A. In normal work it has no voltage across it and does nothing. The sheet gives no rating for a
  shorter pulse, so nothing nearer than the distance in the table is claimed.
- **The 2 Ω are `CRCW2512-HP`,** 5 kW for one pulse of 1 µs (Vishay 20043). At 30 A each takes 1.8
  kW.
- **S1's inputs** may differ by 4 V (SLOS503B); the clamp keeps them to about 1.3.

## 3. The front end

Two of these, loop A and loop B, part for part the same. Values are for one side of the pair; each
is fitted twice.

```
 IN∓ ─▶ S1 THS4520 ─[97.6]─┬─[820n]─┬─[820n]─┬─[820n]─┬─[97.6]─||3.3n─▶ S2 THS4541 ─▶ §4
        Rf1 590 ∥ 6.8p     24p      47p      47p      18p                     Rf2 1.58k ∥ 1p
                           (the four capacitors stand across the pair)        relays across Rf2
```

| position | value | what it does |
|---|---|---|
| S1 | **`THS4520`**, 3.3 V, output and input about 1.65 V | turns the loop's current into a voltage |
| `Rf1` · `Cf1` | 590 Ω 1 % · 6.8 pF C0G | the gain of S1; the capacitor keeps it stable against the clamp's 21 pF |
| series, each side, at both ends of the ladder | 97.6 Ω 1 % | the ladder's ends |
| the coils, three a side | 820 nH, Sunlord `SDWL2012CR82JSTF`, 0805, 5 %, on ceramic | Q at least 23 at 50 MHz, own resonance at 250 MHz or above |
| across the pair | 24 · 47 · 47 · 18 pF C0G, 0603 | the first before the first coil, the last behind the third |
| `Cin` | 3.3 nF C0G | keeps S1's offset out of S2; the band's lower end. S2's input resistor is the ladder itself, 2 × 97.6 Ω |
| S2 | **`THS4541`**, 3.3 V, about 1.65 V | the rest of the gain; drives the converter |
| `Rf2` · `Cf2` | 1.58 kΩ 1 % · 1 pF C0G | ×8, the base |
| the first relay's leg | 82 Ω, the contact, 1.5 kΩ ∥ 2.2 pF | ×4 |
| the second relay's leg | 82 Ω, the contact, 143 Ω ∥ 22 pF | ×1 |

### What comes out

**The answer to a field,** in dB against 5 MHz, S2 at ×8. The droop is even from board to board and
the program takes it back out.

| MHz | 0.5 | 1 | 5 | 10 | 20 | 25 | 30 | 33.55 | 37.1 | 42 | 47 | 60 | 88 | 144 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dB | −1.3 | −0.1 | 0 | −0.6 | −2.6 | −4.0 | −5.2 | −9.3 | −17 | −29 | −39 | −62 | −96 | −143 |

**The gain from the loop's voltage to the converter:**

| | 1 MHz | 5 | 10 | 20 | 30 |
|---|---|---|---|---|---|
| S1 | 60 | 12 | 6.1 | 2.9 | 1.8 |
| S2 with the filter, ×8 | 7.7 | 7.6 | 7.2 | 5.9 | 4.7 |
| **both, ×8** | 460 | 93 | 44 | 17 | 8.6 |
| both, ×4 | 230 | 47 | 22 | 9.5 | 5.0 |
| both, ×1 | 57 | 12 | 5.7 | 2.5 | 1.3 |

These two tables are for the 1 m loop of 10 mm tube; a larger one shifts the whole scale and leaves
the shape within 0.3 dB from 1 to 37 MHz.

**What the board adds to the outside's noise,** by day, ITU-R P.372:

| the 1.4 m loop, ×8 | 5 MHz | 10 | 20 | 30 |
|---|---|---|---|---|
| a rural site | 1.6 dB | 0.7 | 1.4 | 3.5 |
| a quiet rural site | 11.1 dB | 3.9 | 5.2 | 8.9 |

**What folds back into the band.** At 2²⁶ samples a second everything above 33.55 MHz lands below
it: 37.1 MHz on 30, only 12 dB down against what belongs there, 10 at the worst of the parts; 47
MHz on 20, 37 dB down; the FM broadcasts on 20.4–33.6, over 90 dB down. The top 3 MHz are therefore
the weakest part of the band, and the program marks a station that lies where a stronger one above
33.55 MHz would fold.

**S1's offset.** At direct current the loop is 4 Ω, so S1 raises its own offset 295 times: 0.88 V at
the worst 3 mV. The signal that fills the converter at ×1 adds some 1.4 V; the output swings 2.8 V.

**Strong stations.** Two tones that together fill the converter mix in S2 to products some 70 dB
below them at 30 MHz, 77 at 20 and 90 at 10 (SLOS375B, Figure 6-33, read off a graph for a gain of
2). At ×8 it is some 9 dB worse (Figure 6-36). A site with such a station is what the relays are
for.

### The relays

**S2 stands at its most sensitive and a relay only weakens it.** It is set once for a site, by a
command, and stays where it is without power. Both contacts of a pair close together, one a side.

| both open, the base | ×8 | |
|---|---|---|
| **`K1`, `K2` closed** | ×4 | 6 dB off: a site with a transmitter some tens of kilometres away |
| **`K3`, `K4` closed** | ×1 | 18 dB off: a site beside one |

- **The part:** TE `IM41GR`, latching, one coil, two changeover contacts, a 3 V coil of 90 Ω that
  sets and resets at 2.25 V; at most 1 pF across an open contact.
- **The drivers:** two TI `DRV8210DRLR` on the ordinary 3.3 V, `U16` for `K1` and `K2`, `U17` for
  `K3` and `K4`, the coils of a pair side by side: 108 mA at −40 °C for one straight pulse of 20
  ms, 10 µF and 0.1 µF beside each. Asleep with both inputs low.
- **Both loops always stand at the same gain,** or the direction would be wrong.
- **Closing both pairs does no harm:** S2 stays stable, with 18 % of overshoot at the worst.
- They stand on the top side next to S2, the leg shorter than 20 nH. The 82 Ω keep S2 quiet with
  that.
- A contact may jump over in transport, so the program sets all four at every start.

### The layout

- Under 1 pF beside each 590 Ω and 1.58 kΩ: short tracks, no ground under them, none under the
  amplifiers' inputs.
- **The coils of a pair side by side and the same way round,** at least 5 cm from the loop's feed.
  Only coils on ceramic: a core would mix strong stations.
- The two front ends are mirror images with a ground wall between them. What of one loop gets into
  the other spoils the direction: 1 % is half a degree.

## 4. The converter

**`AD9251BCPZ-80`**, two channels, 14 bits, up to 80 million samples a second each, 1.8 V, LFCSP-64
(Rev B). 74.3 dBFS of signal to noise at 9.7 MHz.

```
      +---- 0.1 µF ---+--- 200 Ω ---+             +--- 27 Ω ---+--▶ VIN+
  S2 -|               |             +---- VCM ----|            = 39 pF
      +---- 0.1 µF ---+--- 200 Ω ---+             +--- 27 Ω ---+--▶ VIN−
```

| pin | signal | on this board |
|---|---|---|
| 1 | `CLK+` | 2²⁷ from `U7` |
| 2 | `CLK−` | 0.1 µF to ground |
| 3 | `SYNC` | to ground; the divider is not steered, see §5 |
| 4, 5, 25, 26 | — | not connected |
| 6–9, 11–18, 20–23 | channel B's outputs, `ORB`, `DCOB` | not connected; switched off by the program |
| 10, 19, 28, 37 | `DRVDD` | 1.8 V, through 2.2 µH and a bead, 100 nF at each pin |
| 24 | `DCOA` | 33 Ω, to `VI_CIF_D1`: it tells which loop a word is from |
| 27, 29–36, 38–42 | `D0A`–`D13A` | 33 Ω each, to `VI_CIF_D2`–`VI_CIF_D15` |
| 43 | `ORA` | not connected; a full scale shows in the samples |
| 44 · 45 · 46 | `SDIO` · `SCLK` · `CSB` | `SPI4` of the H523, §8 |
| 47 | `OEB` | to ground |
| 48 | `PDWN` | PE15; **4.7 kΩ to 1.8 V**, so the outputs are off until the H523 says otherwise |
| 49, 50, 53, 54, 59, 60, 63, 64 | `AVDD` | the clean 1.8 V, a bead and 100 nF at each pair |
| 51 · 52 | `VIN+A` · `VIN−A` | loop A |
| 62 · 61 | `VIN+B` · `VIN−B` | loop B |
| 55 | `VREF` | 1 µF and 0.1 µF to ground; the inner 1.0 V, so 2 V from peak to peak |
| 56 | `SENSE` | to ground |
| 57 | `VCM` | 0.1 µF to ground, and the four 200 Ω |
| 58 | `RBIAS` | 10 kΩ 1 % to ground |
| 0 | the pad under it | ground, soldered |

**Two `BAV199` stand across each pair of inputs, one each way round,** for the time when S2 clips.
On 3.3 V it can drive each side 1.45 V from the middle, and the pins bear −0.3 V to `AVDD` + 0.2 V
(Rev B, Table 6). A `BAV199` from end to end is two diodes in series, at most 2.1 V at the 15 mA
that then flow through the 27 Ω (onsemi BAV199LT1/D); so no pin goes below −0.15 V or over 1.95 V.
At full scale each diode has 0.5 V and carries nothing that counts. Diodes to the supply and to
ground would not do: at their 0.9 V the pin is already past its limit.

**What is written into it at the start:** CMOS at 1.8 V, both channels on channel A's pins, two's
complement (`0x14`); the clock halved (`0x0B`); channel B's outputs off; every register read back.

## 5. The clock and the way of the samples into the module

**The converter sends the samples straight into the module's camera input, both loops in turn on
one set of lines**, 2²⁷ words a second. No part stands between them, and the H523 does not touch a
sample.

| | |
|---|---|
| comes in | `CLK` of `NB IN`, 2²² = 4.194304 MHz, through `U25` onto PH0, HSE bypass |
| PLL1 | M 1, N 128 → VCO 2²⁹; **P 4 → 2²⁷**, the core at VOS1; **Q 4 → 2²⁷ = 134.217728 MHz** on MCO1, PA8, prescaler 1 |
| the pin's speed | 155 MHz into 20 pF at 1.71–2 V, speed 11 with `HSLV` on (DS14540 Rev 3, Table 62). The load is the two gates' inputs and 2 cm of track, under 10 pF |
| `U7` | **`SN74AUC2G34`**, two gates in one package, close to the converter: one gate to `CLK+`, the other to `VI_CIF_CLKI`; 0.6–1.6 ns at 1.8 V |
| in the converter | halved: **2²⁶ = 67.1 million samples a second from each loop**, both taken at the same instant |

| line | from | to the module | what it is |
|---|---|---|---|
| `PCLK` | `U7`, 33 Ω | `VI_CIF_CLKI` | 2²⁷ |
| `D0`–`D13` | `U8`, 33 Ω each | `VI_CIF_D2`–`D15` | loop A, loop B, loop A … |
| `LOOP` | `U8` `DCOA`, 33 Ω | `VI_CIF_D1` | which loop the word is from; changes with every word |
| `MARK` | PE9 of the H523, 33 Ω | `VI_CIF_D0` | the time marks, §6 |
| `VSYNC` · `HREF` | PE7 · PE8, 33 Ω | `VI_CIF_VSYNC` · `VI_CIF_HREF` | the start of the input, should it want one; otherwise still |

**`DCOA` marks the loop by itself.** It changes together with the data, 0.1 ns apart (Rev B, Table
4), so it is read as safely as they are, and it does not matter in which half the converter's
divider starts. Which level means loop A, the program finds at every start from the converter's own
test patterns, loop A all ones and loop B all zeros.

**The timing.** The words change once a period of `PCLK`, 7.45 ns.

| | typical | |
|---|---|---|
| the data after the clock's edge | 3 ns (Rev B, Table 4; no limits given) ± 1.0 ns between the two gates of `U7` | |
| so before the next edge there is | 3.4 ns | what the RK3576J wants is not in its papers; asked |
| and after this one | 2.0 ns | the same |

**Should that not suit,** the converter can delay its data by 0.56 to 4.48 ns in eight steps
(`0x17`), so the program sets the middle: at the first start it tries the steps with a test pattern
and takes the middle of those without a mistake. The nineteen lines are matched to 0.3 ns, 4 cm.

**The camera input stores all sixteen lines as they are** in its debug mode, set to BT.1120 (RK3576
TRM V1.2 Part 2, §6.7.9): a word in memory is `D15`…`D0`. Two words, four bytes, are one instant of
both loops. It takes 150 MHz (RK3576 datasheet Rev 1.6). 268 MB a second go into the memory by
themselves, 1.6 % of what it can take.

**What starts it is not in its manual and waits on MYIR's answer.** Three ways are open, and the
board stands for all of them:

1. it starts by itself and takes block after block: `VSYNC` and `HREF` do nothing;
2. it wants an edge of `VSYNC` with `HREF` high, once: the H523 gives it;
3. it wants a start code in the data: the converter makes it from its test patterns, and for that
   PE10, `TIM1_CH2N`, goes to `VI_CIF_D1` through a second 33 Ω that is left unfitted, `DCOA`'s then
   being taken off.

**These pads stand at 1.8 V and all nineteen are brought out,** as the module's second Ethernet, a
few UARTs and free GPIO, none of which this board uses:

| `VI_CIF_` | `CLKI` | `HREF` | `VSYNC` | `D0` | `D1` | `D2` | `D3` | `D4` | `D5` | `D6` |
|---|---|---|---|---|---|---|---|---|---|---|
| pad | B47 | B33 | B32 | A9 | A11 | A33 | A6 | A8 | A30 | B72 |

| `VI_CIF_` | `D7` | `D8` | `D9` | `D10` | `D11` | `D12` | `D13` | `D14` | `D15` |
|---|---|---|---|---|---|---|---|---|---|
| pad | B71 | B29 | B45 | B28 | B62 | B30 | B31 | A89 | A88 |

**The clock's own trembling** is ±15 ps from cycle to cycle, typical (DS14540, Table 46 at 560
MHz). If that whole figure is taken for the converter's uncertainty, a station that fills the
converter leaves noise 60 dB under itself at 10 MHz and 51 dB at 30, spread over 33 MHz; the
converter's own is 74 dB down. So beside a strong transmitter the clock sets the floor and not the
converter, and from 14 dB under full scale at 10 MHz, 23 at 30, it no longer does. **On the
finished board:** a clean tone at 10 and at 30 MHz near full scale and the floor beside it. Should
it be worse than the figure, a cleaning PLL goes ahead of `U7`; the place for it is left on the
board.

## 6. The time marks

`TIM1` puts pulses on PE9 and the camera input stores them as the lowest bit of every word.

| the mark | how often | its length, words | `CCR1` |
|---|---|---|---|
| plain | 1024 a second | 64 | 32 |
| the start of a round | 128 a second | 128 | 64 |
| the start of a second | 1 a second | 256 | 128 |

- `TIM1` counts at 2²⁶, one count two words, and its period is 65 536 counts, **131 072 words**. The
  length comes from a table by DMA.
- **An instant's time is its count of words from the mark.** The mark's edge may fall on either of
  two neighbouring words, 7 ns; it is not sharper, and it need not be.
- **A lost word shows twice:** the count between two marks is short, and with an odd loss the line
  `LOOP` breaks its step at once.
- The samples of the second's mark are 9 clocks of the converter old (Rev B, Table 4), 134 ns, and
  the filter's delay comes on top. Both are in the constant `LAT`.

## 7. The module

**`MYC-LR3576J`, 4 GB and 32 GB, −40…+85 °C:** RK3576J, 4 × Cortex-A72 at 1.6 GHz and 4 ×
Cortex-A53 at 1.4, 43 × 45 mm, LGA 381, soldered. A sample is some USD 147.

### Its lines to the H523

| line | H523 | module | direction | what it does |
|---|---|---|---|---|
| `M_CS` · `M_SCK` · `M_MOSI` · `M_MISO` | PA4 · PA5 · PA7 · PA6, `SPI1`, the slave | `SPI1_M0`, the master: `CSN0` A66 · `CLK` A46 · `MOSI` A47 · `MISO` A65, at 1.8 V | both | the module hands over its records and fetches the time and the settings |
| `M_RDY` | PC4 | `GPIO1_C0`, A81, at 1.8 V | to the module | high while the H523 has room for a block |
| `M_UP` | PC5 | `VCC_1V8_S3`, B18 and B19, through 10 kΩ | to the H523 | high while the pads have their voltage |
| `CON_TX` · `CON_RX` | PD5 · PD6, `USART2` | `UART0`, its `RX` A93 and `TX` A92, **at 3.3 V** | both, `CON_TX` through `U26`, `CON_RX` through `U25` | Linux's console and the boot loader's |
| `M_EN` · `M_PG` | PB0 · PB1 | — | | its 5 V on, and the 5 V good; both at `U29` |

**The console is the only one at 3.3 V,** so it takes a free channel of each translator the sockets
have. `CON_TX` stays low until `M_UP`, so an unfed pad sees no voltage.

The SPI runs at 12.5 MHz at the most, mode 0, and carries 1.5 MB a second; the bus takes 512 frames
of 32 B, 16 kB. The H523's side of its timing: its data 12 ns after the clock's edge, held 6.5 ns;
it wants 2 ns of setup (DS14540 Rev 3, Table 109), of a half period of 40 ns.

### How it is started and stopped

**No pad of the module may see a voltage while its supply is off.** The H523 keeps the order, and
resistors hold everything down until it does.

| step | on | off |
|---|---|---|
| 1 | the H523 runs; its lines to the module low, MCO1 stopped, so `PCLK` is low; `PDWN` high, so the converter's outputs are off | the lines go low, MCO1 stops, `PDWN` high |
| 2 | `M_EN` high: the module gets its 5 V | `M_EN` low |
| 3 | `M_UP` high: its pads have their voltage | 1 s with no 5 V before the next start |
| 4 | MCO1 runs, `PDWN` low, the converter is set up | |

If `M_UP` or `M_PG` falls by itself, the H523's interrupt takes step 1 of the right column at once.
A hung Linux is started again the same way, by its supply.

**No resistor pulls `M_CS` or `CON_RX` up:** 100 kΩ holds each at ground, so an unfed module gets no
voltage by them. After `M_UP` the H523 waits until Linux or the boot loader has raised the line, and
only then opens the SPI or the console; when `M_UP` falls it closes both.

### What else it needs

- **The start:** the module looks at a card, then its eMMC, then USB, by itself; its strap, pad A1,
  stays open. A button from pad A24 to ground is for a new load, over USB on a four-pin header
  beside the module.
- **A soldered frame with a lid** around the module and its converter, on the ground plane. The
  memory and the processor make noise in the very band the loops receive.
- **The heat:** the lid touches the processor through a soft pad and goes to the wall of the box.
  The graphics are off, the cores not needed are off, and the clock goes down as far as the work
  allows.

**On the finished board:** the floor of both loops from 0.5 to 30 MHz with the module off, idle and
loaded, each loop replaced by a coil of its inductance in a closed can. It passes when no line of
the module stands more than 3 dB out of the floor.

## 8. Rails

| rail | made by | from | feeds | switched |
|---|---|---|---|---|
| **4.0 V** | `U23` `TPS629206`, forced PWM at 2.5 MHz, `MODE/S-CONF` 9.1 kΩ, 390 kΩ / 68 kΩ → 4.04 V | 12 V | the two 3.3 V regulators | never |
| **clean 3.3 V** | `U11` `TPS7A2033` | 4.0 V | the four amplifiers, each behind a bead `GZ2012D601TF` with 100 nF on either side · `U12` | never |
| **clean 1.8 V** | `U12` `TPS7A2018` | the clean 3.3 V | the converter's `AVDD` | never |
| **ordinary 3.3 V** | `U13` `TPS7A2033` | 4.0 V | the 3.3 V side of `U25`–`U27` · the relays' drivers · `NB IN`, `PWR IN` | never |
| **1.8 V** | `U22` `TPS629206`, forced PWM at 1 MHz, `MODE/S-CONF` 22 kΩ, 300 kΩ / 150 kΩ, `C_FF` 120 pF | 12 V | the whole H523 · `U7` · the converter's `DRVDD` · the 1.8 V side of `U25`–`U27` | never |
| **5 V of the module** | `U29` `TPS62903`, forced PWM at 2.5 MHz | 12 V, through a filter | the module alone | **by `M_EN`**, §7 |

**The H523 at 1.8 V:** its `VDD` goes from 1.71 V (DS14540 Rev 3, Table 19). The option bit
`BORH_EN` stays 0, or its lowest level, 2.10 V, would hold the chip in reset for ever (Table 23).
**The option bit `IO_VDD_HSLV` is set when the chip is programmed on the board:** without it the
`HSLV` of PA8 cannot be set and 2²⁷ would not get out (RM0481 Rev 6, §13.3.17). A chip with it set
never stands above 2.7 V, which would damage it.
`VDDA` and `VREF+` are one node behind the shielded 2.2 µH `L1`.

**The module's 5 V** is the cell of Jansky's board, part for part ([*The module's 5
V*](../jansky/HARDWARE.md#the-modules-5-v)): `MODE/S-CONF` to `VIN`, 220 kΩ / 30 kΩ,
`XGL4020-222ME` at `L7` and in the filter at `L8`. Here the module is given as "+5V/3A" by MYIR,
the whole of what the part gives. A module of the same kind took 5.87 W with everything loaded
(Forlinx `FET3576-C`), 1.2 A.

**The converters' lines in the band.** 1 and 2.5 MHz and their multiples lie inside 0.5–30 MHz, and
no choice of frequency would put them outside. They are few and known: every converter runs in
forced PWM and never in bursts, with no spreading of its clock, and the program knows the three
families.

### What the board draws

At the sheets' maxima, all at once.

| rail | what it carries | worst |
|---|---|---|
| **clean 3.3 V** | four amplifiers 52 mA · the converter's `AVDD` 86 mA (Rev B, Table 1) | **138 mA** of 300 |
| **ordinary 3.3 V** | a communication board, 125 mA on glass at the most · the power board's ammeter 20 · the translators 1 mA · a pair of relays 108 mA for 20 ms | **146 mA; 254 in the pulse**, of 300 |
| **4.0 V** | the two above | **284 mA, 1.15 W; 392 in the pulse** — 65 % of `U23` |
| **1.8 V** | the H523 57 mA (VOS1, everything on, TJ 105 °C; DS14540 Rev 3, Table 26) · its clock pin 3 · the converter's outputs 27 into 15 pF a line · `U7` 14 · the rest 5 | **106 mA, 0.19 W** — 18 % of `U22` |
| **5 V** | the module, as measured on a like one · MYIR's figure | **1.2 A, 5.9 W · 3 A, 15 W** |
| **the 12 V** | the small converters at 80 %, `U29` at 88 %, both assumed | **8.4 W · 18.7 W** |

**The unit's supply gives at least 20 W at 12 V.** Expected are some 4 W: 1.3 on the board and
1.5–2.5 in the module with the graphics off.

## 9. The sockets

**Connectors: `NB IN` · `PWR IN` · `LOOP A` · `LOOP B` · `12V`.** A measuring unit stands outside,
so both bodies are unit-end sockets and no processor pin switches anything on them.

| part | `DIR1` · `DIR2` | lines | unused |
|---|---|---|---|
| **`U25`** `SN74AXC8T245`, inbound, 3.3 → 1.8 V | both to ground | `NB IN`: `CLK`, `RXD`, `RXD_ECHO`, `SD` · `PWR IN`: `ALERT` · the module's `CON_RX`; each 100 kΩ to ground on the 3.3 V side | two, to ground |
| **`U26`** the same, outbound, 1.8 → 3.3 V | `DIR1` to the 1.8 V, `DIR2` to ground | `NB IN`: `TXD`, `DE` · `PD_AMP` · the relays' four lines · `CON_TX`; each with its 100 kΩ to ground on the 1.8 V side, `TXD` with 10 kΩ up to it | none |
| **`U27`** `TCA9800` | — | `PWR IN`: `SDA`, `SCL`; side A to the socket, `VCCA` and `EN` on the 3.3 V, 4.7 kΩ to 3.3 V; side B to the processor, `VCCB` on the 1.8 V, **no pull-up on it** | — |

| pin | `NB IN`, 2×6 | pin | `PWR IN`, 2×4 |
|---|---|---|---|
| 1 | `CLK/PPS` → PH0 | 1 | `ENABLE`, not connected |
| 2 | `GND` | 2 | `GND` |
| 3 | `TXD` ← PB6 | 3 | `ID` → PC1, 10 kΩ 1 % to `VREF+` |
| 4 | `RXD` → PB7 and PB3 | 4 | `SDA` — PB9 |
| 5 | `ID` → PC0, 10 kΩ 1 % to `VREF+` | 5 | `A_SEL`, to ground: 0x40 |
| 6 | `ID_RET`, not connected | 6 | `SCL` — PB8 |
| 7 | `RXD_ECHO` → PD9 | 7 | `ALERT` → PC8, high = alarm |
| 8 | `DE` ← PE2 | 8 | `3.3 V` |
| 9 | `B_DIR`, to ground | | |
| 10 | `LINE_EN`, 10 kΩ to 3.3 V | | |
| 11 | `SD` → PE4 | | |
| 12 | `3.3 V` | | |

**`12V`** is two two-pole Degson `DGPS2.5R-5.0` on one node, an input and a tap. **`LOOP A` and
`LOOP B`** are two M5 screws each on their own copper, for the lugs of the tube's ends, the 2 Ω
right behind them.

## 10. The processor — pins, timers, clock tree

**STM32H523VET6, LQFP100, the whole of it at 1.8 V.** The pin numbers and functions are DS14540
Rev 3, Tables 13, 14 and 15. Every signal is 1.8 V logic.

### Pins

| pin | port | signal on the board | AF / function | dir | note |
|---|---|---|---|---|---|
| 1 | PE2 | `DE` | GPIO | out | through `U26` to `NB IN`; 100 kΩ to ground |
| 2 | PE3 | — | | | free |
| 3 | PE4 | `SD` | GPIO | in | through `U25`; the optical no-light of `NB IN` |
| 4 | PE5 | — | | | free |
| 5 | PE6 | — | | | free |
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
| 17 | PC2 | — | | | free |
| 18 | PC3 | — | | | free |
| 19 | VSSA | | | | |
| 20 | VREF− | | | | |
| 21 | VREF+ | `VDDA` | | | strapped to it |
| 22 | VDDA | 1.8 V | | | through the shielded 2.2 µH `L1`, 10 µF + 100 nF at the pins |
| 23 | PA0 | — | | | free |
| 24 | PA1 | — | | | free |
| 25 | PA2 | — | | | free |
| 26 | PA3 | `NTC_B` | `ADC12_INP15` | in | the board's own thermometer |
| 27 | VSS | | | | |
| 28 | VDD | 1.8 V | | | 100 nF at the pin |
| 29 | PA4 | `M_CS` | `SPI1_NSS` | in | from the module; 100 kΩ to ground |
| 30 | PA5 | `M_SCK` | `SPI1_SCK` | in | from the module; 100 kΩ to ground |
| 31 | PA6 | `M_MISO` | `SPI1_MISO` | out | to the module, 33 Ω |
| 32 | PA7 | `M_MOSI` | `SPI1_MOSI` | in | from the module; 100 kΩ to ground |
| 33 | PC4 | `M_RDY` | GPIO | out | to the module, 33 Ω: high while there is room for a block |
| 34 | PC5 | `M_UP` | GPIO, EXTI5 | in | the module's 1.8 V, through 10 kΩ; 100 kΩ to ground, so an absent module reads low |
| 35 | PB0 | `M_EN` | GPIO | out | `EN` of the module's converter `U29`; 100 kΩ to ground |
| 36 | PB1 | `M_PG` | GPIO, EXTI1 | in | `PG` of `U29`, open drain; 100 kΩ to 1.8 V |
| 37 | PB2 | — | | | free |
| 38 | PE7 | `VSYNC` | GPIO | out | to `VI_CIF_VSYNC`, 33 Ω; 100 kΩ to ground |
| 39 | PE8 | `HREF` | GPIO | out | to `VI_CIF_HREF`, 33 Ω; 100 kΩ to ground |
| 40 | PE9 | `MARK` | `TIM1_CH1` | out | the time marks, 33 Ω, to `VI_CIF_D0`; 100 kΩ to ground |
| 41 | PE10 | `CODE` | `TIM1_CH2N` | out | to `VI_CIF_D1` through a 33 Ω that is not fitted, §5 |
| 42 | PE11 | `ADC_CS` | `SPI4_NSS` | out | the converter's `CSB`; 100 kΩ to 1.8 V |
| 43 | PE12 | `ADC_SCK` | `SPI4_SCK` | out | the converter's `SCLK`, 33 Ω |
| 44 | PE13 | — | | | free |
| 45 | PE14 | `ADC_SDIO` | `SPI4_MOSI`, half duplex | i/o | the converter's `SDIO`, 33 Ω |
| 46 | PE15 | `PDWN` | GPIO | out | the converter asleep and its outputs off when high; 4.7 kΩ to 1.8 V |
| 47 | PB10 | — | | | free |
| 48 | VCAP | the internal LDO | | | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % |
| 49 | VSS | | | | |
| 50 | VDD | 1.8 V | | | 100 nF at the pin |
| 51 | PB12 | — | | | free |
| 52 | PB13 | — | | | free |
| 53 | PB14 | — | | | free |
| 54 | PB15 | — | | | free |
| 55 | PD8 | — | | | free |
| 56 | PD9 | `RXD_ECHO` | `USART3_RX` | in | through `U25`; the check of the board's own transmission |
| 57 | PD10 | `G4_SET` | GPIO | out | `K1`, `K2` closed, ×4, one 20 ms pulse, through `U26`; 100 kΩ to ground |
| 58 | PD11 | `G4_RST` | GPIO | out | `K1`, `K2` opened, the same |
| 59 | PD12 | `G1_SET` | GPIO | out | `K3`, `K4` closed, ×1, the same |
| 60 | PD13 | `G1_RST` | GPIO | out | `K3`, `K4` opened, the same |
| 61 | PD14 | `PD_AMP` | GPIO | out | the four amplifiers on when high, through `U26`; 100 kΩ to ground |
| 62 | PD15 | — | | | free |
| 63 | PC6 | — | | | free |
| 64 | PC7 | — | | | free |
| 65 | PC8 | `ALERT` | GPIO, EXTI8 | in | through `U25` from `PWR IN`, high = alarm |
| 66 | PC9 | — | | | free |
| 67 | PA8 | `CLK134` | `MCO1` ← PLL1_Q, prescaler 1 | out | **2²⁷ = 134.217728 MHz** to `U7`, 33 Ω, `HSLV` on |
| 68 | PA9 | — | | | free |
| 69 | PA10 | — | | | free |
| 70 | PA11 | — | | | free |
| 71 | PA12 | — | | | free |
| 72 | PA13 | `SWDIO` | SWD | i/o |  |
| 73 | VDDUSB | 1.8 V | | | tied to `VDD`, USB unused |
| 74 | VSS | | | | |
| 75 | VDD | 1.8 V | | | 100 nF at the pin |
| 76 | PA14 | `SWCLK` | SWD | in |  |
| 77 | PA15 | — | | | free |
| 78 | PC10 | — | | | free |
| 79 | PC11 | — | | | free |
| 80 | PC12 | — | | | free |
| 81 | PD0 | — | | | free |
| 82 | PD1 | — | | | free |
| 83 | PD2 | — | | | free |
| 84 | PD3 | — | | | free |
| 85 | PD4 | `LED` | GPIO | out | the status LED, fitted — 1 kΩ from the 3.3 V, the pin open-drain (`../core/HARDWARE.md`) |
| 86 | PD5 | `CON_TX` | `USART2_TX` | out | to the module's console through `U26`, 33 Ω; 100 kΩ to ground |
| 87 | PD6 | `CON_RX` | `USART2_RX` | in | from the module's console through `U25` |
| 88 | PD7 | — | | | free |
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

**40 GPIO used, 39 free, `PH1` unconnected** (PE3 · PE5 · PE6 · PC13 · PC14 · PC15 · PC2 · PC3 · PA0
· PA1 · PA2 · PB2 · PE13 · PB10 · PB12 · PB13 · PB14 · PB15 · PD8 · PD15 · PC6 · PC7 · PC9 · PA9 ·
PA10 · PA11 · PA12 · PA15 · PC10 · PC11 · PC12 · PD0 · PD1 · PD2 · PD3 · PD7 · PB4 · PB5 · PE0).

### Timers

| timer | bits | kernel | pins | job |
|---|---|---|---|---|
| **TIM1** | 16 | 2²⁶ | CH1 → PE9 | the time marks, §6: a period of 65 536, the length from a table by DMA |
| **TIM2** | 32 | 2²⁷ | CH2 ← PB3 | the free-running timebase: the card's frame start and the slots |
| **TIM4** | 16 | 2²⁷ | CH1 → PB6 · CH2 ← PB7 | the NodBus ranging: the edge returned after `CCR` ticks |
| **TIM6** | 16 | 2²⁷ | — | the firmware's housekeeping tick |
| TIM3 · TIM5 · TIM7 · TIM8 · TIM12 · TIM15 · LPTIM1 · LPTIM2 | | | | free |

### Clock tree

| | |
|---|---|
| HSE | 2²², bypass, the wire clock |
| PLL1 | M 1 · N 128 → VCO 2²⁹ · P 4 → **2²⁷** the core, AHB and APB · Q 4 → **2²⁷** |
| MCO1 | PLL1_Q, prescaler 1 → 2²⁷ on PA8, to `U7` |
| `SPI1`, `SPI4` kernel | HSE, 2²², as `per_ck` and as `hse_ck`: the port takes 100 MHz at VOS1 (DS14540 Rev 3, Table 20), and PLL1's outputs are 2²⁷. `SPI1` is a slave and runs on the module's clock; `SPI4`'s is half of 2²², 2.1 MHz |
| the core's scale | VOS1, the internal LDO, 2.2 µF on each `VCAP` |
| the clock gone | the CSS puts the core on the HSI and the node mutes until the clock is back (`FIRMWARE.md` §3); MCO1 stops, and the converter with it (`../core/PROTOCOL.md` §7) |

## 11. Placement

- **The two loops' screws and front ends at one edge, the module and the 12 V at the opposite
  one,** the converter `U8` between them with its digital side to the module.
- **`U7` within 1 cm of the converter's `CLK+`,** with its own 100 nF; the H523 on the converter's
  side of the module, the 2²⁷ track straight and with ground on both sides.
- **The module, `U29` and its two inductors under one frame** (§7). The nineteen lines go under its
  edge on an inner layer between ground planes.
- **33 Ω at the driver** on every fast line.
- **One solid ground plane.** The 12 V comes to a star at its terminals: one branch to the module's
  filter, one to the small converters.

## 12. Parts

| Ref | Part | Qty |
|---|---|--:|
| U1, U4 | **`THS4520`** — S1, one a loop | 2 |
| U2, U5 | **`THS4541`** — S2, one a loop | 2 |
| U7 | **`SN74AUC2G34`** — the clock for the converter and for the module | 1 |
| U8 | **`AD9251BCPZ-80`**, some USD 31 | 1 |
| U11, U13 | **`TPS7A2033`** — the two 3.3 V | 2 |
| U12 | **`TPS7A2018`** — the clean 1.8 V | 1 |
| U14 | **STM32H523VET6**, LQFP100 — the time, the clock, the bus | 1 |
| U16, U17 | **`DRV8210DRLR`** — the relays' drivers | 2 |
| U22, U23 | **`TPS629206`** — 1.8 V and 4.0 V | 2 |
| U25, U26 | **`SN74AXC8T245`** — the translators, `OE` to ground | 2 |
| U27 | **`TCA9800`** — the I²C to `PWR IN` | 1 |
| U28 | **MYIR `MYC-LR3576J`**, 4 GB, 32 GB, −40…+85 °C, some USD 147 | 1 |
| U29 | **`TPS62903`** — the module's 5 V | 1 |
| K1–K4 | **TE `IM41GR`** — the gain of S2, two a loop | 4 |
| D1–D4 | **`ES1D`** — the clamps | 4 |
| D5–D8 | **`BAV199`** — across the converter's inputs, two a pair | 4 |
| L10–L21 | **Sunlord `SDWL2012CR82JSTF`**, 820 nH, 5 % — the filters | 12 |
| L7, L8 | **Coilcraft `XGL4020-222ME`**, 2.2 µH — `U29` and the filter in its feed | 2 |
| L1–L4 | **`WPN252012H2R2MT`**, 2.2 µH shielded — the H523's `VDDA`, the converter's `DRVDD`, the coils of `U22` and `U23` | 4 |
| FB | **`GZ2012D601TF`** — the amplifiers, `AVDD`, `DRVDD` | 9 |
| R, C | as in §3, §4, §8 and *Pins*; the 2 Ω `CRCW2512-HP` ×4 | — |
| RT1 | `NCP18XH103F03RB` with 10 kΩ 1 % — the board's thermometer | 1 |
| the sockets | `BX2.54-2xNA` 2×6 and 2×4 · `DGPS2.5R-5.0` ×2 · M5 screws ×4 | — |
| the frame | as on Jansky's board | 1 |
| the service header | four pins, USB and ground, with the button to pad A24 beside it (§7) | 1 |
