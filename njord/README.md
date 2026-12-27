<div align="center">

# Njord

**Heimdall's air part.**

↑ [NIC-Heimdall](../README.md)

</div>

---

**Njörðr is the part of Heimdall that reaches by radio.** Midgard — the station on its cables and
its glass — measures where a cable reaches; Njord measures beyond it: slow quantities, a sample
every ten minutes, from small units on their own panel and cell, joined to Heimdall or straight to
the internet over LoRa at 868 MHz. Nothing fast rides it: EU 868's air carries tens of bits a second
on average, where a seismometer needs kilobits.

> **Do you watch for frost in an orchard?** Is the temperature at 5 cm and 2 m every ten minutes
> enough, or do you need the wind and the dew point too?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=Njord%3A%20Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F&body=Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F%20Is%20the%20temperature%20at%205%20cm%20and%202%20m%20every%20ten%20minutes%20enough%2C%20or%20do%20you%20need%20the%20wind%20and%20the%20dew%20point%20too%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Njord%3A%20Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F&body=Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F%20Is%20the%20temperature%20at%205%20cm%20and%202%20m%20every%20ten%20minutes%20enough%2C%20or%20do%20you%20need%20the%20wind%20and%20the%20dew%20point%20too%3F%0A%0AAnswer%3A%20)

| unit | what it is | where it stands | MCU |
|---|---|---|---|
| **[Iris](iris/)** | the receiver: on a Palatine arm, ModBus type 8, every field unit a multi-sensor behind its address; two radios, one for far and small data, one for near and large | at the station, its antenna on the mast | `nRF54LM20A` with Wi-Fi, a `WM02C20C` module |
| **[Arke](arke/)** | the large unit — two ModBus arms of its own in the field: bought RS-485 sensors and the house MODs, its own 12 V pack and panel, a GNSS for its time | a mast in the field | `nRF54LM20A`, a `BM20C` module |
| **[Ratatoskr](ratatoskr/)** | the small unit: temperature and humidity at 2 m and 5 cm, pressure, the rain where Imber is fitted; one cell, a small glass panel | a tree or a 3 m pole, an orchard's corners and middle | `nRF54LM20A`, a `BM20C` module |
| **[Huginn](huginn/)** | **Iris's board in a plain box, with no station** — out over Ethernet or Wi-Fi to any server, the time from NTP | a room, a cabinet | as Iris |

```
   MIDGARD (the station)                                   NJORD (the field)
   Palatine ─── ModBus arm ─── IRIS  ))) 868 MHz (((  ARKE ── its two arms ── bought sensors · Ceres · Sakura
                                     │                (12 V pack, BMS, MPPT, panel, GNSS)
                                     ))) 868 MHz (((  RATATOSKR × n  (one cell, a small panel)
   the internet ─── Wi-Fi ── HUGINN  ))) 868 MHz (((  the same units, with no station
   a LoRaWAN network ─ its gateways  ))) 868 MHz (((  the same units, hourly, with neither
```

**One processor and three boards.** Every unit runs on Nordic's `nRF54LM20A`. **Two units stand in
the field**, Ratatoskr the small one and Arke the large one, each a board of its own, and send over
LoRa. **One receiver takes them in**, always fitted whole: in a sealed box it is Iris, in a plain
one Huginn. It hands the data on over 485, Ethernet, Wi-Fi or USB, and finds out by itself which is
joined.

**One link for all four** ([`LINK.md`](LINK.md)): a packet every ten minutes, acknowledged; the
values as the house map's registers, big-endian, so the receiver hands on the bytes that flew; an
8 B tag on every packet and acknowledgement; the time stamped where the packet arrives — Iris by
Palatine's poll, Huginn by NTP — the unit giving only how long before sending it measured. A setting
or two may be sent back in the acknowledgement; never the registers, never the firmware.
**Every unit runs on LoRaWAN as well**, public or a site's own — the same packet as the payload,
six samples hourly where a public network's fair use binds (`LINK.md` §7).

**What each unit measures follows what a field's decisions need.** Ratatoskr gives the frost, the
dew and the leaf's wet hours, the pressure and the rain — the frost warning and the fungal models.
Arke adds the wind at 2 m (spraying stops in wind), the global radiation, the soil (Ceres) and
measured leaf wetness (Sakura) — with them the evapotranspiration and the irrigation. UV, ozone and
particulates are the station's.

| file | what is in it |
|---|---|
| [`LINK.md`](LINK.md) | the radio link — bands, cadence, the packets byte by byte, the acknowledgement, the tag and the keys, the slots, LoRaWAN, the reach |
| [`iris/`](iris/) | Iris and its board — the hardware and the firmware, Huginn's too |
| [`arke/`](arke/) | Arke — its board, its pack and its two arms, its firmware |
| [`ratatoskr/`](ratatoskr/) | Ratatoskr — its board, its probes, its firmware |
| [`huginn/`](huginn/) | Huginn — the gateway |
| [`calc/`](calc/) | the power budgets (`power.py`) and the reach (`link.py`), run as they stand |
