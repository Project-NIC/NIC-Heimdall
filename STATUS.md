<div align="center">

# Status

**Concept 0.6.1:** every unit described to the part, the protocol and the archive written, the
portable firmware tested on a PC; nothing built.

↑ [NIC-Heimdall](README.md)

</div>

---

Nothing has been built or run on hardware: no board fabricated, no sensor calibrated, the boards'
own firmware layer not written. There is no schematic: every board's `HARDWARE.md` carries its
parts, values, pins and the arithmetic behind them. **The numbers in the pages are reckoned:**
another method gives them somewhat otherwise, and the last word is a measurement on a built board.
How a station works is in [`PRINCIPLE.md`](PRINCIPLE.md).

## What is closed

- the station: the head, the clock, the cards, the three buses, the power and the cabling
  ([`core/`](core/README.md), [`core/COMMS.md`](core/COMMS.md)),
- the protocol: the frames, the addresses, CONTROL and the roster
  ([`core/PROTOCOL.md`](core/PROTOCOL.md)),
- every unit described to the part, and its firmware in its `FIRMWARE.md`,
- the archive, MLF and NRC on NIC-SDK, and the exporters
  ([`core/archive/`](core/archive/MLF.md)),
- the firmware's portable layer: the head's whole, the card's data path and Kronos's, in C99,
  unit-tested on a PC ([`core/proto/`](core/proto/)),
- the design's assumptions left to whoever builds, written in their pages: the `XP82B20D`, Gadolin
  and Rhodion's Monte Carlo, NRC's ratios, the ESP32-S31 module's sheet, the modem.

## What is open

- the boot log, NIC-SDK's record of the last 64 starts: written for Njord's units; in the others
  open until the units still worked on are settled, every unit's `FIRMWARE.md` naming it with its
  open points in place; and what the head does with a record it has read,
- whether each part is worth going on: a question for the repository's Discussions, one thread a
  part,
- Njord's cells, Arke's pack, BMS and MPPT, and the working temperature and approvals of the module
  with Wi-Fi on Iris and Huginn ([`njord/`](njord/README.md)),
- the station's pack on sodium-ion: the rule is written, 4S and no other count
  ([`core/POWER.md`](core/POWER.md)); a cell's table of voltage against charge is missing,
- the Linux modules of Tesla's board, Jansky, Marconi and the scintillation boards: their draw, how
  a new program reaches them, and how much of a module the work takes; what starts Marconi's camera
  input and its debug mode in the kernel's driver; and the converter's words at 88 MHz through the
  pins of the scintillation boards' module ([`tesla/`](tesla/README.md),
  [`jansky/`](jansky/README.md), [`marconi/`](marconi/README.md),
  [`quark/scintillation/`](quark/scintillation/README.md)),
- Quake: which boards stand in the strip's tube and where the plate's sensor board stands, settled
  when they are drawn; how far a lying geophone may lean, and what a steel plate under it does to
  its sensitivity, which its sheet does not say; and which coating the `SCH16T-K01` allows
  ([`quake/`](quake/README.md)),
- figures no sheet settles, marked in place: the SI-22G's dead time, and pad 2 of Kronos's TCXO,
  which its sheet draws two ways,
- the firmware against each unit's `FIRMWARE.md`, the board first: the card's and Argus's masters,
  Kronos's receiver dialogue, the head's drivers and radios, the mini units' timing, the units'
  sensor drivers, self-tests and classifiers; the other exporters, the viewer and the server's
  catalogue,
- registration with the existing networks, once a real station has run and its output has been
  checked ([`core/INTEROP.md`](core/INTEROP.md)).

## Awaiting measurement

What only a built board can tell:

- Tesla: the loop's self-resonance on the first wound rod; `Rf1` and the clip radius against the
  wound rod's measured `N·A_eff`; the converter's 39-clock pipeline,
- the boards with a Linux module: the front ends' noise with the module off, idle and loaded; the
  port to the module for a day without a lost sample; the module's draw at work,
- Quake: which of a geophone's terminals is the plus; the geophones' own noise behind their
  amplifiers; whether every channel of a frame describes one instant, on a shaken board; at what the
  strip rings in its grout and the plate on its block,
- the island beside a receiver: `G-48-U`'s light-load end, and how much of the cell's comb couples
  into Tesla's chain input,
- Tesla's board: S1's step in both positions of the range relay,
- recovery from saturation on every unit that saturates; on Pip, after a railed stroke,
- `Quark-Photon`'s gamma head: its saturation ceiling, and the crystal's light over −40 to +60 °C;
  the two `⁶LiF/ZnS(Ag)` screens' threshold and the edge between them over the same,
- Steinmetz: the class rules against a recorded line; the roof's distortion on the vehicle; a
  petrol engine's ignition at a steady 3 000 rpm,
- Pluvius's head: its running and stall current, and the tube's stiffness at the site's lowest
  temperature.

## What anyone can check

The pages cite their sources, so a reader with the datasheets can check any number; the protocol's
core and the archive's library run on a PC with their tests. A wrong number, a misread datasheet or
a broken link goes into [Issues](https://github.com/Project-NIC/NIC-Heimdall/issues); a question,
an alternative or "we tried that and it failed" into
[Discussions](https://github.com/Project-NIC/NIC-Heimdall/discussions). How a change comes in is
in [`CONTRIBUTING.md`](CONTRIBUTING.md).
