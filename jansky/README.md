<div align="center">

# Jansky

**The longwave receiver that does everything at once, 5 to 512 kHz.**

↑ [NIC-Heimdall](../README.md)

</div>

---

**A concept: the board is written, not drawn.** Jansky is a unit of its own, NodBus type 14, a NOD.
It does at the same time what [Tesla](../tesla/README.md),
[Steinmetz](../tesla/steinmetz/README.md) and [Pip](../tesla/pip/README.md) do one at a time on the
light board, which stays as it is.

**What it measures:**

- **lightning** — each stroke's time, strength and direction;
- **power lines** — arcs, corona and partial discharge, told apart;
- **carriers** — the level and the phase of every transmitter it hears;
- **time codes** — read from the longwave time stations; the time goes to Kronos on `TIME OUT`, a
  second data body, as Pip's does;
- **texts** — the sea weather, the warnings and the Morse of `SAQ`, sent openly to everybody.

It finds the stations by itself: the whole band is searched all the time, a station is recognised by
its signal and kept in the unit's table, up to 1024 of them.

It keeps no samples and writes down no conversations.

## How it is built

```
   three ferrite rods ──▶ light board's front end ──▶ ADS127L14, 2²⁰ SPS ──▶ AM6252, Linux
                                                           ▲                  computes
                                                           │ clock               │
                                                           │                     ▼
                                                      STM32H523 ◀──────────── results
                                                      time · framing
                                                           │
                                                           └── NodBus spur, type 14 ──▶ BIFROST
```

- **The input** is the light board's, with its range relay.
- **The STM32H523** keeps the network's time, clocks the converter and talks to the station.
- **The AM6252** takes the samples and computes. The four-core AM6254 comes on the same module, and
  the supply is made for it.
- **On the wire** it is one queue of records in five slots. The first byte of a record says what it
  is, and that gives its length and layout ([`BUS.md`](BUS.md)).

## What is open

- that the module leaves the converter's pads free, and its draw;
- how the module's Linux takes a new program;
- the module's noise in the rods' band, measured on the finished board; the cover and the filter in
  its feed are in [`HARDWARE.md`](HARDWARE.md).

## Files

| file | contents |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the board: the clock, the samples' way into the module, the rails, the sockets, the pins, the parts |
| [`BUS.md`](BUS.md) | the records on the NodBus: the codes, the layouts, the load |
| [`FIRMWARE.md`](FIRMWARE.md) | the two programs: the H523's and the module's, the settings, the faults, what is tested |
| [`WHY.md`](WHY.md) | what was set aside and why |

## Licence

Hardware: CERN-OHL-P v2 (`../LICENSE-HW`) · Software: MIT (`../LICENSE`) — Copyright (c) 2026 NIC —
Native Intellect Community
