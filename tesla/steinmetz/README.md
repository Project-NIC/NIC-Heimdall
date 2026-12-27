<div align="center">

<img src="NIC-Steinmetz.svg" width="200"/>

# Steinmetz

**Line faults on power lines, from a vehicle or a site.**

↑ [Tesla](../README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**Steinmetz is Tesla's board with its own program in the module: NodBus type 13, a NOD.** The
program does one thing: it finds and classifies the mains-locked impulsive sources of a power line —
arcing, corona, partial discharge — and nothing else runs beside it. The unit is the same on a
vehicle roof at 80–100 km/h and on a mast at a static site; nothing is fitted or removed between the
two.

> **Do you look after power lines?** Would you use a survey made from a passing car, or is it done
> better another way?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=Steinmetz%3A%20Do%20you%20look%20after%20power%20lines%3F&body=Do%20you%20look%20after%20power%20lines%3F%20Would%20you%20use%20a%20survey%20made%20from%20a%20passing%20car%2C%20or%20is%20it%20done%20better%20another%20way%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Steinmetz%3A%20Do%20you%20look%20after%20power%20lines%3F&body=Do%20you%20look%20after%20power%20lines%3F%20Would%20you%20use%20a%20survey%20made%20from%20a%20passing%20car%2C%20or%20is%20it%20done%20better%20another%20way%3F%0A%0AAnswer%3A%20)

- **The board is Tesla's to the last part.** The program starts with the range relay closed, **the
  front 20 dB down**, so the line overhead sits inside the range and the floor stands about three
  and a half times higher (`../HARDWARE.md` §2), and with its strips set to the line's own carriers
  and the traps that end them; it is sized for the line, not for the storm beyond the horizon
  (`FIRMWARE.md`).
- **It hangs on a station like any unit**, the unit end of a run: a communication board for its
  medium and the 12 V on its terminals. In a vehicle the station is a Proteus in the cabin
  (`../../proteus/`), the run **one hybrid cable to the roof** through one gland; the GNSS antenna
  sits on the windscreen, the receiver on Kronos as in every station.
- **The record is Tesla's 4 B event**, offset and amplitude unchanged, the two type bits reading **0
  arc · 1 corona · 2 partial discharge · 3 UFO**; the floor and the source states ride in the second
  NOD as on Tesla. **What the server makes of it**: TOA across units along a line whose position is
  known is one unknown coordinate; with the leading edge timed and the scatter of ~1 000 firings an
  episode averaged down some thirty times, a pair of units straddling the fault resolves ~150 m — a
  short list of towers, and the alarm a source changing class from UFO to arc over days.

## How it hangs on the station

```
  roof / mast                                       cabin / enclosure
  ┌─────────────────────────────┐   hybrid cable    ┌──────────────────────────────────────────────────────┐
  │ Tesla's board, Steinmetz's  │ 4 pairs + 2 cores │ PROTEUS — Mayak · Kronos · Bifrost                   │
  │ program, type 13            │◀═════════════════▶│ port 1 — the 485 island, 4 pairs on terminals        │
  │   NB IN  ◀─ communication   │  one gland each   │ PWR OUT 1 — the 12 V across a barrier                │
  │           board             │                   │ Polaris on Kronos — coax — antenna on the windscreen │
  │   12V    ◀─ terminals       │                   │ Wi-Fi · modem · Ethernet · USB                       │
  │   3 rods                    │                   └──────────────────────────────────────────────────────┘
  └─────────────────────────────┘
```

## Files

| file | contents |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | what stands around Tesla's board: the range it is set to, the link to the roof, the feed, the vehicle supply, the antenna, the enclosure. The board is `../HARDWARE.md` |
| [`CONSTRUCTION.md`](CONSTRUCTION.md) | the vehicle mount — the box on the roof bars, the roof under the rods, the cable, the vehicle's own noise; a static site builds as Tesla |
| [`FIRMWARE.md`](FIRMWARE.md) | the program — the record's four classes, the registers it fixes, what the head does for a moving unit, what it leaves out |
| [`WHY.md`](WHY.md) | Steinmetz's own graveyard; the board's is `../WHY.md` |

## Licence

Hardware: CERN-OHL-P v2 (`../../LICENSE-HW`) · Software: MIT (`../../LICENSE`) — Copyright (c) 2026
NIC — Native Intellect Community
