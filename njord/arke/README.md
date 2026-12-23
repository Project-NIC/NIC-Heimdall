<div align="center">

# Arke

**A ModBus arm in the field.**

↑ [Njord](../README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**Arke is the large field unit: the master of two ModBus arms of its own, beyond a cable's reach**,
on its own 12 V pack and panel, reporting to Iris or Huginn — a small Heimdall that knows only slow
things. On its arms hang the bought RS-485 sensors of Palatine's list and the house MODs — **Ceres**
for the soil, **Sakura** for the leaf — the wind fed always, the rest only while they are read. A
cheap GNSS keeps its time and gives its place.

**What it adds to Ratatoskr's set** (`../README.md`): the wind's speed and direction at 2 m, the
global radiation, the soil's moisture and temperature, the leaf's wetness measured — with them the
evapotranspiration (FAO-56 Penman–Monteith) and the irrigation, and the wind that stops a spraying.

| | |
|---|---|
| board | its own — [`HARDWARE.md`](HARDWARE.md); one radio, three 485 pairs, two switched feeds, a GNSS |
| MCU | Nordic `nRF54LM20A` in Fanstel's `BM20C` module, as on Ratatoskr |
| input | M12 male: its pack's 12 V and the pair to its BMS and MPPT |
| outputs | two M12 female, arm A and arm B: each its switched 12 V and its pair |
| pack | 4S sodium-ion charged as LiFePO4, 12.4–14.4 V; a bought BMS and MPPT; a 20–50 W panel |
| link | [`../LINK.md`](../LINK.md) — its blocks in Palatine's shape, at most 51 B a packet |

```
  panel ── MPPT ── pack ── BMS
             │      │       │
             │    12 V      │                       ┌── arm A: 12 V + 485 ── the wind
             │      │       │                       │
             └──────┴─ 485 ─┴──(M12 male)── ARKE ───┤
                                             │      │
                               GNSS · SX1262 ┘      └── arm B: 12 V + 485 ── T/RH · radiation ·
                                                        (both M12 female)    Ceres · Sakura · snow
```

| file | |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the board, the pins, the pack, the BMS and MPPT, the two arms, the GNSS |
| [`FIRMWARE.md`](FIRMWARE.md) | the wake, the feeding of the arms, the GNSS clock, the boot log |
| [`WHY.md`](WHY.md) | what was weighed and left |
