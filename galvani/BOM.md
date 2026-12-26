<div align="center">

# Galvani: the bill of materials

**The parts of every Galvani block, with their order codes.**

↑ [Galvani](README.md) · [NIC-Heimdall](../README.md)

</div>

---

## How to read a table

**An order code beside a part is the cheaper of the maker's packings at JLCPCB** (10 Nov 2026): the
`LT3748` in tubes, $5.44 against $10.53 on a reel; the `LT8316` on a reel, $4.92 against $7.81.

Every row carries a **how** column, and it says what a builder is allowed to change.

| how | meaning |
|---|---|
| **code** | **order this part.** It was chosen against a datasheet figure and a substitute has to be re-derived — controllers, FETs, windings, rectifiers, tubes, transils, isolators, connectors |
| **value** | **the number is the design.** The body is free, the value and the rating are not — a shunt, a feedback divider, an `ID` resistor |
| **class** | **take what you can get.** Package, voltage and dielectric are given; the manufacturer is not. Order a name you trust — Murata, Samsung, Panasonic, Yageo, KEMET — and stock is the only criterion |

**Derating is part of the class, not a preference.** A ceramic at its rated voltage has lost most
of its value to DC bias, so a rail's capacitor is rated at least 1.75× the rail and a node behind
a transil is rated at the clamp, never at the rail. **Every board that meets a cable is a 2 oz stack
on both layers**; the two optical boards are 1 oz.

**Every board is one drawing and the tables follow its blocks**, in the order the current flows.
Three blocks are the same on every board that carries them and are written once, here; a board's
own table names them by their block name.

---

## The common blocks

### Block T · the telemetry front — every power board

| ref | part / value | how | note |
|---|---|---|---|
| U_T | **`INA237`** | code | `ADCRANGE` = 1, ±40.96 mV; conversion 4.12 ms × 128 averages; `APOL` = 1. `A1` to ground on the board, `A0` from the isolator's channel A — 0x40 / 0x41 by the socket's `A_SEL` |
| U_I | **`ISO1642`**, DW-16 | code | the I²C both ways, `A_SEL` down on channel A, `ALERT` up on channel B; side 1 on the host's 3.3 V, side 2 on block S |
| R_SHUNT | **1210 metal-element sense resistor, 1 %, ≤ 75 ppm/°C, 0.5 W** — the value is the board's | value | Kelvin-connected to `IN+`/`IN−`; low-side, in the − pole |
| R_F1, R_F2 · C_F | **2× 82 Ω 0603 · 100 nF 50 V X7R 0603** | class | the shunt input filter, the sheet's Figure 8-1 — 16 µs; 0.18 % gain error, calibrated out |
| R_VT · R_VB | **the `VBUS` divider — top leg the board's, bottom 100 kΩ 1 % 0603**; none on 12 V and 24 V | value | 100 kΩ 1206 (Basic `C17900`) on 48 V; 3× 1 MΩ 1206 (Basic `C17927`) in series on 300 V. The pin's own 1 MΩ in parallel makes the bottom 90.9 kΩ ±2 %, one calibration at commissioning |
| C_VBUS | **10 nF 50 V X7R 0603**, `VBUS` to `GND` | class | the low-pass that keeps a strike's front off the pin — 0.48 ms on 48 V, 0.88 ms on 300 V |
| R_PU1 … R_PU3 | **3× 4.7 kΩ 0603**, Basic | value | from `SDA2`, `SCL2` and the `INA237`'s `ALERT` to the island's 3.3 V: the isolator's far side and `ALERT` are open drains, and nothing else on the island pulls them up |
| C_T1 … C_T3 | **100 nF 50 V X7R 0603** at `VS`, at `VCC1` and at `VCC2` | class | |

### Block S · the measuring-side island — every power board and every copper communication board

| ref | part / value | how | note |
|---|---|---|---|
| U_S | **`SN6505B`** | code | push-pull driver, its own 420 kHz oscillator. `EN` tied to the 3.3 V on a power board — always on; on a communication board `EN` is `LINE_EN` |
| T_S | **`750313734`** | code | Würth, 1:1.1 centre-tap, **5 kV** — the one island winding in the family |
| D_S1, D_S2 | **`PMEG10020ELR`** ×2 on a power board · **`MBR0520LT1G`** ×2 (`C23848`) on a communication board | code | the centre-tapped secondary's rectifier. The line side draws ~100 mA and its `ISO1450` wants 3.0 V: the 20 V part drops 0.30 V at that current and leaves 3.1 |
| C_S1 | **10 µF 50 V X5R 1206 + 100 nF 50 V X7R 0603** at `VCC` | class | basic parts |
| C_S2 | **10 µF 50 V X5R 1206 + 100 nF 50 V X7R 0603** on the isolated 3.3 V | class | no LDO: the raw rectified rail wanders a few hundred millivolts, 3.1 V at the least, and the isolators on it take 3.0–5.5 V |

### Block J · the power connector, and the switch

| ref | part / value | how | note |
|---|---|---|---|
| `PWR` | **`BX2.54-2x4NA`** | code | the power connector, 8 pins: `ENABLE` 1 · `GND` 2 · `ID` 3 · `SDA` 4 · `A_SEL` 5 · `SCL` 6 · `ALERT` 7 · `3.3 V` 8. The cable end is `FC-8P` |
| R_ID | **1 %, Basic or Preferred — the value is the board's** | value | to ground; read against the host's 10 kΩ |
| R_EN | **100 kΩ 0603** | value | on a source board from `EN`/`UVLO` to ground, `ENABLE` from the connector drives the pin; on `G-48-U` from `EN/UVLO` to the input — the board runs whenever the feed is there. **None on the 300 V unit boards**: the `LT8316`'s `EN/UVLO` stands 40 V at most and is tied to its `INTVCC` |

*The data connector on a communication board is `BX2.54-2x6NA`, 12 pins, cable end `FC-12P`; its
pins are `README.md`, *The connectors*.*

---

# `G-48-S` — power, source, 48 V

The battery-side feed cell: taps the 12 V wire on its own terminals, makes the 48 V for one run,
measures it, and holds the source end of the ladder.

```
  12 V off the wire ─▶ L_IN ─▶ LT3748 · Q1 ─▶ T1 ─▶ D1 ─▶ bulk ─▶ D2 ─▶ transils ─▶ chokes ─▶ ═══ 48 V
                                                                          2036-07-SM ─────────▶ ⏚ earth
       block T on the output · block S · block J: 3.3 V · ENABLE · I²C · ID
```

## 1 · The input — 12 V off the wire

| ref | part / value | how | note |
|---|---|---|---|
| `12V` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | Degson, 2 poles, 5 mm, PUSH-SNAP, 0.75–2.5 mm², 20 A, 400 V. **Input and tap, one node** — 2.5 A at the 11 V floor |
| TVS_IN | **`5.0SMDJ14A`** | code | across `12V`, ahead of `L_IN` — stands off 14 V, conducts from 15.6–17.2 V; with the board's fuse in the enclosure's fuse field it clears a reversed pack or a held overvoltage |
| L_IN | **1.5 µH**, shielded, `I_SAT` ≥ 8 A | value | with the bulk it is the filter that keeps the cell's triangle off the shared 12 V wire, ~20 dB at 41 kHz |
| C_IN | **2× hybrid polymer 47 µF 50 V** (Panasonic ZA `EEHZA1H470P`) **+ 2× 10 µF 50 V X5R 1206** | class | the hybrids carry the 3.2 A rms and their ESR damps the filter's peak to ~0.8 Ω against the cell's −4.3 Ω |

## 2 · The cell — `LT3748` + an external FET

| ref | part / value | how | note |
|---|---|---|---|
| U1 | **`LT3748`**, MSOP-16 with four leads removed — `LT3748EMS#PBF` (`C117158`) | code | no-opto flyback controller, boundary mode, no burst — so the board asks a minimum load of 0.82 W |
| Q1 | **`ISC165N15NM6`** | code | 150 V; 26 V on the plateau, 81 V at the leakage clamp's worst corner |
| T1 | **`750310988`** | code | 1:4.42 · `L_PRI` 14 µH ±10 % · `I_SAT` 15 A min · leakage 200 nH · 1500 V AC · SMD 32.3 × 27.0 × 13.7 mm |
| R_SENSE | **9 mΩ, 2512, 3 W** (`C49164690`) | value | 0.9 W peak dissipation. `I_pk` 10.0 A at the guaranteed 90 mV, the 110 mV corner 12.2 A — 81 % of the winding's saturation |
| R_GATE | **10 Ω 0603** | class | |
| R_C, C_C | **24 kΩ + 4.7 nF X7R ∥ 100 pF C0G, 0603** | class | the sheet's compensation |
| C_SS | **100 nF 50 V X7R 0603** | class | 0.05 V/ms at `V_C` |
| R_REF | **5.6 kΩ 1 % + a 1 kΩ trimmer `3314J-1-102E`** (`C23189` · `C124640`) | value | 5.6–6.6 kΩ, set on the bench to the output's target (`HARDWARE.md`, *Setting the output*); the part is trimmed at 6.04 kΩ |
| R_FB | **56 kΩ 1 %**, Basic | value | `R_REF · N_PS · [(V_OUT + V_F) + V_TC] / V_BG` at `N_PS` 1/4.42, `V_F` 0.7 V → **48 V**, set by the trimmer; ~200 µA through it |
| R_TC | **240 kΩ 1 %**, Preferred | value | `R_FB / N_PS` |
| R_CL | **5× 1 kΩ 1206, 1 %, in series**, Basic `C4410` | value | the leakage clamp: 51 V, 0.52 W rated, 0.75 W at the corner, ≤ 0.15 W a part |
| C_CL | **2.2 µF 100 V X7R 1210** | class | |
| D_CL | **`V5N22-M3`** | code | the clamp's Schottky, the drain to `C_CL` |
| C_VIN · C_VCC | **10 µF 50 V X5R 1206 · 4.7 µF 50 V X7R 1206** | class | at `V_IN` and `INTVCC` |

## 3 · The rectifier and the output

| ref | part / value | how | note |
|---|---|---|---|
| D1 | **`V5N22-M3`** | code | 200 V / 5 A Schottky at 0.5 A; `PIV` 114 V |
| C_OUT | **6× 2.2 µF 100 V X7R 1210** | class | ~7 µF at 48 V, ripple ~4 % |
| D2 | **`US3M`** | code | the blocking diode between the bulk and the transil: 1000 V / 3 A, and `I_FSM` 100 A for the bulk emptying into a fired tube |

## 4 · The ladder — source end

| ref | part / value | how | note |
|---|---|---|---|
| GDT1 | **`2036-07-SM`** | code | three electrodes, the centre to the common earthing point; 60 V minimum sparkover, 52 V holdover — quenches itself on 48 V |
| TVS1, TVS2 | **`5.0SMDJ54A`** ×2 | code | in parallel across the pair, clamp ~87 V; one reel, symmetric traces |
| L1, L2 | **22 µH**, surge-rated **5 A** | value | between the tube and the clamp |
| `FEED OUT` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | the feed out, two pairs — one pole to a net |
| `⏚` | the earth stud: M4 plated hole, pad ≥ 10 mm both layers; screw · washer · board · washer · ring lug · washer · spring washer · nut, brass; 2.5 mm² strap with a 4 mm crimped ring lug | — | bolted at a station; the hole empty at a remote site |

## 5 · Telemetry, island, connector

**Block T on the output**: `R_SHUNT` **50 mΩ**, `R_VT` **100 kΩ 1206**, `R_VB` 100 kΩ. **Block S.**
**Block J**: `R_ID` **15.0 kΩ**, 0.60; `R_EN` to ground, `ENABLE` drives `EN/UVLO`.

---

# `G-300-S` — power, source, 300 V

Same cell, same controller, same FET; the winding, the shunt, the rectifier and the codes are the
300 V ones, and the leak watch is added. ~47 W delivered, 52 W in — one number at a station and
at a remote site; the shunt allows ~63 W and block T's threshold holds the 47.

## 1 · The input

As `G-48-S`: **`DGPS2.5R-5.0`** ×2, `TVS_IN` **`5.0SMDJ14A`**, `L_IN` 1.5 µH; **`C_IN` 3× hybrid 47
µF 50 V + 2× 10 µF 50 V 1206** — three, because the ripple is 4.0 A rms. The tap is 4.8 A at the 11
V floor.

## 2 · The cell

| ref | part / value | how | note |
|---|---|---|---|
| U1 · Q1 | **`LT3748`** (`LT3748EMS#PBF`, `C117158`) · **`ISC165N15NM6`** | code | 45 V on the plateau, 134 V at the clamp's corner |
| T1 | **`750310349`** | code | 1:10 · `L_PRI` 5 µH ±10 % · `I_SAT` 25 A typ, `I_R` 18 A thermal · EE35/18/10, wire leads. **1000 V AC insulation, under the family's 1.5 kV floor — accepted for the concept; a production run orders a custom-insulated winding** |
| R_SENSE | **2× 11 mΩ 1206, 1 W, in parallel** — 5.5 mΩ (`C5120925`) | value | the largest the winding rule allows: 4.41 µH needed against 4.5 µH at −10 %. `I_pk` 16.4 A at 90 mV; the 110 mV corner 20.0 A, 80 % of the 25 A saturation. 0.8 W peak at the declared ~47 W, 0.2 W on average |
| R_GATE · R_C, C_C · C_SS · C_VIN, C_VCC | as `G-48-S` | class | |
| R_REF · R_FB · R_TC | **5.6 kΩ + 1 kΩ trimmer · 150 kΩ · 1.5 MΩ**, 1 % | value | at `N_PS` 1/10, `V_F` 1.0 V → **300 V**, set by the trimmer |
| R_CL | **4× 1 kΩ 2512, 1 W, in series** (`C54315`) | value | 81 V, 1.65 W rated, 3.3 W at the corner |
| C_CL | **100 nF 1 kV X7R 1812** | class | |
| D_CL | **`V5N22-M3`** | code | |

## 3 · The rectifier and the output

| ref | part / value | how | note |
|---|---|---|---|
| D1 | **`US3M`** | code | 435–450 V reverse; 1000 V / 3 A ultrafast |
| C_OUT | **4× 100 nF 1 kV X7R 1812** | class | ~0.28 µF at 300 V, ripple ~1.5 % |
| D2 | **`US3M`** | code | the blocking diode, 1000 V against the ~350 V the tube's 650 V let-through stands over the bulk; `I_FSM` 100 A against the bulk's ~29 A discharge into a fired tube |

## 4 · The ladder — source end

| ref | part / value | how | note |
|---|---|---|---|
| GDT1 | **`2036-30-SM`** | code | 300 V ±20 %, 240 V minimum against 150 V a gap; holdover 135 V — **does not quench on 300 V**: the current limit holds the arc, `ENABLE` ends it |
| TVS1, TVS2 | **`5.0SMDJ350A`** ×2 | code | clamp ~565 V |
| L1, L2 | **22 µH**, surge-rated **5 A**, rated for 650 V across | value | |
| `FEED OUT` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | 300 V out |
| `⏚` | the earth stud and strap | — | as `G-48-S` |

## 5 · Telemetry, island, connector — and the leak watch

**Block T on the output**: `R_SHUNT` **200 mΩ**, `R_VT` **3× 1 MΩ 1206 in series**, `R_VB` 100 kΩ.
**Block S.** **Block J**: `R_ID` **18 kΩ**, 0.65.

| ref | part / value | how | note |
|---|---|---|---|
| U_L | **`INA237`**, the second | code | `A1` to `VS`, `A0` from `A_SEL` → 0x44 / 0x45; `VBUS` only, shunt inputs tied, `ALERT` unwired — the host polls it |
| R_A | **9× 1 MΩ 1206, 1 %, in series**, Basic `C17927` | value | + to the tube's centre, 9 MΩ; 16 V a part at the rail, 72 V at a gap's sparkover |
| R_B | **8× 1 MΩ 1206, 1 %, in series**, Basic `C17927` | value | the centre to `VBUS`, 8 MΩ; with the pin's 1 MΩ the lower leg equals `R_A` and the centre sits at half the feed |
| C_L | **10 nF 50 V X7R 0603**, `VBUS` to `GND` | class | τ ≈ 9 ms |
| C_L2 | **100 nF 50 V X7R 0603** at `VS` | class | |

---

# `G-48-U` — power, unit, 48 V

The far end of a 48 V run. **A pressure board — solid parts only.** Takes the feed, makes 12 V
and nothing lower, hands it out on its two terminals, passes the feed on to the next unit. No buck.

## 1 · The input — 48 V off the cable

| ref | part / value | how | note |
|---|---|---|---|
| `FEED IN` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | the feed in and on, straight through — the chain |
| TVS1, TVS2 | **`5.0SMDJ54A`** ×2 | code | clamp ~87 V — the whole ladder on this board; no tube, no chokes, no footprint for either |
| C_BULK | **3× 2.2 µF 100 V X7R 1210** | class | ~3.6 µF at 48 V; the run damps itself |

## 2 · The cell

| ref | part / value | how | note |
|---|---|---|---|
| U1 · Q1 | **`LT3748`** (`LT3748EMS#PBF`, `C117158`) · **`ISC165N15NM6`** | code | 82 V on the plateau, 129 V at the clamp's corner, 147 V with a surge residue on the bulk |
| T1 | **`750311607`** | code | 2.5 : 1 : 0.83, `N3` (pins 5–6) for the gate · `L_PRI` 14 µH · `I_SAT` 9.5 A · 1500 V AC · 29.1 × 23.1 × 11.4 mm |
| R_SENSE | **15 mΩ, 2512, 1 W** | value | the largest the winding rule allows: 12.5 µH needed against 12.6 µH at −10 %. `I_pk` 6.0 A at 90 mV, 3.0 A at the declared 24 W; the corner 7.33 A, 77 % of saturation, 0.81 W peak |
| R_REF · R_FB · R_TC | **5.6 kΩ + 1 kΩ trimmer · 160 kΩ · 62 kΩ**, 1 %, Preferred | value | at `N_PS` 2.5, `V_F` 0.75 V → **12 V**, set by the trimmer; 199 µA through `R_FB` against the sheet's ~200 |
| R_C, C_C · C_SS · R_GATE | as `G-48-S` | class | |
| C_VIN · C_VCC | **2.2 µF 100 V X7R 1210 · 4.7 µF 50 V X7R 1206** | class | `C_VCC` holds `INTVCC`, fed from `N3` |
| R_AUX · D_AUX | **68 Ω 1 % 0603 · `BAV20W-7-F`** | value / code | `N3` → `R_AUX` → `D_AUX` → `INTVCC`, as in the `LT3748` sheet's Figure 25: the gate at ~9 V off the winding, ~60 mW, not ~0.32 W off 48 V; `N3` phased like the secondary, pin 5 (the dot) to ground with the primary's dot on `V_IN`; 26 V of reverse stress against the diode's 150 V |
| R_CL | **2× 750 Ω 2512, 2 W, in series** (`C7038817`) | value | 58 V, 2.2 W rated, 4.2 W at the corner — a fault, until the `INA237` trips the source |
| C_CL | **2.2 µF 100 V X7R 1210** | class | |
| D_CL | **`V5N22-M3`** | code | |

## 3 · The rectifier and the output

| ref | part / value | how | note |
|---|---|---|---|
| D1 | **`V10P10-M3`** | code | 100 V / 10 A; `PIV` 32 V, 2.0 A average, 7.5 A secondary peak at the rated point, 18.3 A at the shunt's 110 mV corner — a fault, carried by its surge rating until the source trips |
| C_OUT | **8× 10 µF 50 V X5R 1206** | class | ceramic only — 2.6 A rms shared eight ways |
| TVS3 | **`5.0SMDJ12A`** | code | on the 12 V output: breakdown 13.3–14.7 V; should the load fall below the cell's minimum and the rail rise, it holds it under the 17 V of the smallest buck behind it |
| `12V` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | the 12 V out — the unit's rails, and the tap an arm's `G-12-S` takes at ≤ 0.5 A |

## 4 · Telemetry, island, connector

**Block T on the input**: `R_SHUNT` **50 mΩ**, `R_VT` **100 kΩ 1206**, `R_VB` 100 kΩ — all ceramic
and solid, so the block is pressure-fit as it stands. **Block S**, ceramic. **Block J**: `R_ID`
**24 kΩ**, 0.70; `R_EN` to the input.

---

# `G-300-U-6` · `G-300-U-40` — power, unit, 300 V

**Two boards, one drawing, and what splits them is the enclosure.** `G-300-U-6` is a pressure board,
`G-300-U-40` is land only. `LT8316` + `FCD260N65S3` on both; the winding, `R_SNS`, `IREG/SS`,
`R_FB2`, the clamp's resistors, the bank, the output's capacitors and `R_ID` differ. `G-300-U-6` is
laid out on 30 × 90 mm with parts on both faces (`HARDWARE.md`).

## 1 · The input — 300 V off the cable

| ref | part / value | how | note |
|---|---|---|---|
| `FEED IN` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | straight through |
| TVS1, TVS2 | **`5.0SMDJ350A`** ×2 | code | clamp ~565 V — the whole ladder; no tube, no chokes |
| C_BANK, `G-300-U-6` | **5× 1 µF 500 V X7R 2220** | class | ~2 µF at 300 V — pressure, ceramic |
| C_BANK, `G-300-U-40` | **4× 1 µF 630 V polypropylene film, 15 mm pitch + 100 nF 1 kV X7R 1812** | class | land only; a pressure build takes the ceramic bank and recalculates |

## 2 · The cell

| ref | part / value | how | note |
|---|---|---|---|
| U1 | **`LT8316`** — `LT8316EFE#TRPBF` (`C673737`) | code | 16–560 V in, quasi-resonant boundary mode, 140 kHz clamp, burst to 3.5 kHz |
| Q1 | **`FCD260N65S3`**, D-PAK | code | 650 V; 402 V of it on `-40`'s plateau, 501 V on its clamp; 472 V on `-6`, 550 V on its clamp |
| T1, `G-300-U-40` | **`11328-T078`** | code | Sumida PQ2620, 8:1:1, `N_TS` 1, 670 µH, 3.0 A, reinforced 3 kV, 31 × 28.5 × 23.5 mm, pins |
| T1, `G-300-U-6` | **`11338-T195`** | code | Sumida CEEH178, 14:1:1.7, 1000 µH ±10 %, 0.9 A, leakage 34 µH max, basic 3 kV, 24.5 × 18 × 9 mm over the leads, SMD |
| R_SNS | **56 mΩ** on `-40` (`C705559`) · **120 mΩ** on `-6` (`C24435`), 1206, 1 % | value | `-40`: `I_pk` 1.61 A at 90 mV · `-6`: what the sampling floor allows at the part's 850 ns, 0.33 A at full load |
| R_IREG | **75 kΩ** on `-40` (4.29 A) · **15 kΩ** on `-6` (0.70 A), 1 % | value | the output-current regulation point, `2.5 MΩ · I_OUT · R_SNS / N_PS` |
| R_FB1 · R_FB2 · R_TC, `G-300-U-40` | **4.7 kΩ + 1 kΩ trimmer · 47 kΩ · 130 kΩ**, 1 % | value | `N_TS` 1, `V_F` 0.3 V, the diode's TC −1.5 mV/°C; `R_TC` from TC to FB |
| R_FB1 · R_FB2 · R_TC, `G-300-U-6` | **4.7 kΩ + 1 kΩ trimmer · 82 kΩ · 130 kΩ**, 1 % | value | `N_TS` 1.7 — 12.0 V out, set by the trimmer; `BIAS` 20.9 V |
| D_BIAS · C_BIAS | **`PMEG10020ELR` · 4.7 µF 50 V X7R 1206** | code / class | `BIAS` off the tertiary, 12.3 V, inside the 10–30 V window |
| C_INTVCC | **4.7 µF 50 V X7R 1206** | class | `EN/UVLO` tied to it |
| R_VC · C_VC | **20 kΩ · 100 nF 50 V X7R 0603**, in series, `VC` to ground | class | the compensation, the sheet's own 12 V circuit |
| C_DCM · R_DCM | **47 pF 200 V C0G · 10 kΩ 0603**, in series, the third winding to `DCM` | class | the end of the flyback; the sheet allows 10–100 pF |
| `SMODE` | to ground | — | the standby mode is not used |
| R_GATE | **10 Ω 0603** | class | |
| D_CL · C_CL | **`US3M` · 100 nF 1 kV X7R 1812** | code / class | the RCD clamp, on both boards |
| R_CL, `G-300-U-40` | **2× 18 kΩ 2512, 1 W, in series** (`C877783`) | value | 201 V above the input, 1.1 W at 47 W in, 1.55 W at the 110 mV corner — the winding's 8 µH of leakage |
| R_CL, `G-300-U-6` | **2× 39 kΩ 2512, 1 W, in series** (`C5713379`) | value | 250 V above the input, 0.81 W — the winding's 34 µH of leakage |

## 3 · The rectifier and the output

| ref | part / value | how | note |
|---|---|---|---|
| D1, `G-300-U-40` | **`V10P10-M3`** | code | 100 V / 10 A; `PIV` 50 V, 3.33 A average at the declared 40 W — more than half of the board's loss |
| D1, `G-300-U-6` | **`V10P10-M3`** | code | 100 V / 10 A; `PIV` 33 V, 0.5 A, 4.6 A peak |
| C_OUT, `G-300-U-6` | **8× 10 µF 50 V X5R 1206** | class | ceramic |
| C_OUT, `G-300-U-40` | **2× hybrid polymer 47 µF 50 V + 2× 10 µF 50 V X5R 1206** | class | land |
| TVS3 | **`5.0SMDJ12A`** | code | on the 12 V output, both boards — as on `G-48-U` |
| `12V` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | 12 V out — 3.33 A on `-40` |

## 4 · Telemetry, island, connector

**Block T on the input**: `R_SHUNT` **200 mΩ**, `R_VT` **3× 1 MΩ 1206**, `R_VB` 100 kΩ. **Block S**
(ceramic on `-6`). **Block J**: `R_ID` **30 kΩ** (0.75) on `-6`, **39 kΩ** (0.80) on `-40`; no
`R_EN`.

---

# `G-12-S` — the isolated 12 V, source

The 12 V across a barrier for a bought ModBus device a few metres out: unregulated, follows the
pack, 0.4 A. No unit-end partner.

## 1 · The input

| ref | part / value | how | note |
|---|---|---|---|
| `12V` | **`DGPS2.5R-5.0`** ×2 | `10060008518` | input and tap; 0.5 A in |
| TVS_IN | **`5.0SMDJ14A`** | code | across `12V`, ahead of `L_IN` — stands off 14 V, conducts from 15.6–17.2 V; with the board's fuse in the enclosure's fuse field it clears a reversed pack or a held overvoltage |
| L_IN | **`WPN252012H2R2MT`**, 2.2 µH | code | the house filter inductor, into `C_IN` |
| C_IN | **2× 10 µF 50 V X5R 1206 + 100 nF 50 V X7R 0603** at `VCC` | class | |

## 2 · The converter

| ref | part / value | how | note |
|---|---|---|---|
| U1 | **`SN6507`** | code | push-pull, 3–36 V in, 0.5 A; `ENABLE` on its `EN` |
| R_LIM | **33 kΩ 1 %** | value | ~0.74 A — above the switches' 0.5 A on purpose; the overload is block T's, not the OCP's |
| C_SS | **2.2 µF 16 V X7R 0805** | class | `SS/ILIM` to ground beside `R_LIM`: the sheet asks for both, 50 nF to 5 µF and more than a tenth of `C_OUT` |
| R_CLK | **7.5 kΩ 1 %** | value | ~1.32 MHz typical, ≥ 1.12 MHz — the winding's 7.5 Vµs asks ≥ 1.0 MHz at the lowest rate at 15 V |
| T1 | **`750319691`** | code | Würth, N 1.13, 7.5 Vµs, 2.5 kV, 8.5 × 12.9 × 5.2 mm |
| D1, D2 | **`PMEG10020ELR`** ×2 | code | `V_R` 51 V needed, 100 V fitted |
| C_OUT | **2× 10 µF 50 V X5R 1206 + 100 nF** | class | on the ~12 V |

## 3 · The ladder and the output

| ref | part / value | how | note |
|---|---|---|---|
| TVS1, TVS2 | **`5.0SMDJ18A`** ×2 | code | 18 V clears the 16.2 V full-pack light-load corner |
| L1, L2 | **22 µH**, surge-rated **5 A** | value | |
| GDT1 | **`2036-07-SM`** | code | to the common earthing point — strapped at a station, the strap unconnected at a remote site |
| `FEED OUT` | **`DGPS2.5R-5.0`** ×4 | `10060008518` | eight poles — four positions, 4× + and 4× −, the star of four sensor cables |
| `⏚` | the earth stud and strap | — | as `G-48-S` |

## 4 · Telemetry, island, connector

**Block T on the isolated output**: `R_SHUNT` **50 mΩ**, `VBUS` straight to the pin, no divider.
**Block S.** **Block J**: `R_ID` **56 kΩ**, 0.85; `R_EN` to ground.

---

# `G-24-S` — power, source, 24 V, switched

A switched 24 V across a barrier for a load that is not a sensor (a pump), on the host's dedicated
power socket; ~29 W; `ENABLE` is the switch and the board stands off between runs.

## 1 · The input

As `G-48-S`: **`DGPS2.5R-5.0`** ×2, `TVS_IN` **`5.0SMDJ14A`**, `L_IN` 1.5 µH, **`C_IN` 2× hybrid 47
µF 50 V + 2× 10 µF 50 V 1206**; ~3 A while the load runs.

## 2 · The cell

| ref | part / value | how | note |
|---|---|---|---|
| U1 · Q1 | **`LT3748`** (`LT3748EMS#PBF`, `C117158`) · **`ISC165N15NM6`** | code | `EN/UVLO` from `ENABLE`, `R_EN` to ground — the switch |
| T1 | **`750311592`** | code | 1:1:0.44 — the third winding open · `L_PRI` 8 µH ±10 % · `I_SAT` 18 A typ · leakage 0.4 µH max · 1500 V AC · SMD 32.3 × 27.0 × 13.7 mm |
| R_SENSE | **10 mΩ, 2512, 1 W** | value | `I_pk` 9.0 A at 90 mV, ~29 W at 24 V, 112 kHz at full load |
| R_REF · R_FB · R_TC | **5.6 kΩ + 1 kΩ trimmer · 120 kΩ · 120 kΩ**, 1 %, Basic | value | at `N_PS` 1, `V_F` 0.5 V → **24 V**, set by the trimmer |
| R_GATE · R_C, C_C · C_SS · C_VIN, C_VCC | as `G-48-S` | class | |
| R_CL | **4× 750 Ω 2512, 2 W, in series** (`C7038817`) | value | 87 V, 2.5 W rated, 3.9 W at the corner — the winding's 0.4 µH of leakage |
| C_CL · D_CL | **100 nF 1 kV X7R 1812** · **`V5N22-M3`** | class / code | |

## 3 · The rectifier and the output

| ref | part / value | how | note |
|---|---|---|---|
| D1 | **`V10P10-M3`** | code | `PIV` 39 V at 1.2 A |
| C_OUT | **4× 2.2 µF 100 V X7R 1210** | class | the 100 V part, 2.2× over the 45 V clamp |
| D2 | **`US3M`** | code | the blocking diode, ~1.3 W at the full 1.2 A |

## 4 · The ladder and the output

| ref | part / value | how | note |
|---|---|---|---|
| GDT1 | **`2036-07-SM`** | code | quenches on 24 V as on 48 |
| TVS1, TVS2 | **`5.0SMDJ28A`** ×2 | code | 28 V is 1.17× the rail, clamp ~45 V |
| L1, L2 | **22 µH**, surge-rated **5 A** | value | |
| `FEED OUT` | **`DGPS2.5R-5.0`** | `10060008518` | one two-pole block, the load's 2-core |
| `⏚` | the earth stud and strap | — | as `G-48-S` |

## 5 · Telemetry, island, connector

**Block T on the output**: `R_SHUNT` **20 mΩ**, `VBUS` straight to the pin. **Block S.** **Block
J**: `R_ID` **4.3 kΩ**, 0.30; `R_EN` to ground — the switch.

---

# `G-I-N-025` — communication, 485 on copper, NodBus

Both ends of a run, one board: data full duplex, the echo receiver, the clock or the PPS on
channel B. No terminal for 12 V, no buck: 3.3 V from the host over the data connector.

## 1 · The connector and the island

| ref | part / value | how | note |
|---|---|---|---|
| `DATA` | **`BX2.54-2x6NA`** | code | the data connector, 12 pins; cable end `FC-12P` |
| R_ID | **6.8 kΩ 1 %** | value | 0.40 |
| R_LE | **100 kΩ 0603** | value | `LINE_EN` pull-down at the `SN6505B`'s `EN`; at a unit end pulled to run |
| block S | `SN6505B` · `750313734` · 2× `MBR0520LT1G` · the capacitors | — | `EN` = `LINE_EN`; ~100 mA of isolated 3.3 V at a source end |

## 2 · The line side

| ref | part / value | how | note |
|---|---|---|---|
| U2, U3 | **`ISO1450`** ×2 | code | U2 on the `TX` terminals: `D` on `TXD`, `DE` on `DE`, `RE#` to ground — its receiver reads the pair back while it drives, the echo on `RXD_ECHO`; U3 on the `RX` terminals, receive only: `R` on `RXD`, `RE#` to ground, `DE` to ground, its driver hard disabled |
| U4 | **`ISO1450`** | code | channel B, either way: `D` and `R` both on the `CLK/PPS` pin, `DE` and `RE#` both on `B_DIR` — `R` is at high impedance while the driver is on |
| C_D | **100 nF 50 V X7R 0603** ×6 | class | at each isolator's `VCC1` and `VCC2` |
| R_S1 … R_S6 | **6× 10 Ω, pulse-withstanding, 2512 anti-surge or MELF** | value | the cable side of the arrays, two per pair, on every board, always |
| R_S7 … R_S12 | **6× 10 Ω 1 % 1206**, Basic `C17903` | value | between the arrays and the `ISO1450`, two per pair: the array clamps at up to 30 V, the bus pins stand ±18 |
| TVS_P1 … TVS_P3 | **`SM712`** ×3 | code | across each pair |
| R_T1 … R_T3 · JP1 … JP3 | **3× 80.6 Ω 1 % 1206 · 3× 2-pin 2.54 mm header with a jumper** | value | one per pair, across the pair at its `SM712`: 80.6 + 2 × 10 is the ~100 Ω the UTP wants. **Jumpered where a pair ends at a receiver**: at the source end JP2 alone, on the `RX` terminals; on the last unit of a segment all three; on a board between none |
| GDT1 … GDT3 | **`2036-07-SM`** ×3 | code | one per pair; the footprints on every board, the tubes and the strap fitted at the source end only |
| `LINE CU` | **`DGPS2.5R-5.0`** ×4, 8 poles | `10060008518` | the four pairs, one pole to a net; a chained run twisted into the pole it shares |
| `⏚` | the earth stud and strap | — | as `G-48-S` |

---

# `G-I-M-005` — communication, 485 on copper, ModBus

`G-I-N-025` stripped to one transceiver on one pair, half duplex; the arm's 12 V is on `G-12-S`
beside it.

| ref | part / value | how | note |
|---|---|---|---|
| `DATA` · R_ID · R_LE | **`BX2.54-2x6NA`** · **8.2 kΩ** (0.45) · 100 kΩ | code / value | `B_DIR` lands on nothing |
| block S | as `G-I-N-025` | — | |
| U2 | **`ISO1450`** | code | `A`/`B`, `DE` from the host frame by frame |
| C_D | **100 nF** ×2 | class | |
| R_S1, R_S2 · TVS_P1 · R_S3, R_S4 | **2× 10 Ω, pulse-withstanding · `SM712` · 2× 10 Ω 1 % 1206**, Basic `C17903` | value / code | from the cable to the `ISO1450` in this order |
| R_T1 · JP1 | **80.6 Ω 1 % 1206 · a 2-pin header with a jumper** | value | across the pair at its `SM712`; the jumper stays open on an arm at 19 200 Bd, to its 50 m cap, and closes only for a faster one (`README.md`); the far end is the sensor's own |
| GDT1 | **`2036-07-SM`** | code | fitted — strapped at a station, the strap unconnected at a remote site |
| `LINE CU` | **`DGPS2.5R-5.0`** ×4, 8 poles | `10060008518` | four positions, 4× `A` and 4× `B` |
| `⏚` | the earth stud and strap | — | as `G-48-S` |

---

# `G-O-10-10` — communication, glass, 10 Mb/s

No barrier, no ladder, no island, no buck — the fibre isolates by construction. 1 oz stack.

| ref | part / value | how | note |
|---|---|---|---|
| `DATA` · R_ID | **`BX2.54-2x6NA`** · **10.0 kΩ** (0.50) | code / value | `LINE_EN` not populated |
| M1, M2 | **`OPT10-31103STR`** (duplex SC) or **`-PTR`** (FC pigtail) ×2 | code | 1310 nm, 10 km, 0–10 Mb/s, TTL, 3.3 V, industrial — **the grade letter `T`**; soldered, not socketed |
| L1 … L4 · C_π | **`WPN252012H2R2MT`** ×4, the station's shielded 2.2 µH · **100 nF** on the host side and **10 µF 50 V X5R 1206 + 100 nF** at the pin, per `Vcc` | code / class | the module sheet's π filter on each `VccT` and `VccR` — the sheets ask a coil of ~1 µH, not a bead, where the supply is not quiet, and every host rail here is a buck at 2–2.7 MHz; the 10 µF is the local bulk for the keyed laser's step |
| U2 | **`74AUP1G126`** | code | from the `CLK/PPS` pin to channel B's `TD`, `OE` on `B_DIR` — active high |
| U5 | **`74AUP1G125`** | code | from channel B's `RD` to the pin, `OE` on `B_DIR` — active low |
| U6 | **`74LVC3G04`** class, VSSOP-8 | code | channel A's three lines inverted: `TXD` → `TD`, `RD` → `RXD`, the module's `SD` → the body's; 100 nF at its supply |
| U3 · U4 | **`TPS22917`** on `VccT` · **`TPS22917L`** on `VccR` | code | both `ON` from `B_DIR` — a static select, not a switch |
| R_TD · R_RD | **100 kΩ 0603** ×2 | value | `TD` and the `125`'s input to ground, so neither floats behind a shut gate; `B_DIR` itself is tied in the socket |
| R_TX | **100 kΩ 0603** | value | U6's `TXD` input to 3.3 V — the laser dark while the host is in reset |

---

# `G-O-2-100` — communication, glass, 2 Mb/s

The same board with the 2 Mb/s module seated; channel B turns round as on `G-O-10-10`, with the same
gates, load switches and resistors. One module, 1 m to 100 km — its receiver takes −39 to 0 dBm — or
the BiDi pair, to 80 km. The
catalogue modules are land parts; the pressure build is the same part obtained from the maker in a
pressure-tolerant form.

| ref | part / value | how | note |
|---|---|---|---|
| `DATA` · R_ID | **`BX2.54-2x6NA`** · **12 kΩ** (0.55) | code / value | |
| M1, M2 | **`OPT2-55A03STR`** ×2, or the BiDi pair **`OTB2-35A03STR` + `OTB2-53A03STR`** | code | 1550 nm DFB, 33 dB budget; the BiDi pair is matched and its ends are not interchangeable |
| L1 … L4 · C_π · U2 … U6 · R_TD · R_RD · R_TX | as `G-O-10-10` | code / class | |
| — | a fixed optical attenuator in the connector on a run much shorter than the module's rating | — | a stocking note, not a board part: every 2 Mb/s module sits on its overload ceiling with no fibre in front of it |
