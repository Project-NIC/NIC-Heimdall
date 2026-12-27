<div align="center">

# The requirements

**What a station must do, in ranges and orders of magnitude.**

↑ [NIC-Heimdall](README.md)

</div>

---

Ranges and orders of magnitude, each from the page that owns it; the exact values come with the
parts. What is not set yet is marked **open**.

| | requirement |
|---|---|
| what it watches | the solid Earth, the atmosphere and the ionosphere, with the fronts a site needs; swap the fronts and it is a different instrument on the same bus and the same code |
| time | ±1 µs across the station, disciplined to GNSS ([`PRINCIPLE.md`](PRINCIPLE.md#time)) |
| a unit's reach | copper to 500 m, glass beyond ([`galvani/`](galvani/README.md)) |
| temperature | the electronics survive −40 to +60 °C: buried, the sensors exposed ([`core/POWER.md`](core/POWER.md)); a colder site, an Arctic winter of −50 °C, is not designed for: the builder adapts the station on site |
| power | solar or grid, by site; the pack ~4 days of the full load, charged between 20 and 80 %; the station does not save power ([`core/POWER.md`](core/POWER.md)) |
| unattended | a station runs alone; it is commissioned from a phone at the open enclosure ([`mayak/handset/`](mayak/handset/README.md)) |
| the data | light enough to process on a home machine; handed to the networks that already exist ([`core/INTEROP.md`](core/INTEROP.md)) |
| the parts | commodity parts, on sale normally; a bought sensor specified by what it must meet, never by type ([`PARTS.md`](PARTS.md)) |
| a network | a 3-byte identity a station, 16.7 million at the most; at mesoscale spacing, ~29 km, the whole planet takes ~178 000 ([README](README.md#what-it-costs)) |
| cost, parts only | the base ~$3–4 k, a full station ~$6–9 k, ±2× ([README](README.md#what-it-costs)) |
| size, weight | **open**: they follow from the build ([`daedalus/`](daedalus/README.md)) |
