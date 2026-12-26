<div align="center">

# Ratatoskr: the hardware

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Ratatoskr](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

## 1 The power chain

```
 panel ─ M12 ─ LMR43610 (5.0 V; its EN on a divider from the panel) ───▶ VBUS ┐
                                                                              nPM1300 ── cell (one sodium-ion)
   VSYS ─┬─ BUCK1 2.4 V ─▶ nRF54LM20A · BMP585 · VDDIO · the pull-ups of the board's two buses
         ├─ BUCK2 2.4 V ─▶ the radio
         ├─ AO3401A ─▶ MBR0520 ─▶ the probe down (5 cm)   │ VSYS on the leads,
         └─ AO3401A ─▶ MBR0520 ─▶ the probe up (2 m)      │ each probe its own LDO
```

**The cell — one sodium-ion cell, about twice an 18650's capacity**, run as LiFePO4: **3.6 V full —
the nPM1300's termination at its power-up default** — down to **2.7 V**, where the MCU puts the
nPM1300 into ship mode — about 72 % of the cell, what `../../core/POWER.md` §3 gives four of them at
11.0–14.4 V. The cell is the builder's pick under these lines: charge from −20 °C under 3.6 V,
self-discharge ≤ 3 % a month, cycles stated to 80 % with their conditions, and **a protection
circuit of its own** against overcharge, overcurrent and a discharge under the unit's 2.6 V, which
the nPM1300 asks of every pack (PS v1.1, §3.4).

**It charges in frost, to −20 °C, by a thermistor of its own**: an `NCP18XH103F03RB` (`C13564`, 10
kΩ, B 3380 K) under the cell, on the nPM1300's `NTC` pin with nothing beside it; the limit is
written into `NTCCOLD`, −20 °C the lowest it takes (PS v1.1, §6.2.5). The cell's temperature in the
packet is this reading.

**An empty cell comes back by the panel alone.** Under a threshold the nPM1300 only trickles, a
tenth of the charge current, and after ten minutes of that it stops with an error until `VBUS` goes
or the host clears it (PS v1.1, §6.2.4, §6.2.7). Out of a reset the threshold is 2.9 V, over this
unit's floor; the firmware writes the other one the part has, 2.5 V, and releases a charge its
timers have stopped (`FIRMWARE.md` §2, §7).

**The nPM1300** (Nordic, PS v1.1): termination 3.50–3.65 V and 4.00–4.45 V, 3.60 V the default and
charging off after a reset; `VBUS` 4.0–5.5 V, 22 V absolute; **its comparator on `VSYS` powers the
part down and resets it** below a set threshold, 2.8 V at power-up and 2.6 V the lowest, so the
firmware sets 2.6 V at the start and ends the run itself at 2.7 V; ship mode 370 nA, woken by
`SHPHLD` held low — the reed under the lid — or by `VBUS`; battery to `VSYS` 160 mΩ. **Nothing hangs
on `VSYS` but the bucks and the two probes' feeds:** the part does not regulate it, and with the
panel's stage up it stands near 5 V.

**Both bucks at 2.4 V**, below the cell's whole window, so they never drop out and the rail stands;
and under `VSYS`, as the nPM1300 wants of its `VDDIO`. The processor takes 1.7–3.6 V, and the
radio's PA regulator draws about the same current at any supply, so 2.4 V takes ~73 % of a 3.3 V
rail's power. The radio tops out near +19 dBm there (`TXDRP` −3 dB at 2.4 V); channel B's 5 mW is
unchanged. At its 120 mA bursts `BUCK2` holds 2.4 V to a cell of ~2.46–2.49 V. **Before the firmware
runs** 47 kΩ on `VSET2` sets `BUCK2` to its 2.4 V; `VSET1` has no such step, so 100 kΩ starts
`BUCK1` at 2.2 V and the firmware writes the 2.4 V (PS v1.1, Tables 18 and 19).

**The panel's stage — the house `LMR43610R3RPER`**, set to 5.00 V by its divider, 30 kΩ and 7.5 kΩ
(`../../galvani/HARDWARE.md`, *The passive set*) — with its `VOUT/FB` straight on the output this
order code gives 3.3 V, under the nPM1300's 4.0 V — into `VBUS`; the nPM1300's `IBUSLIM`, 100 mA,
the current limit; **its `EN` on a divider from the panel** — a precise rising threshold of
1.16–1.23–1.30 V and 0.30–0.40 V of hysteresis — so it starts only when the panel holds its working
voltage under load and stops at ~0.72 of it; set near that voltage it holds the panel there, a
constant-voltage tracker. A few µA not switching and 133 µA in the divider, 0.25 µA shut down, all
of it from the panel; dark, the nPM1300 isolates `VBUS` below 3.6 V. **The panel** a small glass
one, 6 V or 12 V class, 0.5–1 W: the unit's day is a few mAh, and the panel only has to beat the
cell's self-discharge.

## 2 The probes

**A small board of our own at each probe's end**, assembled at JLCPCB:

| part | why |
|---|---|
| `SHT45-AD1F` | the station's sensor, its PTFE membrane fitted by Sensirion; ±0.1 °C, ±1.0 %RH |
| `LP2985-25DBVR` (`C2863838`), 2.5 V | the house family; 2.5–16 V in, so the TVS's clamp sits inside its rating; 150 mA for the heater |
| 2.2 kΩ from SDA and SCL to the probe's 2.5 V | the bus's only pull-ups, so a probe without its feed is fed by nothing through its pins |
| `SMF6.0A` on the feed | 6.0 V standing off, 6.67–7.37 V breakdown, 10.3 V at 19.4 A — one at each end of the feed |
| `TPD4E05U06` on SDA and SCL, 33 Ω after it | the station's rule for a bus on a connector (`../../core/HARDWARE.md`) — at each end |

**The `SHT45` on a tongue at the board's tip, a slot cut round it**, behind the shield's opening;
the LDO and the protection at the cable's end. The LDO dissipates (`VSYS` − 2.5 V) × 0.5 mA for a
read's tens of milliseconds — microwatts on average. **The board potted but the membrane**, on a
bought M8 four-pole cordset.

**The leads carry `VSYS`, each through its own `AO3401A` (`C15127`) and an `MBR0520LT1G`
(`C23848`)**, so a struck lead takes its own two parts and its own LDO, never the rail of the
processor or of the radio. The transistor stands 30 V and opens the lead; the diode after it keeps a
surge off `VSYS`, which the transistor's own diode would let in — `VSYS` stands 5.5 V and the lead's
`SMF6.0A` lets up to 10.3 V through. The gate has 100 kΩ to `VSYS` and is pulled down by an `LED`
pin of the nPM1300 set as the host's open-drain output (PS v1.1, §6.5): **`LED2` the probe down,
`LED0` the probe up** — both off through a reset.

**The I²C is open drain between the probe's 2.5 V and the processor's 2.4 V**, 0.25 V apart with
both rails' tolerances against the 0.3 V the processor's pins allow over their supply (Nordic,
nRF54LM20A datasheet, *Absolute maximum ratings*). The diode costs 0.1–0.3 V: at the cell's 2.7 V
the LDO hands its input through, ~2.45 V, and the sensor reads from 1.08 V.

**The heights** are the construction's: the shielded probe at 2 m, the bare one at 5 cm, the box at
1 m.

## 3 The pins — the module's pads

**Fanstel's `BM20C`**, Nordic's `nRF54LM20A` with its two crystals inside, the module of Arke's
board; the radio on the same pads as there. Each SCK and SCL is on one of the processor's clock pins
(nRF54LM20A datasheet v1.0, §10.1.2):

| function | block | pads |
|---|---|---|
| the radio | `SPIM21` | C3 `P3.04` SCK · H2 `P3.05` MOSI · D8 `P3.06` MISO · C9 `P3.07` NSS · D4 `P3.08` NRST · K7 `P3.09` BUSY · K2 `P3.10` DIO1 · D5 `P3.11` RF_SW |
| the nPM1300 | `TWIM30` | C2 `P0.04` SCL · E7 `P0.03` SDA; its interrupt on A5 `P0.00` |
| the barometer | `TWIM20` | A7 `P3.03` SCL · D7 `P3.02` SDA |
| the probe down | `TWIM22` | F8 `P1.17` SCL · E9 `P1.16` SDA |
| the probe up | `TWIM23` | F9 `P1.18` SCL · G9 `P1.19` SDA |
| the "send now" reed | wake | A3 `P0.06` |
| Imber's tips | wake | A6 `P0.02` |
| USB, pads inside | | G7, G6 the pair, H7 `VBUS` |
| SWD | | J3, K3, G2 the reset |

**Four buses**, so a probe's fault never holds the nPM1300 — the charge and the ship mode — nor the
barometer; the two `SHT45`s keep one address, 0x44, on two buses. 130 pF on a metre of lead; the
probe's 2.2 kΩ give a 242 ns rise against standard mode's 1 000 ns (`../calc/link.py`).

## 4 The connectors and the box

| | connector |
|---|---|
| the probes | M8, four poles, A-coded (IEC 61076-2-104), female: 1 the feed · 3 0 V · 2 SDA · 4 SCL |
| Imber | M8, three poles, female: the reed across two |
| the panel | M12, four poles, male, two used |
| the antenna | a short flexible whip on an N bulkhead |

The M8s cannot meet a 12 V M12; a 12 V plug in the panel's input harms nothing — the `LMR43610`
takes 36 V. **The box:** an ePTFE pressure-equalising vent, the board coated and upright, little
free air, a white roof over it; **no service connector** — the settings and the boot log through the
receiver, the firmware with the lid off on SWD or the USB pads.
