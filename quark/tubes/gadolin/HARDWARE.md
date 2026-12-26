<div align="center">

# Gadolin: the readout electronics

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Gadolin](README.md) · [NIC-Heimdall](../../../README.md)

</div>

---

The **Gadolin readout board**, block by block with its values: the ~400 V GM supply, the **13×
per-tube front-end**, and the **13 tube lines out to Quark-Tubes' EXTI** — no MCU on this board
(`README.md`). The **detector stack** itself (moderator / reflector / Gd-or-Rh converter geometry)
is in [`CONSTRUCTION.md`](CONSTRUCTION.md); the shared neutron physics is in
[`../../NEUTRONS.md`](../../NEUTRONS.md).

## 1. Board block diagram

```
                       GADOLIN READOUT (13 GM tubes → 13 wires out)
 ┌────────────────────────────────────────────────────────────────────────────────────────┐
 │  13× SI-22G tube ─┬─[Ra from HV]──● anode                                              │
 │  (1 central +     │               ● cathode ─┬─[Rk]─ GND                               │
 │   12 ring)        │                          └─[Rs]─ MMBT3904 ─ collector ─► PDx (EXTI)│
 │                                                                                        │
 │  HV: the ~400 V bus from Quark-Tubes' module ──► 13× [R_iso 1 MΩ + 100 nF] ──► 13× Ra  │
 │      (no source on this board — one module feeds every GM tube of the assembly)        │
 │                                                                                        │
 │  NO MCU, NO RAIL, NO SOURCE: the 13 open collectors leave the board on 13 wires and    │
 │  land on Quark-Tubes' EXTI pins, where the merge and the count run. Nothing on this    │
 │  board takes 12 V or 3.3 V.                                                            │
 └────────────────────────────────────────────────────────────────────────────────────────┘
   The tubes + Gd/Rh converter + moderator are the CONSTRUCTION.md assembly, wired to the board.
```

---

## 2. High voltage — the bus from `Quark-Tubes`, no source here

SI-22G runs on its GM plateau at **~400 V** — the same tube and the same plateau as Photon's three,
so **the ring takes the one 400 V module on `Quark-Tubes`** over a bus, and this board carries no
converter, no rectifier, no filter bank and no feedback divider (`../HARDWARE.md`, *The one 400 V
source*). The load is nothing — thirteen tubes at their ~5 000 CPS ceiling are 0.15 mA — and the sag
is met by each tube's own `C_iso`, 23 mV a pulse at the most, so the ring's one-particle salvo of
thirteen pulses is thirteen small dips and not one on the bus.

| Part | Sets | Value | Note |
|---|---|---|---|
| **`R_iso`**, ×13 | one tube's discharge kept off the others | **1 MΩ** — 3 × 330 kΩ 0805 in series | on the bus side of each tube's string |
| **`C_iso`**, ×13 | the tube's own reservoir | **100 nF, 630 V polypropylene film** | to ground, between `R_iso` and `Ra` — never between `Ra` and the anode; a film part, because an HV ceramic loses its value under bias |
| **`Ra`**, ×13 | current limit + self-quench | tube-specified (SI-22G ≈ 10 MΩ) | at the anode, §3 |

**The plateau voltage is the module's setting, not this board's**: a different tube wants a
different plateau and a different `Ra`, and both are set where the module and the tube are
(`../HARDWARE.md`, `../HEADS.md`).

The GM pulse is made a logic edge beside its tube, with no charge front to keep, so the detector,
this board and `Quark-Tubes` are one assembly: the bus arrives on two terminals, the thirteen pulse
wires and their ground leave, and nothing else crosses.

---

## 3. Per-tube front-end — ×13, no caps on the pulse pin

Cathode readout into one transistor beside the tube, its collector the wire:

```
   HV ──[ Ra ]── anode ●═════ SI-22G ═════● cathode ──┬──[ Rk ]── GND
                                                      │
                                                      └──[ Rs ]──▶ base  MMBT3904  emitter ── GND
                                                                         collector ──► PDx / PC4 / PC9 (EXTI), 100 kΩ to 3.3 V there
```

| Part | Sets | Start value | Note |
|---|---|---|---|
| **Ra** (anode) | current limit + self-quench | **the tube's sheet** — `SI-22G` 10 MΩ, as **3 × 3.3 MΩ 0805 in series** | stands at the 400 V: one 0805 is rated 150 V, three in series self-balance to 450 V |
| **Rk** (cathode) | the pulse develops across it | **330 kΩ**, 1206 (`C2933677`) | a discharge pulls the tube's own voltage down by 65–230 V (`SI-22G`; 50 V at the least on the `SBM-20`) and `Ra` puts it back: the cathode gives that voltage over `Ra`, 5–23 µA, and never the 40 µA of the whole 400 V. An arc past `Ra` puts the 400 V on it only while the tube's 100 nF lasts, 8 ms and 2 mJ: behind `R_iso` the bus holds the cathode at 28 V |
| **Rs** (series to the base) | the arc's current | **3 × 33 kΩ 0805 in series** (`C17633`) | microamps in service; the full 400 V on the cathode is 4 mA into the base and to ground, 133 V on each part |
| **`MMBT3904`** (`C20526`), ×13 | the pulse into a logic edge | emitter to ground, the collector the wire | it turns on at 0.5–0.8 V, 0.2–1.6 µs after the discharge, and holds the line low for 6–64 µs, from −40 to +60 °C and with 10–50 pF of the tube's body against ground (`../calc/gm_pulse.py`) |

**`Ra`, `Rk` and the plateau are the tube's.** Every GM tube has its own anode resistor and its own
plateau; the values here are `SI-22G`'s, and a build on another tube sets the three from that
tube's sheet — the plateau at the module, `Ra` and `Rk` here. **Every resistor that stands at
the 400 V is three 0805 parts in series** — `R_iso` as 3 × 330 kΩ, `Ra` and `Rs` as above — because
one 0805 is rated 150 V working.

**No capacitor at the base** — a capacitor with `Rs` rounds the edge and swallows counts.

---

## 4. MCU — none, and no low rail with it

**This board carries no MCU.** The 13 open collectors leave the board on 13 wires and land on
**Quark-Tubes' EXTI**, where the merge and the count run (`README.md`). The board's whole electrical
content is 13× `R_iso`/`C_iso`/`Ra`/`Rk`/`Rs` and a transistor, and the wiring. **Nothing here wants
3.3 V** — the lines are pulled up at the far end — so the board carries no LDO and no logic rail.

## 5. Output — 13 wires

The 13 lines run **across the assembly** to Quark-Tubes, not down a cable to a node: Quark-Tubes and
this board are one build (`../README.md`). They are logic lines, 100 kΩ up at the far end, with a
ground wire beside them; keep them away from the HV bus, which couples into them.

---

## 6. Power tree

```
  the ~400 V bus from Quark-Tubes ──► 13× R_iso + C_iso ──► 13× Ra ──► the anodes
```

**No 12 V and no rail on this board** — the source is `Quark-Tubes`' module (§2). Keep the HV bus
and its return away from the 13 pulse traces.

---

## 7. No thermometer

**None — by the station-wide temperature policy** (`../../../PARTS.md`, *Temperature
sensors*): Geiger-plateau counting is temperature-stable and the threshold-vs-background is
drift-tolerant; classic dosimeters omit it, correctly. The ring's channel on `Quark-Tubes` reads
that board's own NTC — the block's ambient (`../HARDWARE.md`, *The thermometers sit on the head
boards*).

---

## 8. Bench criterion

On a scope, per tube type: the line falls within 2 µs of the discharge, stays low 4 µs or more on
the smallest pulses, and gives one edge a pulse.

## 9. Bill of materials

| Ref | Part | Note |
|---|---|---|
| R_iso/C_iso | per-tube bus RC ×13 | `R_iso` 3 × 330 kΩ 0805, `C_iso` 100 nF 630 V film |
| Ra/Rk/Rs | per-tube front end ×13 | `Ra` 3 × 3.3 MΩ 0805, `Rk` 330 kΩ 1206, `Rs` 3 × 33 kΩ 0805 |
| Q | the pulse's transistor ×13 | `MMBT3904` `C20526` |
| J* | 13× tube terminals, the 13 lines to Quark-Tubes, the 400 V bus in | — |

Off-board: the **detector assembly** (13× SI-22G + Gd/Rh converter + moderator + graphite —
CONSTRUCTION.md).
