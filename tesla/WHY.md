<div align="center">

# Tesla: why not

**The graveyard: what was weighed and set aside, and why.**

↑ [Tesla](README.md) · [NIC-Heimdall](../README.md)

</div>

---

Rejected alternatives and superseded states, with the reason. Nothing returns from here and
nothing is deleted from it.

## Amplifier

**`THS4551` in the 2 × 2 mm `RUN` — not taken.** Its lower parasitics pay at hundreds of
megahertz; the loop closes at ~70 MHz. The reference's `DGK` VSSOP-8 has no bottom pad.

**`THS4541` on S1 — rejected.** 2.2 against 3.3 nV/√Hz, but an `i_n` of 1.9 against 0.5 pA/√Hz
through Tesla's large `Rf1`: **~4 dB worse at 250 kHz**, where the timing lives, for ~7× the supply
current. It stays the drop-in escape should an
in-band carrier saturate S1.

**`NE5532` (the first build).** Single-ended, ±15 V, and at a noise gain of ~140 its 10 MHz GBW
left no loop gain at the old band top.

## Gain and trim

**The switched scale divider (`Rs`/`Rb` arms bridged by `TMUX1511` pairs) — removed.** Replaced by
fixed gain sized to one clip field (`HARDWARE.md` §0.4): **a clip set by physics is the same
everywhere**, so a per-site trim has nothing to trim. Eight switch channels went with it.

**The second range by soldered parts, three values a leg for Steinmetz — superseded by a latching
relay at S1** (`HARDWARE.md` §2, *The range*). It made two assemblies of one board, eighteen parts
apart, and a board could not go from a quiet site to a line or a transmitter without a soldering
iron. The relay puts the same 20 dB in by command, draws nothing while it stands, and S1 keeps more
margin with it than with the soldered parts, 50° against 36°.

**`Rf1` near 1 kΩ (an early revision).** GBW mistyped as 150 kHz for 150 MHz. Bandwidth in S1 is
cheap; headroom is not.

**`Rf1` = 22 kΩ (the sensitive build), and its noise table.** The knee of the noise curve, blind
circle 27 km. The 490 nT clip turned ~28 dB of excess sensitivity into headroom, the noise five-fold
lower; **the amplitude's floor stays at the sky's own**.

## Converter and rates

**2²⁰ SPS from OSR 16, a 32-bit frame — superseded by OSR 12.** A sample was a tick and a status
byte rode with it. But medium wave folded in from 536.6 kHz, and once the FIR had lifted the droop
it stood 1.9 dB down at the top of the band and 33 at 320 kHz, against 24 and 51 at OSR 12; the
whole band's floor was 18.8 pT against 16.9. What spoke for it was a processor that could not have
taken in more. The code at full scale and the time marks stand in for the status byte.

**2²⁰ SPS from OSR 12, at a clock of 3 × 2²³ — rejected.** A binary rate, with the folds as near as
at OSR 16, and the PLL's 2²⁹ divides down to no such clock.

**The wideband filter.** Its long symmetric response smears a µs edge and rings before it, and its
lowest OSR misses the operating rate. The sinc4 is short, linear-phase, its droop a calibration
constant.

**The high strip at 304–320 kHz by default — not taken.** It would have a fifth of the noise there
and 28 dB more against the medium waves. But every site moves its strips to where they are clean, by
one command, and one set of defaults for Tesla, Steinmetz and Jansky is worth more than a better
starting point for one of them.

**A better converter — not taken, for its price.** Below 50 kHz, where a stroke is found, its
direction read and its amplitude taken, the noise is the amplifiers' and the sky's: the floor there
is 4.5 pT with the `ADS127L18`'s pairs, with two 20-bit converters, and with one that had no noise
at all. Timing gains nothing from a faster one, because the band is limited and the CFD
interpolates. A quieter one shows only above 200 kHz, **where only near and strong pulses are
heard**. The pairs take what costs little: 3 dB, for about the price of an `ADS127L14`, some $30 to
60 a piece. The next step is the two converters below at some $70 each, with a filter for every rod,
and the unit is dear enough and does enough without it.

**A simultaneous SAR instead of the ΔΣ — dropped.** A 2 MSPS part is a 2²⁰ part without the sinc4
before the fold. The next rungs:

| class | example | gives | lacks |
|---|---|---|---|
| quad 4–5 MSPS | `AD7380-4`, `LTC2325-16` | four channels at 2²² | **16 bits**, 11 dB of floor below the ΔΣ |
| single 18-bit 5 MSPS | `AD7960`, `LTC2387-18` | ~99 dB, 2²² with margin | **one channel a package**, four on one `CNV`; the `AD7960` is LVDS |
| 20-bit 40 MSPS | `AD4080` | 20 bits, 2²⁵ | one channel, LVDS, its own price and power class |

Four `LTC2387-18` would bring the whole band's floor to ~6.4 pT from 12.6, all of it at the top, and
the amplitude's nowhere. **The decimation decides it:** the sinc4 decimates in hardware; four SARs
would hand on three times the samples, over LVDS, for the program to filter, and four
tens-of-dollars parts replace one.

**Two `AD4630-20`, dual 20-bit SARs at 2 MSPS — not taken.** They would take the high strip's floor
from 5.5 pT to 0.9 and the whole band's from 12.6 to 6.2, but a SAR has no filter of its own: medium
wave would fold in 18 dB down at 320 kHz and 13 at 512, against 51 and 24, and each rod would want a
sharp filter ahead of it.

**The converter's noise as white — wrong.** Between OSR 64 and 12 the noise grows twelvefold for
five times the bandwidth: it is 22 nV/√Hz and the modulator's shaped noise, so there is little of it
where the amplitude is taken and much at the top of the band, and the FIR lifts it there with the
signal (`HARDWARE.md` §5).

**The converter's "internal 4.096 V reference" — a misreading.** The `ADS127L14`'s `REFP`/`REFN`
are required inputs (SBASAM0B §7.3.2); the `REF6041` took the position. The same read fixed the
channels (`AIN0`–`AIN3`, not `AIN1`–`AIN4`) and the mode (`MODE` high, SPI). **The pin-strap mode
went:** strapping loses `STATUS`, `REG_CRC_EN`, `CLK_CNT` and `DEV_ID` with the configuration port.

**`AVDD2` on its own `TPS7A2018`, then on the processor's 1.8 V — superseded by the 3.3 V behind the
same filter.** The LDO was for a range read as 1.8–5 V; the sheet's is 1.74–5.5 V. Off the 1.8 V it
arrived at 1.750 V at the worst corner with the `ADS127L14`'s 15 mA, and the 41 mA an `ADS127L18`
takes at its start would leave it under the sheet's least.

**`STATUS` polled once a capture block — superseded by the `ERROR` pin.** 200 polls a second burst
beside a running modulator for an event that almost never comes. `ERROR`, the OR of the seven flags,
interrupts on PE7; `STATUS` is read on its edge only.

## The processor

**An `STM32H7A3` for everything — superseded by an H523 and a module.** It took the converter into
its SAI and ran the detection beside the bus. Its load was put at 18.5 % by counting two
multiplications a cycle, which holds for samples of 16 bits, and these have 24. Counted on a model
of its core, **the filters alone take 1.6 to 7.9 of it on Tesla**, 1.7 to 7.9 on Steinmetz and 0.8
to 1.6 on Pip. Its 1.4 MB held 10 ms of samples, and a 32 MB PSRAM beside it the classifier's
model.

**A stronger microcontroller — rejected as a class.** None has several of the H7A3 in it, and none
the memory:

| | why not |
|---|---|
| `STM32H725` | twice the H7A3's speed, and less than half its memory |
| `GD32H757` | a 600 MHz M7 on paper; in the errata wait states of its TCM above 350 MHz, ITCM ECC alarms at 600, a broken USART FIFO and OSPI DMA |
| `STM32H7R`/`S` | 64 kB of flash inside, so its program runs from an outside one: **a continuously clocked wide bus beside the antenna** |
| `STM32N657` | an M55 with vectors and 4.2 MB, but no flash inside and BGA only, so the same outside bus |
| `STM32V863` | an M85 at 800 MHz, by ST's presentation, and no datasheet to design from; its 1.5 MB of SRAM hold no more of the samples than the H7A3's |

**The module's other candidates.** MYIR's `MYC-YR3506J` carries the same RK3506J, soldered, at two
to four times the price: the reserve. The `PocketBeagle 2 Industrial` has four stronger cores at
three times the price, which [Jansky](../jansky/README.md) needs, doing all three jobs at once, and
Tesla does not. The RK3576J of [Marconi](../marconi/README.md) does many times what is wanted here.

**The bus and the time on the module — not taken.** Linux answers when it gets to it, and a ranging
edge has to go back within a tick. The H523 beside it does both, and the unit stays on the bus while
the module starts, hangs or is cold.

## Filters

**LC ladders on the board — rejected.** **The antenna is the receive chain's only wound part:** no
SMD inductor beside it, no self-resonance in the band. The soft knee of RC poles is paid
deliberately; pole stagger, the FIR and the calibration straighten it.

**Chebyshev, or any high-Q family.** Skirt bought with Q is paid in group-delay ripple, and Tesla
times edges: **flat delay outranks stopband**.

**A pole at the `AIN` pins against the alias fold.** 1.6 dB at 886 kHz for 0.6 dB at the band edge;
the footprint stays, the part does not. The one coherent in-band fold gets
a digital notch. **The datasheet's 2 × 22 Ω + 2.2 nF** answers a kickback the precharge buffers
already remove; unpopulated.

**Droop at the band top traded for fold rejection — closed.** 6 dB of droop at 512 kHz buys 2.9 dB
at the first fold for 2.3 dB of the whole band's noise, the converter's noise rising with the signal
after the FIR; 10 dB buys 5.6 for 5.8. **The edge pays, for MW carriers the notches remove anyway.**
The chain stays flat (`HARDWARE.md` §2).

## Antenna

**Four rods at 90° azimuth — superseded by three at 120°.** α and α+180° are the same figure-8, so
**four axes at 90° give two distinct responses**; three at 120° give three, and a better worst-case
dip, on one channel fewer. A fourth at 45° would buy ~0.6 dB.

**300 turns (+6 dB).** Where the reach is, at the bottom of the band, the floor is already the sky's
own size, so the 6 dB buys next to no reception and doubles every in-band carrier at S1.

## Temperature and the reference

**`REF3030` on `VREF+` — removed.** A 3.0 V reference from the H523 days whose 75 ppm/°C is ~1.7 °C
worst case across −40/+60, **no better than `VREF+` on `VDDA` corrected against `VREFINT`**: a part
and a `VREF+ ≤ VDDA` argument for nothing.

**`LMT86` ×5 — superseded by NTC dividers.** Volts out, so only as good as `VREF+`, at the cost of a
reference, a 5 V run and a third wire per arm. Its 2522 mV at −40 °C clips a 1.8 V `VREF+` below
~+26 °C and the 2.5 V `VREFBUF` below −38 °C. **A divider outputs a fraction, which is what the
converter measures.**

**A reference plus a divider, for a narrow window under 1.8 V — dropped.** The 10 kΩ / NTC divider
spans 0.95 → 0.23 of full scale across −40/+60 (~12 LSB/°C worst at 12 bit); resolution is not the
limit (§7). `VREF−` belongs on `VSSA`, so only the top could narrow — with the part just removed.

## Records and protocol

**EMP as record type 2 — refuted.** No lab EMP exists to calibrate against, and **the rod cannot
see one**: the Mn-Zn core absorbs the E1 edge above ~1 MHz and saturates at ~400 mT, so any
amplitude is an artefact, indistinguishable from a sferic 200 m away. Survivability is input
protection — series R, TVS clamps, a common-mode choke — not the core. Its slot went to the SID
task, now Pip's (below).

**The supplement inside the event record — rejected twice.** *Azimuth in the 4 B record:* five bits
cost three of amplitude and two of reach for a field 2–3 times finer than a
single stroke's 10–15°. *A zero magnitude in a `type 1` record as a free codepoint:* 19 bits for
`slot | rate | band | lock | max−mean | count` in 3, 3, 3, 2, 5, 3 — **against the rule that nothing
is packed into a half-byte**; cheap in `UBFX`/`BFI`, implemented wrong once and read wrong forever.
The supplement is four whole bytes in a NOD of its own (`BUS.md`, *The supplement record*).

**The 18-bit offset and the 11-bit amplitude — withdrawn.** 18 bits at 2⁻²² s and 11 at 2⁻⁴ dB cost
two magnitude bits and **broke the station's shared rule** — word A 16 bits of context, word B a
14-bit quantity << 2 | type. Now 16 bits of 2⁻²⁰ s ticks, sign + 13 bits at 2⁻⁶ dB and 2 type bits:
nothing straddles a byte, and the rounding is the budget's largest term (`../core/WHY.md`).
**Linear amplitude stays rejected** — 13 bits over 690 nT is an 84 pT LSB against a 3.1 pT floor;
107 dB linear needs 18 bits. **The sign bit stays** — the stroke's polarity, which the TOA-derived
azimuth cannot recover and the ±CG correlation with Quark's TGFs needs.

**`LAT`'s converter term as the datasheet's latency time — superseded.** That is the whole impulse
response, `4 · OSR − 3` modulator cycles, plus a ~39-clock pipeline and the input buffers: 4.1 µs at
OSR 12. An edge sees half the response, `2 · OSR − 2` cycles, plus the same: 2.7 µs. **Every record
would be 1.4 µs early**, past the ±1 µs contract.

**Strike-capture timers as a deployment knob — superseded by the stream detector.** A few to eight
timer capture channels, by network density, for near-simultaneous strikes. An event's time is now a
count of bit-clocks (`FIRMWARE.md` §5–6), **bounded by the event queue and the eight slots a
frame**, and nothing is configured per deployment.

## The SID channel and the Pip task — moved out of Tesla's program

The SID channel (a 2¹⁷-stage band scan) was a default-off task in Tesla's program; Pip was a second
task (`TIME OUT` ranged by a timer of its own), then a unit in `tesla/FIRMWARE.md`. Now Tesla and
Pip are one board under two programs, the SID channel is Pip's (NodBus type 12), and Tesla keeps the
floor record as `type = 2`. **A carrier tracker and a lightning detector want the core at the same
moment, the storm, and the tracker lost every time**; a default-off task goes untested; and Pip
needs the carriers' phase, which the level task never computed. `TASKS` has no bit for it and
`CARRIERS` became `NOTCHES`.

## 16.7 Hz and 25 Hz AC traction as tracked sources — dropped

The tracker's envelope floor is 100 Hz; the 33 Hz and 50 Hz envelopes of 16.7 Hz and 25 Hz catenary
ship as UFO. **A fault there is mechanical and clears in a few cycles**, so there is nothing to
trend, and every further cycle to search is the count's work once more and one more place for
chance. 50/60 Hz catenary and DC traction's ripple track like a power line; `SRC_FMIN` at 33 admits
the legacy systems (`FIRMWARE.md` §8).

## The detector

**A threshold over the plain envelope — superseded by the evened noise.** The envelope of 5–50 kHz
as it comes is as high as the loudest transmitter or harmonic in it, and every weaker stroke is
under it. At a noisy site the evened noise hears 49 strokes a second where the plain envelope heard
28 (`DETECTION.md`, *The evened noise*).

**Shapes of strokes as matched filters — not taken.** Six shapes taught by strong strokes, and the
energy inside them as the detector. Strokes hidden in a noisy site's record came out at a third of
the strength the plain envelope needs. Held against a second station the shapes heard fewer strokes
than the evened noise at the noisy site, 33 a second against 54, and about as many at the quiet one,
66 against 59, both among forty other events (`design/noise.py`): the strokes that come are not the
strokes taught. And every station would time by shapes of its own.

**The time by the first peak over the threshold — superseded by the rule of the half.** The louder a
stroke is heard, the earlier the swing that passes the threshold first. At 40 times the noise nine
in ten were timed only within 118–196 µs, and with the rule within 1–14 (`design/noise.py`).

**The direction and the amplitude from the three rods at one instant — superseded.** The noise of
that one instant goes into the direction whole: 13–18° at 5 times the noise, against 3–6° over
0.25 ms of the evened rods.

**The mains lock on the intervals between events, over 0.3 s — superseded by the count over the
mains cycle.** A stroke between two pulses breaks an interval, and so does a pulse under the
threshold, so the train had to be strong and alone. The count asks only that a part of the cycle be
too full.

## The station interface as a translator class and an I²C shifter choice — superseded

Once a translator class (`SN74AXC4T245`/`8T245`), the I²C on `TXS0102` or `PCA9306`, `LINE_EN` tied
on, `B_DIR` a strap. **The `TXS0102`'s auto-direction one-shots are what the clock lines already
refused**: the I²C is a `TCA9800`, beside two `SN74AXC8T245` with the directions strapped per
package and 100 kΩ on every inbound line (`HARDWARE.md` §8).

## `TIME OUT` on a crossed in-box cable, and the strap read-back — superseded

`TIME OUT` once took a crossed in-box cable, set by the role-strap rule and checked by the strap
read-back. **A measuring unit is never in the box**, so it always carries a Galvani board; `ID_RET`
is not connected, and the socket ties `B_DIR` itself. Withdrawn too: a 1.8 V rail beyond the port's
`ENABLE`, which at the source power board removes the whole feed.

## Earlier states of the board

- **The chain's poles at 362–531 kHz** — 24 dB of alias rejection for −14.7 dB at the band top; no
  pole placement filters a fold so near, so the poles went above the band, and the converter's
  sinc4 and the notches carry the folds.
- **Band tops of 70 kHz (~5 µs rise) and 250 kHz (~1.4 µs)** — superseded by 512 kHz.
- **The core on a PLL of its own beside `CLKIN`'s** — one PLL makes both, with less jitter.
- **2²⁴ at OSR 16, 2¹⁹ SPS** — Nyquist below the band top.
- **The samples through SPIs or the SAI of a microcontroller** — the module's FlexBUS takes the
  lanes, the frame and the time marks as one word.
- **`VDD` 1.8 V with `VDDA` 3.3 V** — sequenced, and pointless once the thermometers went
  ratiometric.
- **The winding a full-length single layer at 1.33 mm pitch** — it links the average flux, losing
  `µ_eff`; now the centre third.
- **`R_w` 10 Ω** — an earlier build's series resistor; the winding is ~1.0 Ω.
- **150 turns of 0.5 mm on the centre third** — 0.55 mm over the enamel is 82 mm of single layer,
  and the centre third of the 190 mm reference rod is 63 mm. Now 0.315 mm, ≤ 0.352 mm over the
  enamel: 53 mm, the section gaps inside the third; `R_w` rises to ~1.0 Ω and S1's lower corner
  from 1.9 to 2.0 kHz, which nothing else feels.
- **µ_rod from the prolate spheroid of the rod's `l/d`, and µ_rod ≈ 140 for the Amidon rod** — two
  models that disagreed: the spheroid read 83 for the 12.7 × 190 mm rod and the text 140, and
  `l/d` 15 → 30 was written 142 → 328. Solved for the cylinder itself (`design/rod_field.py`), the
  centre third the winding sits on reads **94** for the Amidon rod, 140 for the 200 × 10 mm
  prototype, 105 for one H7 and 250 for the pair; `rod_calc.py` takes the spheroid at
  `l/d` × 1.088, which matches the solve within 3 %.
- **The clip at 490 nT and the floor at 6.4 pT** — computed on an antenna of `N·A·µ_eff` ≈ 2.34 m²,
  µ_eff ≈ 200 on the 200 × 10 mm prototype. On the solved 140 (1.65 m²) the same `Rf1` and the same
  2.5 mH clip at ≈ 690 nT — every field-referred figure × 1.41, the µV figures unchanged — and the
  blind circle closes to 2.9–4.3 km. `design/chain.py` computes both from the parts.
- **`Rf1` re-sized to ~6.34 kΩ to keep the clip at 490 nT** — weighed and not taken: `Cf1` would
  follow to ~22 pF, a cascade through the chain for a clip nothing needs lower and 0.1 pT in the
  amplitude's band. `Rf1` stays 4.42 kΩ and the clip is ≈ 690 nT.
- **The `ADS117L14`**, the 16-bit sibling — three bits below the `ADS127L14`, under this chain.
- **A pipeline converter** — no oversampling; ~12.5 ENOB at 80–125 MSPS, 11–14 dB lost.
- **The NTC read over 20 ms** — one 50 Hz period; 100 ms spans whole periods of 50 and 60 Hz.

## Three `TPS7A4701` at 5.0 V — superseded by `LP2985-5.0`s and the house π filter

A 1 A, 4 µVrms regulator at ~20 mA each, behind which the converter rejects `AVDD1` 98 dB, the
`THS4551` its supplies 93 dB and the `REF6041` 60–75 dB: an `LP2985`'s 30 µVrms arrives ~1 nV, and
the π filter takes the buck's 2.5 MHz where the cheap LDO is weak. JLCPCB on 10 Nov 2026: $11.56 a
`TPS7A4701` against $0.18. The feed rose from 5.3 to 5.4 V for the `LP2985`'s dropout.

## Thin film in the chain — superseded by JLCPCB Basic and Preferred thick film

`Rs1`, `Rf1`, the 10 Ω in `Cf1`'s legs and `Rs2` were 1 % thin film. No dc flows through any of
them, so thick film's excess noise has nothing to ride on, and at these levels its voltage
coefficient is nothing: 15 Ω Preferred, 2.2 kΩ Basic for 2.21 kΩ (inside the part's own 1 %), 10 Ω
Basic, 27 Ω Preferred for the converter's 24.9 Ω, its pole at 1.34 MHz instead of 1.45.

## `PCA9306` on the power board's I²C — superseded by the `TCA9800`

A pass switch hands the processor the low it is given, and the power board's `ISO1642` gives
0.57–0.71 V where a 1.8 V input wants 0.54 V or less. The `TCA9800` is a buffer and drives a low of
its own. `TCA9509` and `TCA9517` carry a raised low on one side, which the `ISO1642` would not read.

## Four rods as a pyramid — not taken

Three legs and one upright, no rod parallel to another. The field of a longwave wave that travels
along the ground is horizontal, so **the upright rod hears next to nothing**, and the azimuth comes
out as exact as from the three legs alone. Three rods decide it by their slant: the error at 20° is
about three quarters of the error at 45°. A fourth rod and its channel would give the vertical part
of the field, which three slanted rods give already, and a spare; which of the two opposite
directions a wave came from it does not tell, the network does. The converter's last channels stay
off.
