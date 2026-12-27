<div align="center">

<img src="NIC-Quake.svg" width="200"/>

# Quake

**The seismograph.**

↑ [NIC-Heimdall](../README.md)

</div>

---

**Quake is the station's seismograph: NodBus type 5, a NOD**, set in the ground and left alone for
years. It measures the ground's acceleration on two accelerometers of different range, its rotation
on a gyroscope and its slow tilt from both accelerometers, 128 samples a second, 40 B a frame,
levelled on the node.

> **Do you measure the ground's shaking?** A tube in a drilled hole 40 cm deep, or an instrument
> on a block of concrete: which will a volunteer really install at home?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=Quake%3A%20Do%20you%20measure%20the%20ground%27s%20shaking%3F&body=Do%20you%20measure%20the%20ground%27s%20shaking%3F%20A%20tube%20in%20a%20drilled%20hole%2040%20cm%20deep%2C%20or%20an%20instrument%20on%20a%20block%20of%20concrete%3A%20which%20will%20a%20volunteer%20really%20install%20at%20home%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Quake%3A%20Do%20you%20measure%20the%20ground%27s%20shaking%3F&body=Do%20you%20measure%20the%20ground%27s%20shaking%3F%20A%20tube%20in%20a%20drilled%20hole%2040%20cm%20deep%2C%20or%20an%20instrument%20on%20a%20block%20of%20concrete%3A%20which%20will%20a%20volunteer%20really%20install%20at%20home%3F%0A%0AAnswer%3A%20)

## Two builds

One processor, one firmware, one payload; two boards for two kinds of place.

| | **the strip** | **the plate** |
|---|---|---|
| what it is | everything on one board of 25 × 160 mm, in a plastic tube 32 mm thick and 30 cm long | three geophones and their amplifiers on a three-sided plate, 200 mm a side, under a piece of sewer pipe |
| besides the shared sensors | a magnetometer at the tip, on a small board of its own; it may be left out | the geophones, whose own noise lies under the quietest ground |
| set in | a drilled hole of 35 mm, 40 cm deep | rock, or a block of concrete of its own |
| where it pays | in a town, where the street hides what a geophone would hear; and where a hole is all there is | on quiet ground |
| the run | copper and 48 V, to 500 m | any the station has: copper or glass, 48 or 300 V |

**Both carry** Analog Devices' `ADXL355`, quiet to ±2 g, and Murata's `SCH16T-K01`, an accelerometer
to ±8 g and a gyroscope in one. **They answer for each other**: the tilt is the first one's mean
over a quiet minute, and the difference between the two rides beside it, so a chip that drifts is
told from ground that leans.

**Geophones beside the MEMS, not instead of them.** In 1–20 Hz the ADXL355 has 98 µg of its own
noise, the ground in a quiet hole 0.2, the geophones 0.02. But a coil runs out of travel, at 28 mg
at 1 Hz and at 0.2 g from 8 Hz up; the ADXL355 takes over there and the SCH16T past 2 g. All of them
go up in every frame, and the server takes the finest that is still inside its range.

## What one node sees

From which magnitude a quake at a given distance stands five times over the floor, in 1–20 Hz —
**reckoned, not measured**:

| the floor | 10 km | 30 km | 50 km | 100 km | 200 km | 300 km |
|---|--:|--:|--:|--:|--:|--:|
| **the strip**, its own noise, 98 µg | 2.7 | 3.2 | 3.5 | 3.9 | 4.4 | 5.1 |
| **the plate** in a quiet hole, 0.2 µg | −0.1 | 0.4 | 0.7 | 1.1 | 1.7 | 2.1 |
| **the plate** in a home at night, 0.65 µg | 0.4 | 0.9 | 1.2 | 1.6 | 2.2 | 2.6 |
| **the plate** in a home by day, 4.4 µg | 1.3 | 1.8 | 2.1 | 2.5 | 3.0 | 3.5 |

*The strength of a quake over the distance: below M4.6 a fit to records of Central Europe's networks
in GEOFON, above M6 the relation of Akkar, Sandıkkaya and Bommer (2014), between them their mean;
elsewhere the ground carries it differently. The floors: the ADXL355's sheet, professional stations
of the same networks, and homes with a Raspberry Shake.*

**The network is the instrument**: many nodes on a dense grid recover what one cannot, and the
shared hardware clock aligns them to **±1 µs** where a hobby seismograph on NTP holds ±10 ms —
which is what makes arrival-time and cross-node work possible.

## How it hangs on the station

**Every Quake is alone on its own Bifrost spur — point-to-point, full duplex, the unit end of the
run.** The clock is Kronos's, carried on the spur's clock pair; the node locks to it, clocks its
sensors from it, and fires its frame in its slot. **Set within 3° of level**: one calibration
command, and the node levels itself from the gravity vector.

```
   THE STRIP — in a tube

   a Bifrost spur ══ 48 V + three pairs ══▶ converter · line │ H523 │ ADXL355 · SCH16T ├──┤ RM3100


   THE PLATE — a stack in a piece of pipe

                                        ┌ power board         ┐
   a Bifrost spur ══ the feed + data ══▶└ communication board ┘── NB IN · PWR IN · 12V ──┐
                                                                                         │
            three geophones ──▶ amplifiers · ADS127L14 ──▶ H523 · ADXL355 · SCH16T ◀─────┘
```

![Priority belts and cities](coverage.svg)

> **Where the grid pays off** — the priority belts and cities, from the siting rules in
> [`../gaia/SITING.md`](../gaia/SITING.md); the layer is
> [`../gaia/priority-earthquake.geojson`](../gaia/priority-earthquake.geojson).

## Files

| file | contents |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the two boards — sensors, the strip's converter and line, the plate's geophone front, the supply, the processor's pins, timers and clock tree, the parts |
| [`FIRMWARE.md`](FIRMWARE.md) | the firmware, described — boot, the bus, time, acquisition, calibration and the still zero, registers, faults |
| [`BUS.md`](BUS.md) | the payload of each board, how many bits an axis, the report frame, storage |
| [`CONSTRUCTION.md`](CONSTRUCTION.md) | the strip's tube and its hole, the plate, its block, its stack and its cover |
| [`WHY.md`](WHY.md) | the graveyard — rejected alternatives and superseded states |

## Licence

Hardware: CERN-OHL-P v2 (`../LICENSE-HW`) · Software: MIT (`../LICENSE`) — Copyright (c) 2026 NIC —
Native Intellect Community
