<div align="center">

# Pip: the carriers

**What Pip listens to, what each carrier gives and what its path costs.**

↑ [Pip](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

What Pip listens to, what each carrier gives, what the path costs, and how the program keeps the
atmosphere's noise out of a carrier's level and phase. The firmware that does it, step by step,
is `FIRMWARE.md`.

## Two services on every carrier

Every longwave transmission carries two services at once:

- **the carrier** — caesium-derived; phase-locking to it measures the station's grid against an
  atomic rate at any distance, because a wandering path averages out;
- **the time code** — which second it is, accurate to nothing but the **path delay**, 3.33 µs a
  kilometre: a constant where the path is known, a variable where it is not.

**Knowing the path is the boundary:**

- **Near the transmitter — tens of km — the path is a constant.** Only the groundwave arrives, with
  no diurnal wander, and the delay is arithmetic (5 km = 16.7 µs), computed once and subtracted.
  That close, a time-code station gives **absolute time inside the 1 µs contract**, once the
  carrier's period has been named (below).
- **Far from it, the path breathes.** Groundwave and skywave mix, the reflection height moves
  between day and night, the phase wanders by tens of µs: the time code is **millisecond-class**
  and only the *rate* survives. Relative timing across the station is untouched — every unit
  counts Kronos's clock — and absolute time, which would drift at the TCXO's ±1 ppm ≈ 86 ms a
  day, is held to the **µs-a-day** class: holdover.
- **eLoran (90–110 kHz) is built to know its own path** — pulsed, and differential eLoran adds a
  reference station that measures the path: **~50–100 ns** at range. Where it is receivable it is
  a second independent time source.

| what is wanted | what it needs |
|---|---|
| **the date and the second** | nothing — decoded from the broadcast once a minute; a second's error would take 150 000 km of path |
| **the grid's rate against an atomic reference** | nothing — a constant delay cancels in a difference |
| **the µs inside the second** | the position, the transmitter table and, once, GNSS |

**Which period of the carrier the second falls on, the code does not say:** its mark is good to
about a millisecond, and a period lasts 10 to 25 µs. GNSS names it once, and the count holds while
the carriers are tracked. A station that has never had GNSS has the second to a millisecond and the
rate in full. eLoran names its own period.

**The two families complement each other, because eLoran carries no calendar.** A time-code
station gives identity, eLoran precision. **There is no RTC in the station**, so a site whose only
longwave service is eLoran recovers its rate after an outage but cannot label a record; only a
time-code station closes that loop unaided.

## The path is computed; the table is in the program

A dozen transmitters are worth hearing on the planet, and their coordinates are a few hundred
bytes of flash, so **the table ships inside the program**: great-circle distance ÷ groundwave
velocity, subtracted. What that needs is the station's position, which exists anyway — the archive's
`STATION` section carries it, and the head writes it to `POSITION`. Timing error is position
error ÷ c, so 300 m costs 1 µs and a phone's 5–10 m is a hundred times better than needed. Over a
long path the ground conductivity beneath the route adds an error geometry cannot predict, and
the learning holds it; near the transmitter it is negligible.

## The band — 40–110 kHz for time, the SID carriers below it

**One digital band, one program, everywhere**; the analogue front is Tesla's. The time carriers sit
in 40–110 kHz; the SID channel tracks what it hears from 17 kHz up, the naval VLF transmitters (NAA
24, DHO38 23.4, NML 25.2 kHz) included: those are the strongest D-region probes there are.

```
17──────25──────40────60──66.66─68.5──77.5────90────100────110 kHz
└ naval, ┘     JJY   MSF   RBU   BPC  DCF77   └── eLoran ──┘
  the SID      (JP)  WWVB  (RU)  (CN)  (DE)      CN · KR
  channel            (UK · US)
                └──── time-code stations ───┘ └ time, ~100 ns ┘
```

| service | f | site | power | nominal reach | gives |
|---|---|---|---|---|---|
| JJY | 40 / 60 kHz | Ohtakadoya + Hagane, Japan | 50 kW | ~1200 km | date + carrier |
| MSF | 60 kHz | Anthorn, UK | 17 kW | ~1500 km | date + carrier |
| WWVB | 60 kHz | Fort Collins, USA | 70 kW | ~3000 km | date + carrier; its phase turns by 180° with its bits |
| RBU | 66.66 kHz | Taldom, Russia | ~10 kW | ~1000 km | date + carrier |
| BPC | 68.5 kHz | Shangqiu, China | 90 kW | ~2000 km | date + carrier |
| **DCF77** | 77.5 kHz | Mainflingen, Germany | 50 kW | ~2000 km | date + carrier — the strongest in central Europe |
| **eLoran** | 90–110 kHz | South Korea (operational) · China (BPL) — the US Loran-C chain was shut down in 2010 and the UK eLoran in 2015 | — | ~1000–1500 km | **time to ~100 ns; no date of its own** |

![Nominal coverage](coverage.svg)

> The circles are *nominal free-field* reach. What decides a site is the receiver's surroundings
> ([`../../gaia/SITING.md`](../../gaia/SITING.md), rule 6); a reinforced-concrete building can cost
> more than a thousand kilometres.

**eLoran's timing point is the third zero crossing of the 100 kHz carrier**, ~30 µs in, before the
earliest skywave, so 90–110 kHz must be flat **in phase as well as amplitude** — which Tesla's chain
gives, its poles above the 512 kHz band top. **Every Loran transmitter is on the same 100 kHz**:
identity is the **GRI**, the **coding delay** and the **phase code**, so stations are separated by
correlation in time; the zero crossing is computed from a known-frequency sinusoid fitted across
tens of samples, and the hard part is cycle identification, not the sample rate. **eLoran lives
outside Europe**: the US ended Loran-C in 2010 and has no service since, only a few old sites that
listeners report on the air now and then; China builds it out, South Korea operates it; Europe's
chains went off on 31 December 2015. The European telecontrol transmitters (129.1 / 135.6 / 138.8
kHz) are rejected digitally.

**A time station's code lies in its level.** DCF77 falls to 15 % for 0.1 or 0.2 s of every second
but the last of the minute (BIPM, *Time signals*, 2025), so the mean of whole seconds hops by 0.8 dB
with the bits and by 1.6 at the minute. **The level is taken where the code leaves the carrier
alone:** the last 0.8 s of the second for DCF77, the last 0.5 for MSF, the last 0.2 for WWVB, the
first 0.2 for JJY (BIPM; NIST for WWVB). What RBU's and BPC's codes do to the level is not in BIPM's
table, so theirs is the whole second's.

**The naval transmitters are SID carriers, not time carriers:** they leave the air without notice,
so they never vote on the time. **And they have no carrier.** They send 200 bits a second by
shifting their frequency 50 Hz either way (MSK), and no line stands in the middle: on recordings a
quarter of a second measured there said between a hundredth and a half of what the transmitter sent
(`../design/noise.py`). What does hold still:

- **the level** — the power over the 260 Hz they fill;
- **the phase** — of the squared signal. Squaring turns the keying into two steady lines, 100 Hz
  under and over twice the carrier, and a quarter of the sum of their phases is the carrier's (Gross
  and others, *J. Geophys. Res. Space Physics*, 2018). It is known to a quarter of a turn, which the
  server unwraps. On the recordings it held to 2° or better by the quarter second wherever the lines
  stood eight times over the rest.

**Parts of the world hear nothing** — Africa, South America, the central Pacific. There Pip does not
lock and says so: the sentence on `TIME OUT` has the status `V`, and the SID channel ships whatever
carriers exist.

## Where Pip is worth ranking first

**A station that cannot see the sky.** The common case is not a solar catastrophe; it is an ordinary
site where *this* station's GNSS is bad while the world's is fine — forest canopy, a valley, a shed
over a borehole, a failed antenna, a jammed band. At 40–110 kHz the signal passes foliage, walls and
shallow ground that a 1.5 GHz satellite signal does not. There Pip is ranked first at Kronos and no
GNSS antenna is fitted — a deployment choice, the same board and program. Its second is then good to
a millisecond; a GNSS receiver put on for a day names the periods and lets it learn the paths.

**What it does not cover: a severe space-weather event takes both references.** GNSS goes first, but
longwave reaches the receiver off the ionosphere, and a flare is what disturbs that layer: the
reflection height shifts and the tracked phase moves for minutes to hours — the very sudden
ionospheric disturbance the SID channel measures. Then the station's second moves with the carriers,
by tens of µs, and the SID channel's own record says when.

## It finds its own transmitters, and they vote

**No per-site configuration.** The program scans the band, ranks the steady lines by strength and
stability and tracks the best, up to eight: identical firmware ends on DCF77 in Europe, WWVB in the
USA, BPC and BPL in China, eLoran in Korea. **It looks at the median of sixty spectra, one a
second**, and not at one: in a single spectrum a stroke stands up anywhere, and even the strongest
naval transmitter is now there and now not. **Three or more time carriers vote**, two give their
mean, and one is taken as it comes: a transmitter's maintenance outage is a re-ranking, local noise
hits one frequency and rarely three, and when independent atomic-locked sources disagree beyond
their spread the fault is at this end — reported, never averaged in.

**It learns while GNSS is good, and places the second by it all the time.** While Kronos holds the
grid to GNSS, Pip measures every carrier's phase against a true grid and learns the path — the
offset per carrier and its daily shape, which the ionosphere moves repeatably between day and night.
The learned curve is subtracted, and once GNSS has gone what remains is the grid's real error: a
GPSDO's holdover discipline.

## The noise floor is impulsive — so it is gated

At a properly sited station what is left under the signal is **atmospheric** noise — the world's ~50
flashes a second in the same waveguide, well above any amplifier's floor, and **not Gaussian**: a
sparse train of needles. **Needles are gated, not out-resolved**: an envelope-against-background
test flags the impulse, the input mutes until it is over, and a 1 Hz tracking loop coasts across the
hole.

**The gate arms at 6 times the background.** On twenty recorded nights (`../design/noise.py`) it
muted 1.5 % of the time in the middle one and 4.2 at the most, and the noise a carrier stands in
fell by 4 dB in the middle one and by 22 where a storm was near. At 4 times it mutes twice as much
and the noise falls less, at 10 it lets too much through. It listens to the plain envelope and not
to Tesla's evened noise, which would bring half a decibel more.

- **A near stroke that clips is gated too.** The chain rails at **≈ 690 nT**, or at ≈ 7.0 µT with
  the range relay closed (`../HARDWARE.md` §0.4, §2), and the gate does not need the amplitude, only
  that something is far above the background; a railed chain says so louder than anything. What it
  costs is its length: it mutes until the RC chain and the converter have recovered.
- **The gate takes nothing off the level.** The program knows how much of the second it let through
  and takes the mean over that.
- **Much gating is said, because a storm moves a level too**: what slips past the gate adds to the
  carrier, and a railed chain says nothing at all. Without the flag the archive could take a
  thunderstorm overhead for a solar flare (`FIRMWARE.md` §6).

| | value |
|---|---|
| the band of the stage the carriers are taken from | 110 kHz |
| tracking loop bandwidth | 1 Hz |
| **processing gain** | 10·log₁₀(110 000) = **50 dB ≈ 8 bits** |

The gain is bought by averaging, which recovers only what is still in the samples, so the decimator
keeps the converter's full width and narrows only after the narrowband filter. The converter's
instantaneous bits buy **dynamic range, not accuracy** — a strong local transmitter and a weak
distant one, 60–80 dB apart, both fit at once.

## An arc is the opposite case — it can be foreseen

**A stroke arrives at a random time; an arc fires in step with the mains**, twice a cycle and six
times where all three pairs fire, 33 a second on 16.7 Hz traction — the cycle is learned, not
compiled in (`../DETECTION.md`). A stroke is over in a moment. An arc goes on all day, and what
leaks past a gate that only answers it comes a hundred times a second and more: a floor under every
carrier. A floor and not a line, although the time carriers sit on whole hundreds of hertz: the grid
wanders by hundredths of a hertz, which at its 1 550th harmonic, DCF77's, is tens of hertz, and a
gap fires a fraction of a millisecond early or late.

- **Against an arc the blanker runs locked, not reactive.** The firing instants are periodic, so the
  gate is **predicted** from the count over the mains cycle: no detector latency, nothing missed at
  the leading edge, the gate closed before the front arrives. The reactive detector keeps running
  underneath for everything aperiodic.
- **Constant blanking costs neither level nor phase.** Blanking multiplies by a real non-negative
  gate, so a gated carrier loses the gate's mean, which is known and divided out, and gains
  sidebands a whole comb spacing away — 100 Hz off, outside a 1 Hz bin. What it costs is noise: 20 %
  of blanking is 1 dB of it.
- **An arc does not defeat the vote.** What is left of it is noise, another in each carrier: it
  widens the vote's spread and is seen there.
- **What was gated is said**: a second with more than a tenth of it muted carries `status` 7
  DISTURBED (`FIRMWARE.md` §6).
