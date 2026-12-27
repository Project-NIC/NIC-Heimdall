<div align="center">

# Photon: the `Quark-Photon` board

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Photon](README.md) · [NIC-Heimdall](../../../README.md)

</div>

---

**This board is also the home of what the two scintillation boards share** — the converter's port,
the module, the processor and its pins, the sockets, the rails, the bias supply — and
`Quark-Neutron/Positron` refers here for them
([`../positron/HARDWARE.md`](../positron/HARDWARE.md)).

---

## Two sensors on `Quark-Photon`

**Both watch the same flash and both deliver charge proportional to the photons that reach
them**, and they must be sampled **simultaneously**. That is the whole reason this build has a
board of its own rather than sharing Positron's.

| sensor | front end | on the board |
|---|---|---|
| **SiPM** | **`THS4551`** alone — the anode on its inverting input, one feedback path (*The charge stage*) | converter channel 1 |
| **PIN**, 1–4 segments | **`LTC6268`** → CR + pole-zero 1.5 µs → **`THS4551`** | converter channel 2 |

**The ratio between them is fixed across the range** — about 306 000× — because one photon becomes
~2.8·10⁶ electrons in a SiPM microcell and **one** electron-hole pair in a PIN, with the PIN's
better quantum efficiency and larger share of the split light claiming some of that back. The
hand-over between the two is what gives the channel its span.

**The guard ring is populated on this board and it is populated for the PIN.** ~9 000 electrons
does not swallow surface leakage the way Helion's 1.25 million does, and an outdoor enclosure
condenses water.

## The heads are on the board — its underside, and no head connector

**One PCB. The board lies horizontal in the unit's enclosure and the heads hang under it, windows
down.** The SiPM's and the PIN's pads are on the **bottom layer**; the sealed CsI(Tl) assembly is
bonded to them, its window up against the sensors, and potted. The charge node is the length of
a pad, the guard ring encloses it as drawn, and there is no cable, no head board and no connector
between a sensor and its amplifier — **the one cable out of the unit is the Galvani data body's.**
The crystal's NTC, the leaded `NXFT15XH103FA2B`, is bonded to the assembly beside the sensors.

**The board carries no load.** The assembly is clamped to the enclosure's floor bracket and the
board stands on standoffs off the same bracket, so the bond to the sensors is optical and not
structural. Replacing the assembly is a rework on the bottom layer and nothing else moves.
`Quark-Neutron/Positron` is built the same way, its block and its photomultiplier's socket on the
underside (`../positron/HARDWARE.md`, *The heads are on the board*).

## `Quark-Photon` — SiPM and PIN, both live at once

**The gamma crystal has two sensors and they must be sampled simultaneously**, which is why they
share a board and why this board is not the other one.

| | |
|---|---|
| processors | **`STM32H523VET6`** for the time, the clocks, the bias and the bus · **ArmSoM `CM1`**, an RK3506J with 512 MB under Linux, for everything that needs the samples |
| converter | **`AD9251BCPZ-80`**, both channels in turn on one set of lines straight into the module — **21 × 2²¹ = 44.040192 MSPS a channel, 88.080384 million words a second**. Nothing here asks for more: the energy is an area over tens of samples and the resolution is the scintillator's |
| **channel 1 — SiPM** | **`THS4551` and nothing else.** The anode lands on its inverting input with **`Cf` 2 nF C0G ∥ `Rf` 750 Ω** back to it from one output, τ 1.5 µs; the other input and `VOCM` stand on the converter's own `VCM`, so the anode's node is the virtual ground a SiPM requires (*The charge stage*, below). **One microcell is a step of 3.66 LSB** — the size of the ruler, and the reason `Cf` is 2 nF and not more (`SCINTILLATION.md`, *The calibration chain*) |
| **channel 2 — PIN** | **`LTC6268`** charge amplifier (dual: **`LTC6269`**) on each of 1–4 segments, **`Cf` 10 pF C0G ∥ `Rf` 4.7 MΩ**, its other input on `VCM` → the CR at 1.5 µs with its pole-zero, **1 nF ∥ 47 kΩ, then 1.5 kΩ** a segment → the inverting input of the second **`THS4551`**, sum and gain: `Rf` **37.4 kΩ** from the one output, 50 a segment |
| **PIN bias** | off the `LT3571`'s `APD` pin, **1 MΩ + 100 nF C0G 100 V** at the common cathode — ~25 V (*The SiPM bias supply*) |
| **the guard ring** | **populated, and this is the board that needs it.** The PIN node is picofarads on megohms and its signal is ~9 000 electrons; surface leakage across a PCB in an enclosure where water condenses is the same order. Drawn once, around the `LTC6268` input |
| at the converter's pins | 24.9 Ω ×2 in series + **150 pF differential** (corner 21.2 MHz), **coupled DC**: the amplifiers' `VOCM` is the converter's own 0.9 V, so no capacitor and no bias resistor stands there — the PIN's current mode passes, and a pulse leaves no undershoot under the next |
| the converter's own pins | `RBIAS` (58) **10 kΩ 1 %** to ground · `SENSE` (56) to ground and `VREF` (55) 1 µF + 100 nF — the inner 1.0 V, 2 V from peak to peak · `CLK−` (2) 100 nF to ground · `VCM` (57) 100 nF to ground · `OEB` (47), `SYNC` (3) and the pad to ground · `PDWN` (48) PE15, 4.7 kΩ to 3.3 V · `SDIO` · `SCLK` · `CSB` (44 · 45 · 46) `SPI4` of the H523 · `ORA`, channel B's outputs and `DCOB` not connected · channel 1 on `VIN+A` · `VIN−A` (51 · 52), channel 2 on `VIN+B` · `VIN−B` (62 · 61) (AD9251, Rev. B) |
| **no shaping amplifier** | shaping is digital, in the module. Nothing is stretched in analogue |

**Why 21.2 MHz is the whole anti-alias filter.** Nyquist is **22.02 MHz** and the fastest
feature in any channel is a single cell's ~95 ns recharge at ~3.7 MHz. The corner sits between the
two, so it passes every signal whole and folds nothing back. **`THS4541` is not needed**: the
150 pF absorbs the sample-and-hold kickback and the series arms only recharge it across the whole
period, so the driver's bandwidth serves the ≤ 3.7 MHz signal and not the encode rate.

### The charge stage — one feedback path

```
                 ┌──[ Rs ]──[ Cf ]──┐
                 ├──────[ Rf ]──────┤
   detector ─────┼──▶ IN−     OUT+ ─┴──[ 24.9 Ω ]──┬──▶ one pin
                 │      THS4551                 [ 150 pF ]
          the parts     IN+   OUT− ────[ 24.9 Ω ]──┴──▶ the other pin
         at the node    VOCM
                 │        │
                GND      VCM, 0.9 V
```

**The driven input is held, and nothing else is.** The feedback comes from `OUT+` to `IN−` alone;
`IN+` and `VOCM` stand on the converter's `VCM`. The two outputs move from 0.9 V by the same amount,
one up and one down, so a charge `Q` is a step of `2Q/Cf` between them and the detector's node stays
where it is, behind 2/(2π·GBW·`Cf`) = 1.2 Ω. **Feedback in both arms would hold nothing**: with the
second input idle both inputs follow the idle side's output, the anode moves by half of the signal
and the charge divides with the chip's own 3.4 nF.

| channel | `Cf` | `Rf` | `Rs` | at the node, to ground | τ | the least phase margin | noise at the pins |
|---|---|---|---|---|---|---|---|
| the crystal's SiPM | **2 nF** — 2× 1 nF C0G | **750 Ω** | 15 Ω | 4.7 Ω + 10 nF | 1.5 µs | 63° | 1.6 LSB |
| the block's SiPM, on Positron | **3 nF** — 2× 1.5 nF C0G | **200 Ω** | 15 Ω | 4.7 Ω + 10 nF | 600 ns | 56° | 1.5 LSB |
| the photomultiplier, on Positron | **20 pF** C0G | **4.99 kΩ** | — | 33 pF C0G | 100 ns | 66° | 1.4 LSB |

- **`Rs` and the parts at the node are the loop's margin**, not a filter. Without them the chip's
  3.4 nF and the amplifier's own 8 Ω of output turn the loop past 180°. TI's sheet asks for 10–15 Ω
  in series with a feedback capacitor over 100 pF, and with one puts a capacitor across the inputs
  too (SBOS778D, §10.1.3 and Figure 10-14). [`calc/charge_stage.py`](calc/charge_stage.py) computes
  the margins and the noise over the spread of the chip's wiring.
- **What one path costs is noise**: the amplifier's 15 nV/√Hz of output common mode, which two equal
  arms would cancel, shows in the signal. It is in the table; with the converter's own 1.1 LSB the
  floor is 1.9 LSB.
- **TI describes the circuit and asks for a test before it is relied on** (SLOA054E, Figure 12).
  The first board gets it: a step of charge into each node with no ringing on the outputs, and the
  node itself still within a millivolt on a 662 keV peak.
- **The polarity is made at the outputs, so every pulse is positive.** A SiPM's anode drives current
  into the node and `OUT+` falls: `OUT−` goes to `VIN+`. A photomultiplier's anode delivers
  electrons and the PIN's amplifier inverts, so on those channels `OUT+` goes to `VIN+`.
- **`VCM` reaches each amplifier through 100 Ω into 1 µF + 100 nF at its pins**, and the
  `LTC6268`s' non-inverting inputs the same way.
- **The pins cannot be overdriven.** The outputs' sum is held at 1.8 V and neither goes under 0.2 V,
  so the other stops at 1.6 V, inside the pins' `AVDD` + 0.2 V. The amplifiers' `PD` is low, by
  100 kΩ to ground, until the converter runs.

### The converter's port — straight into the module

*One port, both boards: `Quark-Neutron/Positron` carries the same converter at the same rate on the
same pins, and everything here is that board's too.*

**The converter sends both channels in turn on one set of lines, straight into the module's
FlexBUS**, 88.080384 million words a second. That port stores 16 lines at every edge of an outside
clock, to 100 MHz, and writes them into the memory by itself (RK3506 TRM Part 1, chapter 37).
Nothing stands between the two, no program reads a sample on the way in, and the H523 does not touch
one.

| line | from | at the module, `J8002` | what it is |
|---|---|---|---|
| `CLK88` | PC9 of the H523, 33 Ω | 17, `FLEXBUS1_CLK` | 88.080384 MHz; the words are read on its rising edge |
| `MARK` | PE9 of the H523, 100 Ω | 1, `FLEXBUS1_D0` | the time marks, below |
| `CHAN` | `DCOA`, `U8` pin 24, 100 Ω | 2, `FLEXBUS1_D1` | which channel the word is from; changes with every word |
| `D0`–`D13` | `U8` pins 27, 29–36, 38–42, 100 Ω each | 3–16, `FLEXBUS1_D2`–`D15` | channel A, channel B, channel A … |

A word taken as a signed number of 16 bits is the sample times four, with the channel and the mark
under it.

**One clock, and the H523 makes it.** The converter has no oscillator, its `CLK+` is an encode
input. PLL2 puts 88.080384 MHz on PC9, `MCO2`, and two 33 Ω at the pin make two branches of it: one
to the module, one to **`U7`, an `SN74AUC2G34`** within 1 cm of `CLK+`. That gate is fed from the
converter's own clean 1.8 V, because `CLK+` takes `AVDD` + 0.2 V at the most, and its input takes
3.6 V at that supply (SCES514B). The second gate of the package has its input at ground. In the
converter the clock is halved (`0x0B`): **21 × 2²¹ = 44.040192 MSPS a channel**, both taken at one
instant.

**`DCOA` marks the channel by itself.** It changes with the data, 0.1 ns apart (AD9251, Rev. B,
Table 4), so it is read as safely as they are, and it does not matter in which half the divider
starts. Which level means channel A the program finds at every start from the converter's test
patterns (`FIRMWARE.md` B2). `SYNC` is therefore not used.

**The timing**, by [`calc/port.py`](calc/port.py):

| at the module's pins, 11.35 ns a word | there is | the port wants |
|---|---|---|
| setup before the rising edge | 11.35 − 1.6 of `U7` − 3.1 of the converter − 3.1 until the last line is good + 0.4 of the clock's own way = **4.0 ns** | not in Rockchip's sheets for this chip; the same port of its RK2118M wants 0.7 ns at 3.3 V (datasheet Rev 1.9, §4.9.2) |
| hold after it | 0.6 + 3.1 − 0.4 = **3.3 ns** | the same, 0.4 ns |

The converter's 3.1 ns are typical and given at 1.8 V, with no limits. So **the program sets the
middle**: the converter delays its data and `DCOA` in eight steps from 0.56 to 4.48 ns (`0x17`), and
every start tries them with a pattern that turns all the lines at every word and takes the middle of
those without a mistake. The seventeen lines are matched to 0.3 ns, 4 cm, and are 30 mm long at the
most.

**100 Ω in each line, because the header has no ground among them.** The nearest is pin 30, 15 mm
from the clock and 36 mm from `MARK`. When fifteen lines turn at once, their current moves the
module's ground against the board's: with 33 Ω by 0.42 V, and the clock's low then reaches 0.87 V,
over the 0.8 V the module takes for one. With 100 Ω it is 0.28 V and 0.67 V, and the lines are still
good in 3.1 ns. The board has an unbroken ground plane under all of them.

**A quiet channel does not turn all its bits.** Round zero the sign flips with the noise and takes
the other thirteen with it. The converter adds 96 to both channels (`0x10`), so the noise turns the
lowest few; it costs 1 % of the range, and the baseline is subtracted in any case.

**The converter's outputs stand at 3.3 V.** `DRVDD` takes 1.7–3.6 V and its levels are then the
module's, `0x14` = `00` in its top bits. The parallel CMOS is the only output the part has. What it
costs is on `DRVDD`: by the sheet's own V × C × f × N, 15 pF a line and every bit turning at every
word, **65 mA at the very most**, and the real figure is the number of bits that move. The shielded
2.2 µH, its 10 µF + 100 nF and the bead into 100 nF hold it off the analogue side. The noise in the
converter's sheet is measured with 1.8 V there and 5 pF; what 3.3 V adds is seen on the finished
board, below.

| what is written into it | |
|---|---|
| `0x05` | which channel the writes behind it are for; both in service |
| `0x14` | 3.3 V CMOS, both channels on channel A's pins, two's complement; channel B's drivers off |
| `0x0B` | the clock halved |
| `0x10` | +96 on both channels |
| `0x15` | the strength of its outputs, four steps; the least, as delivered, unless no delay is clean with it |
| `0x17` | the data's and `DCOA`'s delay, the step found at the start |
| `0x0D` | a test pattern while the port is tried, 0 in service |
| `0xFF` | **1 after every group of writes**: nothing written to `0x08`–`0x18` acts before it (*Transfer Register Map*); without it the part runs undivided at 88 MSPS and not interleaved |

**The rate is not a power of two, and that is what buys the samples back.** Two channels in turn
cost half the word rate, so the binary step below the port's 100 MHz, 2²⁶, would leave 2²⁵ a channel
and **3.2 samples** across a single cell's ~95 ns. 21 × 2²¹ gives **4.2**, keeps a whole number of
samples in a second and in a round, comes out of an integer PLL and leaves the port 12 % of reserve;
the next step, 22 × 2²¹, leaves under 8. Nyquist is 22.02 MHz against the network's 21.2 MHz.

**The clock's trembling is not a question.** The H523's PLL has ±20 ps from cycle to cycle, typical
at a VCO of 400 MHz (DS14540 Rev 3, Table 46). On a channel whose fastest feature is at 3.7 MHz,
20 ps move a full-scale sample by under a thousandth, less than the noise of the light itself.

**On the finished board:** the converter's pseudo-random pattern through all fourteen lines for 24
hours, every mark at its place and no overflow, while the memory is kept busy; and the noise of both
channels with the module off, idle and loaded.

### The time marks

`TIM1` puts pulses on PE9 as on the light board
([`../../../tesla/HARDWARE.md`](../../../tesla/HARDWARE.md#the-time-marks)), the same counter with
the same period and lengths, and the port stores them as the lowest bit of the words.

| the mark | how often | its length | `CCR1` |
|---|---|---|---|
| plain | 1024 a second | 168 words | 128 |
| the start of a round | 128 a second | 336 words | 256 |
| the start of a second | 1 a second | 672 words | 512 |

- `TIM1` counts at 2²⁶ and turns over after 65 536 counts, a count is 21/16 of a word: two marks are
  **86 016 words apart, exactly**.
- **An event's time is its count of words from the mark.** The mark's edge may fall on either of two
  neighbouring words, 11 ns; it is not sharper, and it need not be.
- **A lost word shows twice:** the count between two marks is short, and with an odd loss `CHAN`
  breaks its step at once.

### The module — `CM1`

**ArmSoM's `CM1`: RK3506J, three Cortex-A7, 512 MB, −40…+85 °C**, on the two sockets of 2.54 mm —
the light board's, and its figures, its heat, its start, its flash and its cover are written there
([*The module*](../../../tesla/HARDWARE.md#the-module--cm1)). What differs is that the H523 of this
board stands at 3.3 V like the module, so **no translator is between them**.

| line | H523 | module | direction | what it does |
|---|---|---|---|---|
| `M_CS` · `M_SCK` · `M_MOSI` · `M_MISO` | PB12 · PB13 · PB15 · PB14, `SPI2`, the slave | `J8002` 34 · 38 · 36 · 35, `SPI0`, the master | both | the module hands over its records and fetches the time and the settings |
| `M_RDY` | PC4 | `J8002` 33, `GPIO0_C4` | to the module | high while the H523 has room for a block |
| `CON_TX` · `CON_RX` | PD5 · PD6, `USART2` | `J8002` 32, `UART0_RX` · 31, `UART0_TX` | both | Linux's console and the boot loader's |
| `M_UP` | PC5 | `J8001` 2, 4, the module's own 3.3 V, through 10 kΩ | to the H523 | high while the module has its voltage |
| `M_EN` · `M_PG` | PB0 · PB1 | — | | its 5 V on, and the 5 V good; both at `U29` |
| the 5 V | — | `J8001` 34, 36, 38 | to the module | from `U29` |
| ground | — | `J8001` 1, 37, 39 · `J8002` 30, 44 | | |

**The SPI runs at 5 MHz at the most, mode 0.** Its slave's data come out of PB14, a slow pin, up to
35.5 ns after the clock's edge (DS14540 Rev 3, Table 109); half a period is 100 ns. A block of 192 B
both ways each round takes 0.3 ms of its 7.8. `SPI1` stays free, because the DAC of the bias supply
is on its pins and nowhere else.

**No pad of the module may see a voltage while its supply is off**, and here the H523 keeps the
order, as on Marconi's board
([*How it is started and stopped*](../../../marconi/HARDWARE.md#how-it-is-started-and-stopped)):

| step | on | off |
|---|---|---|
| 1 | the H523 runs; its lines to the module low, PC9 with them; `PDWN` high, so the converter's outputs are off; the amplifiers and the bias off | the amplifiers' `PD` low and `PDWN` high, MCO2 stops, the lines go low; then the bias off |
| 2 | `M_EN` high: the module gets its 5 V | `M_EN` low |
| 3 | `M_UP` high: its pads have their voltage | 1 s with no 5 V before the next start |
| 4 | `PDWN` low, and with the converter its `VCM`; the amplifiers on; the bias on | |
| 5 | MCO2 runs, the converter is set up | |

**The amplifiers never run without the converter:** its `VCM` is what holds their outputs inside its
pins' limits.

If `M_UP` or `M_PG` falls by itself, the H523's interrupt takes step 1 of the right column at once.
100 kΩ hold `M_CS` and `CON_RX` at ground; the H523 opens the SPI and the console only when Linux or
the boot loader has raised the line.

**Its light and its heat stay away from the heads**, which hang under the same board. The module has
one green light, behind a transistor on its `RUN_LED` (the maker's drawing V1.1, sheet 16), dark
until the program lights it, which this one never does; the soldered cover closes over it and the
ground plane under the module has no opening. The module stands at the end of the board away from
the heads, so its 1.7 W go to the box and not to the SiPM, whose dark current doubles every 10 °C.

## The processor — `Quark-Photon`: pins, timers, clock tree

**`STM32H523VET6`, LQFP100, the whole of it at 3.3 V**, the station's node processor beside a module
under Linux. The pin numbers and functions are DS14540 Rev 3, Tables 13, 14 and 15. Every pin below
is either assigned or listed free, and **the table holds for Positron's board too**: where the two
differ, the note says it.

**The rule between the two** is the light board's
([*Why an H523 and a module*](../../../tesla/HARDWARE.md#why-an-h523-and-a-module)): what has to
happen at an instant is the H523's — the network's time, the converter's clock, the marks, the bus,
the bias, the thermometers — and what needs the samples is the module's. Reckoned and not measured,
that takes **0.5 to 1.05 of its three cores** on either board (`FIRMWARE.md` B12).

### Pins

| pin | port | signal on the board | AF / function | dir | note |
|---|---|---|---|---|---|
| 1 | PE2 | `DE` | GPIO | out | to `NB IN`; 100 kΩ to ground |
| 2 | PE3 | — | | | free |
| 3 | PE4 | `SD` | GPIO | in | the optical no-light of `NB IN`; 100 kΩ to ground, so an empty line reads quiet |
| 4 | PE5 | `BIAS_EN` | GPIO | out | `SHDN` of the bias converter; 100 kΩ to ground |
| 5 | PE6 | — | | | free; `BIAS_EN2` on Positron's board |
| 6 | VBAT | 3.3 V | | | tied to `VDD` |
| 7 | PC13 | — | | | free |
| 8 | PC14 | — | | | free |
| 9 | PC15 | — | | | free |
| 10 | VSS | | | | |
| 11 | VDD | 3.3 V | | | 100 nF at the pin |
| 12 | PH0 | `CLK_IN` | `OSC_IN`, bypass | in | the wire clock 2²² from `NB IN` |
| 13 | PH1 | — | | | unconnected in bypass mode |
| 14 | NRST | reset | | | 100 nF, no pull beyond the internal |
| 15 | PC0 | `ID_D` | `ADC12_INP10` | in | `NB IN` |
| 16 | PC1 | `ID_P` | `ADC12_INP11` | in | `PWR IN` |
| 17 | PC2 | — | | | free; `IBIAS_MON2`, `ADC12_INP12`, on Positron's board |
| 18 | PC3 | `IBIAS_MON` | `ADC12_INP13` | in | the bias converter's current monitor, off the middle of its 150 kΩ + 330 kΩ, 10 nF at the pin |
| 19 | VSSA | | | | |
| 20 | VREF− | | | | |
| 21 | VREF+ | `VDDA` | | | strapped to it |
| 22 | VDDA | 3.3 V | | | through the shielded 2.2 µH `L1`, 10 µF + 100 nF at the pins |
| 23 | PA0 | `NTC_X` | `ADC12_INP0` | in | the crystal's thermometer; free on Positron's board |
| 24 | PA1 | `NTC_S` | `ADC12_INP1` | in | the SiPM's |
| 25 | PA2 | `NTC_P` | `ADC12_INP14` | in | the PIN's, on Positron's board the photomultiplier's |
| 26 | PA3 | `NTC_EN` | GPIO | out | the top of the three dividers, high from 10 ms before a reading |
| 27 | VSS | | | | |
| 28 | VDD | 3.3 V | | | 100 nF at the pin |
| 29 | PA4 | `BIAS_SET` | `DAC1_OUT1` | out | the bias converter's setpoint, through its divider by two |
| 30 | PA5 | — | | | free; `BIAS_SET2`, `DAC1_OUT2`, on Positron's board |
| 31 | PA6 | — | | | free |
| 32 | PA7 | — | | | free |
| 33 | PC4 | `M_RDY` | GPIO | out | to the module, 33 Ω: high while there is room for a block |
| 34 | PC5 | `M_UP` | GPIO, EXTI5 | in | the module's own 3.3 V, through 10 kΩ; 100 kΩ to ground, so an absent module reads low |
| 35 | PB0 | `M_EN` | GPIO | out | `EN` of the module's converter `U29`; 100 kΩ to ground |
| 36 | PB1 | `M_PG` | GPIO, EXTI1 | in | `PG` of `U29`, open drain; 100 kΩ to 3.3 V |
| 37 | PB2 | — | | | free |
| 38 | PE7 | — | | | free |
| 39 | PE8 | — | | | free |
| 40 | PE9 | `MARK` | `TIM1_CH1` | out | the time marks, 100 Ω, to the module's `FLEXBUS1_D0`; 100 kΩ to ground |
| 41 | PE10 | — | | | free |
| 42 | PE11 | `ADC_CS` | `SPI4_NSS` | out | the converter's `CSB`; 100 kΩ to 3.3 V |
| 43 | PE12 | `ADC_SCK` | `SPI4_SCK` | out | the converter's `SCLK`, 33 Ω |
| 44 | PE13 | — | | | free |
| 45 | PE14 | `ADC_SDIO` | `SPI4_MOSI`, half duplex | i/o | the converter's `SDIO`, 33 Ω |
| 46 | PE15 | `PDWN` | GPIO | out | the converter asleep and its outputs off when high; 4.7 kΩ to 3.3 V |
| 47 | PB10 | — | | | free |
| 48 | VCAP | the internal LDO | | | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % |
| 49 | VSS | | | | |
| 50 | VDD | 3.3 V | | | 100 nF at the pin |
| 51 | PB12 | `M_CS` | `SPI2_NSS` | in | from the module; 100 kΩ to ground |
| 52 | PB13 | `M_SCK` | `SPI2_SCK` | in | from the module; 100 kΩ to ground |
| 53 | PB14 | `M_MISO` | `SPI2_MISO` | out | to the module, 33 Ω |
| 54 | PB15 | `M_MOSI` | `SPI2_MOSI` | in | from the module; 100 kΩ to ground |
| 55 | PD8 | — | | | free |
| 56 | PD9 | `RXD_ECHO` | `USART3_RX` | in | the check of the board's own transmission; 100 kΩ to ground |
| 57 | PD10 | `PD_AMP1` | GPIO | out | channel A's `THS4551` on when high; 100 kΩ to ground |
| 58 | PD11 | `PD_AMP2` | GPIO | out | channel B's, the same |
| 59 | PD12 | — | | | free |
| 60 | PD13 | — | | | free |
| 61 | PD14 | `PGOOD` | GPIO | in | `PG` of the 3.3 V converter `U22`; 100 kΩ to 3.3 V |
| 62 | PD15 | — | | | free |
| 63 | PC6 | — | | | free; `HV_CLK`, `TIM3_CH1`, on Positron's board |
| 64 | PC7 | — | | | free |
| 65 | PC8 | `ALERT` | GPIO, EXTI8 | in | from `PWR IN`; 100 kΩ to ground, high = alarm |
| 66 | PC9 | `CLK88` | `MCO2` ← PLL2_P, prescaler 1 | out | **88.080384 MHz**, 33 Ω to `U7` and 33 Ω to the module's `FLEXBUS1_CLK`; 100 kΩ to ground |
| 67 | PA8 | — | | | free |
| 68 | PA9 | — | | | free |
| 69 | PA10 | — | | | free |
| 70 | PA11 | — | | | free |
| 71 | PA12 | — | | | free |
| 72 | PA13 | `SWDIO` | SWD | i/o |  |
| 73 | VDDUSB | 3.3 V | | | tied to `VDD`, USB unused |
| 74 | VSS | | | | |
| 75 | VDD | 3.3 V | | | 100 nF at the pin |
| 76 | PA14 | `SWCLK` | SWD | in |  |
| 77 | PA15 | — | | | free |
| 78 | PC10 | — | | | free |
| 79 | PC11 | — | | | free |
| 80 | PC12 | — | | | free |
| 81 | PD0 | — | | | free |
| 82 | PD1 | — | | | free |
| 83 | PD2 | — | | | free |
| 84 | PD3 | — | | | free |
| 85 | PD4 | `LED` | GPIO | out | the status LED, fitted — 1 kΩ from the 3.3 V, the pin open-drain (`../../../core/HARDWARE.md`) |
| 86 | PD5 | `CON_TX` | `USART2_TX` | out | to the module's console, 33 Ω; 100 kΩ to ground |
| 87 | PD6 | `CON_RX` | `USART2_RX` | in | from the module's console; 100 kΩ to ground |
| 88 | PD7 | — | | | free |
| 89 | PB3 | `RXD` | `TIM2_CH2` capture | in | the same net as PB7: the start edge of the card's frame |
| 90 | PB4 | — | | | free |
| 91 | PB5 | — | | | free |
| 92 | PB6 | `TXD` | `USART1_TX` / `TIM4_CH1` | out | to `NB IN`, and the ranging return; 10 kΩ to 3.3 V |
| 93 | PB7 | `RXD` | `USART1_RX` / `TIM4_CH2` | in | from `NB IN`; the pins switch to TIM4 for the ranging instant |
| 94 | BOOT0 | 10 kΩ to ground | | |  |
| 95 | PB8 | `SCL` | `I2C1_SCL` | i/o | `PWR IN`; 4.7 kΩ to 3.3 V |
| 96 | PB9 | `SDA` | `I2C1_SDA` | i/o | the same |
| 97 | PE0 | — | | | free |
| 98 | VCAP | the internal LDO | | | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % |
| 99 | VSS | | | | |
| 100 | VDD | 3.3 V | | | 100 nF at the pin |

**41 GPIO used, 38 free, `PH1` unconnected** (PE3 · PE6 · PC13 · PC14 · PC15 · PC2 · PA5 · PA6 · PA7
· PB2 · PE7 · PE8 · PE10 · PE13 · PB10 · PD8 · PD12 · PD13 · PD15 · PC6 · PC7 · PA8 · PA9 · PA10 ·
PA11 · PA12 · PA15 · PC10 · PC11 · PC12 · PD0 · PD1 · PD2 · PD3 · PD7 · PB4 · PB5 · PE0).

### Timers

| timer | bits | kernel | pins | job |
|---|---|---|---|---|
| **TIM1** | 16 | 2²⁶ | CH1 → PE9 | the time marks: a period of 65 536, the length from a table by DMA |
| **TIM2** | 32 | 2²⁷ | CH2 ← PB3 | the free-running timebase: the card's frame start, which places the round on the grid, and the slots |
| **TIM3** | 16 | 2²⁷ | CH1 → PC6 | on Positron's board alone, the kV source's clock: PWM, period 1024, compare 512 — 2¹⁷ Hz at half duty; the output held low off the station's clock (`FIRMWARE.md` B2) |
| **TIM4** | 16 | 2²⁷ | CH1 → PB6 · CH2 ← PB7 | the NodBus ranging: one-pulse, triggered by the capture on CH2, the return raised on CH1 after `CCR` ticks; CH2 captures both edges, so its second reading is the incoming pulse's width |
| **TIM6** | 16 | 2²⁷ | — | the housekeeping second: the `IBIAS_MON` read, the bias servo's step |
| TIM5 · TIM7 · TIM8 · TIM12 · TIM15 · LPTIM1 · LPTIM2 | | | | free |

### The thermometers

**Three NTCs of one kind, never in the data.** At the **scintillation crystal** the leaded
`NXFT15XH103FA2B`, bonded to it: the energy is corrected by it for the crystal's light; it rides the
minute's `REPORT` frame. At the **SiPM** and at the **PIN** the 0603 `NCP18XH103F03RB` beside the
part. The SiPM's sets the window of the bias current, the ladder's longer mean in the cold and the
dark current's figure (`FIRMWARE.md` B2, B6); the PIN's says when its leakage nears the end of the
range. A bias law written on temperature is then firmware and not a board. They ride the `HEALTH`
frame.

The divider is the station's: 10 kΩ from `NTC_EN` to the pin, the NTC from the pin to `VSSA`, **3 kΩ
+ 100 nF at the ADC pin**, read against `VREF+`, so the rail drops out
(`../../../tesla/HARDWARE.md` §7). `NTC_EN` is high from 10 ms before the conversions and low after
them.

### The sockets — the data body and the power body

**Connectors: `NB IN` · `PWR IN` · `12V`** (`../../../galvani/README.md`, *Connector names*).

**`Quark-Photon` is a measuring unit and stands at the U end of its spur, never in the station's
enclosure.** Everything on the Galvani boards behind it runs whenever the board does, held by
resistors: no processor pin switches anything on either body. The bodies' logic is 3.3 V and so is
the processor's, and every line goes straight across.

| pin | `NB IN`, 2×6 | pin | `PWR IN`, 2×4 |
|---|---|---|---|
| 1 | `CLK/PPS` → PH0, the spur's 2²² | 1 | `ENABLE`, not connected: the power board pulls it to its input |
| 2 | `GND` | 2 | `GND` |
| 3 | `TXD` ← PB6 | 3 | `ID` → PC1, 10 kΩ 1 % to `VREF+` |
| 4 | `RXD` → PB7 and PB3 | 4 | `SDA` — PB9, 4.7 kΩ to 3.3 V |
| 5 | `ID` → PC0, 10 kΩ 1 % to `VREF+` | 5 | `A_SEL`, to ground: the `INA237` at 0x40 |
| 6 | `ID_RET`, not connected: a unit carries no host code | 6 | `SCL` — PB8, 4.7 kΩ to 3.3 V |
| 7 | `RXD_ECHO` → PD9 | 7 | `ALERT` → PC8, high = alarm |
| 8 | `DE` ← PE2 | 8 | `3.3 V` |
| 9 | `B_DIR`, to ground: this end listens on channel B | | |
| 10 | `LINE_EN`, 10 kΩ to 3.3 V: the line side runs whenever the board does | | |
| 11 | `SD` → PE4 | | |
| 12 | `3.3 V` | | |

Both are `BX2.54-2xNA`; the pulls are in *Pins*. **The 12 V** arrives from the unit power board's
island output on two two-pole Degson **`DGPS2.5R-5.0`** terminals, an input and a tap, the same
node, and on neither ribbon.

### Clock tree

| | |
|---|---|
| `OSC_IN` | 2²² = 4.194304 MHz, the data body's `CLK` — **no quartz on this board at all**: the station's clock is what runs it, and the word *crystal* in this project's scintillation text means the **scintillator** |
| HSE | bypass |
| PLL1 | M 1 · N 128 · P 4 → VCO 2²⁹ = 536.870912 MHz, `P` **2²⁷** |
| SYSCLK, AHB, APB, the timers | **2²⁷ = 134.217728 MHz** — VOS1, the internal LDO, 2.2 µF on each `VCAP` |
| PLL2 | M 1 · N 84 · **P 4** → VCO 352.321536 MHz, inside the 128–560 MHz of the wide range, the only one a 4.19 MHz input may drive — `P` **21 × 2²² = 88.080384 MHz** |
| MCO2 | PLL2's `P`, prescaler 1 → PC9, speed 11: 166 MHz into 20 pF at 2.7–3.6 V (DS14540 Rev 3, Table 61) |
| `SPI2`, `SPI4` kernel | HSE, 2²², as `per_ck` and as `hse_ck`. `SPI2` is a slave and runs on the module's clock; `SPI4`'s is half of 2²², 2.1 MHz |
| the clock gone | the CSS puts the core on the HSI and the node mutes until the clock is back (`FIRMWARE.md` §B4); MCO2 stops, and the converter with it. The off sequence drops the clock the same way and the returning feed is the wake (`../../../core/PROTOCOL.md` §7) |

Two integer PLLs off the one 2²² reference and no fractional divider anywhere. **2²⁷ / fs = 64/21
exactly**, so a time in ticks becomes a sample index by one multiply and one shift, with no
remainder.

### Analogue and reference

**Every filter inductor on this board is a π filter: 10 µF 1206 + 100 nF 0603 before it on the rail
and the same pair at the pins behind it** — the house rule (`../../../core/POWER.md`, *The filter
parts*).

`VDDA` and `VREF+` are one node on the 3.3 V behind the shielded 2.2 µH `WPN252012H2R2MT`, 10 µF +
100 nF at the pins; `VSSA` and `VREF−` to the ground plane at one point. The two `ID` inputs and the
thermometers are read against that node and their pull-ups hang on it or stand on the same 3.3 V, so
the reading is a ratio. The arrived 12 V and the input current are the power body's `INA237`, over
I2C1. The DAC on PA4 is inside the servo loop, so neither the reference's value nor its drift
reaches the measurement; the bias current's monitor on PC3 carries both and is telemetry.

## The rails — one tree for the two boards

**Both scintillation boards run the same rails, and this section owns the tree**
(`../../../galvani/HARDWARE.md`, *The low rails*, owns the parts). **A unit power board hands the
board 12 V and nothing lower**, so every rail below that is made here.

| rail | part | off | what stands on it |
|---|---|---|---|
| **3.3 V** | `U22` **`TPS629206`**, forced PWM at 2.5 MHz, `MODE/S-CONF` 9.1 kΩ, 680 kΩ / 150 kΩ → 3.32 V; the light board's `U24`, part for part | the 12 V | the H523 · the two bodies with the plugged communication board and the ammeter · the converter's `DRVDD` |
| **4.0 V** | `U23` **`TPS629206`**, forced PWM at 2.5 MHz, `MODE/S-CONF` 9.1 kΩ, `R1` 390 kΩ / `R2` 68 kΩ → 4.04 V | the 12 V | the clean 3.3 V and the `LT3571` |
| **clean 3.3 V** | `U11` **`TPS7A2033`** | the 4.0 V | the `THS4551`s, the `LTC6268`s — 16 mA each, 23 mA at most, so four are the largest share — and `U12`. **Each amplifier takes it through the bead `GZ2012D601TF`, 100 nF on either side of it — the first beside the LDO's output capacitor, the second at its supply pin**: the LDO rejects 45 dB at 1 MHz and less above, and the bead holds what the LDO passes in the tens of MHz where the front works |
| **clean 1.8 V** | `U12` **`TPS7A2018`** | the clean 3.3 V | the converter's `AVDD`, 1.7–1.9 V: **~62 mA** for the two channels at 44 MSPS — the -80 grade's own curve gives ~111 mW there (AD9251, Rev. B, Figure 57), and 80.5 / 85.5 mA typical / maximum at 80 MSPS — so ≤ 66 mA at the ceiling; and the clock gate `U7`. From the output capacitor **the bead `GZ2012D601TF` into 100 nF at every `AVDD` pin** — 66 mA through 0.30 Ω is 20 mV — and another into 100 nF at `U7` |
| the converter's `DRVDD` | **no regulator** — the 3.3 V through **the shielded 2.2 µH into 10 µF + 100 nF, then the bead `GZ2012D601TF` into 100 nF at the pin** | the 3.3 V | the bead is for what lies above the inductor's self-resonance, 32 MHz at the least: words at 88 MHz put a data line's fundamental at 44 MHz at most, and the output edges' harmonics above it |
| **5 V of the module** | `U29` **`TPS62903`**, the cell of the light board with its filter, part for part ([*The module's 5 V*](../../../tesla/HARDWARE.md#the-modules-5-v)) | the 12 V | the module alone; **on and off by `M_EN`** |

**Two supplies are switched from a pin**, the module's by `M_EN` and the SiPM's bias by `BIAS_EN`.
What else sleeps, sleeps by its own pin — the converter's `PDWN`, the amplifiers' `PD`.
**`Quark-Tubes` needs none of this** — an H523 on 3.3 V off the 12 V, the house `LMR43610`
(`../../tubes/HARDWARE.md`).

### What the board draws

At the sheets' maxima, all at once, computed by [`calc/rails.py`](calc/rails.py); a glass board on
`NB IN`, a PIN of four segments.

| rail | what it carries | worst |
|---|---|---|
| **3.3 V** | the H523 57 mA (VOS1, everything on, TJ 105 °C; DS14540 Rev 3, Table 26) · its pins and pulls 11 · `DRVDD` 65 · a communication board, **21 mA on copper, 125 at the most on glass** · the power board's ammeter 20 · the LED and the thermometers 2 | **280 mA, 0.92 W** — 47 % of `U22` |
| **clean 3.3 V** | four `LTC6268` 92 mA · the converter's `AVDD` 66 and `U7` 3 · two `THS4551` with their feedback 14 | **175 mA** of the part's 300 |
| **4.0 V** | that and the bias converter's 4 mA | **179 mA, 0.72 W** — 30 % of `U23` |
| **5 V** | the module, reckoned: its maker gives no figure | **1.7 W** — a tenth of `U29` |
| **the 12 V** | the two small converters at 80 %, `U29` at 88 %, both assumed | **4.0 W on glass, 3.6 on copper**; Positron 3.5 and 3.1, its kV source apart |

## The SiPM bias supply — the whole recipe, one per SiPM

**`LT3571`, 16-lead 3 × 3 mm QFN, off the 4.0 V rail** (the part takes 2.7–20 V). One per SiPM:
one on `Quark-Photon`, one on `Quark-Neutron/Positron` with a second position drawn and
unpopulated — the photomultiplier brings its own kV. Boost with an integrated switch, Schottky
and high-side current monitor, output to 75 V; ours makes **~33 V**, of which the chip gets ~27 V.

**Its switching frequency is fixed by `R_T` and not moved by the load**, which is the reason a
separate converter exists at all rather than a processor with an internal SMPS: one fixed line is
what the filter to the SiPM is sized against (`SCINTILLATION.md`, *The charge economy*). No
frequency the part offers lies outside the chain's band, so what keeps the line out of the charge
amplifier is the filter and the distance — the family rule — and not the choice of rate.

| position | value | why |
|---|---|---|
| `V_IN` | the **4.0 V** rail | 2.7–20 V window; the rail exists for the LDOs anyway |
| `SHDN` | `BIAS_EN`, PE5; 100 kΩ to ground | the pin wants **≥ 1.5 V** and draws **50–65 µA**, which the processor's 3.3 V gives; low is under 0.4 V |
| `CTRL` | `BIAS_SET`, PA4, through **10 kΩ / 10 kΩ**, 100 nF at the pin | half of the DAC's voltage; **the program keeps the DAC between 1.50 and 1.80 V**, the window below; the pin's own 20–100 nA move it by half a millivolt, inside the servo |
| `R_T` | **12 kΩ, JLCPCB Basic, → 1 MHz** (0.85–1.15 MHz over temperature) | the sheet's characterised point (3571fa, Table 1 and the electrical table). The maximum duty there is 85 % guaranteed over temperature against the 89 % a continuous-conduction boost would need at the window's 36 V top — **and it does not bind, because the cell runs discontinuous**: the on-time is set by the energy a cycle delivers, a fraction of the period at a SiPM's microamperes |
| `L` | **4.7 µH, `I_SAT` ≥ 0.6 A**, shielded | **discontinuous conduction**, the sheet's route to low output ripple: `L < D·V_IN / (f·I_LIMIT)` with `D = (V_OUT + 1 − V_IN)/(V_OUT + 1)`. The tight corner is the bottom of the window, 30 V (`D` 0.87), at the fast oscillator corner, 1.15 MHz, and the high current limit, 0.57 A: **L < 5.3 µH**. `I_SAT` clears the 0.57 A limit; the 4.0 V rail's own soft start keeps the power-up inrush through the Schottky under it |
| `C_IN` | **1 µF X7R** at `V_IN` | the sheet's value |
| `VREF` · `SYNC` | 10 nF to ground · to ground | the sheet's least on the reference pin; no outside clock |
| `R1` / `R2` (feedback) | **390 kΩ / 10 kΩ** | `V_OUT = V_CTRL × (1 + R1/R2)` = `V_CTRL × 40`. 82 µA of divider current at 33 V, against a 100 nA `FB` bias — 0.12 %, so the divider owns the node |
| `MONIN` · `APD` | `MONIN` to `V_OUT`, **the chip's cathode to `APD`** through the filter below | the current monitor stands between the two and drops a fixed **5 V**, 4.8–5.2 V: what flows to the chip is what it reads, and `V_OUT` stands 5 V over the bias |
| `MON` | **150 kΩ + 330 kΩ** in series to ground, PC3 between them with 10 nF, a **`BAV199`** from `MON` to the 3.3 V | the pin sources a fifth of the chip's current: at +60 °C, ~9 µA, it is 0.9 V, 0.6 V at the processor; a chip at the sheet's maximum, ~26 µA, makes 2.5 V and 1.7 V; the diode begins at ~3.7 V. At every start the monitor fills the reservoir at its 30 mA limit and `MON` pushes 6 mA toward a clamp of its own at 11.5 V; the diode takes that and PC3 stays under 3.0 V |
| `C_OUT` at the `VOUT` pin | **0.22 µF X7R 100 V** | the datasheet's rule: *less* capacitance above 25 V out, for loop stability |
| filter to the SiPM | **2 × 49R9** | **two independent jobs** — switching noise out, and the monitor's loop separated from the reservoir below; the sheet asks for a resistor there |
| reservoir at the SiPM | **4.7 µF X7R 100 V ∥ 100 nF C0G 100 V** | the charge economy's number. **100 V rated at 28 V applied** — a 50 V part loses ~40 % of its value to DC bias derating and that is directly a gain error |

**The divider sets the window; the DAC sets the point.** `CTRL` accepts **0 to 1 V** and the chip
regulates `FB` to equal it; **above 1.2 V it reverts to its own 1 V reference and the servo loses
the knob**, so `BIAS_SET` is driven, never left floating. With the divider above, the monitor's
5 V and the chip's anode at the amplifier's 0.9 V:

| `CTRL` | `V_OUT` | at `APD` | across the chip |
|---|---|---|---|
| 0.75 V | 30.0 V | 25.0 V | 24.1 V |
| **0.82 V** | **32.8 V** | **27.8 V** | **26.9 V** — nominal, 2.5 V over the breakdown |
| 0.90 V | 36.0 V | 31.0 V | 30.1 V |

That window covers the **±0.25 V** part-to-part `V_br` spread, the monitor's ±0.2 V and the
**2.15 V** of tempco over −40…+60 °C with room at both ends. **One DAC code is 16 mV of bias** —
under one kelvin of that tempco, which is what lets the servo step one code a minute and never hunt
(`FIRMWARE.md`, *The bias servo*).

**`IBIAS_MON` is telemetry and its bands are the part's**: ±7.5 % from 250 nA to 10 µA, ±3 % from
there to 2.5 mA; the second asks for `V_MONIN` over 20 V and has 30–36 V. The chip's dark current is
0.62 µA at 21 °C, 1.75 at the most (onsemi, MICROC-SERIES/D Rev. 10, Table 1), and doubles every 10
K — ~9 nA at −40 °C, ~0.8 µA at 25 °C, ~9 µA at +60 °C — so below about +8 °C the reading is under
the part's floor and says only that nothing leaks; the window the firmware holds it to moves with
the chip's own thermometer (`FIRMWARE.md` B2). **It is not the servo's sensor** — the servo reads
`N`, the one-cell step, which the module takes from the samples, and this pin answers the bring-up
window and the fault only.

**The PIN rides this supply on `Quark-Photon`.** Its common cathode takes the `APD` pin ahead of the
SiPM's 2 × 49R9 filter, through **1 MΩ** and **100 nF C0G 100 V** to ground at the cathode — ~25 V
of reverse bias, no second converter, and the board stays under 40 V. The bias sets the diode's
capacitance and through it the PIN's noise, and nothing else (`SCINTILLATION.md`, *The noise
budget*).

## Placement

- **The heads and their amplifiers at one end of the board, the module, the sockets and the 12 V at
  the opposite one,** the converter `U8` between them with its digital side to the module.
- **`U7` within 1 cm of `CLK+`,** the H523 on the converter's side of the module, the 88 MHz track
  straight and with ground on both sides.
- **The lines from `U8` to `J8002`** are 30 mm at the most, on an inner layer between ground planes,
  and pass under the cover's edge there.
- **The module, `U29` and its two inductors under one soldered cover,** closed on the ground plane
  all round.
- **One solid ground plane.** The 12 V comes to a star at its terminals: one branch to the module's
  filter, one to the two small converters.

## Parts

The two scintillation boards; the feedback, the bias and the pins' networks are in their own tables
above.

| Ref | Part | Photon | Positron |
|---|---|--:|--:|
| U1, U2 | **`THS4551IDGKR`** — channel A and channel B | 2 | 2 |
| U3–U6 | **`LTC6268`**, or `LTC6269` for two — the PIN's, one a segment | 1–4 | — |
| U7 | **`SN74AUC2G34`** — the converter's clock | 1 | 1 |
| U8 | **`AD9251BCPZ-80`**, `C653380`, some USD 31 | 1 | 1 |
| U9 | **`LT3571`** with its 4.7 µH and a `BAV199` — the SiPM's bias; on Positron a second place, not fitted | 1 | 1 |
| U11 · U12 | **`TPS7A2033`** · **`TPS7A2018`** — the clean 3.3 V and 1.8 V | 1 each | 1 each |
| U14 | **`STM32H523VET6`**, LQFP100 — the time, the clock, the bias, the bus | 1 | 1 |
| U22, U23 | **`TPS629206`** — 3.3 V and 4.0 V | 2 | 2 |
| U28 | **ArmSoM `CM1`**, RK3506J, 512 MB, −40…+85 °C, some USD 15 | 1 | 1 |
| `J8002` · `J8001` | the module's two sockets, 2.54 mm, 2 × 22 and 2 × 20 | 1 each | 1 each |
| U29 | **`TPS62903`** — the module's 5 V | 1 | 1 |
| L | **Coilcraft `XGL4020-222ME`** — `U29` and the filter in its feed | 2 | 2 |
| L | **`WPN252012H2R2MT`** — the coils of `U22` and `U23`, the H523's `VDDA`, the converter's `DRVDD` | 4 | 4 |
| FB | **`GZ2012D601TF`** — each amplifier, `AVDD`, `U7`, `DRVDD` | 6–9 | 5 |
| RT | `NXFT15XH103FA2B` · `NCP18XH103F03RB`, each with 10 kΩ 1 %, 3 kΩ and 100 nF | 1 · 2 | 1 · 1 |
| the photomultiplier's base | the socket, the divider with its capacitors, the anode's protection ([`../neutron/HARDWARE.md`](../neutron/HARDWARE.md), *The base*) | — | 1 |
| the sockets | `BX2.54-2xNA` 2×6 and 2×4 · `DGPS2.5R-5.0` ×2; on Positron `HV` and `HV CLK` as well | — | — |
| the cover | a soldered box of tinned steel, the light board's | 1 | 1 |

---

*Physics, windows, charge economy, noise budgets, calibration and the isotope reach tables:
[`SCINTILLATION.md`](SCINTILLATION.md). The tube build: [`../../tubes/`](../../tubes/); the neutron
physics: [`../../NEUTRONS.md`](../../NEUTRONS.md).*
