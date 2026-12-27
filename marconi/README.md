<div align="center">

<img src="NIC-Marconi.svg" width="200"/>

# Marconi

**The shortwave receiver that watches the ionosphere without a pause, 0.5 to 30 MHz.**

↑ [NIC-Heimdall](../README.md)

</div>

---

**A concept: the board is written, not drawn.** Marconi is NodBus type 4, a NOD. A short wave comes
back to the ground from the ionosphere, so how the world's transmitters are heard says what the
ionosphere is doing. Marconi hears the whole band at once, from two crossed loops, all the time.

> **Do you listen on short waves?** Which transmitters have kept a steady level and frequency for
> years?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=Marconi%3A%20Do%20you%20listen%20on%20short%20waves%3F&body=Do%20you%20listen%20on%20short%20waves%3F%20Which%20transmitters%20have%20kept%20a%20steady%20level%20and%20frequency%20for%20years%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Marconi%3A%20Do%20you%20listen%20on%20short%20waves%3F&body=Do%20you%20listen%20on%20short%20waves%3F%20Which%20transmitters%20have%20kept%20a%20steady%20level%20and%20frequency%20for%20years%3F%0A%0AAnswer%3A%20)

**What it measures:**

- **stations** — the level of up to 1024 of them once a second, and of a time station also how the
  layer it reflects from moves;
- **sounders** — the transmitters that sweep through the band; from them the highest frequency that
  comes back, the known ones and the unknown;
- **the whole spectrum** — once a second in 4096 parts, so one sees the band open and close;
- **fading** — how deep and how fast the ten main stations fluctuate;
- **direction** — where a main station's wave comes from, front and back not told apart;
- **noise** — how loud the site is, in ten strips;
- **texts** — the time stations' minutes, `NAVTEX`, the amateurs' beacons, sent openly to everybody.

It finds the stations by itself: the whole band is searched round and round and a station is
recognised by its signal. No list has to be sent to it.

It keeps no recordings and writes down no conversations.

| unit | what it watches | how |
|---|---|---|
| [Jansky](../jansky/README.md), [Pip](../tesla/pip/README.md) | the lowest layer, D | longwave transmitters |
| **Marconi** | the layers above it, E and F | shortwave transmitters and sounders |
| [Sputnik](../sputnik/README.md) | the whole height | the satellites' two frequencies |

## How it is built

```
 loop A ─▶ clamp, S1, filter, S2 ─▶ ┌────────┐ 2²⁷ words a second ┌──────────────┐
 loop B ─▶ clamp, S1, filter, S2 ─▶ │ AD9251 │ ─────────────────▶ │ RK3576J      │
                                    └────────┘                    │ Linux        │
                                        ▲ clock                   │ computes     │
                                        │        time marks       │              │
                                    STM32H523 ──────────────────▶ │              │
                                 time · framing ◀──────────────── └──────────────┘
                                        │             results
                                        └── NodBus spur, type 4 ──▶ BIFROST
```

- **Two loops of copper tube**, 1.4 m across, crossed and standing on one mast. One board takes 1,
  1.4 or 1.8 m.
- **The STM32H523** keeps the network's time, clocks the converter and talks to the station.
- **The RK3576J** takes the samples through its camera input and computes. Should that input not
  take them without a pause, a Zynq 7020 stands ready in its place ([`WHY.md`](WHY.md)).
- **On the wire** it is one queue of records in four slots ([`BUS.md`](BUS.md)).
- **It hangs on a spur of its own,** outside on the mast, on a supply of 20 W. It is expected to
  take some 4 W.

**Of the units of a station it is the one most open to lightning** and the first to be lost. Nothing
else is on its spur.

## What is open

- what starts the RK3576J's camera input, its timing, and the module's draw;
- how the module's Linux takes a new program;
- how much of the module the work takes: the figures are estimates;
- on the finished board: the module's noise in the loops' band, and the trembling of the clock near
  a strong transmitter ([`HARDWARE.md`](HARDWARE.md) §5).

## Files

| file | contents |
|---|---|
| [`BAND.md`](BAND.md) | the band, what is listened to and why, how wide and how often |
| [`HARDWARE.md`](HARDWARE.md) | the board: the clamp, the front ends, the converter, the samples' way into the module, the rails, the pins, the parts |
| [`CONSTRUCTION.md`](CONSTRUCTION.md) | the two loops, the mast, the box |
| [`BUS.md`](BUS.md) | the records on the NodBus: the codes, the layouts, the load |
| [`FIRMWARE.md`](FIRMWARE.md) | the two programs: the H523's and the module's, the settings, the faults, what is tested |
| [`WHY.md`](WHY.md) | what was set aside and why; the single-loop unit before this one |

## Licence

Hardware: CERN-OHL-P v2 (`../LICENSE-HW`) · Software: MIT (`../LICENSE`) — Copyright (c) 2026 NIC —
Native Intellect Community
