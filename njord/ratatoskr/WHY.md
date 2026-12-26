<div align="center">

# Ratatoskr: why not

**The graveyard: what was weighed and set aside, and why.**

↑ [Ratatoskr](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

## The STM32U535

It sleeps with its RAM at 2.2 µA and was the unit's processor beside the station's H523, whose Stop
draws 150–270 µA. The `nRF54LM20A` sleeps with all its RAM at 4.3 µA — 0.05 mAh a day more, a tenth
of what the cell loses by itself — and is the one processor of all Njord's units.

## A buck-boost to 3.3 V

TI's `TPS63900` (1.8–5.5 V in, 75 nA) would hold 3.3 V over the cell's whole window and give the
radio its full 22 dBm instead of ~19. But the nPM1300's `VDDIO`, and with it its bus, may not stand
over `VSYS`, which is the cell's 2.7–3.6 V: a second rail and a level shifter on the PMIC's bus
would come with it. 3 dB is a fifth of the reach over the ground. Both bucks inside the nPM1300
stay, at 2.4 V, with no part added.

## LTO 2S and its chargers

Lithium titanate 2S, 3.6–5.6 V: the nPM1300 charges one cell; TI's `BQ25798` reaches it, but its
power-up default for two cells is Li-ion's 8.4 V, fatal to LTO; TI's `BQ25570` holds a set voltage
by resistors but takes 5.1 V of panel and 100 mA. No 2S LTO pack with a BMS was found. Left for one
sodium-ion cell on the nPM1300.

## A 1.8 V rail

The SX1262 loses 6 dB at 1.8 V, and the Wio-SX1262 has one `VCC` for its supply and its logic. Left
for both bucks at 2.4 V.

## An MPPT part for the panel

ADI's `LTC3130` (2.4–25 V, MPPC) was proposed; the house `LMR43610` with its `EN` on the panel does
the same at this scale.

## The probes on RS-485

Bought probes on one 485 pair, Maxim's `MAX3471` running from 2.5 V at 1.6 µA: the probes themselves
want 5–30 V, a boost from one cell. Left: Ratatoskr stays on I²C.

## A 485 or a differential I²C on the leads, and isolation

A metre of lead is I²C's own; a differential extender or an isolator would want parts and milliamps
— an isolator an isolated supply on the probe's side — and the ESD at the probe's end still lands on
the probe. The station's ESD rule at both ends.

## A probe's own rail from the bucks

The leads fed from `BUCK1` at 2.4 V: a struck lead would reach the MCU's rail, and its protection
could stand no more than 3.6 V. Left for `VSYS` on the leads and an LDO on each probe. The
`TPS7A2024` there wanted a 10 Ω behind the TVS, which the heater's current would drop 0.3–0.6 V
across; TI's `TLV704` is made at 1.8 V and from 3.0 V up, nothing between; Microchip's `MCP1703A`
asks 2.7 V in. The `LP2985` kept, at 2.5 V: TI makes it at 1.8 and 2.5 V and nothing between
(SLVS522S, the package addendum).

## The nPM1300's load switches for the leads

Two of them are in the chip and would save two transistors and two diodes. But they stand 5.5 V
where the lead's `SMF6.0A` clamps at 10.3 V, they are inside the chip that makes the processor's
rail and the radio's, and they have no current limit once they are on. Left for an `AO3401A` and a
Schottky diode a lead.

## The barometer only at the station; a GNSS on every unit

One sensor set on every unit, each a check on the others; the position from the handset at
commissioning, not a module that runs five minutes in the unit's life.

## ST's LPS22DF as the barometer

±0.5 hPa and not gel-filled; the `BMP585` is gel-filled and media-resistant, the one that stands
humid air in the box.

## The antenna inside the box

Sealed and safe from branches, but a few dB below a whip outside and a second build for the far
band.

## A service connector

A sealed USB-C costs ~$13–24 a piece; out of proportion to the unit, one more way in for water.

## Potting the unit

No air to breathe or to mist — but a potted unit does not open for its firmware nor show a cell that
swells. Left for the vent and the coating.

## Sakura and the soil on Ratatoskr

A connoisseur's own; on an Arke.
