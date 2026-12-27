<div align="center">

<img src="NIC-Tesla.svg" width="200"/>

# Tesla

**The lightning and sferic receiver.**

↑ [NIC-Heimdall](../README.md)

</div>

---

**Tesla is the station's lightning receiver: NodBus type 7, a NOD.** Three ferrite rods, a
differential front end, a ΔΣ converter at 1.4 MSPS a rod, an STM32H523 that keeps the time and the
bus, and a small Linux module that runs the detection, share one board in one sealed plastic box,
the rods inside it.

> **Do you run a lightning receiver?** How do you tell an arcing insulator on a power line from
> distant lightning?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=Tesla%3A%20Do%20you%20run%20a%20lightning%20receiver%3F&body=Do%20you%20run%20a%20lightning%20receiver%3F%20How%20do%20you%20tell%20an%20arcing%20insulator%20on%20a%20power%20line%20from%20distant%20lightning%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Tesla%3A%20Do%20you%20run%20a%20lightning%20receiver%3F&body=Do%20you%20run%20a%20lightning%20receiver%3F%20How%20do%20you%20tell%20an%20arcing%20insulator%20on%20a%20power%20line%20from%20distant%20lightning%3F%0A%0AAnswer%3A%20)

**What it measures** — every impulse in 5 kHz – 512 kHz, and for each one:

- **the time**, by constant-fraction discrimination on the rising edge, written in steps of 0.95 µs
  on the network's clock — what lets the network locate a stroke by time of arrival;
- **the signed amplitude**, logarithmic, in a field of 128 dB at 0.016 dB a step — room for the
  receiver's 107 dB, from a ~3 pT floor to a ~690 nT clip, or with the range relay closed 116 dB,
  ~11 pT to ~7 µT;
- **the class** — lightning, power-line arcing, or unknown — decided on the node, because only the
  node has the raw stream and the mains cycle under it;
- where the supplement NOD is armed, **four more bytes**: a raw azimuth, the rise time and two
  between-band delays that range the source.

A persistent source — an arcing insulator, a tracking line — ships as a state, four records a
second, and the running noise floor ships once a second. The node thinks where only it can and
stays dumb where the network is better: polarity, stroke grouping and position are the server's.

**What one node sees.** It detects; it does not locate — position is TOA across stations. A stroke
inside ~3–4 km clips the rods: that blind circle is given away by design, because the network sees
what the nearest station cannot. A quiet site hears a stroke of 30 kA to some 1 200 km by day and
one of 100 kA to 2 500; where only the sky is heard it is two to three times as far (`HARDWARE.md`
§0.4.2). An arc has no blind circle at any distance a station may stand, and its reach is set by the
site's QRN.

## How it hangs on the station

**Tesla is alone on its own Bifrost spur — point-to-point, full duplex, the unit end of the run.**
It carries no line part: a power board for its feed and a communication board for its medium plug
into its sockets, and the run — copper or glass, 48 V or 300 V — changes nothing on its own board.
The clock is Kronos's, on the spur's clock pair; the board locks its core, the converter's clock
and every sample to it. It takes **one NOD, two or three** — events, source states, supplement —
on the same spur.

**The board carries a second unit.** With its other program in the module it is **Pip**, NodBus type
12 — the longwave carriers and the station's longwave time, served on the board's second data body,
`TIME OUT`, which Tesla leaves idle (`pip/`). **And a third**: with its line-fault program it is
**Steinmetz**, NodBus type 13 — the mains-locked sources of a power line, from a vehicle or a site
(`steinmetz/`). **The board is one and the same for all three.** A relay at the first amplifier
takes the front 20 dB down where a line, a vehicle or a transmitter asks for it, set once for the
site by command, under any of the programs. The converter is an `ADS127L18`, two of its channels to
each rod: the best noise for the money, and an `ADS127L14` fits its place.

```
   3 ferrite rods ──▶ 3× S1/S2 THS4551 ──▶ ADS127L18 or L14 ─── 3 lanes ──▶ ┌──────────────────────────┐
                                           1.4 MSPS a rod                   │ CM1 — RK3506J, Linux     │
   REF6041 4.096 V ──────────────────────▶ REFP   ▲ the clock   the marks ─▶│ filterbank · detector ·  │
                                                  │                 │       │ CFD · classifier         │
                                           ┌──────┴─────────────────┴─┐     └────────────┬─────────────┘
   4 NTCs ────────────────────────────────▶│ STM32H523                │◀──── records ────┘
                                           │ time · bus · supply      │──▶ NodBus spur, type 7 ──▶ BIFROST
                                           └──────────────────────────┘    (Pip: type 12, and TIME OUT to Kronos)
   one IP68 plastic box; the Galvani sockets and the 12 V at its edge
```

## The tree

```
tesla/          Tesla — lightning and sferics; one board, three units             NodBus 7
├── design/     the calculations: the rod, the chain, the reach, the filters, the rails, the detector
├── pip/        Pip — the longwave carriers: the SID channel, and time            NodBus 12
└── steinmetz/  Steinmetz — line faults on power lines, from a vehicle or a site  NodBus 13
```

## Files

| file | contents |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the board — the chain with its values, the converter, the clock, the rails, the thermometers, the samples' way into the module, the processor's pins, the sockets, the parts |
| [`DETECTION.md`](DETECTION.md) | timing by CFD, the filterbank, the evened noise, the strips, the three classes and the count over the mains cycle, a grid-only build, the TGF correlation |
| [`BUS.md`](BUS.md) | the backward offset, the 4 B event record, the supplement NOD, the rule for what goes on the wire, one to three NODs |
| [`FIRMWARE.md`](FIRMWARE.md) | the two programs, described — boot, states, the bus, time, the always-on path, emission, registers, faults |
| [`CONSTRUCTION.md`](CONSTRUCTION.md) | the frustum and the one plastic box, the rods and how to choose them, the winding, the rod thermometers |
| [`WHY.md`](WHY.md) | the graveyard — rejected alternatives and superseded states |
| [`pip/`](pip/) | Pip — the same board under its other program |
| [`steinmetz/`](steinmetz/) | Steinmetz — the same board under its line-fault program |
| [`design/`](design/) | `rod_calc.py`, a calculator for a rod you can buy: permeability, inductance, sensitivity and noise floor; `rod_field.py`, the field's solution behind it; `chain.py`, the clip and the floor from the parts; `reach.py`, how far a stroke is heard; `filters.py`, the filters of the module's program; `noise.py`, the detector and Pip's carriers tried on recorded lightning; `rails.py`, what the board draws rail by rail |

## Licence

Hardware: CERN-OHL-P v2 (`../LICENSE-HW`) · Software: MIT (`../LICENSE`) — Copyright (c) 2026 NIC —
Native Intellect Community
