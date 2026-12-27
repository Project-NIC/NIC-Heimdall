<div align="center">

# Quake: hardware

**The two boards: their parts, values and pins, and the arithmetic behind them.**

↑ [Quake](README.md) · [NIC-Heimdall](../README.md)

</div>

---

## The two boards

**The strip** stands in a narrow tube in a drilled hole, **the plate** carries three geophones on
rock or concrete (`README.md`). They share the processor and its pins, the two MEMS, the 3.3 V cell
and the program, which finds what is fitted (`FIRMWARE.md` §2).

| | the strip | the plate |
|---|---|---|
| sensors | `ADXL355` · `SCH16T-K01` · `RM3100` | `ADXL355` · `SCH16T-K01` · three geophones on an `ADS127L14` |
| the line and the feed | laid out on the board: copper, 48 V | the two Galvani bodies: any run of the station |
| rails | 3.3 V | 3.3 V · 5.0 V and 1.8 V for the geophones |
| board | 25 × 160 mm, 1.6 mm, 4 layers; the magnetometer's 25 × 35 mm | round, 98 mm, 2.0 mm thick, 4 layers |
| connectors | none, the cable is soldered on | `NB IN` · `PWR IN` · `12V` (`../galvani/README.md`, *Connector names*) |

- **Crystal-less.** HSE is the arriving clock, 2²², in bypass; a NOD carries no crystal.
- **A Quake never stands in the enclosure** — it is the unit end of its own spur, point to point.
- **An unfitted sensor** leaves its footprint and its passives empty; a pin the other board uses is
  open here, and the firmware sets it to analogue.
- **SWD** on Tag-Connect's `TC2030-NL` pads, no part.

**Every sensor in one orientation.** Each PCB places its sensors on the same measurement axes — by
the datasheets' axis drawings, not by the packages — so one levelling matrix serves all of them, and
the magnetometer's board is set in one plane with the strip's (`CONSTRUCTION.md`). The gyroscope
makes it necessary: at rest it reads zero and has no gravity to be levelled against, so the layout
is its calibration. What remains is the placement's ~1° and each chip's own 1 % between its axes and
its package. The noise separation of the layout comes first; the common orientation is kept within
it. **The X of these axes runs across the strip**, level whether the tube stands or lies: the
calibration needs one that is never upright (`FIRMWARE.md` §7).

### Two hookup rules

1. **One buck for every chip on 3.3 V.** Each sensor's supply and its interface sit on branches of
   one node (*The supply*). The ADXL355 wants `VDDIO` up no later than `VSUPPLY` (Rev. B, *Power
   Sequencing*), the RM3100 its two supplies within 0.1 V; branches off one buck give both by
   construction — they differ only by millivolts across their inductors, and `L_IO` carries no more
   capacitance than `L_ANA` or `L_SCH`, so an interface is never up after its supply.
2. **33 Ω in series on every SPI line**, as everywhere in the station — it damps ringing.

### The sensors' own pins

- **ADXL355**: `VDDIO` (5) powered, 3.3 V + 100 nF — never floating; `VSSIO` (6) and `VSS` (9) to
  ground; **`V1P8ANA` (10) and `V1P8DIG` (8) 1 µF to ground and nothing else** — internal LDO
  outputs, never loaded; `RESERVED` (7) to ground or open; pin 2 used as `SCLK` selects SPI.
- **SCH16T-K01**, 24 pins, by its sheet (Doc.No. 11624 Rev. 6) and the maker's own carrier board
  (*SCH1600 PCB specification*, Doc.No. 12488 Rev. 1, Figure 4):

| pin | name | here |
|---|---|---|
| 1, 24 | `HEATSINK` | ground |
| 2 | reserved | open |
| 3, 4 | `TA9`, `TA8` | ground — address 0, one chip on the bus |
| 5, 7 | reserved | ground |
| 6 | `EXTRESN` | PB2, open drain, 10 kΩ to `L_SCH` |
| 8, 17 | `V3P3` | `L_SCH` — 100 nF at pin 8, 1 µF at pin 17 |
| 9, 12, 13, 16 | `GND` | ground |
| 10, 11 | `VREGA2`, `VREGA` | joined, 10 µF X7R to ground, nothing else |
| 14, 15 | `VREGD2`, `VREGD` | joined, 1 µF X7R to ground, nothing else |
| 18 | `VDDIO` | `L_IO` — 100 nF |
| 19 · 21 · 23 | `MISO` · `SCK` · `MOSI` | PB14 · PA9 · PB15 |
| 20 | `DRY_SYNC` | PE5, the sync pulse |
| 22 | `CS` | PB12 |

## The sensors on both boards

### Precision accelerometer — ADXL355 (Analog Devices), SPI1

**The seismic channel of the strip, the trigger and the still zero of both.** Clocked from the
node's timebase on `EXT_CLK` and phased by `SYNC`, so its samples sit on the grid (`FIRMWARE.md`
§5).

| parameter | value (Rev. B) |
|---|---|
| noise density | 22.5 µg/√Hz |
| range | ±2 / ±4 / ±8 g — **±2 g** in service |
| resolution | 20 bits; 3.9 µg a step at ±2 g (256 000 LSB/g) |
| package | LCC-14, 6.0 × 6.0 × 2.1 mm, hermetic |
| cross-axis | 1 % |

The hermetic LCC is what holds its zero over years in the ground. **±2 g keeps it noise-limited**:
3.9 µg a step against 22.5 µg/√Hz; at ±8 g the step is 15.6 µg and eats the margin. Range is the
other accelerometer's job.

### Accelerometer and gyroscope — SCH16T-K01 (Murata), SPI2

**The clip-free accelerometer, the rotation channel and the second reading of the zero, in one.**

| parameter | value (Doc.No. 11624 Rev. 6) |
|---|---|
| accelerometer range | ±80 m/s², 8.2 g; its output saturates only at ±163.84 m/s² |
| accelerometer noise | 0.8 (mm/s²)/√Hz, 82 µg/√Hz |
| accelerometer zero | ±0.06 m/s² over temperature, ±0.02 m/s² over life |
| gyroscope range | ±300 °/s |
| gyroscope noise | 0.4 mdps/√Hz on X and Y, 0.6 on Z |
| gyroscope zero | ±0.3 °/s on X and Y, ±0.1 on Z, −40…+110 °C |
| filter in service | `LPF5`, 3rd-order Bessel: 235 Hz the gyroscope, 210 Hz the accelerometer; 1.5 and 1.6 ms of delay |
| interface | SafeSPI, 48-bit frames, 20 bits of data, CRC-8; `SCK` to 10.5 MHz |
| supply | 3.0–3.6 V, 41 mA, 47 at the most; on in 250 ms |
| package | SOIC-24, 11.8 × 13.4 × 2.9 mm, pre-moulded plastic |

**The two accelerometers run together at different ranges and the server joins them**: the
ADXL355 while in range, the SCH16T for the peaks it clipped — at those amplitudes the coarser chip's
noise is a negligible fraction of the signal. **±8 g is twice the strongest ground acceleration on
the instrumental record** (≈ 4.1 g, Iwate-Miyagi 2008).

**It is the ADXL355's witness on the zero.** The two are elements of two makers, one sealed in
ceramic and one in plastic, and both feel the same gravity: a slow change both read is the
ground's, one that only one reads is a part's (`FIRMWARE.md` §7).

**No liquid touches it.** Its housing is pre-moulded plastic with a lid, not hermetic, and what
flows under a lid moves the reading; Murata forbids any coating on the `SCL3300`, its sibling in
such a housing (Doc.No. 4921 Rev. 4, §7.2). It is masked when the board is coated, and on the strip
a small cap stands over it before the gel is poured (`CONSTRUCTION.md`).

### Thermometer — TMP117 or STS35, by population

On I3C1 in I²C legacy, PD12/PD13 — the TMP117 at 0x48, the STS35 at 0x4A — beside the ADXL355 on
both boards. It is the temperature of the `REPORT` frame; no sensor's compensation needs it.

## The strip

**Everything but the magnetometer on one narrow board**, because the tube is closed for good and has
no room for two boards beside a third: Galvani's copper line, a 48 V converter, the processor and
the two MEMS. **The magnetometer stands on a small board of its own at the far end**, on a ribbon; a
strip without it is the first board alone. From the cable on:

| from the cable's end | what stands there |
|---|---|
| 0–35 mm | the feed's two pads, its transils and its converter |
| 35–100 mm | the line: the pairs' eight pads and the line side along one edge, the three `ISO1450` and the line-side winding across the barrier, their logic along the other edge |
| 100–130 mm | the 3.3 V buck, the processor, the `TC2030-NL` pads, the LED |
| 130–160 mm | the ADXL355, the SCH16T, the thermometer, the ribbon's pads |
| 160–265 mm | nothing but the ribbon |
| 265–300 mm | the RM3100's board |

**The empty 10 cm are the magnetometer's.** The SCH16T draws 41 mA; round a loop of 1 cm² they make
0.8 nT at 100 mm, and they are steady, so the calibration takes them out. The converters, whose
currents move, stand 15 cm and more from the coils.

**The ribbon** has eleven wires: `AVDD` and `DVDD`, a ground beside each, `SCK3`, `MISO3`, `MOSI3`,
`CS_RM`, `DRDY_RM`, `NTC_EN` and `NTC`.

**Open until the boards are drawn:** how the ribbon's ends are fastened; and whether the line and
the converter stay on this board, as here, or become two Galvani boards of their own in a wider
tube.

**Three islands and two gaps.** The feed's side, the line's side and the logic have no copper in
common. Between the line's side and the logic the board keeps the `ISO1450`'s own 8 mm on every
layer; between the feed's side and the logic, what the winding `L1` leaves between its pads; between
the feed's side and the line's side 3 mm — they meet at the source end of the run
(`../galvani/README.md`, *The cable, the ground and the termination*).

### The feed — 48 V to 10 V, isolated

**An `LM5017` as an isolated buck**, the circuit of its sheet (SNVS783K, 8.2.2): a synchronous buck
whose inductor carries a second winding, and the second winding is the output. It regulates the
primary's 10 V, so nothing crosses the barrier but the winding; it runs in continuous conduction at
every load, so its frequency stands still and the sensors hear one line and not a wandering one.

| position | part and value |
|---|---|
| the pads | `48 V +` · `48 V −`, plated holes for 2.5 mm² |
| the transils | 2× `5.0SMDJ54A` in parallel across the pads, clamp ~87 V — the feed's whole ladder at a unit end (`../galvani/HARDWARE.md`) |
| the bulk | 3× 2.2 µF 100 V X7R 1210 |
| `L1`, the winding | **`LPD8035V-333MRC`** (Coilcraft), 1:1, 33 µH, 1.0 A, 0.66 Ω a winding, 8.0 × 6.4 × 3.5 mm, **1500 V rms for a minute** between the windings, functional insulation (Document 1173) |
| `D1`, the rectifier | `DFLS1150-7`, 150 V 1 A: it sees the feed, 48 V, and 87 V while the transils clamp (SNVS783K, Eq. 31) |
| the primary's output | 1 µF 50 V 0805 + 100 nF |
| the output | 2× 10 µF 50 V 1206 + 100 nF, and one `5.0SMDJ12A` across it, as on every unit power board: should the converter fail, the rail ends in it and not in the buck |

| `LM5017` pin | on the strip |
|---|---|
| 1 `RTN`, the pad | the feed's minus |
| 2 `VIN` | the feed's plus, 100 nF 100 V X7R 0805 at the pin |
| 3 `UVLO` | 200 kΩ to the plus, 8.2 kΩ to the minus — starts at 31 V, stops at 27 V |
| 4 `RON` | 150 kΩ to the plus — 708 kHz |
| 5 `FB` | 6.8 kΩ to the primary's output, 1 kΩ to the minus — 9.55 V at the least; the ripple below adds up to 1 V |
| 6 `VCC` | 1 µF to the minus; `BAT54WS` from the primary's output, so the gates run off 10 V and not off 48 |
| 7 `BST` | 10 nF to `SW` |
| 8 `SW` | `L1`'s dotted end; the other end is the primary's output |

- **The ripple the controller works on is made beside the output**, the sheet's type III: 47 kΩ from
  `SW` to a node, 1 nF C0G from the node to the primary's output, 100 nF from the node to `FB` —
  0.23 V on `FB` at 48 V, 0.19 V at 27 V, against the 25 mV the part asks.
- **The secondary's dotted end is the logic's ground**, the other end `D1`'s anode: it conducts
  while the lower switch does.
- **The draw**: 0.35 W typical and 0.70 W at the ceiling go into the 3.3 V buck; at ~60 and ~70 %,
  12 and 21 mA are taken from 48 V. The sheet's curve for 48 V (Figure 8-11) begins near 60 mA, so
  the typical load's 60 %, at half of that, is drawn on from it.
- **No capacitor across the barrier**, as nowhere in the station.
- **No telemetry of the feed here**: the source end measures the run's voltage and current
  (`../galvani/README.md`).

### The line — four pairs on copper

**`G-I-N-025` at its unit end** (`../galvani/HARDWARE.md`), with no connector, no jumper and no
tube:

| signal | the logic side | through | the line side |
|---|---|---|---|
| the unit's data | PB6 `TXD` → `D` (6) · PE2 `DE` → `DE` (5), 100 kΩ to ground · `R` (3) → PD9 `RXD_ECHO` · `RE#` (4) to ground | `U2` | `A` (12) orange-white · `B` (13) orange |
| the master's data | `R` (3) → PB7 and PB3 `RXD` · `RE#` (4), `DE` (5), `D` (6) to ground | `U3` | `A` (12) brown-white · `B` (13) brown |
| the clock | `R` (3) → PH0 `CLK_IN` · `RE#` (4), `DE` (5), `D` (6) to ground | `U4` | `A` (12) blue-white · `B` (13) blue |
| the signal ground | — | — | both green cores |

- **Each `ISO1450`** (SOIC-16 wide): `VCC1` (1) the 3.3 V node, `GND1` (2, 8) ground, `VCC2` (16)
  the line side's 3.3 V, `GND2` (9, 15) the line side's ground; 100 nF at each `VCC`; 7, 10, 11, 14
  open.
- **Each pair**, from the cable: 10 Ω in each leg, 2512, pulse-withstanding · `SM712` from the two
  legs to the line side's ground · 80.6 Ω 1 % 1206 across the pair · 10 Ω in each leg, 1206 · the
  transceiver. The strip is the last board of its spur, so the termination is soldered.
- **The line side's supply** is the family's: `SN6505B` — `VCC` (2) and `EN` (5) on the 3.3 V node,
  `GND` (4) and `CLK` (6) to ground, `D1` (1) and `D2` (3) to the outer ends of `750313734`'s
  primary, its centre tap on the 3.3 V node — the secondary's outer ends through 2× `MBR0520LT1G`
  to the line side's 3.3 V, its centre tap the line side's ground; 10 µF + 100 nF at `VCC` and
  behind the diodes.
- **`SKEW` is 0**: the clock and the data pass the same part (`../core/PROTOCOL.md` §7).
- **The board says which it is** on `PE3`: tied to ground on the strip, open on the plate.

### Magnetometer — RM3100, SPI3, a board of its own

**Built from the chipset**: the 13156 ASIC, two 13104 Sen-XY-f coils and one 13101 Sen-Z-f, **`REXT`
33 kΩ thin-film 0.1 %** — the timing reference, the oscillator budget's one precision resistor — and
**6× 120 Ω**, JLCPCB Basic, in series with the coils for PNI's 121 Ω thin film, a gain term that
cancels to first order in the ± polarity difference; the rest is gain calibration and temperature
regression. `SSN` on PD1, `DRDY` on PD10, `I2CEN` (pin 22) to ground, which makes the port an SPI.
Its `AVDD` and `DVDD` are two branches of the 3.3 V, their inductors at the buck on the other board:
no magnetic part stands beside the coils (*The supply*).

**An NTC is epoxied between the coils** — the drift regression's thermometer travels with the
sensor, on a divider switched from `NTC_EN` to an ADC pin; no 1-Wire part in the coils' field. The
layout rules — the far end from the switchers, a keep-out, non-ferrous hardware nearby — and the
whole measurement, calibration and temperature record are Gauss's, the same sensor in a sonde of its
own (`../gauss/HARDWARE.md`).

## The plate

**Three geophones, their amplifiers and their converter**, on a board that stands on three posts
over them, the two Galvani boards above it on their ribbons (`CONSTRUCTION.md`). No magnetometer:
the steel under it and the geophones' magnets beside it would be what it reads.

### The geophones — Sunfull PS-4.5B and PSH-4.5B

One upright `PS-4.5B` and two lying `PSH-4.5B`, square to each other:

| parameter | value (Sunfull's sheet) |
|---|---|
| natural frequency | 4.5 Hz ±10 % |
| sensitivity | 28.8 V/(m/s) ±7 % |
| coil | 375 Ω ±5 %, 11.3 g, 4 mm from stop to stop |
| damping, open | 0.60 |
| distortion | ≤ 0.3 % at 0.7 in/s peak to peak, 12 Hz |
| body | Ø 25.4 × 36 mm, 80 g, −40…+70 °C |

**A geophone is a coil on a spring in a magnet's field**: it gives a voltage by its speed against
the case. **Loaded into a virtual short it measures acceleration**: the current brakes the coil, the
braking is 230 /s against the spring's 28.3 rad/s, and between 0.55 and 37 Hz the current follows
the ground's acceleration. The board measures that current. **Its response is a zero at the origin
and two poles**, `s / (s² + 230 s + 28.3²)`, 3.53 and 226.47 rad/s: 3 dB down at 0.55 and 37 Hz, 28°
ahead at 1 Hz, which is 77 ms, and 27° behind at 20 Hz, 3.8 ms. The node leaves it in, the archive
carries it (`../core/INTEROP.md`, *No field calibration*), and the server takes it out before it
lays a geophone over a MEMS.

### The front — one amplifier a geophone

**A transimpedance amplifier** on 5 V round a middle of 2.5 V, three halves of two `OPA2388`; the
fourth half makes the middle.

| position | part and value |
|---|---|
| the amplifier | `OPA2388IDR`, SOIC-8, zero-drift, 7 nV/√Hz: `U6` halves A and B, `U7` half A |
| the geophone | the marked terminal to −IN, the other to the middle; a twisted pair of ~10 cm, soldered at both ends |
| the clamp | `BAV99` across the coil: pin 3 on −IN's side, pins 1 and 2 joined on the other — a knock with the board off gives up to 18 V on the open coil |
| +IN | the middle through 100 Ω |
| `R_F` · `C_F` | 3.65 kΩ 0.1 % ∥ 100 nF C0G 1206 — 12.0 V/g, a corner at 436 Hz |
| to the converter | the output through 27 Ω to `AINP`, the middle through 27 Ω to `AINN` |
| the middle | `REF3425`'s 2.5 V into `U7` half B as a follower; no capacitor on its output |
| the test | PE10 `CAL` through 3× 16 kΩ onto the three 100 Ω; at high impedance outside the test |

- **The gain**: 28.8 V/(m/s) ÷ 375 Ω ÷ 230 /s × 3.65 kΩ is 1.22 V/(m/s²), 12.0 V/g. The amplifier's
  swing of ±2.4 V is ±0.2 g, the converter's step 25 ng.
- **What it hears itself**, ng/√Hz: 8.4 at 0.5 Hz · 4.9 at 1 · 3.2 at 5 · 3.5 at 10 · 4.9 at 20 ·
  8.4 at 40; 17 ng rms in 1–20 Hz, against 98 µg of the ADXL355.
- **Where it ends is the coil's travel, not the volts.** Past 0.17 mm of travel the field the coil
  moves in may err by 1 %, reckoned from the sheet's distortion; that is 14 mg at 0.1 Hz, 28 mg at 1
  Hz, 125 mg at 5 Hz and 256 mg at 10 Hz. Past it the server takes the ADXL355 and then the SCH16T.
- **The test** drops the +IN by 15.5 mV: 41 µA move the coil by 0.13 mm and the output by 0.17 V,
  and the way back, 0.29 s long, is the geophone's own signature (`FIRMWARE.md` §9).
- **The marked terminal's polarity is not in the sheet**; the first piece settles it against the
  ADXL355, and a channel that comes out turned is turned in `M_geo` (`FIRMWARE.md` §7).

### The converter — ADS127L14 (Texas Instruments), SPI3 and SPI4

**Four channels of 24 bits sampled in one instant**, three used, clocked from the grid: `CLKIN` 2²⁴,
sinc4, OSR 1024, 8192 samples a second (`FIRMWARE.md` §5). Set over SPI3, its samples come on its
frame-sync port into SPI4.

| pin | name | here |
|---|---|---|
| 43 · 44 | `AINP0` · `AINN0` | the upright geophone's amplifier · the middle, 27 Ω in each |
| 41 · 42 | `AINP1` · `AINN1` | the first lying one's |
| 39 · 40 | `AINP2` · `AINN2` | the second lying one's |
| 37 · 38 | `AINP3` · `AINN3` | the middle, both; the channel is powered down |
| 49, 50 · 47, 48 | `REFP` · `REFN` | the 2.5 V, 2.2 µF X7R at the pins · ground |
| 46 | `VCM` | open |
| 23, 24 | `AVDD1` | 5.0 V, 2.2 µF to pin 22 |
| 25 | `AVDD2` | 1.8 V, 2.2 µF to pin 22 |
| 26, 27 | `CAPA` | 10 µF to pin 28 |
| 20 | `CAPD` | 2.2 µF to pin 21 |
| 18, 19 | `IOVDD` | 1.8 V, 2.2 µF to pin 17 |
| 22, 28–36, 45, 51, the pad | `AVSS` | ground |
| 17, 21 | `DGND` | ground |
| 54 | `MODE` | `IOVDD` — set over SPI |
| 55 · 56 · 1 | `CS` · `SCLK` · `SDI` | from PD0, PC10, PC12 over `U8` |
| 2 | `SDO` | to PC11 over `U9` |
| 16 | `CLKIN` | from PB10 over `U8` |
| 53 · 52 | `START` · `RESET` | from PE7, PE8 over `U9` |
| 5 | `ERROR` | to PE13 over `U9`; open drain, 4.7 kΩ to `IOVDD` |
| 14 · 15 · 6 | `DCLK` · `FSYNC` · `DOUT0` | to PE12, PE11, PE14 over `U10` |
| 7 | `DOUT1` | open, an output |
| 3, 4, 8–13 | `GPIO0`, `GPIO1`, `DOUT2`, `DOUT3`, `GPIO4`, `GPIO5`, `DIN1`, `DIN0` | 100 kΩ to ground each — inputs in this mode |

**Its buffers are on**, so the amplifiers see a constant microampere and no capacitor stands at the
inputs. The 27 Ω are the ones Tesla has before the same converter.

### The levels — 3.3 V to 1.8 V

The converter's interface is 1.8 V, so three `SN74AXC4T245PWR` stand between it and the processor:
`VCCA` (1) the 3.3 V, `VCCB` (16) the converter's 1.8 V, 100 nF at each, 8 and 9 ground, `1OE` (15)
and `2OE` (14) ground. `DIR` high carries A to B.

| | port 1: `A1` 4 ↔ `B1` 13 | `A2` 5 ↔ `B2` 12 | port 2: `A1` 6 ↔ `B1` 11 | `A2` 7 ↔ `B2` 10 |
|---|---|---|---|---|
| `U8`, `1DIR` (2) and `2DIR` (3) high | PD0 `CS_ADC` → 55 | PC10 `SCK3` → 56 | PC12 `MOSI3` → 1 | PB10 `CLKIN_ADC` → 16 |
| `U9`, `1DIR` high, `2DIR` low | PE7 `START_ADC` → 53 | PE8 `RST_ADC` → 52 | PC11 `MISO3` ← 2 | PE13 `ERR_ADC` ← 5 |
| `U10`, both low | PE12 `DCLK_ADC` ← 14 | PE11 `FSYNC_ADC` ← 15 | PE14 `DOUT_ADC` ← 6 | open; `B2` to ground |

No input floats while the processor is in reset: the part itself holds each data line down with 71
kΩ (SCES877B, §7.3.9), so the converter stays in reset until the firmware lets it out. Against them
a pull-up has to be strong, 7 kΩ at the most: 4.7 kΩ to 3.3 V on `CS_ADC`, and 4.7 kΩ to `IOVDD` on
the converter's `ERROR`, whose own 100 kΩ would leave it at 0.75 V. 33 Ω in series at the source of
`CLKIN`, `DCLK`, `FSYNC` and `DOUT0`.

**`FSYNC` reaches PE11 through 1 kΩ, 100 pF C0G to ground at the pin.** It is the select of the
processor's SPI4, and ST wants the clock at rest before a select (RM0481 Rev 6, §58.4.11), while the
converter turns `FSYNC` within a nanosecond of `DCLK`'s fall (SBASAM0B, §5.7). The two parts put the
select 36–145 ns after that fall, and the clock's next rise comes 238 ns after it.

### The guard, the can and the board

- **A guard ring at the middle's 2.5 V** round each −IN node — the pin, the pads of `R_F`, `C_F`,
  the `BAV99` and the coil's wire — on both outer layers, joined by vias, free of solder mask. The
  node is at the same voltage, so nothing leaks into it; at 375 Ω to ground leakage is small
  already, 9 µV of output for 2.5 V over 1 GΩ, and the ring's work is damp and hum.
- **A soldered can over the front, the reference and the converter**: the frame `BMI-S-205-F`, 38.1
  × 25.4 × 6 mm, with its snap-on cover `BMI-S-205-C`. The frame is soldered to ground all round,
  and under it the second layer is an unbroken ground. The coils' wires come in on one short side,
  the digital lines leave on the other; the levels and the bucks stand outside.
- **Nothing that switches between the geophones and the front**: the bucks stand at the board's far
  edge, the power board's converter above that edge (`CONSTRUCTION.md`).
- **The board is 2.0 mm thick**: on posts 78 mm apart it rings at ~286 Hz, 1.6 mm at ~218 Hz. The
  two MEMS stand beside a post, not in the middle.
- **The electronics float, the plate is earthed by its anchors**, so no copper comes within 10 mm of
  a post's hole on any layer, and the geophones stand on glass laminate (`CONSTRUCTION.md`).

### The Galvani bodies and the 12 V

**`NB IN` is the data body, `PWR IN` the power body, `12V` the two terminals.** This is a unit end:
everything on the plugged Galvani boards runs whenever the node does, held by resistors — no
processor pin switches anything on them. Both bodies are `BX2.54-2xNA` shrouded headers; the pin
numbering is the family's (`../galvani/README.md`, *The connectors*).

**The data body — 12 pins, 2×6.**

| pin | signal | on this board |
|---|---|---|
| 1 | `CLK/PPS` | into PH0 `OSC_IN`, HSE bypass — the spur's 2²² |
| 2 | `GND` | ground |
| 3 | `TXD` | PB6 — `USART1_TX`, `TIM4_CH1` for the ranging instant |
| 4 | `RXD` | PB7 — `USART1_RX`, `TIM4_CH2`; the same net on PB3 `TIM2_CH2`, the frame-start capture |
| 5 | `ID` | PC0 `ADC12_INP10` — 10 kΩ 1 % to `VREF+` |
| 6 | `ID_RET` | not connected — a measuring unit never meets a crossed cable |
| 7 | `RXD_ECHO` | PD9 — `USART3_RX`, the echo check |
| 8 | `DE` | PE2 — GPIO, low from reset, up around the node's slot and the ranging return |
| 9 | `B_DIR` | **tied to ground** — this end listens on channel B; no processor pin |
| 10 | `LINE_EN` | 10 kΩ to 3.3 V — the line side runs whenever the node does; no processor pin |
| 11 | `SD` | PE4 — GPIO input, 100 kΩ to ground; unpopulated on copper, so it reads quiet there |
| 12 | `3.3 V` | the buck's 3.3 V node |

**The power body — 8 pins, 2×4.**

| pin | signal | on this board |
|---|---|---|
| 1 | `ENABLE` | not connected — the unit power board pulls it to its own input and runs whenever the feed is there |
| 2 | `GND` | ground |
| 3 | `ID` | PC1 `ADC12_INP11` — 10 kΩ 1 % to `VREF+` |
| 4 | `SDA` | PB9 `I2C1_SDA` — 4.7 kΩ to 3.3 V |
| 5 | `A_SEL` | strapped to ground — the `INA237` answers at 0x40 |
| 6 | `SCL` | PB8 `I2C1_SCL` — 4.7 kΩ to 3.3 V |
| 7 | `ALERT` | PC8 — GPIO, EXTI, 100 kΩ to ground; high = alarm |
| 8 | `3.3 V` | the buck's 3.3 V node — the power board's supply |

**The 12 V — two two-pole `DGPS2.5R-5.0` spring blocks**, an input and a tap, the same node: the
unit power board's island output lands on the input, and nothing on this board carries it further.
No 12 V rides either body, and nothing above 12 V reaches this board.

## The supply

**The 3.3 V is one cell on both boards: a `TPS629206` in forced PWM, split into branches by
inductors.** The MEMS carry their own internal regulators, so no sensor takes an LDO: what each
needs is a supply free of the buck's ripple, and a 2.2 µH into 10 µF is ~76 dB down at the buck's
frequency, far below what an LDO rejects there. The strip feeds it with the 10 V of its converter,
the plate with the 12 V of the unit power board.

| | |
|---|---|
| the buck | **`TPS629206`**, 600 mA, SOT-5X3, 3–17 V in (SLVSGE1): `VIN` (6) and `EN` (7) on the input, 10 µF 50 V 1206 + 100 nF at the pin, `VOS` (3) on `C_OUT`'s plus, `GND` (5) |
| the divider, `FB` (1) | `R1` 680 kΩ / `R2` 150 kΩ, 1 % → 3.320 V against the 0.6 V reference |
| `MODE/S-CONF` (8) | **9.1 kΩ 1 % to ground** — external feedback, **forced PWM, 2.5 MHz**, no output discharge (the sheet's Smart-CONFIG setting 4; ~2.7 MHz at 12 V in) — the sensors listen, and forced PWM keeps a fixed frequency at any load. The on-time at 14.7 V in is 90 ns against the part's 40 ns minimum |
| the inductor, `SW` (4) | 2.2 µH, Sunlord `WPN252012H2R2MT` — the house cell's, the branches' part |
| `C_OUT` | 2× 10 µF 50 V 1206 + 100 nF. With the 10 µF before each branch and those of the plugged boards the node carries ~100 µF. The sheet lets 47 µF stand on the output and more only behind 10 mΩ of trace (§9.3.1), so each branch's 10 µF stands at its inductor, that far from the buck, and nothing more is hung on the node |
| `PG` (2) | PD14, 100 kΩ to the 3.3 V |

**The branches**, each the station's shielded 2.2 µH `WPN252012H2R2MT` from the buck's node into
10 µF + 100 nF, with 100 nF more at every pin:

| branch | what sits on it | the strip | the plate |
|---|---|---|---|
| the node itself | the line side's supply and the three `ISO1450` · the data body's and the power body's `3.3 V`, the three-volt side of the levels, the 1.8 V regulator | the first | the second |
| `L_MCU` | the H523's `VDD` pins, the pull-ups | ✓ | ✓ |
| `L_VDDA` | `VDDA` and `VREF+` | ✓ | ✓ |
| `L_ANA` | the ADXL355's `VSUPPLY`, alone | ✓ | ✓ |
| `L_SCH` | the SCH16T's `V3P3`, alone: 41 mA, 5 mV across the inductor's 0.12 Ω | ✓ | ✓ |
| `L_IO` | the interfaces — the ADXL355's and the SCH16T's `VDDIO` — and the TMP117 | ✓ | ✓ |
| `L_RM_A` | the RM3100's `AVDD` | ✓ | — |
| `L_RM_D` | the RM3100's `DVDD` — never more capacitance behind it than behind `L_RM_A` | ✓ | — |

**The interface is on its own branch so the SPI's edges never reach a sensor's supply**, and the
SCH16T on its own so its 41 mA never reach the ADXL355's.

**The RM3100 is fed as on Gauss.** Its datasheet asks 2.0–3.6 V on `AVDD` and `DVDD` with at most
50 mV peak to peak of ripple and the two within 0.1 V; the coil drive peaks at ~12 mA on `AVDD`,
1.4 mV across 0.12 Ω. **Both inductors stand at the buck, never beside the coils**; beside the
chipset only 10 µF + 100 nF ceramic on each supply. `DVDD` rises with `AVDD` and never after,
because both start from one node through one inductor type and `L_RM_D` carries no more
capacitance.

### The geophones' two rails, on the plate

| rail | made by | feeds |
|---|---|---|
| **5.4 V** | a second `TPS629206`, the same cell with `R1` 120 kΩ / `R2` 15 kΩ → 5.400 V; its `PG` to PD15, 100 kΩ to the 3.3 V | the 5.0 V regulator, alone |
| **5.0 V** | `LP2985A-50DBVR`: `VIN` (1) and `ON/OFF` (3) on the 5.4 V, 10 µF; `BYPASS` (4) 10 nF; `VOUT` (5) 10 µF + 100 nF, then 2.2 µH into 10 µF + 100 nF | the two `OPA2388`, the `REF3425`, the converter's `AVDD1` — 25 mA |
| **1.8 V** | `TPS7A2018PDBVR` off the 3.3 V: `IN` (1) and `EN` (3), 1 µF; `OUT` (5) 10 µF + 100 nF, then two beads `GZ2012D601TF` | through one bead `AVDD2`, through the other `IOVDD` and the levels' `VCCB` — 19 mA at the most |
| **2.5 V** | `REF3425IDBVR`: `IN` (4) and `EN` (3) on the 5.0 V, 100 nF; `GND_F` (1) and `GND_S` (2) to ground at the converter's pin 47; `OUT_F` (6) and `OUT_S` (5) joined at 1 µF + 100 nF | the converter's `REFP`, the middle's follower |

**The regulator stands between the buck and the front** because an amplifier with 0.2 V over its
output hears its supply; the 5.4 V buck runs at the same forced 2.5 MHz as the other. The
reference's load is 3.3 µF with the converter's own, inside its 0.1–10 µF.

**The 12 V input bulk is the house input — a 47 µF 50 V hybrid polymer (105 °C, 10 000 h) + 2×
10 µF 50 V 1206 + 100 nF**, 50 V like every low-rail part in the station (`../core/POWER.md`).

### The draw

On the 3.3 V, typical and at the ceiling:

| | typical | ceiling |
|---|---|---|
| the H523 at 2²⁷, VOS2, from flash with the cache on — the sheet gives 13 mA with every peripheral off and 29 mA with every one on, 39 mA at 85 °C | ~20 mA | 40 mA |
| the SCH16T | 41 mA | 47 mA |
| the ADXL355 0.2 · the continuous lines, `CLK` 2²² in, `EXT_CLK` 2²⁰ out | ~1.2 mA | ~1.2 mA |
| **the strip** besides: the RM3100 ~1 at 96 axis reads a second, 200 cycle counts · its line side 21, 80 at the ceiling | ~22 mA | ~81 mA |
| **the plate** besides: the 1.8 V rail 13, 19 at the ceiling · the power board's ammeter ~16, 20 · the communication board, copper 21 or glass ~55, 80 or 125 (`../galvani/HARDWARE.md`, *What a communication board costs the host's 3.3 V*) | 50 · ~84 mA | ~119 · ~164 mA |
| **the strip** | **~84 mA** | **~170 mA** |
| **the plate** — copper · glass | **~112 · ~146 mA** | **~207 · ~252 mA** |

**14–24 % of the `TPS629206` typical and 28–42 % at the ceiling**, inside the station's 40–50 / 70 %
rule. Off its 12 V the plate takes 0.6 W typical on copper and 1.2 W at the ceiling on glass, the
5 V rail counted.

**No three-terminal buck module**: its inductor and its light-load behaviour are the vendor's, and
those are what the station's supplies control (`../galvani/README.md`).

**Capacitors**: NP0/C0G for every small capacitor in an analogue or signal path; X7R is enough
elsewhere — the node sits at a stable 10–12 °C in the ground — rated at more than twice its
working voltage.

## The processor — pins, timers, clock tree

*The record to draw the H523 from and to set CubeMX by. Package LQFP100, `STM32H523VE`; pin
numbers and alternate functions from DS14540 Rev 3, Table 13. One map for both boards: a pin
marked "strip" or "plate" is wired on that board and open on the other. Every pin below is either
assigned or listed free — nothing is left to guess.*

### Peripherals

| peripheral | instance | pins | job | mode |
|---|---|---|---|---|
| the NodBus link | **USART1** + **TIM4** | PB6 `TXD` · PB7 `RXD` | the spur to its card, 8N1 at the rung `BUSCFG` hands down — 2²⁰ for a lone unit | the pins switch USART → TIM4 for the ranging instant |
| the frame anchor | **TIM2** (32-bit) | PB3 ← `RXD` on CH2 | the card's frame start on the grid | never reset, read as differences |
| echo receiver | **USART3**, RX only | PD9 `RXD_ECHO` | hears the board's own frames | |
| ADXL355 | **SPI1** + `CS` PA4 | PA5 · PA6 · PA7 | the precision accelerometer | mode 0, ≤ 10 MHz; `INT1` on PB0 |
| ADXL355 clocking | **TIM1** CH1 · **TIM3** CH4 | PE9 `EXT_CLK` · PB1 `SYNC` | full external-clock mode (`EXT_SYNC` 01, `EXT_CLK` 1): 2²⁰ into `INT2`, a 128 Hz pulse into `DRDY` | PWM out |
| SCH16T-K01 | **SPI2** + `CS` PB12 | PA9 · PB14 · PB15 | the second accelerometer and the gyroscope | mode 0, 2²³ = 8.39 MHz; `EXTRESN` on PB2 |
| SCH16T clocking | **TIM15** CH1 | PE5 `SYNC_SCH` | 1024 Hz into `DRY_SYNC` | PWM out, one pulse a sample |
| RM3100 — strip | **SPI3** + `CS` PD1 | PC10 · PC11 · PC12 | the magnetometer | mode 0; `DRDY` on PD10 |
| ADS127L14 — plate | **SPI3** + `CS` PD0 | PC10 · PC11 · PC12 | the converter's registers | mode 1; `START` PE7, `RESET` PE8, `ERROR` PE13 |
| the converter's samples — plate | **SPI4**, slave, receive only | PE11 `FSYNC` · PE12 `DCLK` · PE14 `DOUT0` | four slots of 32 bits a sample on one lane | mode 0, the select active high; 16-bit words, SPI4's longest, circular DMA |
| the converter's clock — plate | **TIM8** CH1 | PB10 `CLKIN_ADC` | 2²⁴ = 16.777216 MHz | PWM out |
| thermometers | **I3C1**, in I²C legacy · **ADC1** | PD12 `SCL_T` · PD13 `SDA_T` · PC2 `NTC` on `ADC12_INP12`, PC3 `NTC_EN` | the TMP117/STS35; on the strip the NTC between the coils on a divider switched from a GPIO, ratiometric. **Its own controller** — a jammed power board must not hold a thermometer down. **Not I2C2**: its only `SCL` pad, PB10, clocks the plate's converter, so the second controller is I3C1, which is I²C-capable and has PD12/PD13 to itself | 2¹⁸ = 262 kHz, the slowest the block gives off 2²⁷ (RM0481 Rev 6, `I3C_TIMINGR0`), under the TMP117's 400 (SNOSD82D); the divider on for the conversion only |
| the power body — plate | **I2C1** | PB8 · PB9 | the unit power board's `INA237` — **`A_SEL` strapped to ground on this board**, so it is 0x40; one socket here and no processor pin reads the strap (`../galvani/README.md`) | 100 kHz, 4.7 kΩ to 3.3 V on both lines; `ALERT` on PC8, 100 kΩ to ground, high = alarm |
| which board | **GPIO** | PE3 `STRIP` | tied to ground on the strip; open on the plate, high by the internal pull-up | read once at boot, then set to analogue |
| ID reads — plate | **ADC1** | PC0 · PC1 | one resistor per body, against 10 kΩ 1 % to `VREF+` | read once at bring-up |
| clock in | **HSE bypass** | PH0 | the arriving `CLK`, 2²² | PH1 unconnected |
| debug | **SWD** | PA13 · PA14 | | no JTAG, no trace |

One sensor on an SPI, so no transfer waits on another. The lines that interrupt are on distinct EXTI
numbers — 0 the ADXL355, 8 the `ALERT`, 10 the RM3100, 13 the converter's `ERROR` — and 11, on
`FSYNC`, is used once, to see where the converter's sample falls (`FIRMWARE.md` §5). One timer a
sensor clock.

### Pins

| pin | port | signal on the board | AF / function | dir | note |
|---|---|---|---|---|---|
| 1 | PE2 | `DE` | GPIO | out | the line driver's enable — `U2` on the strip, the data body on the plate |
| 2 | PE3 | `STRIP` | GPIO | in | strip: ground · plate: open, high by the internal pull-up — read once at boot |
| 3 | PE4 | `SD` | GPIO | in | plate: the data body's optical no-light — 100 kΩ to ground, so an unpopulated `SD` on copper reads quiet |
| 4 | PE5 | `SYNC_SCH` | `TIM15_CH1` | out | SCH16T pin 20 `DRY_SYNC` — 1024 Hz |
| 5 | PE6 | — | | | free |
| 6 | VBAT | — | | | tied to `VDD`; no RTC anywhere |
| 7 | PC13 | — | | | free (tamper/RTC pin, unused) |
| 8 | PC14 | — | | | free — no 32 kHz crystal |
| 9 | PC15 | — | | | free |
| 10 | VSS | | | | |
| 11 | VDD | 3.3 V | | | |
| 12 | PH0 | `CLK_IN` | `OSC_IN`, bypass | in | 2²² — `U4` on the strip, the data body's pin 1 `CLK/PPS` on the plate |
| 13 | PH1 | — | |  | unconnected in bypass mode |
| 14 | NRST | reset | |  | 100 nF, no pull beyond the internal |
| 15 | PC0 | `ID_D` | `ADC12_INP10` | in | plate: the data body's `ID`, 10 kΩ 1 % to `VREF+` |
| 16 | PC1 | `ID_P` | `ADC12_INP11` | in | plate: the power body's `ID`, 10 kΩ 1 % to `VREF+` |
| 17 | PC2 | `NTC` | `ADC12_INP12` | in | strip: the coil NTC's divider midpoint, ratiometric against `VREF+` |
| 18 | PC3 | `NTC_EN` | GPIO | out | strip: the divider's top, high for the conversion only |
| 19 | VSSA | | | | |
| 20 | VREF− | | | | |
| 21 | VREF+ | 3.3 V through `L_VDDA` — the ADC reference | | | |
| 22 | VDDA | 3.3 V through `L_VDDA` | | | |
| 23 | PA0 | — | | | free (ADC) |
| 24 | PA1 | — | | | free (ADC) |
| 25 | PA2 | — | | | free (ADC) |
| 26 | PA3 | — | | | free (ADC) |
| 27 | VSS | | | | |
| 28 | VDD | 3.3 V | | | |
| 29 | PA4 | `CS_ADXL` | GPIO | out | ADXL355 pin 1 `CS#` |
| 30 | PA5 | `SCK1` | `SPI1_SCK` | out | ADXL355 pin 2 `SCLK` — 33 Ω in series, as on every SPI line |
| 31 | PA6 | `MISO1` | `SPI1_MISO` | in | ADXL355 pin 4 |
| 32 | PA7 | `MOSI1` | `SPI1_MOSI` | out | ADXL355 pin 3 |
| 33 | PC4 | — | | | free (ADC) |
| 34 | PC5 | — | | | free (ADC) |
| 35 | PB0 | `INT_ADXL` | GPIO, EXTI0 | in | ADXL355 pin 12 `INT1` — data ready |
| 36 | PB1 | `SYNC` | `TIM3_CH4` | out | ADXL355 pin 14 `DRDY` — the 128 Hz sync pulse |
| 37 | PB2 | `RST_SCH` | GPIO, open drain | out | SCH16T pin 6 `EXTRESN` — 10 kΩ to `L_SCH`, low = reset |
| 38 | PE7 | `START_ADC` | GPIO | out | plate: ADS127L14 pin 53 over `U9` |
| 39 | PE8 | `RST_ADC` | GPIO | out | plate: ADS127L14 pin 52 over `U9`, low = reset |
| 40 | PE9 | `EXT_CLK` | `TIM1_CH1` | out | ADXL355 pin 13 `INT2` — **2²⁰ = 1.048576 MHz**, the external clock |
| 41 | PE10 | `CAL` | GPIO | out | plate: the geophones' test, high impedance outside it |
| 42 | PE11 | `FSYNC_ADC` | `SPI4_NSS`, EXTI11 | in | plate: ADS127L14 pin 15 over `U10`, 1 kΩ and 100 pF — high through the first half of a sample's period |
| 43 | PE12 | `DCLK_ADC` | `SPI4_SCK` | in | plate: ADS127L14 pin 14 over `U10`, 2²¹ |
| 44 | PE13 | `ERR_ADC` | GPIO, EXTI13 | in | plate: ADS127L14 pin 5 over `U9`, low = error |
| 45 | PE14 | `DOUT_ADC` | `SPI4_MOSI` | in | plate: ADS127L14 pin 6 over `U10` |
| 46 | PE15 | — | | | free |
| 47 | PB10 | `CLKIN_ADC` | `TIM8_CH1` | out | plate: ADS127L14 pin 16 over `U8` — 2²⁴ |
| 48 | VCAP | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % | | | |
| 49 | VSS | | | | |
| 50 | VDD | 3.3 V | | | |
| 51 | PB12 | `CS_SCH` | GPIO | out | SCH16T pin 22 `CS` |
| 52 | PB13 | — | | | free — as an SPI's clock it goes to 3 MHz (DS14540 Rev 3, Table 109) |
| 53 | PB14 | `MISO2` | `SPI2_MISO` | in | SCH16T pin 19 |
| 54 | PB15 | `MOSI2` | `SPI2_MOSI` | out | SCH16T pin 23 |
| 55 | PD8 | — | | | free |
| 56 | PD9 | `RXD_ECHO` | `USART3_RX` | in | the echo check on the board's own transmission |
| 57 | PD10 | `DRDY_RM` | GPIO, EXTI10 | in | strip: RM3100 `DRDY` |
| 58 | PD11 | — | | | free |
| 59 | PD12 | `SCL_T` | `I3C1_SCL`, I²C legacy | i/o | the thermometer — its own controller, off the power body's bus |
| 60 | PD13 | `SDA_T` | `I3C1_SDA`, I²C legacy | i/o | |
| 61 | PD14 | `PGOOD` | GPIO | in | the 3.3 V buck's `PG`, 100 kΩ to the 3.3 V |
| 62 | PD15 | `PGOOD_A` | GPIO | in | plate: the 5.4 V buck's `PG`, 100 kΩ to the 3.3 V |
| 63 | PC6 | — | | | free |
| 64 | PC7 | — | | | free |
| 65 | PC8 | `ALERT` | GPIO, EXTI8 | in | plate: the power body's `INA237` — 100 kΩ to ground, high = alarm |
| 66 | PC9 | — | | | free |
| 67 | PA8 | — | | | free |
| 68 | PA9 | `SCK2` | `SPI2_SCK` | out | SCH16T pin 21 |
| 69 | PA10 | — | | | free |
| 70 | PA11 | — | | | free (USB, unused) |
| 71 | PA12 | — | | | free (USB, unused) |
| 72 | PA13 | `SWDIO` | SWD | i/o | |
| 73 | VDDUSB | 3.3 V | | | tied, USB unused |
| 74 | VSS | | | | |
| 75 | VDD | 3.3 V | | | |
| 76 | PA14 | `SWCLK` | SWD | in | |
| 77 | PA15 | — | | | free |
| 78 | PC10 | `SCK3` | `SPI3_SCK` | out | strip: RM3100 `SCK` · plate: ADS127L14 pin 56 over `U8` |
| 79 | PC11 | `MISO3` | `SPI3_MISO` | in | strip: RM3100 `MISO` · plate: ADS127L14 pin 2 over `U9` |
| 80 | PC12 | `MOSI3` | `SPI3_MOSI` | out | strip: RM3100 `MOSI` · plate: ADS127L14 pin 1 over `U8` |
| 81 | PD0 | `CS_ADC` | GPIO | out | plate: ADS127L14 pin 55 over `U8` |
| 82 | PD1 | `CS_RM` | GPIO | out | strip: RM3100 `SSN` |
| 83 | PD2 | — | | | free |
| 84 | PD3 | — | | | free — the coil thermometer is an NTC on an ADC pin (`../gauss/HARDWARE.md`) |
| 85 | PD4 | `LED` | GPIO | out | the status LED, fitted — 1 kΩ from the 3.3 V, one 50 ms blink a minute while healthy, two on a fault (`../core/HARDWARE.md`) |
| 86 | PD5 | — | | | free |
| 87 | PD6 | — | | | free |
| 88 | PD7 | — | | | free |
| 89 | PB3 | `RXD` | `TIM2_CH2` capture | in | the same net as PB7 — the timebase captures the start edge of the card's frame |
| 90 | PB4 | — | | | free |
| 91 | PB5 | — | | | free |
| 92 | PB6 | `TXD` | `USART1_TX` / `TIM4_CH1` | out | the NodBus link — `U2` on the strip, the data body on the plate |
| 93 | PB7 | `RXD` | `USART1_RX` / `TIM4_CH2` | in | the pins switch USART → TIM4 for the ranging instant |
| 94 | BOOT0 | 10 kΩ to ground | |  | |
| 95 | PB8 | `SCL` | `I2C1_SCL` | i/o | plate: the power body's `INA237`, alone on this bus — 4.7 kΩ to 3.3 V |
| 96 | PB9 | `SDA` | `I2C1_SDA` | i/o | plate: 4.7 kΩ to 3.3 V |
| 97 | PE0 | — | | | free |
| 98 | VCAP | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % | | | |
| 99 | VSS | | | | |
| 100 | VDD | 3.3 V | | | |

**49 GPIO used, 30 free, `PH1` unconnected** (PA0–PA3 · PA8 · PA10–PA12 · PA15 · PB4 · PB5 · PB13 ·
PC4–PC7 · PC9 · PC13–PC15 · PD2 · PD3 · PD5–PD8 · PD11 · PE0 · PE6 · PE15).

### Timers

| timer | bits | kernel | pins | job |
|---|---|---|---|---|
| **TIM4** | 16 | 2²⁷ | CH1 → PB6, CH2 ← PB7 | the ranging turnaround: one-pulse, triggered by the capture on CH2, the return raised on CH1 after `CCR` ticks; CH2 captures both edges, so its second reading is the incoming pulse's width |
| **TIM2** | 32 | 2²⁷ | CH2 capture ← PB3 | the free-running timebase; the capture of the card's frame start places the round on the grid |
| **TIM1** | 16 | 2²⁷ | CH1 → PE9 | `EXT_CLK` for the ADXL355: PWM ÷128, **2²⁰ = 1.048576 MHz**, 50 % |
| **TIM3** | 16 | 2²⁷ ÷ 16 = 2²³ | CH4 → PB1 | `SYNC` for the ADXL355: `ARR` 65535 → **128 Hz** exactly, `CCR` 33 → a 3.9 µs pulse (≥ 4 `EXT_CLK` cycles) |
| **TIM15** | 16 | 2²⁷ ÷ 2 = 2²⁶ | CH1 → PE5 | the SCH16T's sync: `ARR` 65535 → **1024 Hz** exactly, `CCR` 8192 → a 122 µs pulse |
| **TIM8** | 16 | 2²⁷ | CH1 → PB10 | plate: `CLKIN` for the ADS127L14: `ARR` 7, `CCR` 4 → **2²⁴ = 16.777216 MHz**, 50 % |
| TIM5 · TIM12 · LPTIM1 · LPTIM2 | | | | free |
| TIM6 | 16 | 2²⁷ | — | the firmware's housekeeping tick (`FIRMWARE.md` §12) |
| TIM7 | 16 | | | free — a basic timer |

Every sensor clock is an integer division of the one 2²⁷ the card's clock makes, so the sample
instants sit on the grid by construction and the archive's differences need no resampling.

### Clock tree

| | |
|---|---|
| `OSC_IN` | 2²² = 4.194304 MHz, the arriving `CLK` straight onto the pin — a NOD carries no crystal |
| HSE | bypass |
| PLL1 | M 1 · N 64 · P 2 → VCO 2²⁸ = 268.435456 MHz, `P` 2²⁷ |
| SYSCLK, AHB, APB1/2, timer kernel | **2²⁷ = 134.217728 MHz**, no further division |
| the clock gone | the CSS puts the core on the HSI and the node mutes until the clock is back (`FIRMWARE.md` §4); the off sequence drops the clock the same way and the returning feed is the wake (`../core/PROTOCOL.md` §7) |

Every timer counts 2²⁷, the grid a card measures on, so a tick here and a tick on the card are the
same tick and a conversion to the 2²³ timebase is a shift of four bits.

### Analogue and reference

**Every filter inductor on this board is a π filter: 10 µF 1206 + 100 nF 0603 before it on the rail
and the same pair at the pins behind it** — the house rule (`../core/POWER.md`, *The filter parts*).

`VDDA` and `VREF+` on `L_VDDA`, the house 2.2 µH, 10 µF + 100 nF at the pins; `VREF−`
and `VSSA` to the ground plane at one point. On the plate the two `ID` inputs are read single-ended
against `VREF+`, and the 10 kΩ 1 % pull-up of each `ID` resistor hangs on `VREF+` itself, so the
reading is a ratio and the rail's tolerance drops out. The feed's voltage and current are the
power body's `INA237` on the plate, over I2C1, and the source end's on the strip — no divider on
either board. The processor's ADC measures only the two `ID` ratios and the coil NTC.

## Parts

| part | the strip | the plate | position |
|---|---|---|---|
| `STM32H523VET6`, LQFP100 | 1 | 1 | the processor |
| `ADXL355` | 1 | 1 | SPI1, the precise accelerometer |
| `SCH16T-K01` | 1 | 1 | SPI2, the second accelerometer and the gyroscope |
| RM3100 chipset — 13156 + 2× 13104 + 13101 | 1 set | — | SPI3, on its own board, by population |
| 33 kΩ thin-film 0.1 % · 120 Ω 1 %, Basic `C22787` | 1 · 6 | — | the RM3100's `REXT` · its coils' series resistors |
| NTC + switched divider | 1 | — | between the coils, with the RM3100 |
| `TMP117` or `STS35` | 1 | 1 | the thermometer, by population |
| `PS-4.5B` · `PSH-4.5B` | — | 1 · 2 | the geophones, upright and lying |
| `ADS127L14IRSHR` | — | 1 | their converter |
| `OPA2388IDR` | — | 2 | the front and the middle |
| 3.65 kΩ 0.1 % · 100 nF C0G 1206 | — | 3 · 3 | `R_F` · `C_F` |
| `BAV99` | — | 3 | across each coil |
| 100 Ω 1 % · 16 kΩ 1 % · 27 Ω 1 % | — | 3 · 3 · 6 | +IN and the test · the converter's inputs |
| `REF3425IDBVR` | — | 1 | the 2.5 V |
| `SN74AXC4T245PWR` | — | 3 | the levels |
| `BMI-S-205-F` and `BMI-S-205-C` | — | 1 | the can over the front |
| `LM5017MRX/NOPB` | 1 | — | the feed's converter |
| `LPD8035V-333MRC` | 1 | — | its winding |
| `DFLS1150-7` · `BAT54WS` | 1 · 1 | — | its rectifier · its `VCC` |
| 200 kΩ · 150 kΩ · 47 kΩ · 8.2 kΩ · 6.8 kΩ · 1 kΩ, 1 % | 1 each | — | its settings |
| 1 nF C0G · 100 nF 50 V | 1 each | — | its ripple · `FB` |
| 10 nF | 1 | 1 | its `BST` · the 5.0 V regulator's `BYPASS` |
| `5.0SMDJ54A` · `5.0SMDJ12A` | 2 · 1 | — | across the feed · across the 10 V |
| 2.2 µF 100 V X7R 1210 · 100 nF 100 V X7R 0805 | 3 · 1 | — | the feed's bulk |
| `ISO1450BDWR` | 3 | — | the line |
| `SN6505BDBVR` + `750313734` + 2× `MBR0520LT1G` | 1 set | — | the line side's supply |
| 10 Ω 2512 pulse-withstanding · `SM712` · 80.6 Ω 1 % 1206 · 10 Ω 1 % 1206 | 6 · 3 · 3 · 6 | — | the pairs |
| `TPS629206` | 1 | 2 | 3.3 V · 5.4 V |
| 680 kΩ · 150 kΩ · 9.1 kΩ, 1 % | 1 each | 1 each | the 3.3 V buck |
| 120 kΩ · 15 kΩ · 9.1 kΩ, 1 % | — | 1 each | the 5.4 V buck |
| `LP2985A-50DBVR` · `TPS7A2018PDBVR` | — | 1 each | 5.0 V · 1.8 V |
| `GZ2012D601TF` (`C1017`) | — | 2 | the converter's two 1.8 V supplies |
| 2.2 µH `WPN252012H2R2MT` (`C98350`) | 8 | 8 | the bucks' inductors and the branches |
| 10 µF 50 V 1206 | 22 | 24 | the rails, each inductor before and behind |
| 2.2 µF X7R 0805 | — | 5 | the converter's pins |
| 1 µF 50 V 0805 | 10 | 10 | `VCAP` 4 · the sensors' regulators and `V3P3` 4 · the supplies 2 |
| 47 µF 50 V hybrid polymer | — | 1 | the 12 V input |
| 100 nF | one a supply pin | one a supply pin | and beside each 10 µF |
| 33 Ω | one a SPI line | one a SPI line and one a clock | |
| 10 kΩ 1 % | — | 2 | the `ID` pull-ups to `VREF+` |
| 10 kΩ | 2 | 3 | `EXTRESN` · BOOT0 · the plate's `LINE_EN` |
| 4.7 kΩ | 2 | 6 | the thermometer's I3C1 · the plate's I2C1, `CS_ADC` and `ERROR` |
| 100 kΩ | 2 | 12 | `PG` · `DE` · the plate's `PG`, `SD`, `ALERT` and the converter's eight |
| 1 kΩ + LED | 1 | 1 | the status LED on PD4 |
| 1 kΩ · 100 pF C0G | — | 1 · 1 | `FSYNC` at the processor |
| `BX2.54-2x6NA` · `BX2.54-2x4NA` | — | 1 each | `NB IN` · `PWR IN` |
| `DGPS2.5R-5.0`, two-pole | — | 2 | `12V` |
