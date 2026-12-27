<div align="center">

# Steinmetz: the firmware, described

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Steinmetz](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**The program is Tesla's — the ring, the ladder, the strips, the detector, the CFD, the source
tracker, the three NODs, the control plane (`../FIRMWARE.md` §4–§8) — with five changes: the two
type bits mean line classes, the floor record moves to type 3, the class is decided over a source
and not an event, a source's pulse goes into the first NOD too, and the reset values are the
grid's.** All five are in the module; the STM32H523 runs the same program as on Tesla and knows
Steinmetz by the board's TYPE, 13 (`../FIRMWARE.md` §1). Steinmetz #1 is `0xD1`. **The amplitude
keeps Tesla's scale:** the program divides by the gain of the range the relay stands in
(`HARDWARE.md`), so a level means the same field on either. **The boot log** is kept as Tesla keeps
it, its open point with it (`../FIRMWARE.md` §2). **The load** is reckoned as Tesla's
(`../FIRMWARE.md` §12): 121 to 215 % of the module's three cores' 300, the count running over two
mains cycles, the grid's and the railway's.

## The three NODs — always three

Steinmetz takes **three NUMBERs and three slots a frame, always**: on its port it is the one unit,
and three slots are ~15 % of its 2²⁰ spur (3 × 40 B × 10 bits × 128/s). Every slot is sent
every frame whether or not it has content; an empty payload is zeros, exactly as on Tesla.

| NOD | address | what the 32 B payload carries |
|---|---|---|
| **1 — events** | `0xD1` | up to eight 4 B event records: word A the 16-bit backward offset in ticks of 2⁻²⁰ s, word B `sign << 15 \| magnitude << 2 \| type`, **type 0 arc · 1 corona · 2 partial discharge · 3 UFO**. The pulse that goes into NOD 2 as a source's state goes here as well, with the source's class, so that it has its row in NOD 8; an impulse locked to no source is UFO |
| **2 — sources and the floor** | `0xD2` | one 4 B record per tracked source every 32nd frame, the layout of NOD 1, the latest pulse and the source's class; up to eight sources. **The floor once a second: type 3, word A = 0, word B the noise between 5 and 50 kHz as on Tesla, 14-bit log in 2⁻⁶ dB**; the zero tells it from a source that is still UFO, whose pulse is never so young |
| **8 — the supplement** | `0xD8` | per event, slot for slot with NOD 1 in the same frame: azimuth (uint8, 0..255 over 180°, the frustum's own frame) · rise time (uint8, logarithmic) · `t(mid) − t(lo)` · `t(hi) − t(lo)` (int8 each, whole ticks, saturated; −128 where a strip has no edge). The two deltas are the modal split on the line, 0.52–1.04 µs a kilometre — **the distance to the fault along the line from one unit**; the azimuth and the rise time as on Tesla |

The record shapes, the backward offset, the filling of a frame and of its supplement, `NUMBER > 7`
as the supplement's mark — all `../BUS.md` and `../FIRMWARE.md` §7, unchanged.

## The classes

**A source is classified, an event inherits.** Tesla's source tracker finds a train of impulses by
the count over the mains cycle (`../FIRMWARE.md` §7), here over the cycles of 16.7 and 25 Hz too,
and gives it a slot; Steinmetz reads the slot's features over the seconds that follow and assigns
the class, which every further event of that slot carries. The features are Tesla's: how the pulses
lie in the cycle and of which sign, the amplitude against the background, the rise time, the decay.

**The unit cannot know the voltage's phase**, because nothing in it touches the line. What it does
know is how many groups of pulses a cycle holds, how far apart they lie and which way each one's
field points. A gap breaks down near both peaks of the voltage, the current once one way and once
the other, and now and then at one of the peaks alone (ARRL, *Power Line Noise FAQ*; *T&D World*, *A
smarter approach to resolving powerline noise*); corona keeps to one half of the cycle.

| class | in the mains cycle | amplitude | shape |
|---|---|---|---|
| **0 arc** | groups in pairs, half a cycle apart and of opposite signs; now and then one of a pair alone | at or above 8 × background | rise under a microsecond to microseconds; the rate holds or grows over seconds |
| **1 corona** | one group for a phase and none half a cycle away, all of one sign | between 4 and 8 × background | regular intervals within the group |
| **2 partial discharge** | groups in pairs, half a cycle apart and of opposite signs, each at its place from cycle to cycle | small, regular | — |
| **3 UFO** | no part fuller than the rest | any | a stroke, a vehicle, a switch, anything not locked |

**The 8 is a constant of the program**, the multiple that keeps wet corona out of Tesla's table; it
is not `SRC_MULT`, which stands at 4 here so that corona earns a slot at all (below).

A source that locks but fits no row stays UFO until it does. No lightning class: a stroke is
impulsive and unlocked and is UFO.

**The vehicle's own sources are told by geometry, not by spectrum, and the server tells them.**
Every pulse sent has its azimuth and its two strip deltas beside it, and the server has the
vehicle's track. A source on the vehicle — ignition, an inverter, a motor — sits at one azimuth with
zero deltas and stays there however the rate, the amplitude and the spectrum move with the engine,
while every source on a line walks through azimuth as the vehicle passes it and carries a modal
split. On the unit it holds a slot only while it keeps step with the grid, and loses it 2 s after.

**The histogram.** For each of the eight slots the node keeps the count's own **36 parts of 10°, the
pulses in each and the signed sum of their amplitudes**, decaying with a time constant of 10 s, and
decides the class from it. The sign is taken along the source's direction, which is followed across
180° as the vehicle passes. The histogram is not emitted; it answers `GET PHASE_HIST n` with `kind`
5 register frames, one slot per read — its 72 B paged over three, so the server can see the pattern
behind a class it doubts.

## The registers the program fixes

Tesla's registers (`../FIRMWARE.md` §8), with these reset values:

| register | Tesla | Steinmetz |
|---|---|---|
| `SRC_FMIN` | 100 Hz | **33 Hz** — the railways' cycles of 16.7 and 25 Hz are counted beside the grid's |
| `DET_MULT` | 4 | 4 |
| `SRC_MULT` | 8 | **4** — corona is a product here, not a nuisance, and earns a slot |
| `TASKS` | one NOD, no supplement | **7** — all three NODs |
| `STRIP_LO` · `STRIP_MID` · `STRIP_HI` | 8–24 · 248–264 · 496–512 kHz | the same: one below the line's own carriers, one among them, one past the traps that end them; **set anew under the line** at commissioning |
| `0x001C GAIN` | 0, the range relay open | **1, closed** — the front 20 dB down (`HARDWARE.md`) |
| `0x001B PHASE_HIST` n | — | **new, read only**: the slot's histogram, 36 × (uint8 count in steps of 4, the sign and a 7-bit log amplitude in 1 dB), `kind` 5, paged |

Each is a register and a `SET`, and a change is an archive epoch, as on Tesla.

## What the head does for it

**A moving unit's position is the head's.** The head reads Kronos's `POSITION` register once a
second and writes it to the archive; the server lays each event on the track by its time. At
28 m/s the interpolation between two seconds is under a metre. At a static site the head reads it
once, as for any station.

**The navigation rate is Kronos's `NAV_RATE`, 1 Hz as shipped, and a build sets what it wants**:
at 5 Hz the head reads `POSITION` five times a second and the fixes are 5.6 m apart instead of
28 m. The pulse and the time do not move with it. The server's trigonometry carries a 5 m position
error without noticing, which is why 1 Hz is the default and 5 Hz a choice, not a requirement.

## What the program leaves out

`TIME OUT` is not served; Pip's carrier trackers and the lightning branch of Tesla's classifier are
not in it. The board's second data body stays populated and dark.
