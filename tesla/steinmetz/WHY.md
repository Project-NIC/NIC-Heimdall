<div align="center">

# Steinmetz: why not

**The graveyard: what was weighed and set aside, and why.**

↑ [Steinmetz](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

Rejected alternatives and superseded states, with the reason. Nothing returns from here and
nothing is deleted from it. The board's graveyard is `../WHY.md`.

## The 20 dB taken at S2, on Tesla's attenuation terminals — superseded

221 Ω across each `Rf2` leg would have made a Steinmetz of any Tesla board with two resistors a
channel. **S1 clips first:** it gives 2.0 V at 690 nT and swings to ±4.60 V, so the unit clipped at
1.58 µT and not at 6.9 µT, and a line's arcing overhead sat on the rail above ~170 A. TI's model of
the `THS4551` shows the same. The attenuation went to S1 (`HARDWARE.md`).

**Shared between the stages**, 470 Ω at S1 and the rest at S2, has the same floor and 6° more
margin, but S1 then clips only 6 % above the converter, and two more values change at S2.

## Three values a leg soldered at S1 — superseded by the range relay

220 Ω, 620 pF and 47 Ω in place of Tesla's 2.2 kΩ, 62 pF and 10 Ω: the same range and the same
floor, and a second assembly of one board. The relay's reasons are the board's (`../WHY.md`, *Gain
and trim*).

## The class from the phase of the mains voltage — superseded

Corona at 270°, partial discharge at 0–90° and 180–270°, an arc at the peaks. The rods hear the
pulses and not the voltage, so every such place is known only up to a turn of the whole cycle. How
the groups lie to one another and which way they point is known without it (`FIRMWARE.md`, *The
classes*).

## Glass to the roof — rejected

A fibre buys isolation and immunity the copper board already has (`G-I-N-025`, isolated through
`SN6505B` and `ISO1450`, is written for 500 m in lightning country) and **loses on everything a
vehicle does to a cable**: the bend at the gland, the door seal, vibration at the connector, no
field repair without tools. The magnetic argument is even: the feed cores carry the sub-512 kHz
currents in both builds, and the roof board itself carries the data pairs' 2²² and above. Four 1×9
modules a link against one `SN6505B` and two `ISO1450` an end.

## 48 V on the hybrid cable's spare pairs, the return shared with the 485 — rejected

A NodBus run uses all four pairs, and a shared return puts the feed's drop and switching current
into the signal reference **the isolated line side keeps clean**. On 3–5 m 48 V buys nothing — 12 V
at 0.4 A on 0.75 mm² drops 55–90 mV there and back — and costs a source cell below and a
boundary-mode flyback beside the rods.

## The GNSS receiver in the roof box — rejected

Polaris is a carrier, fed 3.3 V and booted by Kronos. On the roof it would need **a second link to
Kronos, a second pair of communication boards and a host to feed it**. The receiver stays in the
enclosure, only the coax long; the windscreen sees the sky as well as the roof.

## A 3-bit class field — rejected

Eight classes cost a bit of amplitude for nothing: **arc against corona against partial discharge
is a property of a source over time** (rate, phase, drift over days), already in the source-state
record. The event keeps Tesla's two bits and layout, so one decoder reads both.

## Lightning as a class of the record — dropped

The program is a line monitor: a stroke the rods still see is impulsive, not mains-locked, and
**falls to UFO** like anything else that is not a line.

## The short waves, 0.5–16 MHz, on a second board — rejected

They would tell an arc from corona by the spectrum: 61 m from lines of 110 to 800 kV an arcing gap
is level from ~0.3 to ~50 MHz, while the conductor's corona falls 20 dB a decade, so at 10 MHz the
arc stands some 30–40 dB above it (Pakala and Chartier, *IEEE Trans.* PAS-90, 1971, Figs. 7, 8 and
10, read off the charts). **The reach decides against it.** Along a 22 kV line with its taps and
transformers they lose 30 dB/km and more (Olsen, PSERC, 2005, for 2–30 MHz), so a source is gone
within a kilometre, and the place by times of arrival wants two units that hear the same one.
Only a clean high-voltage line carries them for kilometres, at 1–2 dB/km (Pakala and Chartier,
Fig. 5). Arc and corona are told apart already by how their pulses lie in the mains cycle, and below
70 kV the lines gave gaps alone. It would cost a second board, and a loop of one metre on a car's
roof.

## A base board of its own under this name — superseded by Proteus

The cabin base was first Steinmetz's own board, so **one name covered a unit and a board**. The
board is Proteus (`../../proteus/`); Steinmetz is the unit alone, as Pip is.
