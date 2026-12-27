<div align="center">

# Jansky

**The longwave receiver that does everything at once, 5 to 512 kHz.**

↑ [NIC-Heimdall](../README.md)

</div>

---

**A concept: the board is written, not drawn.** Jansky is a unit of its own, NodBus type 14, a NOD.
It does at the same time what [Tesla](../tesla/README.md),
[Steinmetz](../tesla/steinmetz/README.md) and [Pip](../tesla/pip/README.md) do one at a time on the
light board, and it is that board with a stronger module.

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
   three ferrite rods ──▶ light board's front end ──▶ ADS127L18 or L14 ──▶ PocketBeagle 2
                                                       1.4 MSPS a rod       Industrial, Linux
                                                           ▲                    computes
                                                           │ clock                 │
                                                           │                       ▼
                                                      STM32H523 ◀────────────── results
                                                      time · framing
                                                           │
                                                           └── NodBus spur, type 14 ──▶ BIFROST
```

- **The input** is the light board's: the rods, the channels with their range relays, the converter.
- **The STM32H523** keeps the network's time, clocks the converter and talks to the station.
- **The module** takes the samples and computes: BeagleBoard's `PocketBeagle 2 Industrial`, plugged
  in, with the four cores of TI's AM6254.
- **On the wire** it is one queue of records in five slots. The first byte of a record says what it
  is, and that gives its length and layout ([`BUS.md`](BUS.md)).

## What is open

- that the module starts by itself from its own memory when its 5 V comes, and its draw at work;
- how the module's Linux takes a new program;
- the module's noise in the rods' band, measured on the finished board; the cover and the filter in
  its feed are in [`HARDWARE.md`](HARDWARE.md).

## Files

| file | contents |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the board, what it has of its own beside the light board: the samples' way into the module, the time marks, the module, the draw, the parts |
| [`BUS.md`](BUS.md) | the records on the NodBus: the codes, the layouts, the load |
| [`FIRMWARE.md`](FIRMWARE.md) | the module's program and its system, the settings, the faults, the load, what is tested |
| [`WHY.md`](WHY.md) | what was set aside and why |

## Licence

Hardware: CERN-OHL-P v2 (`../LICENSE-HW`) · Software: MIT (`../LICENSE`) — Copyright (c) 2026 NIC —
Native Intellect Community
