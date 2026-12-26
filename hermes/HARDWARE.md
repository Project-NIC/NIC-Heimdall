<div align="center">

# Hermes: hardware

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Hermes](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**The board:** an STM32H523 (LQFP100), a `THVD1450`, a `TCAN3414`, an `SN74LVC2G17`, a `PCA9306`,
the `ID` resistor, four two-pole terminal blocks, two pin headers, the SWD header, the status LED
and the power body. And the house crystal. Nothing else — no buck, no LDO, no I²C pull-up toward the
head.

## Rails

| rail | source | load |
|---|---|---|
| **3.3 V** | the Mayak's, over the power body, behind the Mayak's 0.15 A polyfuse | the H523, the three transceivers, the UART's buffer, the pull-ups — **≤ 100 mA in all**, the budget on the pin |

No 12 V terminal and no regulator on the board. The `PCA9306`'s high side takes the bought part's
own rail on the I²C-out terminal: `VREF1` on the 3.3 V, `VREF2` and `EN` joined and 200 kΩ to
`V_ref`, 4.7 kΩ to 3.3 V on this board's side and 4.7 kΩ to `V_ref` on the bought part's (TI,
SCPS113).

**Draw, by part:** the H523 at 16.8 MHz from flash ~2–3 mA · `THVD1450` receiving ~1 mA, in
shutdown (`RE#` high, `DE` low) microamps · `TCAN3414` in standby (`STB` high) 10 µA, 17 µA at
most, up to 8.2 mA recessive and **55 mA on dominant bits** into 60 Ω (SLLSFS8A, §5.6) — the one
figure that sets the budget. **The budget on the pin is 100 mA**, which leaves the parts' own
numbers room to move without moving the polyfuse, and the polyfuse's 0.15 A hold is one and a
half times it.

## Clock

**The house crystal, 2²⁴ = 16.777216 MHz, straight into SYSCLK.** An internal RC does not hold the
faces: the CSI drifts −3.7/+4.5 % over 0–85 °C and the HSI −2/+1 % (DS14540, Tables 43 and 44),
where a UART takes about 2 % and CAN a fraction of one. PLL1 runs only while the CAN face is in use
and gives the FDCAN **16.000 MHz**, whole quanta at CAN's rates and under the bus clock, as the
FDCAN asks (RM0481 Rev 6, §60.3.3). What runs: one I²C (slave to the head), two USARTs (485, TTL),
one I²C (out), the FDCAN — each clocked only while its face is in use. Everything else off. The
rates the faces carry: Modbus RTU up to 115 200 8N1 on the 485, a BMS's UART at 9 600, CAN at 250 or
500 kb/s, the head's I²C 100–400 kHz. The errors: 115 200 out of 2²⁴ is a divisor of 146, 0.25 %; 9
600 is 1748, 0.02 %; CAN out of 16.000 MHz is 64 or 32 quanta a bit, exact.

## The processor — pins, timers, clock tree

*The record to draw the H523 from and to set CubeMX by. Package LQFP100, `STM32H523VE`; pin
numbers and alternate functions from DS14540 Rev 3, Table 13. Every pin below is either
assigned or listed free — nothing is left to guess.*

### Peripherals

| peripheral | instance | pins | job | mode |
|---|---|---|---|---|
| toward the head | **I2C1**, slave | PB8 `SCL` · PB9 `SDA` | the power body, the Mayak's LP I²C — the pull-ups are the Mayak's 4.7 kΩ; `ALERT` on PC8, push-pull, high = alarm | 100–400 kHz, the head's choice |
| 485 Modbus RTU | **USART1** | PB6 `TX` · PB7 `RX` · PE2 `DE` · PE3 `RE#` | the `THVD1450` — the MPPT, or a BMS with a 485 port, at the map's rate up to 115 200 | the standard face |
| UART TTL | **USART2** | PA2 `TX` · PA3 `RX` | a BMS's own UART, through the `SN74LVC2G17`, one gate a direction | 3.3 V levels; the terminal takes 5 V, this board fed or not (*Transceivers*) |
| I²C out | **I2C3**, master | PD6 `SCL` · PD7 `SDA` | the `PCA9306`'s low side | 100 kHz |
| CAN | **FDCAN1** | PD1 `TX` · PD0 `RX` · PE5 `STB` | the `TCAN3414`, asleep until a part wants it | classic CAN, 250 or 500 kb/s |
| clock | **HSE crystal** | PH0 · PH1 | 2²⁴, the house crystal; PLL1 for the FDCAN alone | |
| debug | **SWD** | PA13 · PA14 | | no JTAG, no trace |

The `ID` resistor, **91 kΩ to ground**, sits on the body's `ID` pin and no processor pin reads it;
the Mayak does, against its 10 kΩ, as 0.90.

### Pins

| pin | port | signal on the board | AF / function | dir | note |
|---|---|---|---|---|---|
| 1 | PE2 | `DE_485` | GPIO | out | the `THVD1450`'s `DE` |
| 2 | PE3 | `RE_485` | GPIO | out | the `THVD1450`'s `RE#` — high with `DE` low is shutdown |
| 3 | PE4 | — | | | free |
| 4 | PE5 | `CAN_STB` | GPIO | out | the `TCAN3414`'s `STB`, pin 8 — high is standby with wake |
| 5 | PE6 | — | | | free |
| 6 | VBAT | — | | | tied to `VDD`; no RTC anywhere |
| 7 | PC13 | — | | | free (tamper/RTC pin, unused) |
| 8 | PC14 | — | | | free — no 32 kHz crystal |
| 9 | PC15 | — | | | free |
| 10 | VSS | | | | |
| 11 | VDD | 3.3 V | | | |
| 12 | PH0 | `OSC_IN` | HSE crystal | | 2²⁴ = 16.777216 MHz, the house crystal |
| 13 | PH1 | `OSC_OUT` | HSE crystal | |  |
| 14 | NRST | reset | |  | 100 nF, no pull beyond the internal |
| 15 | PC0 | — | | | free (ADC) |
| 16 | PC1 | — | | | free (ADC) |
| 17 | PC2 | — | | | free (ADC) |
| 18 | PC3 | — | | | free (ADC) |
| 19 | VSSA | | | | |
| 20 | VREF− | | | | |
| 21 | VREF+ | 3.3 V through the shielded 2.2 µH, 10 µF + 100 nF at the pins — the ADC reference | | | |
| 22 | VDDA | 3.3 V through the shielded 2.2 µH, 10 µF + 100 nF at the pins | | | |
| 23 | PA0 | — | | | free (ADC) |
| 24 | PA1 | — | | | free (ADC) |
| 25 | PA2 | `TX_TTL` | `USART2_TX` | out | through the `SN74LVC2G17` to the UART terminal |
| 26 | PA3 | `RX_TTL` | `USART2_RX` | in | from the terminal through the `SN74LVC2G17` |
| 27 | VSS | | | | |
| 28 | VDD | 3.3 V | | | |
| 29 | PA4 | — | | | free (ADC) |
| 30 | PA5 | — | | | free (ADC) |
| 31 | PA6 | — | | | free (ADC) |
| 32 | PA7 | — | | | free (ADC) |
| 33 | PC4 | — | | | free (ADC) |
| 34 | PC5 | — | | | free (ADC) |
| 35 | PB0 | — | | | free (ADC) |
| 36 | PB1 | — | | | free (ADC) |
| 37 | PB2 | — | | | free |
| 38 | PE7 | — | | | free |
| 39 | PE8 | — | | | free |
| 40 | PE9 | — | | | free |
| 41 | PE10 | — | | | free |
| 42 | PE11 | — | | | free |
| 43 | PE12 | — | | | free |
| 44 | PE13 | — | | | free |
| 45 | PE14 | — | | | free |
| 46 | PE15 | — | | | free |
| 47 | PB10 | — | | | free |
| 48 | VCAP | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % | | | |
| 49 | VSS | | | | |
| 50 | VDD | 3.3 V | | | |
| 51 | PB12 | — | | | free |
| 52 | PB13 | — | | | free |
| 53 | PB14 | — | | | free |
| 54 | PB15 | — | | | free |
| 55 | PD8 | — | | | free |
| 56 | PD9 | — | | | free |
| 57 | PD10 | — | | | free |
| 58 | PD11 | — | | | free |
| 59 | PD12 | — | | | free |
| 60 | PD13 | — | | | free |
| 61 | PD14 | — | | | free |
| 62 | PD15 | — | | | free |
| 63 | PC6 | — | | | free |
| 64 | PC7 | — | | | free |
| 65 | PC8 | `ALERT` | GPIO, push-pull | out | the power body — **high = alarm**, low otherwise; the Mayak's 100 kΩ to ground holds it low while the H523 is in reset |
| 66 | PC9 | — | | | free |
| 67 | PA8 | — | | | free |
| 68 | PA9 | — | | | free |
| 69 | PA10 | — | | | free |
| 70 | PA11 | — | | | free (USB, unused) |
| 71 | PA12 | — | | | free (USB, unused) |
| 72 | PA13 | `SWDIO` | SWD | i/o | |
| 73 | VDDUSB | 3.3 V | | | tied, USB unused |
| 74 | VSS | | | | |
| 75 | VDD | 3.3 V | | | |
| 76 | PA14 | `SWCLK` | SWD | in | |
| 77 | PA15 | — | | | free |
| 78 | PC10 | — | | | free |
| 79 | PC11 | — | | | free |
| 80 | PC12 | — | | | free |
| 81 | PD0 | `CAN_RX` | `FDCAN1_RX` | in | the `TCAN3414`'s `RXD`, pin 4 |
| 82 | PD1 | `CAN_TX` | `FDCAN1_TX` | out | the `TCAN3414`'s `TXD`, pin 1 |
| 83 | PD2 | — | | | free |
| 84 | PD3 | — | | | free |
| 85 | PD4 | `LED` | GPIO | out | the status LED, fitted — 1 kΩ from the 3.3 V, one 50 ms blink a minute while healthy, two on a fault (`../core/HARDWARE.md`) |
| 86 | PD5 | — | | | free |
| 87 | PD6 | `SCL_OUT` | `I2C3_SCL`, master | i/o | the `PCA9306`'s low side |
| 88 | PD7 | `SDA_OUT` | `I2C3_SDA`, master | i/o | |
| 89 | PB3 | — | | | free |
| 90 | PB4 | — | | | free |
| 91 | PB5 | — | | | free |
| 92 | PB6 | `TX_485` | `USART1_TX` | out | the `THVD1450`'s `D` |
| 93 | PB7 | `RX_485` | `USART1_RX` | in | the `THVD1450`'s `R` |
| 94 | BOOT0 | 10 kΩ to ground | |  | |
| 95 | PB8 | `SCL` | `I2C1_SCL`, slave | i/o | the power body — the Mayak's LP I²C |
| 96 | PB9 | `SDA` | `I2C1_SDA`, slave | i/o | |
| 97 | PE0 | — | | | free |
| 98 | VCAP | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % | | | |
| 99 | VSS | | | | |
| 100 | VDD | 3.3 V | | | |

**19 GPIO used, 61 free** (PA0 · PA1 · PA4–PA12 · PA15 · PB0–PB5 · PB10 · PB12–PB15 · PC0–PC7 ·
PC9–PC15 · PD2 · PD3 · PD5 · PD8–PD15 · PE0 · PE4 · PE6–PE15).

### Timers

| timer | width | clock | channels used | role |
|---|---|---|---|---|
| **TIM6** | 16 | the core clock | none | the Modbus RTU frame gap (3.5 characters) |
| **TIM7** | 16 | the core clock | none | the poll cadence |
| all others | | | | free — nothing on this board is timed to a grid |

### Clock tree

| | |
|---|---|
| source | **HSE, the house crystal 2²⁴ = 16.777216 MHz — `SWXBEABVF0-16.777216`**, 12 pF C0G on each side |
| PLL1 | **M 2 · N 30 · `FRACN` 4240 · Q 16** → VCO 256.000 MHz, `Q` 16.000 MHz into the FDCAN; on only while the CAN face is in use |
| SYSCLK, AHB, APB1/2 | the source, undivided |
| peripheral kernels | each face's clock enabled only while the face is in use |

The crystal is here for the UART's and the CAN's bit times; the board has no time role.

### Analogue and reference

**Every filter inductor on this board is a π filter: 10 µF 1206 + 100 nF 0603 before it on the rail
and the same pair at the pins behind it** — the house rule (`../core/POWER.md`, *The filter parts*).

`VDDA` and `VREF+` on the 3.3 V through the shielded 2.2 µH `WPN252012H2R2MT`, 10 µF + 100 nF;
nothing is measured on this board and no ADC channel is used.

## Transceivers

| face | part | supply | control | fault tolerance on the bus pins |
|---|---|---|---|---|
| 485 | `THVD1450` (TI, SOIC-8), behind 2× 10 Ω and an `SM712` at the terminal | 3.3 V | `RE#` high + `DE` low = shutdown | ±18 V on `A`/`B` |
| CAN | `TCAN3414` (TI, SOIC-8), behind 2× 10 Ω and a `PESD2CAN` at the terminal | 3.3 V | `STB` high = standby, a bus wake-up pattern driving `RXD` low; `STB` low = normal; `SHDN` (pin 5) tied to ground | **±58 V on `CANH`/`CANL`** — over the 24 V the clamp stands off, and over the pack's; ±30 V common mode, ±10 kV IEC 61000-4-2 on the bus pins, a dominant time-out on `TXD` (SLLSFS8A) |
| UART | `SN74LVC2G17` (TI, SOT-23-6), a gate a direction, between the H523 and the header | 3.3 V | none | **0–5.5 V at its input with this board fed or not, at its output with this board off** (`I_off`, SCES381O); while the output drives it stands at 3.3 V, and a pull-up to 5 V on the bought side gives it a fraction of a milliampere; 100 kΩ to ground at its input, so an open header is quiet |
| I²C out | `PCA9306` (TI) | 3.3 V low side, the bought part's rail high side | `EN` with `VREF2`, 200 kΩ to `V_ref` | one channel of `TPD4E05U06` a line at the header, then 33 Ω |

**Every bus that meets a cable carries the house three parts, in the house order** — from the
terminal inward the transil, the series resistors, the transceiver (`../core/HARDWARE.md`): on the
485 pair an `SM712` and 2× 10 Ω, on the CAN pair a `PESD2CAN` and 2× 10 Ω, on each line of the UART
and the I²C headers one channel of a `TPD4E05U06` and 33 Ω. **CAN termination:** **100 Ω across
`CANH`/`CANL` behind a jumper, on the transceiver side of the 10 Ω pair, so the bus sees its 120
Ω**; fitted when Hermes is one end of the bus, which on an in-box cable to one BMS it is. **485:**
no termination and no bias on the board; the cable is in-box and short, and the bought unit carries
its own.

**3.3 V is enough on every face and no face carries a supply.** 485 is differential — a 3.3 V
transceiver drives ≥ 1.5 V into a receiver that thresholds at ±200 mV, whatever the far end runs on.
CAN is the same: a receiver reads the difference, ≥ 1.5 V on a dominant bit, and the `TCAN3414`
shares a bus with 5 V transceivers (SLLSFS8A, §8.3.1.4). A CAN bus is `CANH · CANL · GND` and
nothing else; the BMS and the MPPT power themselves from the pack. A supply pin a unit puts on its
connector — many an MPPT carries +5 V on its RJ45 — is left unconnected.

**The UART goes through a buffer because a BMS is awake when Hermes is not.** It lives on the pack
and holds its `TX` high, 5 V on many, while the Mayak is off or the polyfuse is open; an H523 pin
with no supply takes 4.0 V at most (DS14540 Rev 3, Table 16).

**The faces are not isolated, and the bought parts must be common-negative.** The BMS, the MPPT
and Hermes stand in the one enclosure on the pack's negative, which is the station's ground, so a
barrier on the 485 or the CAN would separate a ground that is joined on the far side anyway
(`WHY.md`). An MPPT or a BMS whose communication ground is its positive rail — a common-positive
regulator — is not a part for this card.

## Terminals

| terminal | part | pins | goes to |
|---|---|---|---|
| 485 | 2× **`DGPS2.5R-5.0`**, three of four poles | `A · B · GND` | the MPPT's or the BMS's 485 — a unit's RJ45 cut to bare wires, any supply pin on it left unconnected |
| CAN | 2× **`DGPS2.5R-5.0`**, three of four poles | `CANH · CANL · GND` | a part with no other bus |
| UART | 2.54 mm pin header, 1×3 | `TX · RX · GND` | a BMS's UART port |
| I²C out | 2.54 mm pin header, 1×4 | `SDA · SCL · V_ref · GND` — `V_ref` is the bought part's rail into the `PCA9306`'s high side | a part that offers I²C |

The field terminals are the family's one block, `DGPS2.5R-5.0`, two poles each, at the card's right
edge; the power body, the card's input, at the left (`../galvani/README.md`, *The connectors*).
The UART and the I²C out are headers because a bought BMS's UART and an I²C part come
on a flying lead with a crimped plug.

## The power body

The Galvani **power body**, 8-pin 2×4 `BX2.54-2x4NA`, pin for pin as every power body. Hermes is
not a power board: `ENABLE` and `A_SEL` land on nothing, and its I²C address is its own.

| pin | signal | on this board |
|---|---|---|
| 1 | `ENABLE` | not connected — the link is never gated |
| 2 | `GND` | ground |
| 3 | `ID` | **91 kΩ to ground** — 0.90 against the Mayak's 10 kΩ 1 % |
| 4 | `SDA` | PB9, `I2C1_SDA` slave — no pull-up on this board, the Mayak's 4.7 kΩ holds the bus |
| 5 | `A_SEL` | not connected — the Mayak straps it to ground; nothing here reads it |
| 6 | `SCL` | PB8, `I2C1_SCL` slave |
| 7 | `ALERT` | PC8, **push-pull, high = alarm** — into the Mayak's `GPIO1`, 100 kΩ to ground there |
| 8 | `3.3 V` | the board's whole supply, from the Mayak's rail behind its 0.15 A polyfuse |

## Bench criteria

- Draw on the 3.3 V pin, every face fitted and the 485 polling at 115 200: **≤ 100 mA**.
- The `ID` pin reads **0.90 ± 0.025** of the Mayak's full scale.
- One block read a minute from the head completes at 100 kHz in under 10 ms.
- `ALERT` rises within one poll cycle of a written threshold being crossed.

## Parts

| part | qty | where |
|---|---|---|
| `STM32H523VE`, LQFP100 | 1 | the processor |
| `SWXBEABVF0-16.777216` + 2× 12 pF C0G | 1 set | HSE |
| 2× 1 µF 50 V 0805 + 2× 100 nF 0603 | 2 sets | `VCAP` |
| 100 nF 50 V | one a supply pin | every `VDD`, the three transceivers, the UART's buffer |
| 10 µF 50 V | 1 | the processor's bulk |
| 100 nF · 10 kΩ | 1 each | `NRST` · `BOOT0` to ground |
| 2.2 µH `WPN252012H2R2MT` + 2× (10 µF + 100 nF) | 1 set | `VDDA` / `VREF+`, π |
| `THVD1450` · 2× 10 Ω · `SM712` | 1 set | the 485 face |
| `TCAN3414` · 2× 10 Ω · `PESD2CAN` · 100 Ω + a 2-pin jumper | 1 set | the CAN face and its termination |
| `SN74LVC2G17` + 100 kΩ | 1 set | the UART face, a gate a direction |
| `PCA9306` + 4× 4.7 kΩ + 200 kΩ | 1 set | the I²C out, two pull-ups a side, the bias of `VREF2` and `EN` |
| `TPD4E05U06` + 4× 33 Ω | 1 set | the UART and the I²C headers, one channel a line |
| 91 kΩ | 1 | `ID`, 0.90 |
| 1 kΩ + LED | 1 | the status LED on PD4 |
| `DGPS2.5R-5.0`, two-pole | 4 | the 485 and the CAN terminals |
| 2.54 mm pin headers, 1×3 · 1×4 | 1 each | the UART · the I²C out |
| `BX2.54-2x4NA` | 1 | the power body |
| 6-pin header | 1 | SWD |
