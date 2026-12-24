<div align="center">

# Arke: the hardware

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Arke](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

A 12 V board with three ModBus pairs: its pack's, and one for each of its two arms of sensors, each
arm with a switch of its own on its 12 V.

## 1 The board

| block | parts | why |
|---|---|---|
| the 12 V in | 2× `5.0SMDJ18A` across the input, the MOD's basic set | the pack charges to ~14.4 V |
| the USB | a USB-C socket under the lid, 5.1 kΩ on each `CC`, `SMF5.0A` on `VBUS`, `H5VUT2U` on the data pair, 10 kΩ across `VBUS`; a `PMEG10020ELR` from it and from the 12 V to one node | the firmware and the settings, on the bench without the pack |
| 3.3 V | `LMR43610R3RPER` | the house buck, 36 V in |
| the module | Fanstel `BM20C`, Nordic's `nRF54LM20A` with its two crystals | 1.7–3.6 V; no Wi-Fi |
| the pack's 485 | `THVD1450`, 2× 10 Ω in series, `SM712` across the pair | the master of its BMS and MPPT |
| arm A's 485, arm B's 485 | the same on each | the master of each arm; a pair each, so a sensor without its supply never loads the line of one that runs |
| the two switched 12 V outs | a `TPS259474LRPW` eFuse each off the 12 V input, `ILM` read, `EN` pulled down | each arm's feed; a short on one arm leaves the other running |
| the radio | one Seeed Wio-SX1262, its IPEX to an N bulkhead | 22 dBm at 125 mA, 1.62 µA asleep, −40 to +85 °C (its sheet V1.0) |
| the board's own sensors | `SHT45` (on a tongue, slotted off the board) and `BMP585` on one I²C | the box's own climate, the pressure |
| the GNSS | a multi-constellation module of the cheapest class (ZKW `ATGM336H`, Quectel `L76K`), its PPS on a timer capture | §5 |
| the reed | one, under the lid | "send now" |

**The three `THVD1450`s have `RE#` on a pin**, so a line sleeps with what is on it. The module
stands behind a `BLM18PG121SN1D` bead with 100 µF + 100 nF; 10 µF + 100 nF at the radio.

**The pins**, the module's pads, one serial block of the processor a bus:

| function | block | pads |
|---|---|---|
| the radio | `SPIM21` | C3 `P3.04` SCK · H2 `P3.05` MOSI · D8 `P3.06` MISO · C9 `P3.07` NSS · D4 `P3.08` NRST · K7 `P3.09` BUSY · K2 `P3.10` DIO1 · D5 `P3.11` RF_SW |
| the GNSS | `UARTE20` | D7 `P3.02` TX · E6 `P3.01` RX · K5 `P3.00` PPS · G3 `P1.28` reset |
| the pack's 485 | `UARTE23` | J9 `P1.26` TX · J8 `P1.27` RX · E8 `P1.25` DE · F8 `P1.17` RE# |
| arm A's 485 | `UARTE24` | E9 `P1.16` TX · F9 `P1.18` RX · G9 `P1.19` DE · F2 `P1.15` RE# |
| arm B's 485 | `UARTE22` | K9 `P1.31` TX · J5 `P1.30` RX · F7 `P1.29` DE · G8 `P1.08` RE# |
| `SHT45`, `BMP585` | `TWIM30` | C2 `P0.04` SCL · E7 `P0.03` SDA |
| arm A's eFuse | GPIO · ADC | J2 `P3.12` EN · D9 `P0.05` PG · J7 `P1.00` ILM (`AIN0`) |
| arm B's eFuse | GPIO · ADC | K4 `P1.12` EN · H9 `P1.09` PG · K8 `P1.06` ILM (`AIN4`) |
| the reed · the status LED | wake · GPIO | A3 `P0.06` · A5 `P0.00` |
| USB · SWD | | G7, G6 the pair, H7 `VBUS` · J3, K3 and G2 the reset |

The pads are Fanstel's (BM20C Product Specifications v1.00), the analogue inputs the processor's
(nRF54LM20A datasheet v1.0, §10.1.5). `P1.06`–`P1.12` are free here because this module has no
Wi-Fi.

**The connectors**, M12, A-coded, four poles (IEC 61076-2-101), the side that feeds female, so the
pack and an arm cannot be swapped:

| | gender | 1 brown | 2 white | 3 blue | 4 black |
|---|---|---|---|---|---|
| **in** | male | 12 V | A | 0 V | B |
| **arm A**, **arm B** | female | switched 12 V | A | 0 V | B |

The arms' connectors are alike and marked; Arke finds each sensor on the arm it hangs on.

**The box** is Iris's sealed one (`../iris/HARDWARE.md` §4), the antenna on an N bulkhead.

## 2 The pack

**4S sodium-ion charged as LiFePO4** — 3.1–3.6 V a cell, **12.4–14.4 V**, a LiFePO4 4S pack's own
window, so a bought LiFePO4 4S BMS and an MPPT's LiFePO4 profile take it unchanged, their limits
(~3.65 V up, ~2.5 V down) inside sodium's 1.5–4.0 V. **It charges in frost without heating**, which
is why it is sodium. The floor may go as low as the highest of: the arms' sensors' minimum supply,
the BMS's under-voltage stop, the MPPT's low-voltage cut. **Not isolated** — no wire joins Arke to
the station.

**What the cell, the BMS and the MPPT must meet** — the builder's pick at the build, the market
moving faster than the design:

| | |
|---|---|
| cell | charges from −20 °C under 3.6 V a cell; self-discharge ≤ 3 % a month; cycles stated to 80 % with their depth and temperature — from its maker's sheet |
| BMS | LiFePO4 4S limits; its own standby draw stated and small; its cold-charge limit a setting; RS-485 ModBus |
| MPPT | a LiFePO4 profile; **common negative**; its own draw stated and small; RS-485 ModBus |

Both on the pack's pair as ModBus slaves, read at every wake as Hermes reads the station's.

## 3 Its day

`../calc/power.py`, December near Prague taken as ~1 peak-sun hour on a steep panel:

| the arms | a day | panel |
|---|---|---|
| A always fed, B only for its reads, a quiet MPPT and BMS | ~19 Wh | 50 W |
| the same, a hungry wind unit of 1.2 W, a smart BMS at 20 mA | ~44 Wh | more than 50 W |
| the pack weak: A fed a minute in ten as well | ~5 Wh | 20 W |

**The wind sensor sets the panel and the pack:** bought ones state 0.3 W (Rika `RK120-09`) to 1.2 W
at the most (Dragino `WSS-09`). The node is ~1 mWh of the day, the radio ~116 mWh. **A pack of four
10 Ah cells, ~75–85 Wh in its window, carries the first line some four dark days** and the last some
fifteen; seven days with the wind always fed want twice the cells. A snow radar is not in these
figures: its draw is its maker's.

## 4 The two arms

The bought RS-485 sensors of Palatine's list (`../../palatine/SENSORS.md`) and the house MODs —
Ceres at a soil depth, Sakura in the canopy; each sensor's supply range checked against the pack's
14.4 V; their ModBus addresses unique on this Arke, for Iris names a sensor by Arke's number and its
address (`../iris/FIRMWARE.md` §3). **They are given at commissioning over the USB, one sensor on
the arm at a time** — a house MOD's `NUMBER` in its house register `0xFF05`, a bought sensor's
address in its own. **A sensor hangs where its feeding fits:**

| arm | what hangs there | its 12 V |
|---|---|---|
| **A** | the wind; a bought rain bucket that counts by itself | always, so the wind has its mean and its gusts; for short whiles when the pack is weak |
| **B** | temperature and humidity, pressure, radiation, Ceres, Sakura, a snow radar | only for a read |

**The snow radar on B, not beside the wind:** read once an hour, the arm kept fed for as long as it
needs to settle. One whose maker forbids cutting hangs on A. Makers seldom state how long a sensor
takes from power-up, so its warm-up is a setting, 60 s until it is measured.

## 5 The GNSS

Its antenna on the mast; a fix once a day, ~30 s at 25–29 mA; between fixes the 32.768 kHz crystal
holds. Both run off the 3.3 V, which carries 100 mA for them; **the `L76K` takes 3.4 V at the
most**, the `ATGM336H` 3.6 V. The module's own supply pin feeds an active antenna.

## 6 The mast

The antenna and the GNSS antenna at the top, the panel steep so the snow slides, the box under its
roof, one earthing point at the foot for the panel's frame and the barriers.
