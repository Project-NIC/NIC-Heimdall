<div align="center">

<img src="NIC-Pascal.svg" width="200"/>

# Pascal

**The pressure sonde.**

↑ [NIC-Heimdall](../README.md)

</div>

---

**Pascal reads the water column above it from the sea floor: NodBus mini type 3, a mini-NOD on an
Argus segment.** It is the Tier 1 tsunami gauge — where a coastal site cannot keep a radar mast,
Pascal measures the same wave from underneath (`../atlantis/README.md`). Its address is the
computed one, `TYPE«4 | NUMBER`, **0x31** for unit 1; it ships 4 B of pressure a frame, the
wave-period mean, and its temperatures and the arrived feed once a minute (`FIRMWARE.md`).

> **Have you left an instrument on the sea floor for a year?** Which housing and which cable held?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=Pascal%3A%20Have%20you%20left%20an%20instrument%20on%20the%20sea%20floor%20for%20a%20year%3F&body=Have%20you%20left%20an%20instrument%20on%20the%20sea%20floor%20for%20a%20year%3F%20Which%20housing%20and%20which%20cable%20held%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Pascal%3A%20Have%20you%20left%20an%20instrument%20on%20the%20sea%20floor%20for%20a%20year%3F&body=Have%20you%20left%20an%20instrument%20on%20the%20sea%20floor%20for%20a%20year%3F%20Which%20housing%20and%20which%20cable%20held%3F%0A%0AAnswer%3A%20)

**The body is Gauss's sea build with one hole in it**: a PVDF tube, a glued gland at the bottom, a
water-blocked cable, filled with oil or petroleum jelly, no bladder (`../gauss/CONSTRUCTION.md`),
and through its wall the pressure gauge in a threaded stainless housing, whose steel face is the
face in the water. The fill protects the electronics and never enters the measurement. A static
offset is harmless — Pascal measures a *change*, never an absolute depth; creep and thermal drift
sit in hours, the wave in minutes (`HARDWARE.md`, *What it measures*).

| | |
|---|---|
| MCU | `STM32H523VE`, LQFP100 — no crystal, the core on the HSI disciplined by the segment's rung (`HARDWARE.md`, *The rung disciplines the core*) |
| the sensor | **Blue Robotics `Bar30XT`** — a Keller 4LD transmitter, 0–30 bar ≈ 300 m, I²C, a stainless membrane in a 316L body with an M10 thread, through the tube wall. It is made to stay under water for good |
| resolution | **0.92 mbar** a step ≈ 9 mm of water; its noise at the most ±4.5 mbar a reading, some 0.3 mbar in the 16 s mean (`HARDWARE.md`, *The gauge*) |
| absolute accuracy | ±45 mbar at room temperature, ±210 mbar over 0–50 °C — half a metre to two, and the measurement is a change |
| thermometer | a **`TMP117` on the tube wall**, in the oil — the bottom-water temperature, 0.1 °C absolute, mK trend; the gauge's own temperature stays its compensation |
| the parts | `STM32H523VE` · the depth gauge · `TMP117` · `LMR43610` |
| bus | **NodBus mini** — one Galvani data body and one power body, a segment behind an Argus; mini carries the clock, which is why the sonde is on it |
| boards | a power board and a communication board in the family's pressure build — solid parts only, no air cavity, potted into the oil with the rest; the module that suits the run (`../galvani/README.md`, *Pressure boards and land boards*) |

## Where it sits

**150–200 m of water**: deep enough to be under the surface world, shallow enough to sit close in on
a steep island flank. At 200 m a tsunami is roughly **20 cm ≈ 20 mbar** (Green's law from ~10 cm in
the deep ocean) and travels at √(g·h) ≈ **44 m/s**. The sondes stand in a ring of 4, 8 or 12 round
the island, as Gauss's do — the ring and its ceiling are `../gauss/ARRAY.md`. The pod is anchored to
a footing and its cable clamped to it, because a pod that rises 10 cm reports 10 mbar that never
happened (`CONSTRUCTION.md`).

**Depth kills the wind sea and leaves the long swell**, and the swell is the size of the tsunami
itself; what separates them is the band, seconds against minutes, so Pascal burst-samples and
averages over the wave period (`HARDWARE.md`, *What it measures*).

## The block

```
   an ARGUS segment ══ the feed + the 2¹⁹ rung ══════▶ ┌───────────────────────────────────────────┐
   the family's pressure boards, feed and medium       │ PASCAL — the oil-filled tube, mini type 3 │
                                                       │ H523 · LMR43610 · the depth gauge through │  pressure, 4 B a frame · the temperatures
                                                       │ the wall · TMP117 on the wall             │  and the feed once a minute in the REPORT frame
                                                       └───────────────────────────────────────────┘
```

## Files

| file | contents |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the board — what it measures and how, the rail, the clock and its discipline, every pin, the bodies, the parts, the bench criteria |
| [`CONSTRUCTION.md`](CONSTRUCTION.md) | what Pascal adds to Gauss's sea build — the hole and the sensor body, the footing, the cable |
| [`FIRMWARE.md`](FIRMWARE.md) | the firmware, described — the conversion train, the wave-period mean, the alarm, the payload, the registers, what is tested |
| [`WHY.md`](WHY.md) | the graveyard |

## Licence

Hardware: CERN-OHL-P v2 (`../LICENSE-HW`) · Software: MIT (`../LICENSE`) — Copyright (c) 2026 NIC —
Native Intellect Community
