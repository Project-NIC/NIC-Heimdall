<div align="center">

# Tesla: the board

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Tesla](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**One board**: the three-rod magnetic front end, the `ADS127L18` converter, two channels to a rod,
with its reference, an STM32H523VET6 that keeps the time and the bus, the module `CM1` with
Rockchip's RK3506J, on which Linux does the detection, the rails, the thermometers and the Galvani
sockets.
**It is one board under three programs**, Tesla, Pip and Steinmetz, and not a part on it differs
between them. Its range is one of two, set by a relay at each first amplifier (§2, *The range*).
`TIME OUT` is populated on every board, served by Pip's program and left idle by the others.
**Jansky's board is this one with another module**
([`../jansky/HARDWARE.md`](../jansky/HARDWARE.md)).
§0 is the whole board at value level; the sections after it carry the calculation behind each value.

---

## 0. The starting build — what to draw

**Build exactly this.** What is set afterwards is the range, by command, and rows in the station
database (§0.5).

### 0.1 The antenna — wound once, then left alone

| | value | why |
|---|---|---|
| rod | Mn-Zn ferrite, µ ≈ 800, **200 × 10 mm** on the prototype | Amidon `R33-050-750` (12.7 × 190 mm) or a Stormwise VLF rod for the network build (`CONSTRUCTION.md`) |
| turns | **150**, 0.315 mm enamelled — ≤ 0.352 mm over the enamel, **53 mm of single layer** | `SNR ∝ N · µ_eff`; halving N costs 6 dB. The wire is what fits 150 turns and the section gaps into the centre third of a 190 mm rod, 63 mm; 0.5 mm would want 82 mm |
| winding | **single layer, sectioned, on the centre third** | the sections keep the self-capacitance down and the centre keeps the sensitivity up; the pitch and the sectioning are the bench's |
| position | **centre third of the rod** | flux peaks at the centre and falls to zero at the ends; a full-length winding links the average and loses `µ_eff` |
| `L` | **2.5 mH** | the design value; `design/rod_calc.py` gives 2.3–3.3 mH on the prototype for a coupling of 0.5–0.7 — measured on the wound rod |
| `R_w` | **≈ 1.0 Ω** | 150 turns of 0.315 mm on a 10 mm rod is ~4.7 m of wire at 0.221 Ω/m — computed, not measured. It sets nothing: S1's lower corner is `Rs1`'s (§0.2) |
| self-capacitance | **≤ 125 pF** | sets S1's virtual-short bandwidth |
| `SRF` | ≈ 285 kHz — **passivated by the virtual short**: S1 holds the winding at zero volts, its capacitance carries no current and the resonance never develops. The current response stays flat past it (§2) | |
| shield | Faraday, gapped, to AGND, **stood off from the winding** | a shield laid on the winding is most of the 125 pF |

**The band is defended by the filter chain (§0.2), not by the rod.** With the resonance passivated
the rod is live well past the band, so out-of-band carriers reach S1 — the RC chain and `Rf1`'s
headroom are sized for that. **Do not re-wind for more turns**: where the reach is, the electronics
already sit at the sky's own noise (§2), so turns buy next to no reception and double every in-band
carrier at S1.

### 0.2 One channel — three identical copies

#### The differential convention — read this before picking a resistor

**`Rf1` and `Cf1` below are the DIFFERENTIAL values. Each physical part is half the resistance and
twice the capacitance, and there are two of each.**

An FDA transimpedance stage has feedback on both legs — `OUT+` → `IN−` and `OUT−` → `IN+` — with the
source bridged across the inputs. For a signal current `I_s` through that bridge:

```
V(OUT+) = V_cm + I_s·R          V(OUT−) = V_cm − I_s·R
V_diff  = 2 · I_s · R
```

**so the differential transimpedance is `2R`, not `R`.** Everything in this document — the
transimpedance, the noise gain `1 + Rf1/ωL`, the loop gain `2π·GBW·L/Rf1` and the feedback noise
`√(4kT·Rf1)` — is written in terms of the differential value, which keeps the equations
single-ended in form. The BOM is where the factor of two lands:

| stated | fits the equations | **on the board** |
|---|---|---|
| `Rf1` | differential | **`Rf1`/2, two of them** |
| `Cf1` | differential | **2 × `Cf1`, two of them** — the pole `R·C` per leg is what must stay put |

**`Rg`, `Rf2`, `Rs` are already written per leg** (marked ×2) and do not carry this factor, and the
bridging elements — the ladder's `C1`/`C2` and the unpopulated `Cd` — span the two legs and are
single parts by construction. S2's gain is `Rf2/(R1+R2+Rg)` with no factor of two, because it is a
voltage stage and not a transimpedance one.

**This does not apply to Helion**, whose `LTC6268` charge amplifier is single-ended against ground.

| Ref | value | tol / dielectric | what it sets |
|---|---|---|---|
| **S1** `THS4551` | **+5 V**, `VOCM` = 2.5 V, **`PD` to its own +5 V** | — | transimpedance, virtual short across the loop. `PD` has no pull-up inside, so it is tied on both stages (SBOS778D, §10.1.5). **The 5 V is the converter's requirement, not the amplifier's**: `VCM` is 2.5 V and the FSR is ±4.096 V differential, so each pin has to reach **0.452 … 4.548 V**. On +5 V the THS4551 gives 0.20 … 4.80 V, a 0.25 V margin at each end; on +3.3 V it gives 0.21 … 3.09 V and is **1.46 V short at the top** |
| `Rs1` | **15 Ω ×2** | 1 % thick film, JLCPCB Preferred `C22810` — no dc flows through it, so a thick film's excess noise has nothing to ride on | **in series with the coil, one per leg — the same value on both legs, so the differential input sees a symmetric source.** With the winding's own 1.0 Ω that is 31.0 Ω, which puts S1's lower corner at **2.0 kHz** — **31.9 dB of mains rejection at 50 Hz**, for **0.6 dB** at the bottom of the band. The 31.0 Ω together are 0.72 nV/√Hz against the amplifier's 3.3 nV. **It is also the current limit for the clamp below, so it goes first** |
| `D1` | **BAV199** ×1, two diodes anti-parallel across the pair | low leakage | **the surge clamp, on the amplifier side of `Rs1`.** Behind the virtual short the coil sees 4.3 mV at full swing, so a 0.5 V threshold is 120× clear; it conducts only once S1 has stopped holding the short. ~4 pF (2 pF a diode) against the winding's 125 pF. Shot noise at 1 nA leakage is 0.018 pA/√Hz against 6.2 pA/√Hz of signal floor — 340× below |
| `Rf1` | **4.42 kΩ** differential → **2.21 kΩ ×2**, fitted as **2.2 kΩ ×2** | 1 % thick film, JLCPCB Basic `C4190` — 2.21 kΩ lies inside a 2.2 kΩ part's 1 %, so every figure computed at 4.42 kΩ stands; no dc, as `Rs1` | the transimpedance, and the **build constant — the same on every board, no trim.** It sets the **clipping field, ≈ 690 nT** on the prototype rod with the relay open (§0.4 for what range that is, and for the recompute against the built rod). The noise floor that comes with it is §0.4's: at the bottom of the band, where the amplitude is taken, of the sky's own size (§2, *Sensitivity is bounded on purpose*) |
| `Cf1` | **31 pF** differential → **62 pF ×2**, each with **10 Ω** in series | C0G · 0402, the 10 Ω JLCPCB Basic `C25077` | **the first pole of the chain** — corner **1.16 MHz**, an octave above the 512 kHz band top rather than at it (§2); the parts land where E24 lands and the node's FIR calibrates the whole measured curve. Stability: the minimum against the winding's 125 pF is **5.8 pF**, so this keeps 5.3× of margin, the high-frequency noise gain `1 + C_in/Cf1` is ~5.0, and the THS4551 is unity-gain stable. **10 Ω in series with each `Cf1`** — TI's differential-transimpedance procedure, so the capacitor does not resonate with the amplifier's inductive open-loop output impedance; the zero it makes with 62 pF sits at 257 MHz, over the 69–73 MHz where the loop closes (§2, *The range*), so the 1.16 MHz pole does not move |
| **the relay's leg**, one a leg of S1 | **22 Ω** + a contact + (**220 Ω** ∥ (**560 pF** + **47 Ω**)), across `Rf1` and `Cf1` | 1 %, C0G · 0402: 22 Ω Basic `C25092`, 220 Ω Basic `C25091`, 47 Ω Preferred `C25118`, 560 pF `C107008` | **the range** (§2, *The range*). Open, S1 is as the rows above; closed, 20 dB down, the clipping field ≈ 7.0 µT and the pole where it was |
| **S2** `THS4551` | +5 V, `VOCM` = ADC `VCM`, `PD` to its own +5 V | — | band-pass + ADC drive, gain ×2. Swing **4.60 V** differential at 25 °C, **4.56 V** over −40/+125 (rails 0.20/4.80 and 0.22/4.78) |
| `Cin` | **33 nF** ×2 | X7R | high-pass **4.9 kHz** — the second high-pass pole (the antenna's 2.0 kHz is the first). The corner is set against the whole 990 Ω series sum below |
| **RC ladder** | **2 sections**: `R1` **270 Ω** ×2 → `C1` **330 pF** across the pair → `R2` **390 Ω** ×2 → `C2` **330 pF** across the pair | 1 % / C0G | **the inter-stage chain.** Its poles, solved with `R1`, `R2` and `Rg` in place, **0.81 and 2.05 MHz** — with `Cf1` (1.16 MHz) and `Cf2` (1.17 MHz) four staggered real poles, all of them above the band, each section different values, the high-pass poles turning back part of the phase the low-pass poles cost. The shunt capacitors bridge the pair (one part per node, no ground reference). No inductor anywhere — the only wound part in the chain is the antenna |
| `Rg` | **330 Ω** ×2 | 1 % | the ladder's termination — and the third piece of the gain resistance: **`R1`+`R2`+`Rg` = 990 Ω per leg is what `Rf2` works against**, so the ladder's series resistance is not an insertion loss at all, it is part of the gain resistor. S2's noise gain is ×3 |
| `Rf2` | **2 kΩ** ×2 | 1 % | **×2** (2 kΩ / 990 Ω = 2.02): the ladder takes nothing off it, for its resistors are in the sum above |
| `Cf2` | **68 pF** ×2 | C0G | the closing low-pass pole, **1.17 MHz** |
| **attenuation terminals** | 2× push-in clamp across the `Rf2` legs, **unpopulated** | — | a step between the relay's two ranges: a metal-film resistor pressed in per leg lowers the driver gain; `Cf2`'s pole goes up with it, to 2.6 MHz at 1.6 kΩ, and the FIR takes the new curve. **1.6 kΩ is the least that helps, 7 dB:** below it S1 reaches its own rails first, at 1.58 µT; a site that needs more closes the relay (§2, *The range*) |
| `Rs2` | **27 Ω ×2** | 1 % thick film, JLCPCB Preferred `C25190` | the series arm between S2 and the converter — they form the RC at `AIN±` with the footprint below; the datasheet's own input network has 22 Ω, and 27 isolates the amplifier a little more |
| `Cd` | **not populated** | — | the datasheet's 2 × 22 Ω + 2.2 nF is the charge reservoir for a sampling input; with the precharge buffers ON the input is a fixed ±2 µA and `Rs2` alone is the network. Fitted, 2.2 nF against 2 × 27 Ω is a fifth pole at 1.34 MHz — 0.6 dB more droop at 512 kHz and 1.9 dB more at 1 MHz, inside the one curve the FIR corrects and worth neither. The footprint stays across `AIN±` as the fallback if the buffers are ever turned off |

**Nothing in the chain switches in service.** The range is one of two, ≈ 690 nT or ≈ 7.0 µT on the
prototype rod; the relay at S1 is set once for the site and stays (§2, *The range*). Besides it
there is only the pair of unpopulated clamp positions across `Rf2` above — a pressed-in resistor.

### 0.3 The converter

| | value | note |
|---|---|---|
| part | **`ADS127L18IRSHR`**, eight channels, two to a rod | ΔΣ, 24-bit, RSH QFN-56. The mean of two channels takes 3 dB off the noise for about the price of the four-channel **`ADS127L14IRSHR`** ([`WHY.md`](WHY.md), *Converter and rates*), which fits the same place: four resistors of 0 Ω tell the board which one it carries (§4, *One board for both*) |
| filter | **sinc4** | short impulse response, linear phase — the CFD edge needs flat group delay |
| `OSR` | **12** | the least the filter has |
| `CLKIN` | **33.554432 MHz = 2²⁵** | the H523's `MCO1`, PLL1's Q output, VCO 2²⁹ ÷ 16 (§5) |
| `f_DATA` | **1 398 101.33 SPS = 2²⁵ / 24** | **`f_DATA = f_CLK / (2 · OSR)`** at `CLK_DIV` = 1 — the factor of two is a divider in the part's clock tree and it is easy to miss (§4). It is 4/3 of 2²⁰, and the program makes binary rates of it (`DETECTION.md`) |
| speed mode | **max speed** | `AVDD1` must then be 4.5–5.5 V (§5.3 of the datasheet), which is why the 3.3 V rail is not an option for this part |
| noise · dynamic range | **46.0 µV · 96.0 dB**, 17.4 bits | the pairs', over the whole output, to 699 kHz; an `L14`'s 65.1 µV · 93.0 dB, 16.9 bits. What it is in the band and in a strip is §5 |
| −3 dB | **317.7 kHz** | 0.2272 × `f_DATA`; the band runs to **512 kHz**, and the sinc4 droop across it, −8.0 dB at the top, is part of the one measured curve the node's FIR corrects |
| reference | **external, `REF6041`, 4.096 V on `REFP`, `REFN` on `AVSS`** | the part has no reference of its own; FSR ±4.096 V differential, `REF_RNG` the high-reference range |
| input range | **1×** | 2× is only offered with the input buffers off |
| **input precharge buffers** | **ON** | turns a 125 µA/V signal-dependent load into a fixed ±2 µA a channel. This is what allows a resistive divider on the pin at all |
| **reference precharge buffer** | **ON** | ±3 µA a channel on `REFP` instead of 225 µA/V a channel — with the `REF6041`'s own output stage it is why the reference needs no op-amp beside it |
| `DCLK` | **33.554432 MHz = 2²⁵** | `CLKIN` itself, 24 bit-times a sample, all of them data |
| data path | the frame-sync data port, `DOUT0..2` through `U32` into the module's FlexBUS, not SPI | §8 |

### 0.4 What the board should measure

| | value | where it comes from |
|---|---|---|
| converter noise | **46.0 µV** RMS, 65.1 with an `L14` | sinc4, OSR 12, max speed — datasheet; flat at 15.5 nV/√Hz to 150 kHz, then rising to 25 at 256 kHz and 175 at 504 (§5) |
| **noise floor, field-referred** | **≈ 12.6 pT** RMS over 5–512 kHz, 16.9 with an `L14` · **≈ 3.1 pT** over 10–50 kHz with either | computed at `Rf1` 4.42 kΩ through the full chain after the FIR has flattened it, on the prototype rod's `N·A·µ_eff` of 1.65 m² (`design/chain.py`) — over the whole band the chain 5.6 pT ⊕ the converter 11.2 pT (§5); per strip 3.1 pT low, 0.8 pT middle, 5.5 pT high. At the bottom of the band the sky is of the same size, at the top the converter decides (§2, *Sensitivity is bounded on purpose*) |
| **clipping field** | **≈ 690 nT** | the converter's ±4.096 V full scale through S2's ×2.02 and `Rf1` — S2's 4.60 V rail sits above it and is the margin, not the clip — **this is the sized number and the one the bench can check**. With the relay closed ≈ 7.0 µT (§2, *The range*) |
| **blind circle**, 30 kA stroke | **≈ 3–4 km** | a model output, not a specification — below. Given away by design; the network sees what the nearest station cannot |
| sinc4 flatness | **−3 dB at 318 kHz**, −8.0 dB at the 512 kHz band top | corrected by the node's FIR — the phase is linear, so the timing is untouched |
| alias exposure | what folds into the band comes from **886 kHz up**, and onto the high strip at its default from **886–902 kHz** | the decimator's sinc4 and the chain hold it **24 dB** down there and more below, 51 dB for a strip at 304–320 kHz (§2, the strip table). What stands between 512 and 886 kHz lands outside the band, and the program cuts it (§5) |
| **recovery from the rail** | the bench's number: a pulse past the clip into a rod's input, the time until the chain is back inside its linear range | it is how long a clipped event mutes the stream — the detector's dead time on a near stroke, and the blanker's under Pip's program |

**The blind circle is intentional.** Blitzortung's stations clip on near strokes too and the
network works, because time-of-arrival needs four stations and never the nearest one. A stroke
inside 5 km is seen cleanly by every other station in the country, and nothing man-made at these
frequencies comes near 690 nT — DCF77 at one kilometre is 5 nT, over forty decibels under the clip.

**The blind circle is a model output, not a specification.** The clip field is the hard number — **≈
690 nT** — and it falls out of the built chain: `Rf1` 4.42 kΩ, `L` 2.5 mH, the rod's effective area
and the converter's 4.096 V full scale through S2's ×2.02 — S2's own 4.60 V rail is the headroom
over it, not the clip. What *range* that corresponds to needs a return-stroke model the chain does
not contain:

```
B = µ0 · I · v / (2π · c · d)        transmission-line radiation field
```

`I` the peak current, `v` the return-stroke velocity, `d` the range. **`v` is quoted between c/3
and c/2**, so a 30 kA stroke reaches 690 nT somewhere between **2.9 and 4.3 km**. One figure to two
digits is precision this model does not have, which is why the row above gives a range. *(The
induction term `µ0·I/2πd` is the wrong one here: at 5 km it is already the radiation field that
carries a sferic into this band.)*

**Both numbers follow the antenna actually built.** The chain's clip field
scales with the rod's **`N·A_eff`** — turns × core area × `µ_eff` — and `µ_eff` is a
demagnetisation figure set by the rod's length-to-diameter ratio and by the ferrite's *delivered*
permeability, not by the material figure on the datasheet. It is measured once on the wound rod at
characterisation, and the clip field and the blind circle follow from it; a 20 % `µ_eff` error
moves the clip field by the same 20 %.

#### 0.4.1 An arc has no blind circle, and its horizon is the site

**What the band hears from an arc is the re-ignition, not the fault current.** A 400 kV arcing
fault carries **30–54 kA** — the arc's own voltage is a kilovolt or two against 231 kV
phase-to-earth, so the current is set by source impedance and it is lightning class. It is also
at 50 Hz: `dI/dt` is ~1.3·10⁷ A/s against a return stroke's ~10¹¹, and `Cin`'s 4.9 kHz
high-pass plus `Rs1`'s 31.9 dB remove what is left. **What lands in band is the gap re-striking**
— the recovery voltage collapses across it twice a mains cycle and launches a travelling wave
with a sub-µs front. Its amplitude is the step voltage over the line's surge impedance, and the
fault current does not enter:

| source | step across the gap | `I = V/Z`, `Z` ≈ 400 Ω aerial mode | clips at 690 nT |
|---|---|---|---|
| **400 kV** phase-to-earth flashover | 327 kV peak | **820 A** | **225 m** |
| 110 kV | 90 kV | 225 A | 62 m |
| 22 kV | 18 kV | 45 A | 12 m |
| dry-band arcing insulator | 1–20 kV across the band only | 2–50 A | **under 15 m** |

Same model as §0.4, `β` 0.95 for an aerial-mode wave. **So no arc has a blind circle at any
distance a station is allowed to stand** — the siting rules keep Tesla kilometres off a line for
hum and rain static, and the nearest of these is 225 m. **The blind circle is a lightning
phenomenon and nothing else.**

**The horizon is the site's QRN and nothing else.** The board's own 12.6 pT lies far under the 1–10
nT a site detects at, so the reach follows the running floor:

```
d = 0.19 · I · (1 nT / B_det)        km, I in amps
```

`B_det` is the detection threshold — the running floor times the arming multiple. A site
detecting at **10 nT** reaches **16 km** on a 400 kV flashover, **4.3 km** on 110 kV, **850 m** on
22 kV and **40–950 m** on a tracking insulator; a quiet site an order lower reaches ten times
further. **The floor is measured on site at commissioning, and the horizon with it.**

**As a condition an arc is heard about twice as far as by one pulse, and no more.** The count over
the mains cycle finds a train when every other of its pulses passes the threshold, at some 1.4 times
the noise, where a pulse by itself is sure at 2.8 (`DETECTION.md`, *What the classifier sees*). The
repetition gives no more than that: a gap's pulses wander by tenths of a millisecond, so their waves
cannot be laid over one another and only their number grows. **Timing one edge to ±1 µs needs the
pulse itself**, so localisation runs on the shorter reach.

**A single station cannot range an arc.** Amplitude is not range here — the step voltage is
unknown, the coupling to the rods depends on the line's geometry and the site's, and the line
re-radiates along its length. Range comes from TOA across stations or not at all, which is the
rule the board already lives under for lightning.

**The line guides the band, so the whole line radiates — but the first arrival is still the
fault.** Power-line carrier works at **30–500 kHz**, Tesla's band exactly, over sections of 25 km
and links past 1000 km; the conductor is a low-loss waveguide at these frequencies and the
transient runs both ways at 0.95–0.98 c, re-radiating everywhere it passes. Nothing re-radiated
can arrive first — it must travel to its point of re-radiation before it leaves the line. **Time
the leading edge, not the peak**, which is what the CFD already does; dispersion moves the peak
further behind the edge the further the wave has run, so the peak biases every station
differently.

#### 0.4.2 How far a stroke is heard

**The site decides that too.** Past a thousand kilometres a stroke comes in the waveguide between
the ground and the ionosphere. It spreads, it loses 2–5 dB a thousand kilometres by day and 1–3 by
night, and its frequencies travel at their own speeds, so the pulse draws out and its peak falls
faster than the loss alone would have it. Against what a site detects at, by
[`design/reach.py`](design/reach.py):

| the site detects at | which is | 30 kA by day | by night | 100 kA by day | by night |
|---|---|--:|--:|--:|--:|
| 10 nT | the noisy end of §0.4.1 | 250 km | 250 km | 800 km | 800 km |
| 1 nT | a quiet site | 1 200 km | 1 400 km | 2 500 km | 3 200 km |
| 0.1 nT | the sky in its loud hours and nothing else (§2) | 4 000 km | 6 000 km | 6 000 km | 10 000 km |
| 0.018 nT | the board alone, in the sky's quietest hours | 7 000 km | 11 000 km | 10 000 km | the whole globe |

**It is a model, good by day to a factor of two,** the loss at either end of its range. Its middle
is what a strong stroke did by day at four stations, 5.2 nT at 1 250 km and 0.52 at 4 480 (W. L.
Taylor, *J. Res. NBS* 64D, 1960): the four agree on its current within 15 %. By night two strokes of
known place and current fall inside it: 117 kA at 2 003 km gave 2.56 nT against 1.4–4.5, and 79 kA
at 2 213 km 1.15 against 0.8–2.6 (`design/noise.py`). Blitzortung gives its ferrite rods of 20 cm
1 000 km by day and over 2 000 by night.

### 0.5 Trimmed at commissioning · fixed at build

**Trimmed** — measured on site, recorded in the station database, no soldering:

- **the detection threshold** and the filter that evens the noise ahead of it, both learned from the
  site's own noise as it runs
- **the placement of the three 16 kHz analysis strips**, moved off local interference
- **the inter-loop crosstalk matrix**, measured once and inverted in software
- **the carrier list** — which the site actually receives, in-band and folded, so the
  node's notches are set once instead of hunted for
- **the range** — the relay at S1, open or closed (§2, *The range*)

**Fixed** — chosen here, changed only by a new build:

- **the antenna**, to §0.1
- **`Rf1` = 4.42 kΩ** and the relay's leg beside it — they set the two clips, ≈ 690 nT and ≈ 7.0 µT
- **the band, ≈5 kHz to 512 kHz**, and its upper half is shaped by the decimator, not by the RC
  chain of §0.2 (§2)

**Where adjustment lives.** Every operating point is reachable by an integer divide and a register
write, so a mode that turns out badly is a register, not a redraw. What sits in the signal path is
soldered, the relay at S1 apart:

| adjustable in firmware | soldered |
|---|---|
| `CLKIN`, the OSR, the speed mode, the filter | `Rf1` — the sensitivity, and with it the blind circle |
| which of the two ranges, by the relay | the relay's leg — how far apart they stand |
| the decimation ladder and every product it makes | `Cf1`, `Cf2` — the band |
| which strips the classifier compares | the series `Rs1` and the clamp |

**One survey before commissioning settles the site**: a spectrum sweep at the position gives the
QRN floor, the LF carriers received in band and folded (§5), the spectrum at the top of the band
that the clock-jitter table reads (§5), and — where Marconi shares the site — its medium-wave
strength and strong-carrier list. One instrument, one sweep, one record.

---

## 1. Board block diagram

```
                         TESLA — ONE BOARD, ONE plastic IP68 box, rods inside
 ┌────────────────────────────────────────────────────────────────────────────────────────┐
 │  3× IDENTICAL CHANNEL (one per ferrite rod)                                            │
 │                                                                                        │
 │   Rod k ─[Rs1+BAV199]─▶ [S1 THS4551 transimpedance, Cf1] ─▶ [RC ladder] ─▶             │
 │  (loop)                 [S2 THS4551 ×2, Cf2, VOCM=VCM] ─▶ U9 AINP/AINN                 │
 │   S1 carries a relay's leg across Rf1 and Cf1: the range, set once for the site        │
 │                                                                                        │
 │   U9 ADS127L18 or L14 ── DCLK, FSYNC, DOUT0..2 ─▶ U32 ─▶ ┌───────────────────────┐     │
 │      2²⁵/24 SPS, sinc4, OSR 12, REF6041 4.096 V          │  CM1, RK3506J         │     │
 │        ▲            ▲                ┌── MARK ───▶ U32 ─▶│  FlexBUS              │     │
 │  CLKIN │ 2²⁵   SPI4 │                │                   │  Linux: the ladder,   │     │
 │     ┌──┴────────────┴────────────────┴──┐◀─ U31, SPI0 ──▶│  the strips, the      │     │
 │     │  STM32H523: the clock, the time,  │── U31, UART0 ─▶│  detector, the edge,  │     │
 │     │  the bus, the relays, the NTCs    │── M_EN ─▶ U29 ▶│  the class            │     │
 │     └──┬──────────┬───────────┬─────────┘       5 V      └───────────────────────┘     │
 │     U25/U26     U25/U26      U27                                                       │
 │     NB IN       TIME OUT     PWR IN                                                    │
 │                                                                                        │
 │   POWER, §6:                                                                           │
 │     12 V → TPS629206 (FPWM, 2.5 MHz) → 5.4 V → 3× LP2985-5.0, π → 5.0 V analogue       │
 │     12 V → TPS629206 (FPWM, 1 MHz)   → 1.8 V: the H523, U9's IOVDD                     │
 │     12 V → TPS629206 (FPWM, 2.5 MHz) → 3.3 V: the interface, U9's AVDD2                │
 │     12 V → a filter → TPS62903 (FPWM, 2.5 MHz) → 5 V: the module alone                 │
 └────────────────────────────────────────────────────────────────────────────────────────┘
  The antenna (3 shielded ferrite loops, 120° azimuth) and 3 of the 4 temperature sensors are
  off the board but inside the same plastic enclosure; the unit's cables are its only
  penetrations. Against the noise inside one volume: the converters run in forced PWM at 1 and
  2.5 MHz, above the band, the module stands under a cover, and the rods sit at the frame's outer
  ends, as far from both as the frame allows.
```

---

## 2. One channel — the signal chain

Two **THS4551** FDAs per loop, fully differential end-to-end into the differential ADC.

```
 FERRITE LOOP (Mn-Zn μ≈800, ~150 t → L≈2.5 mH, SRF ≈285 kHz, Rw≈1.0 Ω, shielded/gapped Faraday → AGND)
                                        S1 : TRANSIMPEDANCE (current-mode, flat ∝ B)
        a ●───────────────── IN− ○──┐   ┌──[ Rf1 ]──┬──[ Cf1 ]──┐
                                 THS4551 #1 (FDA)    │           │
        b ●───────────────── IN+ ○──┘   │   OUT+ ○───┴───────────┼──► to S2 (+)
                              VOCM1 = 2.5 V (=VCM)  OUT− ○───┬────┼──► to S2 (−)
                                        └──[ Rf1 ]──┴──[ Cf1 ]──┘
   (across each Rf1 and Cf1: the relay's leg, 22 Ω — contact — 220 Ω ∥ 560 pF + 47 Ω, below)
   Loop is bridged ACROSS the FDA inputs (virtual short) → reads CURRENT. The loop's own
   inductance integrates dB/dt → OUT ∝ B (flat), no equaliser. Bias current returns through
   the DC-conductive winding, so an ordinary low-noise FDA is fine (no fA/electrometer part).

                                        S2 : ADC DRIVE (the RC ladder sits ahead of it)
   S1 ──[ Cin ]──[ RC ladder ]─[ Rg ]─ IN∓ ○──┐    ┌──[ Rf2 ]──┬──[ Cf2 ]──┐
                                           THS4551 #2 (FDA)     │           │
                                      VOCM2 = ADC VCM (2.5 V)   │  OUT+ ○─[Rs2]─► AINkP
                                                                │  OUT− ○─[Rs2]─► AINkN
                                           └──[ Rf2 ]──┴──[ Cf2 ]──┘
   (across the Rf2 legs: the two unpopulated clamp positions, a step of attenuation, §0.2)
```

### Values and the equation that sets each

| Part | Sets | Equation | Start value | Note |
|---|---|---|---|---|
| **Rf1** | S1 transimpedance gain | Z_t(flat) = Rf1·(N·A)/L | **4.42 kΩ** differential = **2.21 kΩ ×2** | the build constant — it sets the clip, **≈ 690 nT** on the prototype rod (§0.4). §0.2 for the factor of two |
| **Cf1** | first anti-alias pole | f = 1/(2π·Rf1·Cf1), **per leg** | **31 pF** differential → **62 pF ×2** (E24), 10 Ω in series with each | corner **1.16 MHz** — per leg, 2.21 kΩ against 62 pF; above the band, not at its edge (below). Also the stability element: against the winding's ~125 pF the minimum is **5.8 pF on the differential R** or **8.2 pF per leg** (`√(C_in/(2π·Rf1·GBW))`, GBW 135 MHz, *The differential convention*) — **31 pF keeps a margin of 3.8× to 5.3× under either convention, so which one the formula wants does not move the part**. The noise gain `1 + C_in/Cf1` is **5.0 on the differential Cf1**; where the loop closes is in *The range*, below |
| **the relay's leg** | the second range | closed, `Rf1`'s leg is 2.2 kΩ ∥ 242 Ω = 218 Ω, `Cf1`'s 622 pF | **22 Ω · 220 Ω · 560 pF · 47 Ω** | 20 dB down, the pole at **1.17 MHz** (*The range*, below) |
| (loop Rw/L + Rs1) | S1 lower corner | f = R/(2π·L) | ≈2.0 kHz | the antenna-level high-pass; **the resistor changes with the antenna** |
| **RC ladder** | inter-stage anti-alias | the two poles of the solved network | **270 Ω / 330 pF · 390 Ω / 330 pF** | poles **0.81 and 2.05 MHz** — the resistors do not move (they are part of the gain resistance), only the caps. Staggered against `Cf1`'s 1.16 and `Cf2`'s 1.17; the caps bridge the pair |
| **Rg** | S2 input R, ladder termination | gain = Rf2/(R1+R2+Rg) | **330 Ω** | the series sum is **990 Ω** — the ladder resistors are part of the gain resistance, so they cost no gain |
| **Rf2** | S2 gain | **×2.02** = Rf2/(R1+R2+Rg), **per leg** | **2 kΩ ×2** = 4 kΩ differential | the smallest gain that keeps the front end above the converter where a sferic has its energy. Stated both ways for the same reason Rf1 is |
| **Cin** | high-pass (4.9 kHz) | f = 1/(2π·(R1+R2+Rg)·Cin) | **33 nF** | AC-couples the chain; kills mains/sub-kHz |
| **Cf2** | closing low-pass pole | f = 1/(2π·Rf2·Cf2) | **68 pF** | corner **1.17 MHz** |
| **Rs2** | series into the ADC pins | — | **27 Ω** ×2 | the datasheet's input network has 22; the precharge buffers carry the rest |

**The chain's computed response** (0 dB = the 30–100 kHz plateau; analog only, before the sinc4
and the FIR):

| | dB |
|---|---|
| 5 kHz (band bottom) | −3.3 |
| 16 kHz (the low strip) | −0.3 |
| 256 kHz (the middle strip) | −0.7 |
| 504 kHz (the high strip) | −3.0 |
| **512 kHz (band top)** | **−3.1** |
| **886 kHz (what folds onto the band top)** | **−7.9** |
| 1 MHz | −9.6 |

**The four poles sit above the band, not at its edge.** What folds onto 512 kHz lies at 886 kHz, 1.7
times the band top, and no analogue filter passes the one and stops the other. So the chain is flat
across the band, and **what carries the folds is the converter's decimator** (*Aliasing*, §5). Group
delay runs from 1.6 µs at 32 kHz down to 0.45 µs at 512 kHz; below 10 kHz it rises on the high-pass
poles, which is the same measured curve.

The values are written as **computed (ideal) targets**; the parts land where E12/E24 lands, the
response floats ±1 dB with tolerance and layout, and none of it matters — **the node measures the
whole curve once and the FIR corrects it entire.** Accuracy lives in the digital correction;
the analog chain only has to be stable. Steeper skirts, if ever wanted, go to that linear-phase
FIR, **not** more analog poles.

### The band is 5 kHz – 512 kHz — timing is bought with bandwidth

The onset a CFD can resolve is **rise ≈ 0.35 / BW**, so the band *is* the timing floor:

| band top | rise | for comparison |
|---|---|---|
| 70 kHz | ~5 µs | |
| 250 kHz | ~1.4 µs | |
| **512 kHz** | **~0.68 µs** | Blitzortung's System Blue stops at 300 kHz |

**The FIR ends the band at 512 kHz,** and not the converter: its own Nyquist is 699 kHz, and what
stands between the two is heard and thrown away (§5). 512 is the round number the strips are laid
out against. The strips are recommended positions, not fixed ones.

### The three strips — width, default placement, and how far they move

**Everything the classifier computes, it computes from three narrow strips** (`DETECTION.md`, *The
strips*). They are cut digitally out of the converter's stream by mixing and decimation, so
their placement is firmware, not a component:

| | width | default | edges |
|---|---|---|---|
| **low** | 16 kHz | centre 16 kHz | **8 – 24 kHz** |
| **middle** | 16 kHz | centre 256 kHz | **248 – 264 kHz** |
| **high** | 16 kHz | centre 504 kHz | **496 – 512 kHz** |

**The defaults are a starting point and nothing more, the same on Tesla, Steinmetz and Jansky.** A
site's interference decides where the strips actually sit: PV inverters switch across 16–100 kHz,
broadcast carriers stand in the band and fold in from above, and what is clean in Bohemia is
occupied in Texas, on Kamchatka or in Australia. **Every strip moves anywhere inside 5 – 512 kHz** —
its mixer's sine comes out of a table — and moves again when the interference does.

**What a strip's height costs it — this is the table to read before moving one.** Interferers
fold onto `|f − f_DATA|`, so a strip with its upper edge at `f_top` receives its folds from
`f_DATA − f_top` upward. Against them stand the decimator's sinc4 and what the chain has left there;
the FIR that lifts the top of the band to flat lifts the fold with it, and that is taken off. The
converter's own noise rises steeply from 200 kHz up (§5), so height costs a strip its floor as well.
Computed by `design/chain.py`; the floors are the `ADS127L14`'s, then the `ADS127L18`'s:

| strip upper edge | folds arrive from | sinc4 | analog | the lift | **total** | floor of the strip | floor of 5 kHz to the edge |
|---|---|--:|--:|--:|--:|--:|--:|
| 24 kHz | 1374 kHz | −140.3 | −14.9 | +0.1 | **−155 dB** | 3.1 · 3.1 pT | 4.2 · 4.2 pT |
| 64 kHz | 1334 kHz | −105.3 | −14.3 | +0.1 | **−120 dB** | 1.0 · 1.0 pT | 4.7 · 4.6 pT |
| 128 kHz | 1270 kHz | −79.9 | −13.4 | +0.6 | **−93 dB** | 0.8 · 0.7 pT | 4.9 · 4.9 pT |
| 192 kHz | 1206 kHz | −64.6 | −12.5 | +1.4 | **−76 dB** | 0.8 · 0.7 pT | 5.2 · 5.0 pT |
| 264 kHz | 1134 kHz | −52.4 | −11.5 | +2.8 | **−61 dB** | 1.0 · 0.8 pT | 5.5 · 5.3 pT |
| 320 kHz | 1078 kHz | −45.0 | −10.7 | +4.2 | **−51 dB** | 1.5 · 1.1 pT | 6.1 · 5.6 pT |
| 384 kHz | 1014 kHz | −38.0 | −9.8 | +6.2 | **−42 dB** | 2.6 · 1.9 pT | 7.5 · 6.5 pT |
| 448 kHz | 950 kHz | −32.0 | −8.8 | +8.4 | **−32 dB** | 4.5 · 3.2 pT | 10.7 · 8.5 pT |
| **512 kHz** | **886 kHz** | −26.9 | −7.9 | +11.1 | **−24 dB** | **7.7 · 5.5 pT** | **16.9 · 12.6 pT** |

**The high strip starts at the top of the band,** as far from the low one as the band allows and
past the traps that end a power line's own carriers (`steinmetz/`). That is the noisiest place: a
strip there hears what is near and strong. What folds onto it stands at 886–902 kHz, two broadcast
channels, and a carrier is a fixed, permanently-on tone that one notch takes out (§5). **The lever
the site has is the strip itself:** moved down it gains protection fast — 9 dB at 448 kHz, 18 at
384, 28 at 320 — and the floor with it, 5, 9 and 14 dB.

### What the analogue filter can and cannot do

**The decimator carries the protection, and three things that would add to it were weighed:**

- **More poles.** They buy nothing here, and the arithmetic is exact rather than approximate. A
  flat passband fixes `n·(B/f_c)²`, so the attenuation just past the band is the same whatever the
  order: at 886 kHz the four poles give 7.9 dB, and any number of them would give 9.
- **Zeros — an elliptic filter.** An analog elliptic section is not linear phase, and a filter that
  rings *before* the event destroys the CFD edge the unit exists for; the family carries no
  inductors either.
- **The part's own wideband filter**, which is the sound-card answer — flat to 0.41 · `f_DATA`
  with a deep stopband. Two things exclude it: its output rate stops at **512 kSPS**, capping the
  band near **211 kHz**, and its long symmetric impulse response smears and pre-rings a µs-class
  edge (§4, *Tesla takes the sinc4*).

**And under all three: aliasing is irreversible.** Once folded, an interferer sits at a real in-band
frequency and no filter downstream — an FIR however long — separates it from signal there. That is
why the answer is placement and mobility rather than filtering, and why the station's own bucks are
kept out of the chain by distance and layout rather than filtered away — forced PWM at 1 and
2.5 MHz, above the band, and the bench criterion (§6; the family rule, `../galvani/README.md`,
*Converters and measuring boards*).

**The passband is flat as drawn, and the droop lever is closed.** Droop is corrected by the node's
FIR and a fold is not, so flatness could be traded for rejection by lowering the four corners
together — but the FIR restores the response and not the SNR: the converter's noise is generated
*after* the filter and comes back up with the signal, while the chain's own does not, and the
converter is the larger term over the upper band (§5). The trade, integrated per strip after the
FIR, field-referred, the four corners lowered by one factor (`design/chain.py`), with an
`ADS127L14`, the louder of the two converters:

| droop at 512 kHz | `Cf1` corner | at 886 kHz | at 1 MHz | low strip 8–24 | middle 248–264 | high 496–512 | 5–512 kHz |
|---|---|---|---|---|---|---|---|
| **3 dB — as drawn** | 1.16 MHz | −7.9 | −9.6 | 3.1 pT | 1.0 pT | **7.7 pT** | **16.9 pT** |
| 6 dB | 797 kHz | −13.7 | −16.0 | 3.1 pT | 1.1 pT | 10.7 pT | 22.0 pT (+2.3 dB) |
| 10 dB | 571 kHz | −20.5 | −23.4 | 3.1 pT | 1.3 pT | 17.2 pT | 32.9 pT (+5.8 dB) |

**What it buys against a fold it costs in noise, decibel for decibel:** six decibels of droop gain
2.9 dB at the top of the band and cost 2.3, ten gain 5.6 and cost 5.8. The chain stays flat.

**Moving a strip is a protocol act, not a rebuild.** Placement rides the front's registers — `SET
register value`, *"what a register means past the common map is the front glue's"*
(`../core/PROTOCOL.md` §5, §9) — one register per strip carrying its centre. Two consequences follow
from the protocol and are not this board's to choose: a runtime setting change **is a config in the
archive** (the head writes the new settings into the unit's file from that second, and a reader
applies them from there), and the node keeps no history of its own. That is exactly right here,
because every classifier feature is computed *in* the strips: a record is only interpretable against
the placement that produced it.

**The low end does not move.** 5 kHz is where sferic energy peaks and where the long paths live.

**The sinc4 is 8 dB down at the band top and that is not a defect.** The whole response — sinc4
droop, RC chain, tolerances — is one measured curve, and the node's linear-phase FIR corrects it
entire. The phase is linear at every step, so the CFD edge is untouched.

### The winding resonance is passivated, not avoided

The winding's ~125 pF self-capacitance would resonate the 2.5 mH near 285 kHz — inside the band.
It does not, because **S1's virtual short holds the winding at zero volts: a capacitance with no
voltage across it carries no current, and the tank never forms.** The current response `I = EMF/ωL`
stays flat past the resonance, which is what lets the band run to 512 kHz on the rod.

### Why the load is a virtual short and not a resistor

**Damping removes the peak, not the roll-off.** With any resistive load the flat region is bounded
above by `SRF`: past it the winding's own capacitance shunts the source and the current available
to the load falls as `1/ω²`, however heavily it is damped. *(And a 2 kΩ load would put the lower
corner at `R/2πL` = **127 kHz**, so the bottom of the band would rise with frequency. Flat from
5 kHz wants ≈ **78 Ω**, which is affordable on noise — 1.1 nV/√Hz — and fatal at the top.)*

**A virtual short holds the winding at zero volts, so its self-capacitance has no voltage across
it and draws nothing.** The flat band then runs until the amplifier stops holding that zero.

**Which has a number, and the same 125 pF sets it:**

```
f ≈ √( GBW / (2π · R_f · C_in) )        THS4551: GBW 135 MHz
```

**135 MHz, not the 150 on the front page** — that figure is the small-signal bandwidth at G = 1;
the gain-bandwidth product is 135 MHz. And `C_in` is **126.2 pF**: 125 pF of winding plus the
amplifier's own **1.2 pF** differential input capacitance (the datasheet gives 100 kΩ ∥ 1.2 pF).
The self-capacitance really is all coil.

| `R_f` on S1 | where the virtual short ends |
|---|---|
| 22 kΩ | 2.78 MHz |
| **4.42 kΩ — as built** | **~6.2 MHz** |
| 1 kΩ | 13.0 MHz |

**So the virtual short is not the limit — the feedback's own pole is.** At the built `Rf1` the
amplifier holds zero more than eleven times past the band top, and what actually bounds S1 is `Rf1 ·
Cf1` = 1.16 MHz, a corner put an octave above the band on purpose. Cutting the self-capacitance
still helps the coil; it buys the amplifier nothing it needs.

### The gain belongs in the first stage, and the clip spec is what sizes it

**Current mode costs no signal-to-noise.** Where the amplifier's voltage noise dominates — up to
100 kHz, where a sferic has its energy — the ratio is `ω·N·A·B/e_n` in either mode. What current
mode changes is the *shape* (flat instead of rising) and the *capacitance* (bypassed instead of
shunting).

**A second stage cannot improve what the first sets**, so `Rf1` decides the whole board — and it is
sized by one number, **the clip field.** With the relay open `Rf1` **4.42 kΩ** puts it at
≈ 690 nT on the prototype rod and the noise floor of 10–50 kHz at ~3 pT, where the sky's own lies
(*Sensitivity is bounded on purpose*, below). What range a 30 kA stroke reaches that field at is a
model output and is in §0.4, not a requirement.

### The range — a latching relay at S1

**Every board ships identical. The relay takes 20 dB off for a board under a power line, on a
vehicle or under a strong transmitter.** It is set by command and stays where it was put, power or
no power. Nothing switches it in service.

| | open | closed |
|---|---|---|
| `Rf1`, a leg, as S1 sees it | 2.2 kΩ | 218 Ω |
| the first pole | 1.17 MHz | 1.17 MHz |
| **clipping field** | **≈ 690 nT** | **≈ 7.0 µT** |
| S1 reaches its own rails, ±4.60 V, at | 1.58 µT | 15.9 µT |
| floor of 10–50 kHz, field-referred | 3.1 pT | **≈ 10.8 pT** |
| floor of 5–512 kHz | 16.9 pT — 5.6 the chain, 15.9 the converter | **≈ 163 pT** — 27 the chain, 161 the converter |
| what a program starts with | Tesla, Pip | Steinmetz |

Computed by `design/chain.py` with an `ADS127L14`; the `ADS127L18`'s pairs take 3 dB off the
converter's part. **The closed range costs reach only where nothing but the sky is heard:** the
floor of 10–50 kHz rises three and a half times, and four times that is 0.04 nT, still under what
any other site detects at (§0.4.2).

**It has to be S1.** With 2.2 kΩ alone S1 reaches its rails at 1.58 µT, so a resistor across `Rf2`
buys 7 dB of range and no more. With the relay closed the converter clips first, as it does with
the relay open.

**The contact switches the resistor and its capacitor together**, so the pole keeps its place. A leg
runs from S1's output through 22 Ω to the contact, then through 220 Ω, with 560 pF and 47 Ω in
series across it, into the summing node.

**S1 is stable in both positions.** On TI's model of the `THS4551`, over the parts' 5 %, 10–30 nH of
track and relay, 2–4 pF of stray at the contact and 5 pF more at the input:

| | the loop closes at | margin |
|---|---|---|
| no relay fitted | 67 MHz | 71° |
| open | 69–73 MHz | 50–68°, 62° at the values as drawn |
| closed | 53–58 MHz | 49–54°, 50° as drawn |

A step settles without overshoot in all of them, to 1 % in 0.6–0.7 µs. The response at 512 kHz moves
by less than 0.1 dB from one position to the other, so one measured curve serves both.

| | part | |
|---|---|---|
| **relay**, one a channel | **TE `IM41GR`** (Axicom IM), latching, one coil, two changeover contacts — one a leg; LCSC `C22418567` | 3 V coil, 90 Ω ±10 %, sets and resets at 2.25 V; ≤ 1 pF across an open contact, ≤ 2 pF contact to coil; operates in 3 ms, bounces 5 ms at the most; −40…+85 °C; SMT, 10 × 6 mm |
| **driver**, one for the three | **TI `DRV8210DRLR`**, LCSC `C3681297` | 1.65–11 V on `VM`, 1.76 A; asleep by itself with both inputs low, 55 nA at the most (SLVSFY8B, §7) |

**The three coils stand side by side on the one driver and change over together.** They run from the
3.3 V interface rail, never from the fronts': 110 mA, 165 mA at −40 °C, for one straight pulse of
20 ms, with 0.1 µF and 10 µF at the driver. With all else on that rail it is 342 mA of the
`TPS629206`'s 600, and 517 with a board on `TIME OUT` (§6). At +85 °C a coil asks for 2.8 V, its
copper's rise counted, and has 3.1. **No PWM on it** — its edges would land in the band.

**1 nF from each end of the coils to ground.** The coils are one net and the driver leaves it
floating while it sleeps, so S1's swing on one channel would pass to the next through the 2 pF
between contact and coil.

**Each relay stands beside its S1, on the same side as the other parts**, the two legs short and
alike, no plane under the summing nodes.

**The contact can change over in transport** (TE's sheet), so the firmware drives the relays to the
stored position at every start.

**The driver's two lines are `GAIN_SET` and `GAIN_RST`**, on PD10 and PD11 through two channels of
`U26` (§8): its inputs read high from 1.45 V, too near the processor's 1.8 V. The first closes the
contacts, the second opens them; both low, the driver sleeps. The relay's reset position is the
open one.

### S2 is ×2, and the converter is why

**The rule is the smallest gain that keeps the front end's noise above the converter's**, because a
converter that contributes nothing leaves nothing for analogue gain to rescue. **×2** keeps it so up
to 250 kHz, 195 with an `ADS127L14`, and at least 12 dB over it in 10–50 kHz; above that the
converter's noise rises too steeply for any gain the clip could pay for (§5). The ladder's series
resistors are part of the gain resistance (`R1`+`R2`+`Rg` = 990 Ω per leg against `Rf2` = 2 kΩ,
§0.2), so the ladder has no insertion loss to make back. The path's gain budget: rod → `Rf1` 4.42 kΩ
differential → chain ×2.02 → converter, clip at ≈ 690 nT exactly as §0.2 sizes it.

**And the virtual short is comfortable.** At the built `Rf1` = 4.42 kΩ it holds to ~6 MHz, an
order past the band top.

### Choosing an amplifier for S1 — one inequality

**At the bottom of the band, where a sferic has its energy, the front end is the limit, and within
it one term is the whole story.** At `Rf1` = 22 kΩ, where the terms separate most clearly:

| | `e_n` × noise gain | `4kT·Rf` | `i_n` × `Rf` |
|---|---|---|---|
| 5 kHz | **927.7 nV** | 19.1 nV | 11.0 nV |
| 50 kHz | **95.7 nV** | 19.1 nV | 11.0 nV |
| 250 kHz | 21.8 nV | 19.1 nV | 11.0 nV |

The amplifier's voltage noise against the coil's 78 Ω at the bottom of the band is forty times
everything else, and because the density there is thirty times higher, it carries the integral. At
the built 4.42 kΩ it is five times smaller and the resistor's a little over two, so the two meet at
100 kHz. Input-referred this is `B_n = e_n / (ω·N·A_eff)` — the two levers are `e_n` and the
antenna.

**A candidate part must stay voltage-noise-limited across the band**, which is one inequality:

```
i_n  <  e_n / (2π · L · 2¹⁹)  =  e_n / 8235
```

| `e_n` | `i_n` must be under |
|---|---|
| 3.3 nV/√Hz | 0.40 pA/√Hz |
| 2.2 nV/√Hz | 0.27 pA/√Hz |

The `THS4551` is 3.3 nV / 0.5 pA — at the widened band top it sits at its own bar rather than under
it, which is parity at the one frequency; `e_n` still carries the integral. **The trap is that
almost every FDA below 2 nV is bipolar with 2–11 pA**, and `i_n` × `Rf1` is expensive here — that is
exactly what disqualified the `THS4541`. Low `e_n` *and* low `i_n` together means a FET input, and
those are few.

### Sensitivity is bounded on purpose

**There is nothing to win below the sky and a great deal to lose.** The stop rule already says it —
once the electronics sit under atmospheric QRN, stop. Where that is, strip by strip, the sky after
ITU-R P.372-14, Figure 2, for a vertical field over ground, from its quietest hours (exceeded 99.5 %
of the time) to its loudest (0.5 %):

| strip, 16 kHz wide | the board | the sky |
|---|--:|---|
| 8–24 kHz | 3.1 pT | 0.6 to 24 pT |
| 248–264 kHz | 0.8 pT, 1.0 with an `ADS127L14` | up to 4.0 pT |
| 496–512 kHz | 5.5 pT, 7.7 with an `ADS127L14` | up to 1.6 pT |

**At the bottom of the band, where a sferic has its energy and the amplitude is taken, the board
lies between the sky's quiet hours and its loud ones,** and in the middle strip a loud hour still
stands over it. **At the top the converter's noise decides, always:** what a pulse has there is
heard only from near and strong, and it is the rise time's, never the reach's.

The reason to stop is not economy. **A receiver
quieter than the sky does not hear more lightning; it hears everything local instead**: mains
switching, motors, fences, drives, the station's own converters. Every one of those becomes an
event the classifier has to reject and a candidate for the frame budget.

The bounds are already in place and they are three: **the analogue gain**, which decides whether
the floor at the converter is the sky or the electronics · **the detection threshold**, learned
from the site's own noise as it runs rather than set by hand · and **the emission rule**, four
records per source a second. **The gain must not chase a site quieter than the design assumed —
the threshold is what follows a quiet site, not `Rf2`.**

**What the bound costs.**

- **N stays at 150 turns.** More turns buy next to no reception where the reach is (the low strip's
  floor is the sky's own size) and double every in-band carrier at S1 — the stop rule decides
  (`CONSTRUCTION.md`, *The stop rule*).
- **DCF77 is in-band and harmless.** The converter holds a strong local carrier and a weak distant
  sferic 60–80 dB apart at once; with the clip at 690 nT even a station one kilometre from
  Mainflingen sees the carrier 40 dB under the rail. MSF/WWVB 60 kHz, RBU 66.66, BPC 68.5 and the
  129–139 kHz telecontrol carriers arrive on the same argument.
- **The unit learns the band.** The filter that evens the noise, the running floor and the count
  over the mains cycle follow what the site puts in 5–512 kHz; nothing about them is compiled in.

**This same band carries the SID channel, and the SID channel is Pip's program on this board** — no
added parts: the carriers sit inside the band, the identical analogue front feeds the carrier
trackers (≤ 8, `pip/FIRMWARE.md`), and the board and the record
contract are the same under either program. Tesla's program tracks no carriers — during the storms
and arcing it exists for, they are the quietest thing in the band.

**Tolerances / dielectrics:** Rf/Rg **1 %** (a *ratio* sets the gain, so even 5 % is fine); `Rs1`
and `Rs2` 1 % thick film, JLCPCB Basic or Preferred, as §0.2 has them. Small caps **C0G/NP0** (Cf1,
Cf2 — they hold the corner over temperature and are low-loss). **Cin: X7R is fine** (it only sets
the 4.9 kHz mains-killer HP); make it **C0G only if you want that corner pinned** — X7R drifts ±15 %
over temperature. What each part is at JLCPCB, Basic or Extended, §9 says.

**FDA supply = single +5 V, VOCM = 2.5 V**: the converter runs 0–5 V with its common-mode at ≈2.5 V,
so a single +5 V rail with VOCM tied to the ADC's VCM is the standard, lower-parts driver topology —
one fewer rail, no negative LDO. The loop simply floats at the 2.5 V common mode (differential
signal unaffected). THS4551 max supply 5.4 V → +5 V is in range.

---

## 3. The channels — three rods

**Three identical copies of §2, one per rod.** On the `ADS127L14` each has one input of the
converter and the fourth is powered down; on the `ADS127L18` each has two (§4, *One board for
both*).

**Why three and not four.** A rod's pattern is a figure-8 and the station detects **per rod**,
because the CFD needs one clean edge and combining channels as RSS destroys the timing. Under
per-rod detection three rods at 120° dip to **−1.25 dB** in the worst direction (three axes 60°
apart, `sin 60°`) and four on the frustum at 90° dip to **−3.0 dB** (`sin 45°`), because for a
horizontally-arriving wave the four axes at 90° azimuth give only **two** distinct responses: the
coupling is `cos θ · |sin(α − φ)|`, and α and α + 180° give the same number. Four rods at 45° would
be four distinct axes and −0.69 dB — 0.6 dB over three, not worth a channel. **The fourth rod is
four distinct sensors only for an elevated arrival**, and elevated arrivals come from inside the
blind circle, which is given away anyway.

**And the dip does not cost what it looks like.** −1.25 dB is 1.15× of range in one azimuth, and
this station is not range-limited — it joins an existing network rather than extending one. A dip
only matters when the far edge of coverage is the constraint, and here it is not.

Fixed inter-rod crosstalk is a constant linear mixing → measured once at commissioning and inverted
in software on the node, so the three front-ends need only be **stable and identical to each
other**, not perfectly decoupled. Lay them out as matched as practical (same routing, same part
lots).

---

## 4. The converter — `ADS127L14` or `ADS127L18`

Four channels or eight, sampled together, 24-bit ΔΣ, differential inputs, dynamic range **96.0 dB at
the board's operating point**, two channels to a rod, and 93.0 with one (sinc4, OSR 12, max speed —
the part reaches 130 dB at OSR 4096 and 4 kSPS), THD −106 dB typical at max speed on 4.096 V
(SBASAM0B, §5.5). Both are the same package, **RSH (QFN, 56-pin, 7 × 7 mm)**, and differ in twelve
pins; the order codes are **`ADS127L14IRSHR`** and **`ADS127L18IRSHR`**. **The board carries the
`ADS127L18`**; the `ADS127L14` stands in where the other is not to be had.

**Two digital filters, and the data-rate ceiling is the filter's, not the part's:**

| filter | lowest OSR | ceiling | shape |
|---|---|---|---|
| **wideband, linear phase** | 32 | **512 kSPS** | flat to 0.41 × `f_DATA` |
| **low-latency sinc4** | 12 | **1365 kSPS** max-speed · **1066 kSPS** high-speed · 533 mid · 133 low | short impulse response, −3 dB at 0.227 × `f_DATA` |

**The factor of two is a divider in the clock tree, not a property of the OSR.** `CLKIN` becomes
`f_CLK`; the modulator runs at `f_MOD = f_CLK / (CLK_DIV · 2)` and the filter decimates *that* by
the OSR, so `f_DATA = f_CLK / (CLK_DIV · 2 · OSR)`. **`CLK_DIV` is 1 on this board** — the
divide-by-1 setting is also what removes the synchronisation uncertainty a divided clock carries —
so the working form is `f_DATA = f_CLK / (2 · OSR)`. At the board's `CLKIN` of 2²⁵ the
wideband filter's lowest OSR lands on 2¹⁹, whose Nyquist is below the band top — so the filter
choice is forced as well as preferred (§5).

**Tesla takes the sinc4, and for the signal rather than for the rate.** The wideband filter's
long symmetric impulse response smears a µs-class event across its whole length and rings
*before* it; a sinc4 is short and still linear phase, so the group delay the CFD edge depends on
stays flat. Its passband droop is corrected by the node's FIR, which is where the shaping lives
anyway.

### One board for both

**The `ADS127L18` takes the mean of two channels in itself** (`AVG_MODE` 01b in `GEN_CFG2`; SBASAM0B
§7.4.8): 0 and 1, 2 and 3, 4 and 5. Each rod goes into a pair, the converter's noise falls by 3 dB,
and the lanes are the same three.

| | `ADS127L14` | `ADS127L18` |
|---|---|---|
| rod 1, `ROD X` | channel 0 | channels 0 and 1 |
| rod 2, `ROD Y` | channel 2 | channels 2 and 3 |
| rod 3, `ROD Z` | channel 1 | channels 4 and 5 |
| the lanes `DOUT0` · `DOUT1` · `DOUT2` | rods 1 · 3 · 2 | rods 1 · 2 · 3 |
| powered down | channel 3 | channels 6 and 7 |
| noise · dynamic range | 65.1 µV · 93.0 dB | 46.0 µV · 96.0 dB |
| the field's floor over 5–512 kHz | 16.9 pT | 12.6 pT |
| `AVDD1` with the reference · `AVDD2` · `IOVDD`, at the most | 25 · 15 · 4 mA | 49 · 31 · 6 mA |

**Eight places for 0 Ω, four of them fitted, say which part it is:**

| from | with the `ADS127L14` to | with the `ADS127L18` to |
|---|---|---|
| `AINP1` 41 and `AINN1` 42, two places each | rod 3 | rod 1 |
| pins 33 and 35 joined, 34 and 36 joined, two places each | `AVSS`, which is what these pins are there | rod 3 — they are `AINP5`, `AINP4`, `AINN5` and `AINN4` |

**The program learns it from `DEV_ID` (00h)**, 04h or 06h, before it writes anything, and sets the
pairs, the channels put to sleep and the order of the lanes by it. `REV_ID` (01h) is the die
revision and TI changes it without notice, so nothing may depend on it. **What the pairs are worth**
lies above 200 kHz, where the converter's noise rules (§5): the high strip and the edge of a weak
pulse. Detection and amplitude gain nothing one would notice, because there the noise is the
amplifiers' and the sky's. The pairs are the choice for their price: the next better converter costs
several times as much and is no better where the lightning is ([`WHY.md`](WHY.md), *Converter and
rates*).

### Its supplies, reference and inputs

- **Supplies:** `AVDD1 = +5.0 V`, **`AVDD2 = +3.3 V` off the interface rail through the shielded 2.2
  µH, 2× 10 µF + 100 nF and the bead into 100 nF** — 20 µF puts the corner at ~24 kHz with a Q of
  ~3, ~80 dB at the buck's 2.5 MHz; the sheet allows 1.74–5.5 V — `AVSS = 0 V = AGND`, **`IOVDD =
  +1.8 V`**: the digital interface is **1.8 V CMOS only**, 1.65–1.95 V, and `IOVDD` also feeds the
  converter's digital core through an internal regulator, so the rail carries more than pin drive.
  Every line of the converter therefore lives at 1.8 V, the H523's pins with it (§8). **`IOVDD` ≤
  6 mA**: 0.8 mA a channel at max speed on the sinc4 (SBASAM0B §5.5, the row at OSR 32) and ~1.2 mA
  of line drive (`DCLK` at 2²⁵ and the lanes on ~10 pF each). **`AVDD2`'s rejection is ≥ 105 dB from
  dc to 100 kHz and ≥ 85 dB to 1 MHz** (SBASAM0B Figure 5-65), so what the communication boards draw
  from the same rail reaches the conversion 100 dB down — 10 mV of ripple is 0.1 µV against the
  converter's 46.
- **Reference: `REF6041`, external, and the part needs one** — neither part carries a reference
  of its own; `REFP`/`REFN` are inputs (SBASAM0B §7.3.2). The `REF6041` is TI's own pairing for the
  part (SBASAM0B Figure 9-1): 4.096 V ±0.05 %, 5 ppm/°C, 5 µV RMS integrated noise, and an output
  stage built to drive a sampled reference pin, stable on 10–47 µF (SBOS708C).

  | | |
  |---|---|
  | `VIN` | the converter's 5.0 V `AVDD1` rail — `VOUT` + 0.25 V to 5.5 V is its window, so 5.0 V has 0.65 V to spare; ≤ 1.1 mA |
  | `EN` | to `VIN` — never switched from a pin |
  | `SS` | open — the characterised condition, 10.5 mA short-circuit limit; the load is 3 µA a channel |
  | `FILT` | **1 µF** X7R to ground — the sheet's minimum for stability |
  | `OUT_F` · `OUT_S` | two traces to **22 µF** X7R at the converter's `REFP` (49, 50), the sense taken at the capacitor |
  | `GND_F` · `GND_S` | one plane, run to the capacitor's ground and to `REFN` (47, 48) — `REFN` is `AVSS` |
  | `VIN` bypass | 100 nF at the pin |
  | package | VSSOP-8, `DGK` |

  **Rejection of its supply is 60–75 dB across the band** (SBOS708C Figure 6-15), and what it
  rejects is an LDO's output, not a buck's. A disturbance on the reference scales the signal, not
  the floor: 5 µV on 4.096 V is 1.2 ppm of the reading.

  **4.096 V and not 2.5 V, for the swing**: ±4.096 V about `VCM` 2.5 V asks 0.45–4.55 V of each leg,
  and the `THS4551`'s 0.20–4.80 V on a single +5 V covers it with 0.25 V to spare (§0.2); a 2.5 V
  reference clips 4.3 dB earlier for the same `Rf1`, and `AVDD1` as the reference leaves the top
  0.7 dB out of the amplifier's reach and puts the converter's own switching load on it. **Accuracy
  is not what picks it**: amplitude is calibrated per rod against a ferrite whose µ(T) moves by
  percent and the classification is relative; a precision reference without an output stage would
  want an op-amp beside it and buy nothing measurable.
- **VCM:** the converter's own **`VCM` output pin** drives both stages' `VOCM` — 2.5 V, the middle
  of `AVDD1`, 0.1 mA in the §6 draw table; no buffer and no divider on the board.
- **Inputs:** from the three S2 outputs through `Rs2` (§0.2). **The input precharge buffers are
  ON**, which is what makes a resistive source on these pins legitimate at all:

  | max-speed mode (SBASAM0B, §5.5) | differential input current | as an input resistance |
  |---|---|---|
  | buffers **off** | 125 µA/V, drift 5 nA/V/°C | **8 kΩ** — a signal-dependent load that would also change with the speed mode |
  | buffers **on** | **±2 µA**, drift 20 nA/°C | fixed current, no voltage dependence |

  Through the **54 Ω** source the pins actually see (`2·Rs2`), the fixed ±2 µA leaves **108 µV** of
  DC offset and 1.1 µV/°C of drift, twice that where a rod drives a pair, both out of band. The `2×`
  input range is offered only with the buffers off, which is one more reason not to use it.
- **Digital: the frame-sync data port into the module**, the configuration port beside it, no `DRDY`
  (§8). Mode and OSR are set by the H523 at boot.
- Run **flat-out** — no decimation past what the OSR gives. The narrowing into products belongs in
  the node (§5), and the filter that preserves the CFD edge is the **sinc4**, chosen above.

### The pins — RSH, VQFN-56, SBASAM0B Table 4-1 and Table 9-3

| pin | name | on this board |
|---|---|---|
| 43 · 44 | `AINP0` · `AINN0` | rod 1, from S2 through `Rs2` |
| 41 · 42 | `AINP1` · `AINN1` | through the places for 0 Ω: rod 3 or rod 1 |
| 39 · 40 | `AINP2` · `AINN2` | rod 2 |
| 37 · 38 | `AINP3` · `AINN3` | rod 2, beside the pair above; powered down on the `ADS127L14` |
| 35, 33 · 36, 34 | `AVSS`, or `AINP4`, `AINP5` · `AINN4`, `AINN5` | through the places for 0 Ω: `AVSS` or rod 3 |
| 29–32 | `AVSS`, or `AINN7`…`AINP6` | `AVSS`; channels 6 and 7 are powered down |
| 49, 50 | `REFP` | the `REF6041`'s `OUT_F`/`OUT_S` node; **2.2 µF** X7R to `REFN` at the pins (the value with the `REFP` buffer on) beside the reference's 22 µF |
| 47, 48 | `REFN` | `AVSS`, run straight to the reference's ground pins |
| 46 | `VCM` | both stages' `VOCM` |
| 23, 24 | `AVDD1` | 5.0 V; **2.2 µF** to `AVSS` pin 22 |
| 25 | `AVDD2` | 3.3 V through the filter of §6; **2.2 µF** to `AVSS` pin 22 at the pin, the 100 nF behind the bead beside it |
| 26, 27 | `CAPA` | the internal analogue regulator; **10 µF** to `AVSS` pin 28, no load |
| 20 | `CAPD` | the internal digital regulator; **2.2 µF** to `DGND` pin 21, no load |
| 18, 19 | `IOVDD` | 1.8 V through the filter of §6; **2.2 µF** to `DGND` pin 17 |
| 22, 28, 45, 51 · pad | `AVSS` | the one ground plane; 45 and 51 take no capacitor (Table 9-3) |
| 17, 21 | `DGND` | the same plane, joined at the converter |
| 54 | `MODE` | **to `IOVDD`** — SPI programming mode; the pin straps `OSR0`/`OSR1`/`FLTR`/`SPEED`/`TDM`/`HDR` mean nothing in it |
| 55 · 56 · 1 · 2 | `CS` · `SCLK` · `SDI` · `SDO` | the configuration port, `SPI4` of the H523 (§8); 100 kΩ from `CS` to `IOVDD` |
| 16 | `CLKIN` | MCO1 of the H523, 2²⁵ |
| 14 · 15 | `DCLK` · `FSYNC` | the data port's clocks, out (§8) |
| 6 · 7 · 8 | `DOUT0` · `DOUT1` · `DOUT2` | the three rods' lanes, out (§8) |
| 9 | `DOUT3` | the lane of nothing — not connected |
| 10 · 11 · 12 · 13 | `GPIO4` · `GPIO5` · `DIN1` · `DIN0`, or `DOUT4`…`DOUT7` | **100 kΩ to `DGND` each** — TI's own layout holds these pins so none floats if it is ever programmed as an input |
| 3 · 4 | `GPIO0` · `GPIO1` | not used in SPI mode; 100 kΩ to `DGND` |
| 52 · 53 | `RESET` · `START` | PE15 · PE10, 100 kΩ to `DGND` each: while the processor is in reset, its pins open, the converter stays in reset too |
| 5 | `ERROR` | open-drain, **to PE7** on EXTI, falling edge; the part's own 100 kΩ pull-up to `IOVDD` holds it high, no part on the board — low is any `STATUS` flag set (below) |

**The supplies need no sequencing** (§9.3): any order, any ramp, as long as no input rises above
its own supply. The front ends and the converter stand on three regulators, so the two of the front
ends start last: their `ON/OFF` hang on the 5.4 V buck's `PG` with 10 kΩ to the 5.4 V, the
converter's on its own `VIN`, and S2 never drives an unfed input. The edge has to be a fast one: a
driven `ON/OFF` asks for 40 mV/µs (SNVS018AB), and a rail in its soft start gives 8.

### The fault channel — the `ERROR` pin, and `STATUS` read on its edge

**The `STATUS` register (02h) carries the device's faults, every flag in it is `R/W1C`** — the
hardware holds the event until firmware writes a one — **and the `ERROR` pin is their OR** (SBASAM0B
§7.4.9.1): open-drain, pulled up inside to `IOVDD`, driven low while any of the seven flags is set.
**It lands on PE7 on EXTI, falling edge, so in operation nothing is polled**: the configuration port
is silent beside a running modulator but for `CLK_CNT`, one register once a second (below). On the
edge the H523 reads `STATUS` once, clears it, and **tells the module which round it fell in** — for
an event record that is the right granularity: what the record wants to know is that *this event*
was taken under a fault, not which sample it landed on. The pin stays low while a flag's cause
persists, so a flag that cannot be cleared keeps the edge from coming back and is reported once, not
in a loop.

| bit | flag | what it witnesses |
|---|---|---|
| 6 | `ALV_FLAG` | analog supply low voltage, tripped at 2.17 V typical — a witness that `AVDD1` is missing, not that it is weak |
| 5 | `POR_FLAG` | the ADC reset itself: power-on, `IOVDD` brownout, or a commanded reset |
| 4 | `SPI_ERR` | config-port CRC error, enabled by `SPI_CRC_EN` |
| 3 | **`REG_ERR`** | **register-map CRC over 08h–50h**, enabled by `REG_CRC_EN` |
| 2 | `ADC_ERR` | internal ADC error. Read-only, and **only a reset or a power cycle clears it** — the pin stays low until then |
| 1 | `ADDR_ERR` | an invalid register address was used (valid range 00h–50h), enabled by `SPI_ADDR_EN` |
| 0 | `SCLK_ERR` | the config port was clocked a number of cycles that was not a multiple of eight, enabled by `SCLK_CNT_EN` |

**`REG_CRC_EN` is the one to turn on and the reason is the deployment.** The configuration is
written once at boot and the part then runs for months unattended. A flipped bit in the OSR, filter
or gain registers would not stop anything — it would produce plausible, wrong data indefinitely, and
nothing else in the chain can see that. The register-map CRC is the only thing that can.

**Two traps in the boot sequence, and both are silent if missed.**

- **`ALV_FLAG` and `POR_FLAG` reset to 1b**, so `ERROR` is low from power-up. Until boot clears
  them they mean nothing, and the EXTI is armed only after the clear.
- **Three flags block register writes while they are set** — `SPI_ERR`, `ADDR_ERR` and `SCLK_ERR`,
  each once its check is enabled: the SPI CRC (`SPI_CRC_EN`, which this board turns on), the address
  range (`SPI_ADDR_EN`) and the SCLK count (`SCLK_CNT_EN`), which it does not. Only `STATUS` itself
  stays writable. **A single config-port error therefore makes the whole configuration silently
  fail**, so boot must clear `STATUS` *before* it writes anything else, not after.

**No header rides with the samples.** The frame at OSR 12 has 24 bit-times and all of them are data
(§5), so the status byte `DP_STAT_EN` would add has no room, and the fault channel above stands in
its place. **A clipped sample is told by its code**: the modulator saturates about 1 dB above full
scale and S2's own rails stand there too, so a sample within 0.1 % of full scale counts as clipped —
on a pair too, whose two channels see one voltage (`FIRMWARE.md` §6, §9). **A shifted lane is told
by the time marks and by its content**: the frame sync opens each word anew, so a lost bit costs one
sample, and a lost sample shows between two marks (§8).

**`CLK_CNT` (03h) is a free check that the ADC is getting the clock the MCU thinks it is sending.**
It counts at `f_CLK / 32`, rolling over, and is enabled by `CLK_CNT_EN`. Here that is 2²⁵/32 = 2²⁰
Hz, so **in one second it advances 1 048 576 counts — exactly 4096 × 256, so an 8-bit counter read
one second apart returns to the same value.** One count is 0.95 µs, so two reads of the program
differ by its own delay: within 64 counts, 61 µs, the clock is right, past them it is not what it
should be. **The sheet reads the counter only while the part is converting and with `SCLK` at
`f_CLK / 32` or faster** — `SPI4` runs at 2.1 MHz, against 1.05 MHz.

**Three more facts of the sheet that the boot stands on.** The part is reset by `RESET` held low for
**4 `CLKIN` cycles** at least and is ready **104 cycles after the rise** — the interval is counted
in `CLKIN`, so the reset is released and the registers written with `CLKIN` running, never before it
(`FIRMWARE.md` §2). **A write to any register from 08h to 50h restarts every channel and loses the
alignment to `START`**, so configuration happens before `START` and a reconfiguration in service is
a restart, `START` low and high again and the samples' phase measured anew (`FIRMWARE.md` §4). **The
configuration port is SPI mode 1** — `CPOL` 0, `CPHA` 1, `SCLK` idle low, data launched on the
rising edge and read on the falling.

---

## 5. Clock — phase-locked to the network

**The whole tree is binary, from the TCXO to `CLKIN`, and `CLKIN` falls out as a divider.** What
arrives on the pin is the wire's 2²² (`../kronos/HARDWARE.md`), and one PLL of the H523 makes
everything from it:

```
the wire 2²² ──► HSE ──► PLL1 ×128 ──► VCO 2²⁹ ──┬── P ÷4 ──► core 2²⁷
                                                 └── Q ÷16 ──► MCO1 ──► CLKIN = 2²⁵ = 33.554432 MHz
```

**One PLL doing one job.** Every sample is phase-locked to network time: it takes exactly 24 bit
clocks of 2²⁵, a round of 1/128 s has 2¹⁸ of them, and so a strike's timestamp is a count and is
never resampled. **The clock is the H523's and not the module's**, which runs on a crystal of its
own; a restart of Linux does not stop the converter.

**The line clock arrives on the HSE bypass input, and what this board needs from it is the
levels.** There is no crystal for it on this board: the wire carries 2²² = 4.194304 MHz and it
enters the clock-pin switch like every node's does, 4.9 % over the pin's floor of 4 MHz. DS14540
Rev 3, Table 38, asks `VHSEH` ≥ 0.7 `VDD` = **1.26 V**, `VHSEL` ≤ 0.3 `VDD` = **0.54 V**, and a high
or low time above **7 ns** against the wire's 119 ns half-period. Plain 1.8 V CMOS out of the
receiver meets all three with room.

**The part divides by two on top of the OSR** — it is a divider in the clock tree ahead of the
modulator (§4). With `CLK_DIV` = 1 as drawn:

```
f_DATA = f_CLK / (2 · OSR) = 2²⁵ / 24 = 1 398 101.33 SPS
```

Read off the datasheet's own noise tables — max speed at 32.768 MHz with OSR 12 gives 1365.3 kSPS,
and OSR 4096 at 3.2 MHz gives 0.39 kSPS. **Both fit only with the factor of two**, and it is easy
to lose.

**It is the fastest the part goes, and the distance to the folds is what it is for**: from 886 kHz
up instead of from 536.6 at OSR 16. Seven tenths of the converter's noise power stand between 512
and 699 kHz, where the program cuts them off; the band itself is no noisier than at OSR 16
([`WHY.md`](WHY.md), *Converter and rates*).

**`f_CLK` = 2²⁵ is inside the part's window.** The **32.768 MHz** in the filter tables is the
*nominal*; §5.3
Recommended Operating Conditions gives max-speed mode as **0.5 / 32.768 / 33.66 MHz**, so 2²⁵ =
33.554432 MHz sits **0.31 % under the maximum**. The clock is synthesised from a crystal-disciplined
timebase, so there is no tolerance to eat that margin.

**The rate is not a power of two, and nothing asks it to be.** 2²⁵ / 24 is 4/3 of 2²⁰; the program's
ladder brings it to binary rates by one step of four to three (`DETECTION.md`), and the time is
counted in bit-clocks, of which there are 2²⁵ a second.

**The delay of an edge** is the sinc4's group delay, `2 · OSR − 2` = 22 modulator cycles, 44 clocks,
with the 39 clocks of pipeline the datasheet's latency table carries over the impulse response and
the 8 of the input buffers (its note 1): 91 clocks, **2.71 µs** — `LAT`'s converter term
(`FIRMWARE.md` §5).

**Sinc4 passband at `f_DATA` = 2²⁵/24:** −3 dB at **317.7 kHz** = 0.2272 × `f_DATA`, −8.0 dB at the
512 kHz band top. The droop is corrected by the node's FIR; the phase is linear, so the CFD edge is
untouched. **The same curve is the alias filter** (§2).

### Aliasing — the fold band is medium wave, and the answer is the decimator plus notches

An interferer at `f` folds onto `|f − 1 398 101|`, so where it stands decides what it does:

| it stands at | it lands at | what takes it |
|---|---|---|
| 512–699 kHz | where it is, above the band | the FIR that ends the band at 512 kHz |
| 699–886 kHz | 512–699 kHz | the same |
| **886–1910 kHz** | **the band** | the decimator's sinc4 and the chain: 24 dB at 886 kHz, 42 at 1014, 51 at 1078, 76 at 1206 (§2) |

**So the lower third of the medium waves never reaches the band, and what lands at its bottom**,
where a sferic has its energy, comes from 1350–1390 kHz and **is taken down the most**. What is left
stands on two things:

- **the spectrum** — MW is sparse and dying; a realistic site hears a handful of carriers, not a
  wall, and only the ones that fold *into a strip* matter at all;
- **the notches** — a folded broadcast carrier is a fixed, coherent, permanently-on tone on a
  computed raster, 9 kHz or 10 kHz in the Americas. One biquad per carrier removes it entirely
  rather than trading it against noise.

**The `Cd` footprint across `AIN±` stays unpopulated** (§0.2) — fitted, it is a fifth pole at
1.34 MHz that takes 1.6 dB at 886 kHz and 0.6 dB of the band top; a station under a transmitter
closes the relay at S1 and sets the notches instead. **Commissioning records which carriers the
site receives**, in band and folded alike, beside the crosstalk matrix; the notches are set from
that list.

### Clock jitter — the datasheet's number, and what this board's clock costs

**The datasheet asks for `CLKIN` jitter below 10 ps RMS at a 200 kHz signal frequency**, and `CLKIN`
here is the H523's MCO. Aperture jitter becomes noise as `SNR = −20·log₁₀(2π · f · t_j)`, so at the
top of the band, against the 56.4 µV of the full-band product below (`design/chain.py`):

| at the 512 kHz band top | full-scale sine | the real ceiling — a carrier ≥ 40 dB under clip (§0.4) |
|---|---|---|
| to reach the pair's own 96.0 dB | 4.9 ps | — |
| to equal the band's noise — a **3 dB** loss | 6.1 ps | **605 ps** |
| to cost the band 0.5 dB | 2.1 ps | 211 ps |
| to cost the band 0.1 dB | 0.9 ps | 92 ps |

**Read against a full-scale sine the requirement is absurd — and no full-scale sine exists.**
Aperture noise is proportional to the amplitude and frequency of what is present, the datasheet's
figure is written for a full-scale tone, and §0.4's own bound says nothing man-made comes within
40 dB of the clip (DCF77 at one kilometre). At −40 dBFS the allowances multiply by 100. Tesla's
spectrum peaks at the bottom of the band besides, and jitter noise falls with the content's
frequency.

**The source's own number is the error the clock gathers, not the step from one period to the
next.** The PLL runs 4.194304 MHz (the 2²² line clock, inside the 2–16 MHz PLL window) × 128 =
536.9 MHz (inside the 128–560 MHz VCO range). DS14540 Rev 3, Table 46, gives it ±15 ps from cycle to
cycle, and over the long term ±0.2 % at a 2 MHz input and ±0.8 % at 16 without saying of what. Read
as a share of the input's period, the one reading in which the two rows agree, that is **0.5–1 ns**:
a carrier 40 dB under the clip at the very top of the band then costs the whole band 2.3–5.7 dB, and
DCF77's at 77.5 kHz 0.3 dB at most. It is measured on the bench, with one clean tone.

**The site's spectrum at the top of the band decides it** — the commissioning survey (§0.5): a
strong carrier high in the band raises the floor round itself, and no filter takes that noise out
again.

**The clock's two halves are inside the part's limit, narrowly.** In max-speed mode it asks 13.2 ns
of each (SBASAM0B, *Timing Requirements*); half of 2²⁵ is 14.9 ns, and at the 45 % the processor's
pin is specified to (DS14540 Rev 3, Table 61, note 2) 13.4 are left.

### One stream, several products — the decimation belongs in firmware, not in the sample rate

**The converter delivers one wide stream and the node makes as many products from it as it has
jobs.** Each job wants a different bandwidth, and narrowing costs nothing but arithmetic:

| product | chain | converter | total | vs the full band | field-referred | with an `ADS127L14` |
|---|---|---|---|---|---|---|
| **5–512 kHz** — the CFD edge | 28.5 µV | 48.7 µV | 56.4 µV | 0 dB | **12.6 pT** | 16.9 pT |
| 5–50 kHz — detection, a far edge | 22.5 µV | 3.3 µV | 22.8 µV | −7.9 dB | 4.5 pT | 4.6 pT |
| **10–50 kHz** — amplitude | 16.8 µV | 3.1 µV | **17.1 µV** | **−10.4 dB** | 3.1 pT | 3.1 pT |
| 19–24 kHz — the SID carriers | 6.3 µV | 1.1 µV | 6.4 µV | **−18.9 dB** | 1.1 pT | 1.2 pT |

Computed at the built `Rf1` = 4.42 kΩ through the §0.2 chain as drawn — the four poles at
0.81–2.05 MHz, S1's four noise terms (`e_n` × the noise gain against the coil and its 126 pF,
`4kT·Rf1`, `i_n·Rf1`, the 31.0 Ω), S2's own 17 nV/√Hz, and the converter (`design/chain.py`). **The
converter's noise is two things.** From OSR 64 up it is flat, 22 nV/√Hz; below OSR 32 the sheet's
table grows far faster than the bandwidth, because the modulator's own shaped noise, rising with the
third order, comes in under the sinc4. The two terms fit every max-speed row of Table 6-2 from OSR
12 to 256 within 3 %, and at OSR 12 the shaped one is 63.8 of a channel's 65.1 µV. After the FIR,
which lifts it with the signal, the converter's density stands so, in nV/√Hz:

| | 10–100 kHz | 200 kHz | 256 kHz | 312 kHz | 400 kHz | 504 kHz |
|---|--:|--:|--:|--:|--:|--:|
| `ADS127L14` | 22 | 25 | 35 | 55 | 116 | 248 |
| `ADS127L18`, pairs | 15.5 | 18 | 25 | 39 | 82 | 175 |

The field column is likewise taken after the FIR, with the high-pass corners' loss at the bottom
restored. The converter stands under the chain up to 250 kHz, 195 with an `ADS127L14`, 15 dB under
it in the amplitude product, and 5 dB above it over the whole band, nearly all of that from the top
200 kHz.

**Timing needs the whole band and amplitude does not**, so they do not share a filter: a near
pulse's edge is timed on the whole band and the amplitude taken on 10–50 kHz. A far pulse has
nothing up there, and its edge is taken from 5–50 kHz (`DETECTION.md`, *Timing*).

**The two noises lie at opposite ends.** 10–50 kHz is a thirteenth of the band and 10.4 dB quieter:
the converter's part falls from 49 to 3 µV, because it sits at the top; the front end's only from 28
to 17, because it sits where the signal does, at the bottom.

**The amplitude wants no other converter; the edge gains from a quieter one:**

- **On timing, a higher rate adds nothing.** The signal is band-limited by the RC chain, so sampling
  above twice the band top carries no further information about it — sinc interpolation reconstructs
  the waveform exactly, and the CFD already interpolates. The timing floor is the rise time (~0.7 µs
  at the 512 kHz band top) and the in-band SNR, not the sample spacing.
- **On noise, the converter costs the whole band 5.9 dB and the amplitude product 0.1 dB**, an
  `ADS127L14` 8.3 and 0.3. That weighs on the edge of a weak pulse only: at a threshold of 1 nT, a
  quiet site's, the pulse stands 38 dB over the 12.6 pT. An edge taken from 5–350 kHz instead has
  the best ratio of noise to rise time, 5.9 pT over two thirds of the band.
- **On bits, more of them would only cut the noise finer.** A step of the converter's 19 bits is
  16 µV and its own noise 46, three steps, so the step is lost in the noise and the program's
  averaging reads far below it. Between 5 and 50 kHz the amplifiers put 22.5 µV under the signal and
  the converter 3.3; from there to the clip are 102 dB, and a converter with no noise at all would
  add a tenth of one.

### How long the frame is — the clock ratio, not `2 · OSR`

**`FSYNC` marks the conversion, so a frame is one conversion period long and the bit-times in it are
the ratio of the two clocks:**

```
bit-times per sample = f_DCLK / f_DATA = f_CLK / (f_DATA · DCLK_DIV) = CLK_DIV · 2 · OSR / DCLK_DIV
```

`DCLK` is tapped from `f_CLK` ahead of the ADC clock's divider and its own divider only divides, so
at `CLK_DIV` = `DCLK_DIV` = 1 the frame has **24 bit-times, the length of the data and not one
more**: the status byte and the CRC stay off (`DP_STAT_EN`, `DP_CRC_EN` 0 in `DP_CFG1`).

**Four lanes or eight, `DP_TDM[1:0]` = 11b**, one channel a lane: with fewer lanes than channels a
lane would need twice the bit-times. A powered-down channel keeps its slot with frozen data, so the
frame is the same whichever part is fitted.

*(TI's "effective resolution" figure is `log₂(FSR_pp / e_n)` and the dynamic range is
`20·log₁₀(FSR_pp/2√2 / e_n)`, so the two differ by a fixed 9.03 dB — 1.5 bits. It is not ENOB from
SINAD and the two must not be compared across a table.)*

---

## 6. Rails — what this board needs, downstream of the connector

**The unit power board delivers 12 V and nothing lower** (`../galvani/HARDWARE.md`, *The low
rails*) and this board makes every rail from it. The doctrine: **the processor's rail is never
switched** — a processor that cuts its own supply cannot be woken — so only one regulator has its
`EN` on a pin, the module's. **Off is the source end's**: `ENABLE` at the source power board takes
the whole feed away and every rail here with it.

**The 5.0 V analogue rails — an `LP2985-5.0` each, into the house π filter.** What reaches the
signal from these rails is the regulator's noise times the rejection behind it: the converter
rejects `AVDD1` 98 dB at dc (SBASAM0B, 5.5), each `THS4551` either supply 93 dB at least (SBOS778D,
*Electrical Characteristics*), the `REF6041` 60–75 dB across the band (SBOS708C Figure 6-15), and
what passes the reference scales the reading, not the floor. The `LP2985`'s 30 µVrms with 10 nF on
`BYPASS` (SNVS018AB) is then ~1 nV at the converter against its 46 µV. **Where the LDO is weak, at
the buck's 2.5 MHz** — 40 dB at 1 MHz — the house π behind each regulator takes ~70 dB more
(`../core/POWER.md`, *The filter parts*): the two front-end regulators feed the channel split's
inductors, the third its own π before `AVDD1` and the `REF6041`. The 16 V input stands 10 V over the
5.4 V feed.

**Three `TPS629206` straight off the 12 V, no cascade**: one makes **5.4 V** at 2.5 MHz, one the
processor's **1.8 V** at 1 MHz — 12 → 1.8 V is 150 ns of on-time there, 122 ns at the 14.7 V the
transil lets through, against the part's 40 ns minimum — 49 ns at 2.5 MHz, too close — and one the
**3.3 V** interface rail at 2.5 MHz; all three in forced PWM (`../galvani/HARDWARE.md`, *The buck
cell*). The three `LP2985-5.0` stand on the same 5.4 V — 0.4 V of headroom against a dropout of at
most 225 mV at 50 mA over temperature (SNVS018AB). The 3.3 V is its own `TPS629206` in forced PWM,
because at 5 mA on a copper end a power-save buck's burst rate would land in the band. **A sleeping
board puts its parts down by their own means** — the converter's `START` and standby register
(`../galvani/README.md`, *Three states*) — **and the module by its supply.**

| rail on board | made by | from | feeds | switched |
|---|---|---|---|---|
| **5.4 V** | **`TPS629206`** `U23`, forced PWM at 2.5 MHz, `MODE/S-CONF` 9.1 kΩ, `R1` 120 kΩ / `R2` 15 kΩ → 5.400 V | 12 V | the three 5 V LDOs | never |
| **5.0 V analog** ×3 | **`LP2985-5.0`** ×3, each into the house π filter | 5.4 V | ADC `AVDD1` and the `REF6041` (their own regulator) · S1+S2 of the channels, two regulators: `U12` rods X and Y, `U13` rod Z, each behind its shielded 2.2 µH | never |
| **1.8 V digital** | **`TPS629206`** `U22`, forced PWM at 1 MHz, `MODE/S-CONF` 22 kΩ, `R1` 300 kΩ / `R2` 150 kΩ → 1.800 V, `C_FF` 120 pF | 12 V | **the whole H523** — `VDD` and `VDDA` alike, `VREF+` strapped to it (§7), `VDDA`/`VREF+` through the station's shielded 2.2 µH `WPN252012H2R2MT` into 10 µF + 100 nF, the buck's own 1 MHz on an ADC reference being the inductor's position · the 1.8 V side of `U25`–`U27`, `U31` and `U32` | **never** |
| **`IOVDD`** | no regulator — the 1.8 V through a second shielded 2.2 µH into 10 µF + 100 nF, then the bead `GZ2012D601TF` into 100 nF at the pin: a digital supply whose 33 MHz clock is about the inductor's self-resonance, 32 MHz at the least, and whose edges' harmonics are above it (`../core/POWER.md`, *The filter parts*) | the 1.8 V | ADC `IOVDD` | never |
| **`AVDD2`** | no regulator — the 3.3 V through the shielded 2.2 µH into 2× 10 µF + 100 nF (~24 kHz, Q ~3), then the bead `GZ2012D601TF` into 100 nF at the pin | the 3.3 V | ADC `AVDD2`, ≤ 31 mA | never |
| **3.3 V interface** | **`TPS629206`** `U24`, forced PWM at 2.5 MHz, `MODE/S-CONF` 9.1 kΩ, `R1` 680 kΩ / `R2` 150 kΩ → 3.320 V | 12 V | the 3.3 V side of `U25` and `U26` · the `TCA9800` · the range relays' driver (§2) · `AVDD2` · the communication boards on `NB IN` and `TIME OUT` · the power body's pin 8 (`../galvani/HARDWARE.md`, *What a communication board costs the host's 3.3 V*) | never |
| **5 V of the module** | **`TPS62903`** `U29`, forced PWM at 2.5 MHz | 12 V, through a filter | the module alone; the module's own 3.3 V feeds its side of `U31` and `U32` (§8) | **by `M_EN`** |

- **All the bucks run in forced PWM, at 1 and 2.5 MHz, above the 512 kHz band, and never in
  power save**, whose burst rate would fall with the load into the band; the `MODE/S-CONF`
  resistor fixes the mode and the frequency at start-up. What
  keeps those lines out of the chain is distance and layout, not a frequency trick
  (`../galvani/README.md`, *Converters and measuring boards*).
- **The bench criterion**: with every converter running and the winding replaced by its own `L` and
  `R`, no line of theirs stands more than 3 dB out of the floor. **`U22` is the one to watch.** Its
  1 MHz folds to 398 kHz, inside the band, only 32 dB down, where 2.5 MHz folds to 296 and 88 dB
  down. At S1's output that leaves the one 0.4 mV and the others over a hundred (`design/chain.py`),
  so `U22` stands the farthest from the front ends.
- **The whole H523 at `VDD` = 1.8 V** — every pin is a 1.8 V pin and the converter needs no
  translation. Its `VDD` goes from **1.71 V** (DS14540 Rev 3, Table 19) and its ADC from 1.62 V
  (Table 89). The rail's converter keeps ±1 % and its divider's two 1 % resistors make 1.758 V at
  the low corner, **48 mV over the floor**, the room for the dip of this rail's step — the
  processor's 57 mA at the most — into the output's ceramics; **the dip is measured on the bench**.
  - **`VDDA` is `VDD`** — one buck, one node, `VREF+` strapped to it, so nothing has an order.
    `VDDUSB` and `VBAT` are tied to `VDD`.
  - **The option bit `BORH_EN` stays 0**: the lowest brown-out level with it set, 2.10 V, would hold
    the chip in reset for ever (Table 23).
  - **The core runs from the internal LDO at VOS1**, which carries 200 MHz; ours is 2²⁷, 134 MHz.
    2.2 µF on each `VCAP`.
  - **The pins**: at 1.71–2 V a pin at speed 11 gives 60 MHz into 30 pF (Table 61, HSLV off), 1.8×
    over the 2²⁵ of `CLKIN`, the fastest thing this processor puts out.
- **The station interface stays 3.3 V** — the Galvani bodies are 3.3 V logic on every board in the
  station and do not change for a board whose processor runs 1.8 V. **Every one-way line crosses a
  direction-set translator, `SN74AXC8T245`, two packages — one inbound, one outbound — the
  directions strapped, no processor pin**; the I²C crosses a **`TCA9800`** buffer, 4.7 kΩ on the 3.3
  V side alone, to the power board's `ISO1642`, which does not take 1.8 V. `ID` needs nothing — a
  ratio against the board's own 1.8 V. The lines, the straps and the pulls are §8, *The Galvani
  sockets*. An auto-direction translator is not used on a clock line: its one-shot accelerators and
  pass-gate pull-ups round the edges into series resistance and cable capacitance.
- **NON-isolated.** The data port needs a shared ground, so the analog section cannot be
  galvanically isolated from the digital corner; isolation lives on the spur, where it crosses a
  ground domain. Grounding: one solid analog ground, AGND↔DGND meet at a single star point under
  the ADC.

### The module's 5 V

**One converter of 3 A for every module the board may carry**, some 0.4 A for the `CM1` and 1 A for
Jansky's.

| position | value | reason (SLVSES3A) |
|---|---|---|
| `EN` | `M_EN`, 100 kΩ to ground | on from 1.03 V at the most, so the H523's 1.8 V does it; the pin's own pull-down helps |
| `MODE/S-CONF` | **to `VIN`**, at the input capacitor | external divider, 2.5 MHz, forced PWM, **and the output emptied when off** (Table 7-1), which makes a restart a real one |
| the divider | **220 kΩ / 30 kΩ, 1 % → 5.00 V** | 0.6 V × (1 + 220/30) |
| `L10` | **2.2 µH, Coilcraft `XGL4020-222ME`**, 6.2 A | the sheet's own part (Table 8-4); the ripple at 14.7 V in is 0.75 A with the inductor 20 % down, and the limit of 5.5 A stays under the 6.2 A |
| `C_OUT` · `C_IN` | 3× 10 µF 50 V 1206 + 100 nF · 10 µF 50 V 1206 + 100 nF | the sheet's 22 µF and 10 µF |
| `SS/TR` | 10 nF | 2.4 ms of start, against the current into the module's own capacitors |
| `PG` | `M_PG`, 100 kΩ to 1.8 V | |

The on-time is 136 ns at 14.7 V in, against 50 ns at the least.

**The filter in its feed** keeps the module's changing current off the 12 V, which feeds the front
end too: `L11` 2.2 µH, the same part, then the 10 µF of `C_IN` and beside it 3× 10 µF in series with
0.47 Ω, which takes the ringing out. The capacitors count at 60 % of their value at 12 V. Together
it is **−15 dB at 100 kHz, −33 dB at 300 kHz and −42 dB at 500 kHz**, a rise of 4 dB at 20 kHz, and
nothing below 5 kHz; there the converter's own regulation of the 5.4 V does the work.

### What the board draws

At the sheets' maxima, all at once, computed by `design/rails.py`; an `ADS127L18` with six channels
awake, a glass board on `NB IN`. **Pip and Jansky have a second one on `TIME OUT`**, which sends the
second and takes 175 mA at the most on glass.

| rail | what it carries | worst |
|---|---|---|
| **1.8 V** | the H523 57 mA (VOS1, 150 MHz, everything on, TJ 105 °C; DS14540 Rev 3, Table 26) · `IOVDD` 6 · its pins and pulls 5, reckoned | **68 mA, 0.12 W** — 11 % of `U22` |
| **5.0 V `AVDD1`** | the converter's core 12.1 mA · twelve input buffers 25.2 · six reference buffers 10.2 · `VCM` 0.1 · the `REF6041` 1.1 | **49 mA** of the `LP2985`'s 150; 25 with an `ADS127L14` |
| **5.0 V fronts**, two LDOs | six `THS4551` at 1.92 mA · S1's full swing into the ladder, 4.6 mA a channel | **26 mA** |
| **5.4 V** | the three LDOs | **75 mA, 0.41 W** — 13 % of `U23` |
| **3.3 V** | the communication board on `NB IN`, **21 mA on copper, 125 at the most on glass** · the power board's ammeter 20 · the translators and the `TCA9800` 1 · `AVDD2` 31 · the range relays, 165 mA for 20 ms at a start or a change of range | **177 mA, 0.58 W; 342 mA in the relays' pulse** — 57 % of `U24`; with a board on `TIME OUT` 352 and 517, 86 % |
| **5 V** | the module, reckoned: its maker gives no figure | **1.7 W** — a tenth of `U29` |
| **the 12 V** | the three small converters at 80 %, `U29` at 88 %, both assumed | **3.3 W on glass, 2.9 on copper**; 3.1 with an `ADS127L14`; Pip 4.0, glass on both |

**A 6 W supply carries the unit with room.** From its reset to the end of the boot the `ADS127L18`
has all eight channels on, 64 mA on `AVDD1` and 41 on `AVDD2`, which the same parts carry. **The
module's draw is measured first**: 1.7 W is the RK3506J's 0.65 W, which a shop's listing gives and
no sheet of Rockchip's confirms, its memory, its converters and a reserve.

**Thermal: nothing is interesting on the light side.** The LDOs drop 0.4 V across tens of mA, 30 mW.
The module is §8's.

## 7. Temperature — four NTCs, read ratiometrically

μ(T) amplitude correction is **digital**: the H523 reads the thermometers and the module applies the
rods' curves — no analog ferrite compensation.
Timing is CFD (amplitude-independent), so μ(T) drift never moves the edge; only amplitude is
corrected; one NTC per rod because the frustum's faces see different sun (`CONSTRUCTION.md`).

**The sensor is passive because the receiver is a wideband magnetic front.** A 1-Wire part signals
in 60–120 µs slots — a fundamental of 8–16 kHz with GPIO-fast edges, i.e. an **impulsive** emitter
inside the band, which is the one class the interference discriminator cannot reject (it screens
narrowband/periodic). At ~0.7 mA a single un-twisted wire is ~14 nT at 1 cm and still ~0.9 nT at 15
cm — the amplitude of a real sferic. **An NTC is a resistor**: no clock, no edges, no active device
at the rod at all, so nothing has to be blanked and there is no dead time.

| | |
|---|---|
| part | **10 kΩ NTC, B 3380 K, ±1 %** — the station's two codes: the leaded **`NXFT15XH103FA2B`** on the three rods, the 0603 **`NCP18XH103F03RB`** on the board (`../quark/scintillation/photon/HARDWARE.md`); in a divider with a **10 kΩ** fixed resistor at the board |
| count | **4** — one per rod (3), plus one on the PCB for the electronics' own temperature |
| the divider | fixed 10 kΩ from `VREF+` to the ADC pin, **NTC from that pin to `VSSA`**. Two wires per rod instead of three: the NTC needs no supply of its own |
| **ratiometric — the reference does not enter** | both legs sit between `VREF+` and `VSSA` and the ADC reads their ratio, so `VREF+`'s value, its tempco and its tolerance all cancel **exactly**. There is no reference part, no `VREFINT` correction and no rail to keep quiet — which is why `VREF+` is simply strapped to `VDDA` = **1.8 V** (§6) and the number is never used |
| what the divider covers | 10 kΩ against an NTC that runs ~196 kΩ → 10 kΩ → 3.0 kΩ across −40 / +25 / +60 °C (the part's own table), so the reading spans **0.95 → 0.50 → 0.23 of full scale** — three quarters of the range. The slope is **~40 LSB/°C at 25 °C and worst at the cold end**, where the divider is compressed: **~12 LSB/°C at −40 °C** at 12 bit before any oversampling. **The series resistor is the window**; nothing is gained by narrowing the converter's |
| self-heating | worst case is the matched point, `R_NTC` = 10 kΩ: 90 µA and **81 µW**. Against a bead's 1–2 mW/°C that is **under 0.1 °C**, so the divider stands permanently — no gating, no settling wait. All four together draw ≤ 0.6 mA |
| supply | **none — it is `VREF+`**, the 1.8 V the processor runs on |
| output | **3 kΩ + 100 nF at the ADC pin** — the cap is the charge reservoir for the SAR, so the sampling transient is served locally and the divider's source impedance never has to: one conversion shares the ADC's 3 pF `C_ADC` (DS14540 Rev 3, Table 89) with 100 nF, 3·10⁻⁵ of the reading, and the pin recovers through ≤ 12.5 kΩ — 3 kΩ plus 10 kΩ ∥ the NTC at −40 °C — in 1.25 ms. **What bounds it is the average draw**: 3 pF × 1.8 V × the conversion rate through ≤ 12.5 kΩ stays under one 12-bit LSB (0.44 mV) below **6.5 kSPS** — the read below runs at 2.56 kSPS, 0.17 mV |
| read | hardware oversampling **256×**, spread evenly over **100 ms** by `TIM15` — five periods of 50 Hz and six of 60 Hz, so averaging across whole mains cycles nulls the mains and its harmonics on a cable running beside a magnetic receiver on either grid. At a few readings a minute the resolution is free and is not the limit |

**A ratiometric divider is what deletes the whole reference question**, and with it a rail, a part
and a firmware correction: an analog sensor outputs volts and is only as good as `VREF+`, while a
resistive divider outputs a *fraction*, and the converter measures fractions. An NTC has no supply
pin, so two wires run to each rod.

**Mounting.** The bead is the thermal path entire — glue it to the rod and run both leads along the
rod before they leave, or the reading drags toward air. The bead and its leads are conformal-coated
— class SR to IPC-CC-830 / IEC 61086, neutral cure, flexible at −40 °C — because condensation over
−40/+60 °C shunts a 10 kΩ leg and reads as heat. **The wiring must never form a turn around a rod**
— that is a shorted secondary; it damps the rod, moves L and Q, and its own drift lands in the
calibration. Twisted pair, along the axis, out at the end.

**Absolute accuracy is not a requirement**, which is what makes an NTC's curve tolerance a
non-issue: no temperature rides an event — the record is 4 B with no temperature field, and the
board's NTC leaves only in the minute's `REPORT` frame, the rods' in `HEALTH`; a rod's reading only
ever enters as a correction curve measured per unit at characterisation, which absorbs both offset
and curve. What is needed is repeatability, and a resistor bonded to a rod has that. The fixed leg
is the one part whose tolerance does *not* wash out in characterisation if it drifts, so it is the
one to buy at grade.

**The package constrains nothing here** — `VREF+` is `VDDA`; the LQFP100 brings the pin out and it
is strapped. The 10 µF + 100 nF on the `VDDA`/`VREF+` node serve the conversion transients locally.

### Behaviour of the electronics over −40 / +60 °C

Worked from the datasheet **worst-case (Tmax) columns, not the 25 °C "typ"** — the standing rule for
this project: leakage / FET input bias roughly **doubles every ~10 °C**, so a headline typical
number is meaningless at the extreme.

- **Gain (`Rf2/(R1+R2+Rg)`):** a resistor *ratio* — the tempcos cancel → drift in ppm → effectively
  **zero**.
- **Band-pass corners (RC):** C0G ±30 ppm/°C + resistors ~100–150 ppm/°C → the RC product drifts
  ~1–1.5 % over the whole range → the LP corner 1.2 MHz ± ~15 kHz → **negligible**, and doubly so
  with the corner an octave above the band.
- **Cin (HP 4.9 kHz):** X7R drifts ±15 % → the corner wanders 4.2–5.7 kHz. Harmless (it only kills
  mains); use C0G if you want it pinned.
- **Op-amp Vos / I_B:** sub-mV over 100 °C and the band-pass strips DC anyway → **irrelevant** to
  the AC signal (and the loop is low-Z, so bias current never bites).
- **The one live variable is the ferrite, μ(T)** — it moves *amplitude*, corrected digitally (the
  rod sensors and the rods' curves); CFD timing is amplitude-independent, so the *edge* (⇒ position)
  never moves.

**Net:** the electronics are temperature-robust across −40/+60 °C; the only temperature-sensitive
element is the antenna core, handled in software.

---

## 8. From the converter into the module

### The samples

**The converter has no parallel port — an SPI and a frame-sync port, a lane a channel — and the
module takes the lanes as one word.** Rockchip's FlexBUS stores 8 or 16 lines at every edge of an
outside clock, to 100 MHz, and writes them into the memory by itself (RK3506 TRM Part 1, chapter
37). So the bit clock is its clock, and the three lanes, the frame and the time marks are five of
its lines. **No program reads a sample on the way in, and the H523 does not touch one.**

| line | from | through `U32` | at the module, `J8002` | what it is |
|---|---|---|---|---|
| `DOUT0` | `U9` pin 6, 33 Ω | A1 → B1, 100 Ω | 1, `FLEXBUS1_D0` | the first lane (§4, *One board for both*) |
| `DOUT1` | `U9` pin 7, 33 Ω | A2 → B2, 100 Ω | 2, `FLEXBUS1_D1` | the second |
| `DOUT2` | `U9` pin 8, 33 Ω | A3 → B3, 100 Ω | 3, `FLEXBUS1_D2` | the third |
| `FSYNC` | `U9` pin 15, 33 Ω | A4 → B4, 100 Ω | 4, `FLEXBUS1_D3` | the frame, one period a sample; a second branch, with 33 Ω of its own, goes to PB10 of the H523 |
| `MARK` | PE9 of the H523, 33 Ω | A5 → B5, 100 Ω | 5, `FLEXBUS1_D4` | the time marks, below |
| `DCLK` | `U9` pin 14, 33 Ω | A6 → B6, 33 Ω | 17, `FLEXBUS1_CLK` | 2²⁵; the data change on its falling edge and are read on the rising one |

- **One byte a bit-clock**, 33.55 MB/s: bits 0 to 2 the lanes, 3 the frame, 4 the mark, 5 to 7 zeros
  — pins 6, 7 and 8 have 100 kΩ to ground. A round of 1/128 s is 262 144 bytes.
- **The port writes two buffers in turn** and asks for the next one by an interrupt (§37.3.3.2). Its
  own memory of 1 kB holds 30 µs, and an overflow raises an interrupt too.
- **`U32` is a `TXV0106`** because the converter's `IOVDD` allows 1.8 V only and the module's lines
  stand at 3.3 V: six lines one way, 1.2 to 3.0 ns, **1.8 ns between the slowest and the fastest**
  (SCES957A). **`OE`, pin 9, to ground**: low opens it. A translator with 0.5–6 ns and no figure for
  the difference, as the station's other one is, would leave nothing of the time below.

| at the module's pins | there is | the port wants |
|---|---|---|
| the clock's period | 29.8 ns | ≥ 10 ns |
| setup before the rising edge | 14.9 − 7 of the converter (SBASAM0B, the switching characteristics) − 1.8 of `U32` = **6.1 ns** | not in Rockchip's sheets for this chip; the same port of its RK2118M wants 0.7 ns at 3.3 V (datasheet Rev 1.9, §4.9.2) |
| hold after it | 14.9 − 2 − 1.8 = **11.1 ns** | the same, 0.4 ns |

**The unequal resistors** take a nanosecond of the 6.1 with 10 pF at the pin. They are what they are
for the noise: `J8002` has no ground among these pins, the nearest being pin 30, 15 mm from the
clock and 36 mm from `DOUT0`, so the edges are slowed where they may be and the current of each is
kept small. The lines run from `U32` straight to the header, 30 mm at the most, over an unbroken
plane.

### The time marks

**A timer of the H523 writes the time in beside the samples.** `TIM1` puts pulses on PE9 and the
port stores them as a bit of the same bytes, with no program between.

| the mark | how often | its length | `CCR1` |
|---|---|---|---|
| plain | 1024 a second | 64 bit-clocks | 128 |
| the start of a round | 128 a second | 128 bit-clocks | 256 |
| the start of a second | 1 a second | 256 bit-clocks | 512 |

- `TIM1` counts at 2²⁶, its prescaler 2 from 2²⁷, two counts a bit-clock. Its period is 65 536
  counts, **32 768 bit-clocks**, 1365⅓ samples. The length comes from a table by DMA.
- **An event's time is its count of bit-clocks from the mark**, 2⁻²⁵ s each, and the samples' own
  edges lie in the same bytes. No sample has to fall on a mark.
- **Two marks are always 32 768 apart.** A count that is one more and one less by turns says that
  the mark changes at the edge the port reads on; the H523 then moves `TIM1` by one count, half a
  bit-clock. Any other count says that bytes were lost, and after a restart the module finds the
  round within 8 ms and the second within one.
- **`TIM2` captures `FSYNC` on PB10**, so the H523 knows for itself where a sample starts on its
  timebase, to a tick of 2⁻²⁷ s.

The track is short and stays far from the inputs. **On the finished board:** the spectrum with the
marks on and off; if lines 1024 Hz apart stand out of the noise, the program goes down to the 128
round marks a second.

### The module — `CM1`

**ArmSoM's `CM1`: Rockchip's RK3506J, three Cortex-A7 to 1.2 GHz, 512 MB of DDR3L, 512 MB of SPI
NAND, −40…+85 °C, 70 × 42 mm**, some USD 15. It stands on two sockets of 2.54 mm, `J8002` of 2 × 22
and `J8001` of 2 × 20, and comes off by hand. The pins below are the maker's drawing V1.1.

| line | H523 | module | direction | what it does |
|---|---|---|---|---|
| `M_CS` · `M_SCK` · `M_MOSI` · `M_MISO` | PA4 · PA5 · PA7 · PA6, `SPI1`, the slave | `J8002` 34 · 38 · 36 · 35, `SPI0`, the master | both, `U31` | the module hands over its records and fetches the time and the settings |
| `M_RDY` | PC4 | `J8002` 33, `GPIO0_C4` | to the module, `U31` | high while the H523 has room for a block |
| `CON_TX` · `CON_RX` | PD5 · PD6, `USART2` | `J8002` 32, `UART0_RX` · 31, `UART0_TX` | both, `U31` | Linux's console and the boot loader's |
| `M_UP` | PC5 | `J8001` 2, 4, the module's own 3.3 V | to the H523, `U25` | high while the module has its voltage |
| `M_EN` · `M_PG` | PB0 · PB1 | — | | its 5 V on, and the 5 V good; both at `U29` |
| the 5 V | — | `J8001` 34, 36, 38 | to the module | from `U29` (§6) |
| ground | — | `J8001` 1, 37, 39 · `J8002` 30, 44 | | |

**`U31` is the station's `SN74AXC8T245`**, the H523's side at 1.8 V, the module's at the module's
own 3.3 V, `OE#` to ground:

| `U31` | lines | `DIR` |
|---|---|---|
| channels 1–4, from the module | `M_CS`, `M_SCK`, `M_MOSI`, `CON_RX` | `DIR1` to ground |
| channels 5–8, to the module | `M_MISO`, `M_RDY`, `CON_TX`, one free, its input to ground | `DIR2` to 1.8 V |

**The module's own 3.3 V feeds the module's side of `U31` and `U32`, and so nothing has an order.**
While that voltage is not there both parts hold their outputs open (SCES875C, SCES957A §7.3.3: under
100 mV on either side), so no line puts a voltage on a pin of an unfed chip, and the converter may
run or stand whatever the module does. 100 nF at each supply pin. The four lines from the module
have 100 kΩ to ground on both sides of `U31`, and after `M_UP` the H523 opens its SPI and the
console only when Linux or the boot loader has raised the line.

**The SPI runs at 12.5 MHz at the most, mode 0**: the block of 192 B that goes both ways each round
(`FIRMWARE.md` §7) takes 123 µs of its 7.8 ms.

| at 12.5 MHz, half a period of 40 ns, `U31` at most 5 ns a way (SCES875C, §5.11) | there is | wanted |
|---|---|---|
| the H523's data at the module | 40 − 5 − 12 − 5 = 18 ns | no figure in the RK3506J's sheet; its port can read them up to three of its own clocks later (TRM Part 1, chapter 29) |
| the module's data at the H523 | 40 − 3.5 = 36 ns less the module's own delay, which its sheet does not give | setup ≥ 2 ns (DS14540 Rev 3, Table 109) |

The H523's 12 ns stand for 1.71–2.7 V at VOS0; at VOS1 the sheet gives no figure.

**How it is started and stopped.** `M_EN` high gives it 5 V; `M_PG` follows within 10 ms, `M_UP`
within a second at the most, the first block on the SPI when Linux is up. To stop it the H523 asks
it over the SPI to close its files and then takes `M_EN` low; `U29` empties its own output, and a
second later it may start again. **A stopped Linux:** the bus and the time go on, the H523 sends an
empty frame, and when no block has come for 5 s it takes the 5 V away for a second (`FIRMWARE.md`
§10). The headers bring out no reset, and none is needed: one that works by the supply cannot hang.

**The system lies in the module's SPI NAND**, twice (`../jansky/FIRMWARE.md`, *The module's
system*). It gets there first over the module's own USB socket with its key `SW1` held; a card in
its slot is the reserve.

**Its heat and its noise.** The chip's 0.65 W lift it 23 °C over the air by its sheet's 35.7 °C/W,
so at +85 °C inside the enclosure it stands at 108 °C of the 125 it is allowed, with no pad. **A
soldered box of tinned steel** closes the module and `U29` with its two inductors on the ground
plane, against the memory's and the processor's noise in the rods' band; it is the first thing the
board is tried for.

**On the finished board:** the noise of the three channels with the module off, idle and fully
loaded, the winding replaced by its own `L` and `R`. It passes when no line of the module stands
more than 3 dB out of the floor. With it the port for 24 hours, every mark at its place and no
overflow, while the memory is kept busy.

### Placement

- **The rods' terminals and the front ends at one edge, the module, the sockets and the 12 V at the
  opposite one,** the converter `U9` between them with its digital side to the module. One board
  carries a 5–512 kHz magnetic receiver and a 33.6 MHz bus, so the separation between them is bought
  with layout.
- **The Galvani port belongs at the far edge** too: the unit power board behind it is a wide-input
  switcher. The board plugs in rather than being built in, so it can be moved without touching this
  one.
- **The module and `U29` with its two inductors under one cover.** `U32` stands at its edge, by
  `J8002`; `DCLK`, `FSYNC`, the lanes and `MARK` reach it on an inner layer between ground planes
  and nowhere else.
- **`CLKIN`** goes from the H523 to `U9` by itself, a ground track on each side.
- **33 Ω at the driver** on every fast line: `CLKIN`, `DCLK`, `FSYNC` twice, `DOUT0`–`DOUT2`,
  `MARK`, both SPIs.
- **The 12 V** comes to a star at its terminals: one branch to the module's filter, one to the small
  converters.

### The Galvani sockets — `NB IN`, `PWR IN`, `TIME OUT` and the 12 V terminals

**Connectors: `NB IN` · `PWR IN` · `TIME OUT` · `ROD X` · `ROD Y` · `ROD Z` · `NTC X` · `NTC Y` ·
`NTC Z` · `12V`** (`../galvani/README.md`, *Connector names*). **The rods and their thermometers are
soldered:** `ROD X` is three plated holes, the winding's two ends and its shield to AGND, and `NTC
X` two beside them, the thermometer's pair; the same for Y and Z.

**Tesla is a measuring unit and stands outside the enclosure, always behind a unit power board, so
every socket on this board is a unit-end socket**: what sits on the Galvani board runs from the
moment the feed arrives, held there by resistors, and no processor pin switches anything on it.
**`NB IN`** is the NodBus data body, **`PWR IN`** the power body, **`TIME OUT`** the second data
body — Pip's time port toward Kronos, populated on every board, served by Pip's program and left
idle by Tesla's — and **`12V`** the 12 V terminals. The bodies are `BX2.54-2xNA` shrouded headers,
2×6 for `NB IN` and `TIME OUT`, 2×4 for `PWR IN`.

**Every one-way line crosses a direction-set translator; the I²C crosses a `TCA9800`.** The
processor is 1.8 V and the bodies are 3.3 V logic. Two `SN74AXC8T245` — 1.8 V on `VCCA` from the
processor's rail, 3.3 V on `VCCB` from the interface rail, `OE#` to ground, **the directions
strapped and no processor pin on them** — one package a direction. The part has two direction pins,
both on the `VCCA` levels: with both low all eight lines run B → A; with `DIR1` high and `DIR2` low
all eight run A → B; with both high they split four and four (SCES875C, Table 7-1). Both supplies
are isolated inside the part, so either rail rising first leaves the outputs high-impedance and
nothing is sequenced.

| part | `DIR1` · `DIR2` | lines | unused |
|---|---|---|---|
| **`U25`**, inbound, B → A | both to ground | `NB IN`: `CLK`, `RXD`, `RXD_ECHO`, `SD` · `PWR IN`: `ALERT` · `TIME OUT`: `RXD`, `SD` · the module's own 3.3 V, `M_UP` — eight | none |
| **`U26`**, outbound, A → B | `DIR1` to the 1.8 V, **`DIR2` to ground** | `NB IN`: `TXD`, `DE` · `TIME OUT`: `TXD`, `DE`, `CLK/PPS` · the range relays' `GAIN_SET`, `GAIN_RST` — seven | one; its A input to ground |
| **`U27`** `TCA9800` | — | `PWR IN`: `SDA`, `SCL` — side A to the socket, `VCCA` and `EN` on the 3.3 V, 4.7 kΩ to 3.3 V on each line; side B to the processor, `VCCB` on the 1.8 V, **no pull-up on it** — the part has its own current source there | — |

**Why a buffer and not a pass switch.** The power board's `ISO1642` pulls its side 1 low only to
0.57–0.71 V and reads a low only under 0.48 V (SLLSFC2D, §6.9), and the 1.8 V processor reads a low
under 0.54 V: a pass switch would hand it 0.71 V. The `TCA9800` takes anything under 0.99 V on side
A as a low and gives the processor 0.26 V at the most; the other way it pulls the socket to 0.13 V
at the most (SCPS264B, §7.5). Side B asks a driver of 150 Ω or less: the pin's 0.4 V at 4 mA is 100
Ω, and the 33 Ω in series fits beside it. Pins: `VCCA` 1 · `SCLA` 2 · `SDAA` 3 · GND 4 · `EN` 5 ·
`SDAB` 6 · `SCLB` 7 · `VCCB` 8; either supply may rise first.

**No translator input floats.** Every inbound line carries **100 kΩ to ground on the 3.3 V side**,
so an empty socket — `TIME OUT` on every Tesla, and any socket on the bench — reads a defined low:
`SD` quiet, `ALERT` quiet, `RXD` and `CLK` dead. Every outbound line carries a resistor on the 1.8 V
side for the processor's reset, when its pins are high-impedance: 100 kΩ to ground on **`DE`**, the
driver off, and on **`GAIN_SET` and `GAIN_RST`**, the relays left where they are. **The PPS has 10
kΩ**, because PA15 is `JTDI` and comes out of reset pulled up by 30–50 kΩ (DS14540 Rev 3, Table 56),
and an edge there is a false second. **Both `TXD` have 10 kΩ to the 1.8 V**, a UART's idle: the
translator holds its inputs down with 288 kΩ and asks 30 kΩ or less against it (SCES875C, §7.3.4).

**`NB IN` — the NodBus data body.**

| pin | signal | on this board |
|---|---|---|
| 1 | `CLK/PPS` | **in** — the 2²² wire clock, through `U25` onto PH0 `OSC_IN`, HSE bypass; 100 kΩ to ground on the 3.3 V side |
| 2 | `GND` | the ground plane of the digital corner |
| 3 | `TXD` | PB6 `USART1_TX` / `TIM4_CH1`, through `U26`; 10 kΩ to 1.8 V at the pin |
| 4 | `RXD` | through `U25` onto PB7 `USART1_RX` / `TIM4_CH2` and PB3 `TIM2_CH2`; 100 kΩ to ground on the 3.3 V side |
| 5 | `ID` | PC0 `ID_D`, `ADC12_INP10`; **10 kΩ 1 % to `VREF+`**, the 1.8 V — no translator, the reading is a ratio |
| 6 | `ID_RET` | **not connected** — a measuring unit never meets a crossed cable |
| 7 | `RXD_ECHO` | through `U25` onto PD9 `USART3_RX`; 100 kΩ to ground on the 3.3 V side |
| 8 | `DE` | PE2, through `U26`; 100 kΩ to ground at the pin |
| 9 | `B_DIR` | **tied to ground** — this end listens on channel B, the clock arrives; no processor pin |
| 10 | `LINE_EN` | **10 kΩ to 3.3 V** — the line side runs whenever the unit does; no processor pin |
| 11 | `SD` | through `U25` onto PE4; 100 kΩ to ground on the 3.3 V side — a copper board leaves it unpopulated and it reads quiet |
| 12 | `3.3 V` | the 3.3 V interface rail, `U24` |

**`PWR IN` — the power body.** One power socket on the board, so its `INA237` is 0x40.

| pin | signal | on this board |
|---|---|---|
| 1 | `ENABLE` | **not connected** — the unit power board pulls its own `ENABLE` to its input |
| 2 | `GND` | the ground plane |
| 3 | `ID` | PC1 `ID_P`, `ADC12_INP11`; **10 kΩ 1 % to `VREF+`** |
| 4 | `SDA` | PB9 `I2C1_SDA` through `U27`; 4.7 kΩ to 3.3 V on this side of it |
| 5 | `A_SEL` | **straight to ground** — 0x40 |
| 6 | `SCL` | PB8 `I2C1_SCL` through `U27`; 4.7 kΩ to 3.3 V on this side of it |
| 7 | `ALERT` | through `U25` onto PC8, GPIO on EXTI; **100 kΩ to ground on the 3.3 V side, high = alarm** |
| 8 | `3.3 V` | the 3.3 V interface rail, `U24` — the power board's supply |

**`TIME OUT` — the second data body, Pip's time port.** Pip stands outside like Tesla, so `TIME OUT`
always carries a Galvani board and never a crossed cable — any communication board with a channel B.
`TIME OUT` drives channel B: the PPS goes out.

| pin | signal | on this board |
|---|---|---|
| 1 | `CLK/PPS` | **out** — PA15 `PPS_T`, `TIM2_CH1` compare, through `U26` and **33 Ω** at its output; Pip's second. 10 kΩ to ground at PA15 |
| 2 | `GND` | the ground plane |
| 3 | `TXD` | PC6 `TXD_T`, `USART6_TX` / `TIM3_CH1`, through `U26` — NMEA, and the ranging return; 10 kΩ to 1.8 V at the pin |
| 4 | `RXD` | through `U25` onto PC7 `RXD_T`, `USART6_RX` / `TIM3_CH2` — Kronos's heartbeat and the ranging edge; 100 kΩ to ground on the 3.3 V side |
| 5 | `ID` | PC2 `ID_T`, `ADC12_INP12`; **10 kΩ 1 % to `VREF+`** |
| 6 | `ID_RET` | **not connected** — `TIME OUT` never meets a crossed cable |
| 7 | `RXD_ECHO` | **not connected** — one talker on the pair and nothing echo-checks NMEA; Kronos's parser checks the sentence |
| 8 | `DE` | PE5 `DE_T`, through `U26`; 100 kΩ to ground at the pin |
| 9 | `B_DIR` | **tied to 3.3 V** — this end drives channel B; no processor pin |
| 10 | `LINE_EN` | **10 kΩ to 3.3 V** — the line side runs whenever the unit does; it follows no processor pin |
| 11 | `SD` | through `U25` onto PE6 `SD_T`; 100 kΩ to ground on the 3.3 V side |
| 12 | `3.3 V` | the 3.3 V interface rail, `U24` |

**Bench, on every board:** `TIME OUT`'s PPS edge within **±1 tick of 2²⁷** of the TIM2 compare
value it was placed at, on a counter, the socket driven into a Kronos; with nothing plugged,
`ID_T` reads 1.00 ± 0.025.

**`12V` — the 12 V terminals.** Two two-pole Degson **`DGPS2.5R-5.0`**, 5 mm, 0.75–2.5 mm², an
input and a tap on the same node, taking the unit power board's island output off its own
terminals. No 12 V rides a ribbon: pin 12 of a data body and pin 8 of the power body are this
board's 3.3 V, and nothing else on the bodies is a supply.

---

## The processor — pins, timers, clock tree

**STM32H523VET6, LQFP100, the whole of it at 1.8 V.** The pin numbers and functions are DS14540 Rev
3, Tables 13, 14 and 15. Every signal is 1.8 V logic. Every pin below is either assigned or listed
free, and the table holds for Jansky's board too.

### Why an H523 and a module

**The time and the computing want two different machines.**

| | does | why there |
|---|---|---|
| **the H523** | the network's time, the converter's clock, the time marks, the frames on the bus, the thermometers, the range, the module's supply | an edge is made and taken by a timer, and no program's turn stands in its way. It runs from the first moment and at the converter's own 1.8 V |
| **the `CM1`** | everything that needs the samples | three cores with arithmetic four numbers wide, and 512 MB that hold the raw samples and the classifier's model |

**What the computing takes**, reckoned from the filters and not measured: **Tesla 1.2 to 2.1 of the
three cores at 1.2 GHz**, Steinmetz 1.2 to 2.2, Pip 0.7 to 1.0, with Linux and the port counted in
([`FIRMWARE.md`](FIRMWARE.md) §12). No microcontroller has that much; what was tried is in
[`WHY.md`](WHY.md).

**The rule between them:** the module says *what* and *at which bit-clock*, the H523 *when that
was*. A late Linux costs nothing while its memory lasts, because the time lies in the samples, and a
stopped one leaves the unit on the bus and in time.

### Peripherals

| peripheral | instance | pins | job | mode |
|---|---|---|---|---|
| the NodBus link | **USART1** + **TIM4** | PB6 `TXD` · PB7 `RXD` | the spur to its card, 8N1 at the rung `BUSCFG` hands down — 2²⁰ alone, 2²¹ chained, through the fixed-direction translators | the pins switch USART → TIM4 for the ranging instant |
| the frame anchor | **TIM2** (32-bit) | PB3 ← `RXD` on CH2 | the card's frame start on the grid | never reset, read as differences |
| echo receiver | **USART3**, RX only | PD9 `RXD_ECHO` | hears the board's own frames | |
| the converter's clock | **MCO1** ← PLL1_Q | PA8 `CLKIN` | 2²⁵, phase-locked to the network | prescaler 1 |
| the converter's registers | **SPI4**, mode 1 (`CPOL` 0, `CPHA` 1), 2.1 MHz | PE11 `CS` · PE12 · PE13 · PE14 | the configuration port — written once at boot, `CLK_CNT` read once a second for the free-clock check, `STATUS` read on `ERROR`'s edge | `START` PE10, `RESET` PE15, `ERROR` PE7 on EXTI |
| the time marks | **TIM1** | PE9 `MARK` | 1024 pulses a second beside the samples (§8) | the length from a table by DMA |
| the samples' phase | **TIM2** CH3 | PB10 ← `FSYNC` | where a sample starts on the timebase | capture |
| the module | **SPI1**, the slave, mode 0 | PA4–PA7, `M_RDY` PC4 | its records in, the time and the settings out (§8) | ≤ 12.5 MHz, both ways by DMA |
| the module's console | **USART2** | PD5 · PD6 | Linux's console and the boot loader's | 1.5 MBd, Rockchip's own |
| the module's supply | **GPIO** | PB0 `M_EN` · PB1 `M_PG` · PC5 `M_UP` | its 5 V on and off, and what became of it | the last two on EXTI |
| thermometers | **ADC1** | PA0 · PA1 · PA2 · PA3 | four NTCs, ratiometric to `VREF+` | 256× hardware oversampling, by DMA |
| ID reads | **ADC1** | PC0 · PC1 · PC2 | `NB IN`'s data body, `PWR IN`'s power body and `TIME OUT`'s data body | read once at bring-up |
| `TIME OUT`, Pip's socket | **USART6** + **TIM3** · TIM2 CH1 | PC6 · PC7 · PA15 · PE5 · PE6 | NMEA out and the PPS out, channel B outward — Kronos's capture end, this board's compare end. **Populated on every board; Tesla's program leaves it idle, Pip's serves it under Kronos's heartbeat** (`pip/FIRMWARE.md`) | 115 200 8N1; TIM3 the turnaround |
| power body | **I2C1** through the `TCA9800` | PB8 · PB9 | the unit power board's `INA237` | 100 kHz; `ALERT` on PC8, EXTI |
| the range relays | **GPIO** | PD10 `GAIN_SET` · PD11 `GAIN_RST` | the `DRV8210`'s two inputs, through `U26` (§2, *The range*) | one 20 ms pulse, never both |
| clock in | **HSE bypass** | PH0 | the data body's `CLK`, 2²², through the translator | PH1 unconnected |
| debug | **SWD** | PA13 · PA14 | | no JTAG, no trace |

### Pins

| pin | port | signal on the board | AF / function | dir | note |
|---|---|---|---|---|---|
| 1 | PE2 | `DE` | GPIO | out | through `U26` to `NB IN`; 100 kΩ to ground |
| 2 | PE3 | — | | | free |
| 3 | PE4 | `SD` | GPIO | in | through `U25`; the optical no-light of `NB IN` |
| 4 | PE5 | `DE_T` | GPIO | out | through `U26` to `TIME OUT`; 100 kΩ to ground |
| 5 | PE6 | `SD_T` | GPIO | in | through `U25`; the optical no-light of `TIME OUT` |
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
| 17 | PC2 | `ID_T` | `ADC12_INP12` | in | `TIME OUT` |
| 18 | PC3 | — | | | free |
| 19 | VSSA | | | | |
| 20 | VREF− | | | | |
| 21 | VREF+ | `VDDA` | | | strapped to it |
| 22 | VDDA | 1.8 V | | | through the shielded 2.2 µH `L1`, 10 µF + 100 nF at the pins |
| 23 | PA0 | `NTC_X` | `ADC12_INP0` | in | the rod X thermometer |
| 24 | PA1 | `NTC_Y` | `ADC12_INP1` | in | the rod Y thermometer |
| 25 | PA2 | `NTC_Z` | `ADC12_INP14` | in | the rod Z thermometer |
| 26 | PA3 | `NTC_B` | `ADC12_INP15` | in | the board's own thermometer |
| 27 | VSS | | | | |
| 28 | VDD | 1.8 V | | | 100 nF at the pin |
| 29 | PA4 | `M_CS` | `SPI1_NSS` | in | from the module's `SPI0_CSN0` through `U31` |
| 30 | PA5 | `M_SCK` | `SPI1_SCK` | in | from the module's `SPI0_CLK` through `U31` |
| 31 | PA6 | `M_MISO` | `SPI1_MISO` | out | to the module's `SPI0_MISO` through `U31`, 33 Ω |
| 32 | PA7 | `M_MOSI` | `SPI1_MOSI` | in | from the module's `SPI0_MOSI` through `U31` |
| 33 | PC4 | `M_RDY` | GPIO | out | to the module through `U31`, 33 Ω: high while there is room for a block |
| 34 | PC5 | `M_UP` | GPIO, EXTI5 | in | the module's own 3.3 V through `U25`; 100 kΩ to ground at the module, so an absent one reads low |
| 35 | PB0 | `M_EN` | GPIO | out | `EN` of the module's converter `U29`; 100 kΩ to ground |
| 36 | PB1 | `M_PG` | GPIO, EXTI1 | in | `PG` of `U29`, open drain; 100 kΩ to 1.8 V |
| 37 | PB2 | — | | | free |
| 38 | PE7 | `ERROR` | GPIO, EXTI7 | in | the converter's `ERROR`, falling edge; its own 100 kΩ pull-up |
| 39 | PE8 | — | | | free |
| 40 | PE9 | `MARK` | `TIM1_CH1` | out | the time marks, 33 Ω, to `U32`; 100 kΩ to ground |
| 41 | PE10 | `START` | GPIO | out | the converter's `START`; 100 kΩ to ground |
| 42 | PE11 | `ADC_CS` | `SPI4_NSS` | out | the converter's `CS`; 100 kΩ to `IOVDD` |
| 43 | PE12 | `ADC_SCK` | `SPI4_SCK` | out | the converter's `SCLK`, 33 Ω |
| 44 | PE13 | `ADC_MISO` | `SPI4_MISO` | in | the converter's `SDO`; 100 kΩ to ground |
| 45 | PE14 | `ADC_MOSI` | `SPI4_MOSI` | out | the converter's `SDI`, 33 Ω |
| 46 | PE15 | `RESET` | GPIO | out | the converter's `RESET`; 100 kΩ to ground, held in reset until told otherwise |
| 47 | PB10 | `FSYNC_C` | `TIM2_CH3` capture | in | the converter's `FSYNC`, a branch of its own behind 33 Ω: a sample's start on the timebase |
| 48 | VCAP | the internal LDO | | | 2× 1 µF 50 V 0805 + 2× 100 nF 50 V 0603 — 2.2 µF, the sheet's 2.2 µF ±20 % |
| 49 | VSS | | | | |
| 50 | VDD | 1.8 V | | | 100 nF at the pin |
| 51 | PB12 | — | | | free |
| 52 | PB13 | — | | | free |
| 53 | PB14 | — | | | free |
| 54 | PB15 | — | | | free |
| 55 | PD8 | — | | | free |
| 56 | PD9 | `RXD_ECHO` | `USART3_RX` | in | through `U25`; the check of the board's own transmission |
| 57 | PD10 | `GAIN_SET` | GPIO | out | the range relays closed, one 20 ms pulse, through `U26`; 100 kΩ to ground |
| 58 | PD11 | `GAIN_RST` | GPIO | out | the range relays opened, the same |
| 59 | PD12 | — | | | free |
| 60 | PD13 | — | | | free |
| 61 | PD14 | — | | | free |
| 62 | PD15 | — | | | free |
| 63 | PC6 | `TXD_T` | `USART6_TX` / `TIM3_CH1` | out | through `U26` to `TIME OUT`, and the ranging return; 10 kΩ to 1.8 V |
| 64 | PC7 | `RXD_T` | `USART6_RX` / `TIM3_CH2` | in | through `U25`; Kronos's heartbeat and the ranging edge |
| 65 | PC8 | `ALERT` | GPIO, EXTI8 | in | through `U25` from `PWR IN`, high = alarm |
| 66 | PC9 | — | | | free |
| 67 | PA8 | `CLKIN` | `MCO1` ← PLL1_Q, prescaler 1 | out | **2²⁵ = 33.554432 MHz** to the converter's `CLKIN`, 33 Ω |
| 68 | PA9 | — | | | free |
| 69 | PA10 | — | | | free |
| 70 | PA11 | — | | | free |
| 71 | PA12 | — | | | free |
| 72 | PA13 | `SWDIO` | SWD | i/o |  |
| 73 | VDDUSB | 1.8 V | | | tied to `VDD`, USB unused |
| 74 | VSS | | | | |
| 75 | VDD | 1.8 V | | | 100 nF at the pin |
| 76 | PA14 | `SWCLK` | SWD | in |  |
| 77 | PA15 | `PPS_T` | `TIM2_CH1` compare | out | through `U26` and 33 Ω to `TIME OUT`'s `CLK/PPS`; 10 kΩ to ground, against the pull-up `JTDI` has from reset |
| 78 | PC10 | — | | | free |
| 79 | PC11 | — | | | free |
| 80 | PC12 | — | | | free |
| 81 | PD0 | — | | | free |
| 82 | PD1 | — | | | free |
| 83 | PD2 | — | | | free |
| 84 | PD3 | — | | | free |
| 85 | PD4 | `LED` | GPIO | out | the status LED, fitted — 1 kΩ from the 3.3 V, the pin open-drain (`../core/HARDWARE.md`) |
| 86 | PD5 | `CON_TX` | `USART2_TX` | out | to the module's `UART0_RX` through `U31`, 33 Ω |
| 87 | PD6 | `CON_RX` | `USART2_RX` | in | from the module's `UART0_TX` through `U31` |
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

**47 GPIO used, 32 free, `PH1` unconnected** (PE3 · PC13 · PC14 · PC15 · PC3 · PB2 · PE8 · PB12 ·
PB13 · PB14 · PB15 · PD8 · PD12 · PD13 · PD14 · PD15 · PC9 · PA9 · PA10 · PA11 · PA12 · PC10 · PC11
· PC12 · PD0 · PD1 · PD2 · PD3 · PD7 · PB4 · PB5 · PE0).

### Timers

| timer | bits | kernel | pins | job |
|---|---|---|---|---|
| **TIM1** | 16 | 2²⁶ | CH1 → PE9 | the time marks (§8): a period of 65 536, the length from a table by DMA |
| **TIM2** | 32 | 2²⁷ | CH1 → PA15 · CH2 ← PB3 · CH3 ← PB10 · CH4 internal | the free-running timebase: the second out to Kronos, the card's frame start, the converter's `FSYNC`. **CH4 fires the transmit slots and is one channel re-armed per slot** — slots never overlap inside a round, so the NOD count costs no channels |
| **TIM3** | 16 | 2²⁷ | CH1 → PC6 · CH2 ← PC7 | Kronos's ranging: the edge returned after `CCR` ticks |
| **TIM4** | 16 | 2²⁷ | CH1 → PB6 · CH2 ← PB7 | the NodBus ranging: one-pulse, triggered by the capture on CH2, the return raised on CH1 after `CCR` ticks; CH2 captures both edges, so its second reading is the incoming pulse's width. 488 µs of range at 2²⁷ |
| **TIM6** | 16 | 2²⁷ | — | the housekeeping second (`FIRMWARE.md` §12) |
| **TIM15** | 16 | 2²⁷ | — | the thermometers' pace, 2.56 kHz: its `TRGO` starts each conversion of `ADC1` while the four are read (§7) |
| TIM5 · TIM7 · TIM8 · TIM12 · LPTIM1 · LPTIM2 | | | | free |

### Clock tree

| | |
|---|---|
| `OSC_IN` | 2²² = 4.194304 MHz, the data body's `CLK` through the translator — no crystal on this board |
| HSE | bypass |
| PLL1 | M 1 · N 128, no fraction → VCO 2²⁹ = 536.870912 MHz · P 4 → **2²⁷** · Q 16 → **2²⁵** |
| SYSCLK, AHB, APB, the timers | **2²⁷ = 134.217728 MHz** — VOS1, the internal LDO, 2.2 µF on each `VCAP` |
| MCO1 | PLL1_Q, prescaler 1 → **2²⁵** on PA8 — the converter's `CLKIN` |
| `SPI1`, `SPI4` kernel | PLL1_Q, 2²⁵ · HSE, 2²²: `SPI4` has no way to PLL1 (RM0481 Rev 6, §11.8.42). Its clock is half of that, 2.1 MHz |
| the clock gone | the CSS puts the core on the HSI and the node mutes until the clock is back (`FIRMWARE.md` §4); `CLKIN` stops and the converter with it. The off sequence drops the clock the same way and the returning feed is the wake (`../core/PROTOCOL.md` §7) |

The one PLL, integer, no fractional divider: a round has exactly 2²⁰ ticks of the timebase and 2¹⁸
bit-clocks of the converter.

### Analogue and reference

**Every filter inductor on this board is a π filter: 10 µF 1206 + 100 nF 0603 before it on the rail
and the same pair at the pins behind it** — the house rule (`../core/POWER.md`, *The filter parts*);
`AVDD2` has a second 10 µF behind it (§6).

`VDDA` and `VREF+` are one node on the **1.8 V** through one shielded 2.2 µH `WPN252012H2R2MT`, 10
µF + 100 nF at the pins — the rail is a buck's own, so the filter is the buck-noise inductor of
`../core/POWER.md` and not a ferrite; `VSSA` and `VREF−` to the ground plane at one point. The three
`ID` inputs are read single-ended against `VREF+`, and their 10 kΩ 1 % pull-ups hang on the same 1.8
V, so the reading is a ratio and the rail's tolerance drops out; the bodies' 3.3 V is not used for
the `ID` on this board. The arrived 12 V and the input current are the power body's `INA237`, over
I2C1. The four NTC dividers hang on the same `VREF+`, so the thermometers read whenever the
processor runs.

## 9. Reference BOM (JLCPCB-assemblable)

| Ref | Part | LCSC class | Qty |
|---|---|---|---|
| U1..U6 | **`THS4551IDGKR`** FDA, VSSOP-8 (2 per channel, three channels) — the `DGK`, not the 2 × 2 mm `RUN`: 0.65 mm pitch, no bottom pad, hand-reworkable, the same body as `U10`; the WQFN's lower parasitics matter at hundreds of megahertz, the loop closes at 70; `PD`, pin 7, to the part's own +5 V | Extended, stocked | 6 |
| U9 | **`ADS127L18IRSHR`** — the converter, two channels to a rod; an **`ADS127L14IRSHR`** fits the same place (§4, *One board for both*) | Extended `C44197866` · `C46377303` | 1 |
| 0 Ω | the four that say which converter it is, of eight places (§4) | Basic | 4 |
| K1..K3 | **TE `IM41GR`** — the range relay, one a channel, latching (§2, *The range*) | Extended `C22418567` | 3 |
| U16 | **`DRV8210DRLR`** — the relays' driver, 0.1 µF and 10 µF at `VM`, 1 nF from each output to ground (§2) | Extended `C3681297` | 1 |
| U10 | **`REF6041IDGKR`** — the converter's 4.096 V reference, VSSOP-8, on the `AVDD1` LDO; 1 µF on `FILT`, 22 µF on the output, 100 nF at `VIN` (§4) | Extended | 1 |
| U14 | **`STM32H523VET6`**, LQFP100 — the time, the clock, the bus | Extended | 1 |
| U28 | **ArmSoM `CM1`**, RK3506J, 512 MB and 512 MB, −40…+85 °C — the computing (§8); some USD 15 | from its maker | 1 |
| `J8002` · `J8001` | the module's two sockets, 2.54 mm, 2 × 22 and 2 × 20 (§8) | — | 1 each |
| U29 | **`TPS62903`** — 12 V → 5 V for the module, 3 A, forced PWM at 2.5 MHz (§6) | Extended | 1 |
| U31 | **`SN74AXC8T245`** — the module's 3.3 V lines to the H523's 1.8 V, `OE#` to ground, 100 nF at each supply (§8) | Extended | 1 |
| U32 | **`TXV0106BQBR`** — the samples and the marks, 1.8 V → the module's 3.3 V, `OE` to ground, 100 nF at each supply (§8) | Extended `C22414342` | 1 |
| U11..U13 | **`LP2985IM5X-5.0`** — 5.0 V: `U11` `AVDD1` (max-speed mode needs 4.5–5.5 V) and the reference, `U12` and `U13` the front ends, fed from the 5.4 V, each into the house π filter (§6); `ON/OFF` of the converter's to `VIN`, of the two front-end ones to `U23`'s `PG`, 10 kΩ up to the 5.4 V, so the front ends come up behind the converter; 1 µF at `VIN`, 10 nF on `BYPASS` | Extended `C5380652` | 3 |
| U23 | **`TPS629206`** — 12 V → 5.4 V for the three 5 V LDOs, forced PWM at 2.5 MHz (§6); each of the three converters with its own 2.2 µH and the cell's capacitors ([the buck cell](../galvani/HARDWARE.md)) | | 1 |
| U22 | **`TPS629206`** — 12 V → 1.8 V for the H523 and the converter's `IOVDD`, never switched, forced PWM at 1 MHz (§6) | | 1 |
| U24 | **`TPS629206`** — 12 V → 3.3 V, the interface rail, forced PWM at 2.5 MHz (§6) | | 1 |
| D1..D3 | **BAV199** — the coil clamp, two diodes anti-parallel across each rod's pair, on the amplifier side of `Rs1` (§0.2) | Extended — `LBAV199LT1G` `C12740` | 3 |
| R/C | Rf/Cf (with the 10 Ω in each `Cf1` leg)/the relay's legs: 22 Ω, 220 Ω, 47 Ω and 560 pF C0G ×6 each/`R1`/`R2`/`C1`/`C2`/Rg/Cin/Rs/decoupling per §0.2, §2, §4 | Basic (jellybean) | — |
| 1 kΩ + LED | the status LED on PD4 (`../core/HARDWARE.md`) | Basic `C21190` · `C2286` | 1 |
| L1 | **`WPN252012H2R2MT`** — shielded 2.2 µH, the station's buck-noise inductor: the MCU's `VDDA`/`VREF+` off the 1.8 V, into 10 µF + 100 nF (§6, §7) | Extended `C98350` | 1 |
| L2..L5 | **`WPN252012H2R2MT`** — the station's shielded 2.2 µH: the converter's `IOVDD` and `AVDD2`, and the channel split behind the two 5.0 V front-end LDOs (§6) | Extended `C98350` | 4 |
| L6 | **`WPN252012H2R2MT`** — the π behind the `AVDD1` and `REF6041` LDO, 10 µF + 100 nF on each side (§6) | Extended `C98350` | 1 |
| L7..L9 | **`WPN252012H2R2MT`** — the coils of `U22`, `U23` and `U24` (§6) | Extended `C98350` | 3 |
| L10, L11 | **Coilcraft `XGL4020-222ME`**, 2.2 µH, 6.2 A — `U29` and the filter in its feed (§6) | Extended | 2 |
| C, R (module) | 10 µF 50 V 1206 ×7 · 100 nF ×2 · 10 nF · 220 kΩ and 30 kΩ 1 % · 0.47 Ω 1206 (§6) · 100 Ω ×5 and 33 Ω at `U32`, 100 kΩ pulls and 33 Ω as in *Pins* and §8 | Basic | — |
| the cover | a soldered box of tinned steel over the module and `U29` (§8) | — | 1 |
| FB | **`GZ2012D601TF`** — the 0805 bead, 600 Ω at 100 MHz, behind the inductors of `IOVDD` and `AVDD2`, for what reaches past the inductor's self-resonance, 32 MHz at the least (§6) | Basic `C1017` | 2 |
| U25, U26 | **`SN74AXC8T245`** — the direction-set translators, 1.8 V ↔ 3.3 V, `OE#` to ground: `U25` inbound, `DIR1` and `DIR2` to ground; `U26` outbound, `DIR1` to the 1.8 V and `DIR2` to ground (§8, *The Galvani sockets*) | Extended | 2 |
| U27 | **`TCA9800DGKR`** — the I²C buffer to `PWR IN`, `VCCB` on the 1.8 V, `VCCA` and `EN` on the 3.3 V (§8); LCSC `C2677364`, under a dollar | Extended | 1 |
| R (sockets) | `ID_D`, `ID_P`, `ID_T` 10 kΩ 1 % to `VREF+` ×3 · `NB IN` and `TIME OUT` `LINE_EN` 10 kΩ to 3.3 V ×2 · the inbound lines 100 kΩ to ground ×8 · outbound, 100 kΩ to ground ×4, 10 kΩ to 1.8 V on both `TXD` and to ground on the PPS · the I²C 4.7 kΩ ×2, to 3.3 V · 33 Ω on `TIME OUT` pin 1 (§8) | Basic | — |
| `NB IN` | Galvani data body, `BX2.54-2xNA` 2×6 — NodBus (§8, *The Galvani sockets*) | — | 1 |
| `PWR IN` | Galvani power body, `BX2.54-2xNA` 2×4 — `A_SEL` to ground, so its board is 0x40; `ENABLE` not connected (§8) | — | 1 |
| `12V` | **`DGPS2.5R-5.0`**, two-pole — the 12 V terminals, an input and a tap, off the unit power board's terminals (§8) | — | 2 |
| `ROD X` · `ROD Y` · `ROD Z` | three plated holes each — the winding's two ends and its shield, soldered (§8) | — | 3 |
| `NTC X` · `NTC Y` · `NTC Z` | two plated holes each — the rod's thermometer, soldered (§8) | — | 3 |
| RT, R, C (thermometers) | the board's own `NCP18XH103F03RB` ×1 · 10 kΩ 1 % to `VREF+`, 3 kΩ and 100 nF at the pin, ×4 each (§7) | `C13564`, the rest Basic | — |
| `TIME OUT` | Galvani data body, `BX2.54-2xNA` 2×6 — **the second data body, populated on every board**: Pip's time port toward Kronos, PPS out on channel B and NMEA on channel A, through a communication board; `B_DIR` tied to 3.3 V. Tesla's program leaves it idle, Pip's serves it when Kronos's heartbeat answers (§8, `pip/README.md`) | — | 1 |

Off-board / not JLC-assembled: **3× ferrite rod** (Mn-Zn μ≈800, datasheet grade — Amidon 33
`R33-050-750` or Stormwise VLF) + **hand-wound shielded loops**, and **3× `NXFT15XH103FA2B`** on the
rods (§7; the fourth, an `NCP18XH103F03RB`, sits on the board, and every fixed 10 kΩ leg is on the
board).
