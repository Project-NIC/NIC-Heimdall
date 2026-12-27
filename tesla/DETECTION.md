<div align="center">

# Tesla: detection

**How the node times an edge, cuts the band and tells a stroke from an arc.**

↑ [Tesla](README.md) · [NIC-Heimdall](../README.md)

</div>

---

What the node does with the converter's stream of 1.398 MSPS: how it times an edge, how it cuts the
band, what separates a stroke from an arc, and where the node's decisions stop and the server's
begin. The firmware that runs it, register by register, is `FIRMWARE.md`; what goes on the wire is
`BUS.md`.

## The method in short

1. **Take the three rods between 5 and 50 kHz,** where a stroke has its energy.
2. **Even the noise.** What the site has all the time — transmitters, the harmonics of the mains,
   switching supplies — is turned down by a filter made anew every second. What comes once stays.
3. **Wait for a swing four times over what is left.** That is an event.
4. **Read its direction** out of the three rods over a quarter of a millisecond.
5. **Read its time** at half of its first big swing, on the whole band when the source is near and
   sharp, on 5–50 kHz when it is far.
6. **Read its height** between 10 and 50 kHz along that direction.
7. **Count ten seconds of events over the mains cycle.** Strokes fall anywhere in it, an arc always
   into the same place.
8. **Send four bytes:** the time, the signed height, the class.

**What comes out, roughly.** A noisy site hears nearly twice as many strokes as it would without the
second step, a quiet one the same. The direction of a weak stroke is good to a few degrees, of a
strong one to half a degree; the time to some ten microseconds and to one. An arc is found even when
half of its pulses are lost in the noise.

**What the numbers on this page are worth.** They are reckoned, on recordings of others. They serve
to choose one way over another, and another way of reckoning gives them somewhat otherwise; what the
unit really does, a measurement on the built board will say.

## Timing — constant-fraction, on the rising edge

**A strike is timed by constant-fraction discrimination**, at half of a peak on the rising edge:

- **amplitude-independent** — a fixed threshold fires later on a weak stroke, which is pure
  time-walk;
- **early on the edge** — less dispersion than the event's largest swing, which arrives late and
  smeared.

**Which peak is a rule: the first one over a half of the event's largest, and over 4 × the floor.**
A stroke from afar comes as several swings, and the largest is seldom the first. The first peak over
the threshold alone would be an earlier swing the louder the stroke is heard, and the time would
jump by a swing, tens of µs, from one station to another.

**Which band, the strips tell.** An event with an edge in the middle or the high strip — a near
stroke, an arc — is timed on the whole band, to 512 kHz. Any other has nothing up there but noise,
and is timed on the 5–50 kHz product, the three rods laid into the event's own direction.

**On the whole band the rise is as long as one sample**, ~0.7 µs, so the edge lands between samples
more often than on one. Nothing is lost — the samples determine the band fully — but recovering it
takes a **band-limited reconstruction** and not a two-point fit. It has two steps:

1. **A filter of 180 taps takes 64 samples of each rod round the event from 2²⁵/24 to 2²⁰ SPS**,
   four samples to three. In the same sum it lifts the droop of the converter's sinc4 and of the
   chain, 11 dB at 512 kHz, and ends the band there: from 536.6 kHz, where the converter's own
   noise is greatest (`HARDWARE.md` §5), 78 dB are off.
2. **A 16-tap windowed-sinc interpolator** finds the crossing between two of them.

It is paid per event, not per sample: 35 million multiplications a second at the 1024 events/s
ceiling.

**The fine value is the node's; the record ships whole ticks.** On the whole band the CFD reaches
~0.3 µs at 20 dB SNR; the record rounds once, at the end, to ±0.48 µs (`BUS.md`).

**A far stroke's edge lies behind its front**, because the way spreads the wave: half of the first
peak comes 5–10 µs after the front to 2 000 km, and tens of µs to a hundred beyond 4 000
(`design/reach.py`). It depends on the distance and on day or night, which the server knows, so it
is the server that takes it off.

**Why µs and not ns.** 1 µs is 300 m of light travel, and at the scale the network locates
strikes 300 m is below the ferrite and front-end edge distortion and the propagation smearing of a
distant sferic; the band's rise is the real floor. Timing precision is rise / SNR, so the floor is
what one impulse buys; a source that repeats buys √N by coherent averaging, which is why a
mains-locked arc can be timed better than any single stroke.

## Processing — one ladder of halving filters

The converter's samples lie in a ring in the module's memory (`HARDWARE.md` §8), and four things
run over it:

| stage | when |
|---|---|
| **dyadic filterbank** — halfband decimators, one octave a stage | always on |
| **the noise evened** — the three rods at 2¹⁷ through a filter of the site's own spectrum | always on |
| **detector** — the evened rods' envelope against its rolling background | every round |
| **the direction, the edge and the classifier** — the samples round the event and its features | on a trigger |

What each costs is the budget in `FIRMWARE.md` §12.

**A ladder of halfband decimators is a filterbank**, and each stage halves the rate and gives an
octave. One step of it is not a half: **four samples to three**, which takes the converter's rate to
a binary one, so that everything below stands on the network's grid.

| step | rate | flat to | what reads it |
|---|---|---|---|
| — | 2²⁵/24 = 1398 kSPS | 512 kHz, once the droop is lifted | the edge, the middle and the high strip |
| ÷2 | 699 kSPS | 110 kHz | |
| ÷2 | 350 kSPS | 110 kHz | |
| 4 : 3 | **2¹⁸** | 110 kHz | Pip's carriers, to the end of eLoran |
| ÷2 | 2¹⁷ | 52 kHz | the evened noise and the detector (5–50 kHz), the amplitude (10–50 kHz), the low strip |
| ÷2 | 2¹⁶ | 26 kHz | |
| ÷2 | 2¹⁵ | 13 kHz | |
| ÷2 | 2¹⁴ | 6.5 kHz | |

- **The half-bands** have 6 different taps in the first step and 16 in each of the others; the step
  of four to three takes 44 for an output. What folds is at least 89 dB down in all of them
  (`design/filters.py`).
- **The difference of two neighbouring stages' levels is the level of the octave between them**, so
  every octave costs one subtraction, and each rung runs at half the rate of the one above.

**A transform filters here, it does not detect.** Blocks of 2048 points are the cheapest way to lay
the evening's 513 taps over the samples, and nothing is decided on a spectrum: it says what a block
holds, not when inside the block it came, and `Δt · Δf` is bounded — a ~100 µs sferic in a
1024-point window of 1 ms smears and dilutes, while a shorter window makes the bins coarse. The
filterbank spends that bound the other way: short windows high up where the transients are, long
ones at the bottom where the carriers are.

## The evened noise — what the detector listens to

**A site's noise is not even.** Naval transmitters, the harmonics of the mains, switching supplies
and the sky each fill their own places between 5 and 50 kHz, and a plain envelope is as high as the
loudest of them. **So the noise is evened, all the time.** Once a second the spectrum of 4096
samples is taken at 2¹⁷, in steps of 32 Hz. The median of the last thirty is the site's own; one
over its root, cut to 513 taps, is the filter every sample goes through. What is loud all the time
is turned down, and what comes once stays. The filter is the same for the three rods, so a direction
leaves it as it came.

**The detector listens to that and to nothing else.** The evened rods' envelope stands against its
own rolling background, and `DET_MULT`, 4, arms an event. No threshold lies over the raw signal.

**What it brings**, tried on two pairs of stations that recorded the same seconds
(`design/noise.py`). An event counts as a stroke when the other station, 900 and 1 700 km away, has
one from the same place:

| | the noise | a plain envelope: events a second · strokes | the evened: events a second · strokes |
|---|--:|--:|--:|
| FIT, Florida — a noisy site | 106 pT | 36 · 28 | 73 · **49** |
| OU, Oklahoma — a quiet one | not calibrated | 125 · 66 | 220 · 66 |

A noisy site gains three quarters more strokes; a quiet one has little to even out and gains none.

**The direction gains everywhere**, because it is read over 0.25 ms of the evened rods and not in
one instant. Strokes of the same records, made weaker and hidden in their noise, came back so:

| the stroke's peak | the time, in half of them · in nine of ten | the direction, in two thirds |
|---|--:|--:|
| 5 × the noise | within 6–13 µs · 58–247 | within 2.8–5.7° |
| 8 × | 2–9 · 51–106 | 1.5–3.1° |
| 15 × | 1–5 · 5–43 | 0.8–1.5° |
| 40 × | 0–1 · 1–14 | 0.3–0.6° |

Two strokes whose place and current are known, 117 kA at 2 003 km and 79 kA at 2 213, came from 1.9°
and 1.3° beside the truth. **What these numbers are worth:** the records are short, 0.7 s of FIT and
1.7 of OU beside Duke Forest, and all of them nights: a day has not been tried.

## The strips — three narrow cuts, and the strongest feature is time

**What separates a sferic, an insulator discharge and an arc is not the level in one band:**

| feature | what it separates | cost |
|---|---|---|
| **which strips hear it, and how far apart** | **a distant sferic from a local source** — the way takes the upper bands and draws the rest out, so a far stroke has an edge in the low strip alone; a source close by has one in all three, at once | three CFDs instead of one |
| **mains synchronism** | insulator, arc, inverter — all locked to the mains | the count of the events over its cycle |
| rise time | a slow arc from a sharp discharge | the CFD has it |
| decay envelope | a single discharge from a ringing one | a few samples |
| spectral slope | — | free from the ladder |

**The first row is why three strips beat one FFT**: an FFT gives the slope and destroys the
between-band timing, the strongest feature on the list.

**Three strips of 16 kHz, low, middle and high, inside 5–512 kHz**, cut by their own mixers: the
low one from the 2¹⁷ stage, the other two from the converter's own samples through half-bands and a
step of four to three. All three come out complex at 2¹⁵, on one grid. A narrow strip sees only its
own 16 kHz of noise; what lies between the strips never enters the analysis.

| | width | default | edges |
|---|---|---|---|
| **low** | 16 kHz | centre 16 kHz | **8 – 24 kHz** |
| **middle** | 16 kHz | centre 256 kHz | **248 – 264 kHz** |
| **high** | 16 kHz | centre 504 kHz | **496 – 512 kHz** |

**The site places them, not the design.** PV inverters switch across 16–100 kHz, MW carriers fold
in from above, and what is clean in Bohemia is occupied in Texas, on Kamchatka or in Australia. The
defaults are where every station starts, the same on Tesla, Steinmetz and Jansky; it is commissioned
with a spectrum in hand, each strip goes anywhere inside 5–512 kHz, and it moves again when the
interference does. The mixers' sine comes out of a table, so no centre is dearer than another.

**A strip has an edge where its own envelope passes 4 × its background.** One without says so in the
supplement (`BUS.md`), and an event without one in the upper two is timed on the 5–50 kHz product
(*Timing*).

**What a strip's height costs** is the medium-wave transmitters that fold into it and the
converter's own noise (the table in `HARDWARE.md` §2). The high strip at its default has the most of
both: a transmitter is 24 dB down there and the floor is 5.5 pT, against 51 dB and 1.1 pT at 304–320
kHz. Moved down it is quieter fast.

**Moving a strip is a `SET`**, one register a strip (`FIRMWARE.md` §8), and it is a config in the
archive: every feature is computed in the strips, so a record means something only against the
placement that produced it, and the head writes the new placement into the unit's file from the
frame it took effect (`../core/PROTOCOL.md` §5). The low end does not move: 5 kHz is where sferic
energy peaks and the long paths live.

## What the classifier sees — three classes of impulse

A sferic is **impulsive and broadband**; steady noise — mains and harmonics, switchers, carriers —
is narrowband or periodic. The evening turns it down and what is left sits in the detector's rolling
background, so it never reaches the classifier. What does reach it is everything impulsive, and it
splits three ways.

**Lightning.** Sharp onset, characteristic decay, and **random arrival** — nothing in the sky is
synchronised to anything.

**Arcing on a power line.** Also impulsive and broadband, so the pulse shape does not separate it;
**the envelope does**. A gap fires near a voltage peak, so the train is amplitude-modulated by the
mains and repeats at a harmonic of it:

| gap | fires per cycle | envelope on 50 / 60 Hz |
|---|---|---|
| phase to earth | 2 | 100 / 120 Hz |
| one phase pair | 2 | 100 / 120 Hz |
| all three pairs | 6 | **300 / 360 Hz** |

**The test is a count over the mains cycle.** Every event of the last ten seconds falls by its time
into one of 36 parts of the cycle. A stroke falls into any of them, a gap always into the same ones,
so a train shows as parts that are too full, although strokes fall between its pulses and many of
the pulses never pass the threshold. The cycle's own length is searched with it, because the grid's
wanders (`FIRMWARE.md` §7).

**What it finds**, tried on 18 one-second records of Duke Forest and on trains added to their noise
(`design/noise.py`):

- **15 of the 18 records hold a train at 60 Hz**, and none at eight other periods;
- **a train at 1.4 times the noise is found every time**, though only some 45 % of its pulses pass
  the threshold, and one as weak as the noise itself three times of four; a pulse by itself is sure
  at 2.8;
- **chance does not get there**: beside the grid's own period the fullest parts of 1 400 searches
  stood 4.6 roots over the rest in the cycle and its half, 6.2 in its sixth and 7.5 in its twelfth,
  and a source begins at 8, 8 and 12.

The mains is only one candidate:

| source | fundamental | envelope near | tracked |
|---|---|---|---|
| mains | 50 · 60 Hz | 100 / 200 / 300 · 120 / 240 / 360 Hz | **yes** |
| **AC traction, 25 kV 50/60 Hz** — CZ (south/east), FR, UK, CN, IN, TR, RU | **50 · 60 Hz** | **100 · 120 Hz** | **yes — identical to mains** |
| DC traction, 3 kV / 1.5 kV — CZ (north/west), NL, IT, PL, ES | rectifier ripple | 300 Hz (6-pulse) · 600 Hz (12-pulse) | **yes** |
| AC traction, 15 kV 16.7 Hz — DE, AT, CH, SE, NO | 16.7 Hz | 33 Hz | **no — UFO** |
| AC traction, 11 kV 25 Hz — legacy US | 25 Hz | 50 Hz | **no — UFO** |

**The cycle is searched and not compiled in** — 50 or 60 Hz, and a rectifier's ripple as the cycle's
sixth or twelfth part; the count that fills says which. **Envelope rates below 100 Hz are not
tracked**, and a source locking there ships as UFO: that drops two legacy railway systems and
nothing else. The world's standard AC catenary is 25 kV at the grid's own frequency, envelope
100 Hz, so a failing catenary insulator is located by the same machinery; DC traction stays at 300
or 600 Hz. A fault on the two dropped systems is mechanical and cleared by protection in a few
cycles — nothing to trend. A build that wants 16.7 Hz writes `SRC_FMIN` down to 33 and takes its own
archive epoch (`FIRMWARE.md` §8).

**Arcing is kept, not discarded**: a rising rate on a line is a developing fault — a tracking
insulator, a cracked bushing, a loose clamp — and the station already computes everything the
count needs.

**Wet-weather corona is kept out by threshold.** It is mains-locked like an arc, so the envelope
test does not reject it, and a station with a dozen lines in view would fill its source table
every time it rains with an answer — *it is wet* — that the hygrometer already gives. **A source
earns a tracked slot only on a second, higher multiple of the running floor than the one that arms
the detector** (`SRC_MULT` 8 against `DET_MULT` 4). Corona sits close to the floor and mostly
raises it; an arc does not. A weak, distant arc falls through the same gap, and at that strength it
was never a usable product.

**UFO — Unknown Frequency Overload.** Everything impulsive that is neither of the above. An
explicit *don't know* is the honest output for what has not been characterised — an EMP signature,
an ionospheric disturbance and a town's HF rubbish look alike until a station has seen many — and
it is the only way the training set for the other two gets collected.

**The record is the contract; the classifier is implementation.** What leaves the node is an
offset, a signed amplitude and a 2-bit type. A hand-built rule set and a trained network produce
the same fields and nothing downstream can tell which ran, so the choice is firmware, sized to the
part under it: rules are what a first build is written against with no recorded waveform; a
learned classifier drops in behind the same record when the module's flash carries its model; its
ceiling is the station's own recordings.

**What the node decides and what it does not.** Only the node can tell that an impulse is locally
generated — it has the raw stream, the mains cycle under it and the returning signature, none of
which survives into 4 B. Only the server can tell where a strike was and whether it was real,
because that needs several stations. What the node discards nobody re-examines, and the UFO records
are what keeps that from being irreversible.

## A grid-only build — the same board, the same record, other registers

**The unit is sized for what is most common**: the 100 Hz floor, three strips, eight source slots,
each the commonest case taken as the default. **Nothing in the hardware changes for a line
monitor** — the analogue path is a 5–512 kHz magnetic receiver either way — and the record does
not change either, so a grid-only archive reads with the same decoder.

| | the universal setting | a grid-only setting |
|---|---|---|
| `SRC_FMIN` | 100 Hz | **33 Hz**, the envelope of the slowest railway |
| the strips | 8–24 · 248–264 · 496–512 kHz, sited on a clean spectrum | on the line — one below the PLC band, one inside it, one past the traps |
| `DET_MULT` · `SRC_MULT` | 4 · 8, sized to keep wet corona out | lowered — corona is the product when an insulator is trended |
| the source table | 8 slots, keyed by the fold, the part of the cycle and the direction | the same 8, every slot a line |
| lightning | the primary product | still emitted — the same detector |
| the priority | lightning · arcing · UFO | unchanged |

**Every row is a register or a task bit** (`FIRMWARE.md` §8) — a `SET` and an archive epoch. A
grid-only station does not stop seeing lightning; it stops putting it first.

## TGF correlation — the coupling to the radiation units

**Every node shares the one network clock**, so a strike and the gamma and neutron counts of the
`Quark` units carry the same time. **The counts are binned to the frame**: T0 is Tesla's, and the
radiation channel only says which bin its counts fell in. The network then TOA-locates each strike
across stations and correlates by amplitude — a weak strike makes no hard gamma, a strong one does
— so a TGF in a frame with several strikes is attributed to the strong one. That spatial and
temporal correlation of TGF and neutron production with specific strikes is the scientific product
of a dense grid.

## The SID channel is Pip's

The same band hears the VLF and LF transmitters — DHO38 23.4 kHz, NML 25.2 kHz, NAA 24 kHz, DCF77
77.5 kHz, MSF and WWVB 60, RBU 66.66, BPC 68.5, JJY 40 — as steady carriers off the D-region, whose
level jumps or drops in a solar flare. **Tracking them is Pip's program on this board**, NodBus type
12 (`pip/README.md`). Tesla's program tracks no carriers: during the storms and arcing it exists for
they are the quietest thing in the band. Its one `type = 2` record is the floor at frequency 0.

**The clip blinds both units alike, and they answer it differently.** Tesla gives the blind circle
away — the network sees what the nearest station cannot. A carrier level has no network behind it,
so Pip gates instead and says when it gated much (`pip/CARRIERS.md`).
