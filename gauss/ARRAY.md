<div align="center">

# Gauss: the array

**Tsunami and ocean flow: why an array of sondes, its ring and its place on the slope.**

↑ [Gauss](README.md) · [NIC-Heimdall](../README.md)

</div>

---

![Trench roster](coverage.svg)

> **The trench roster** — the megathrust sources and the shore and islet sites whose sector fans
> face them, from the siting rules in [`../gaia/SITING.md`](../gaia/SITING.md); the interactive
> layer is [`../gaia/priority-tsunami.geojson`](../gaia/priority-tsunami.geojson).

**On solid ground one quiet magnetometer is enough; moving seawater is the one case where many pay
off.** A crustal or magma change is so large a mass that its field barely differs over 100 m, so
dense spacing buys nothing. Moving seawater is spatially structured and it propagates.

## The physics

Seawater is conductive; moved through Earth's field it induces currents (**v × B**) that make a
secondary field. A tsunami moves the **whole water column in phase**, and that full-column
transport makes a **~1–2 nT, minutes-period signal that slightly leads the wave** (documented,
Tohoku 2011). Currents and storm surge do the same, weaker.

## Why one sonde cannot and an array can

One sonde sees ~1 nT against ~15–30 nT of its own noise and a geomagnetic background swinging tens
to hundreds of nT. But the background is **coherent over hundreds of km**, so across a ring round an
island it is nearly identical: **common-mode rejection across the array** removes it and leaves the
local flow signal. √N takes the uncorrelated noise down, the tsunami's tens of minutes allow long
integration, and **the arrival moveout across the sondes gives the bearing and the speed**, which
also confirms a real propagating front.

**The enemy is the in-band geomagnetic variation**, not the white noise — Sq and the Pc
pulsations, tens of nT in the same mHz band — and only common-mode rejection removes it. One sonde
low-passed to the tsunami band is already down to ~1–1.5 nT; the array's rejection and √N do the
rest.

## Geometry — the ring and the fan

**The deep tier stands at the toe of the slope, where the signal is** (*Where along the slope*), as
a 4–5-sonde fan on the source-facing sector; only an island that two arcs reach keeps a ring there,
of eight (`../gaia/SITING.md`, rule 4). **The shallow tier, 150–200 m down the flank, is a ring of
four, eight or twelve**, Pascal and Gauss alike (`../atlantis/README.md`, *The ring*), and the
ceiling is the laying. What a ring hears:

| sondes | spacing | what a front from any bearing meets |
|---|---|---|
| **4** — the minimum | 90° | one sonde head-on and the two beside it on the flanks, partly; the lee one is the reference |
| **8** — the reconstruction | 45° | two or more head-on and the flanks either side — the bearing and the wrap round the island resolved |
| **12** — the ceiling | 30° | the same, with a sonde to lose |

**Twelve is set by the cable, not by the sensor.** Every sonde is a run of its own laid out from the
shore, and the cable and its laying cost many times the sonde; past twelve a site buys cable, not
information.

The ring's common mode is what removes the background: the whole ring lies inside the hundreds of
kilometres over which the geomagnetic variation is one, and the lee side sees none of the front.

## Where along the slope — the depth siting rule

The magnetometer sees **transport = velocity × depth**, so the signal tracks water depth. A linear
2-D shallow-water sweep past a circular island ([`models/`](models/), the script and the figure)
gives, normalised to deep water on the wave-facing side:

| where the sonde sits | transport signal |
|---|---|
| on the shelf, near shore | ~0.30× — most of the signal thrown away |
| up the slope | 0.4 → 0.97× |
| **the toe of the slope** | **~1.00×** |
| further out, the deep plain to the trench | 1.00× — no gain |

- **The optimum is the toe of the island's own slope, the nearest deep water.** Cable beyond it
  buys nothing; three quarters of its depth, the knee, keeps ~85 %.
- **Do not creep onto the shelf to save cable** — it holds ~30 % of the signal.
- **The shape is universal, the distance is not.** On real ETOPO1 profiles across the network's
  coastal sites the full-signal toe is at a **median 116 km**, 30 at the steepest. The honest
  deployment trades depth for cable: **the 100 km reach of the module reaches the full toe at 47 of
  the 126 measured sites and puts the median site in ~3.1 km of water, 81 % of its toe's depth and
  ≈ 88 % of the transport signal**; the shortfall is recovered by the array's rejection and long
  integration (`../gaia/bathy-per-site.csv`).
- **The flanks do slightly better** than the head-on sweep — the wave wraps round the island; the
  lee is dead.

The model is linear and frictionless: it fixes the depth-tracking shape and the toe optimum, not
the local run-up at a sharp break.

## Fusion at the gateway

**The common-mode rejection needs all sondes together, so the fusion runs at the cluster gateway,
not in the pods**, and only the reduced product goes up — a detection with bearing, speed and
amplitude, trivial for the uplink (`../core/UPLINK_TRANSPORT.md`). **The gateway is Tesla's H7A3
board**: offshore there is no lightning to watch, and a ring's twelve slow magnetometer streams at
most are a fraction of the sferic DSP the same part already carries. **A co-located Quake** gives
the P-wave minutes ahead of the magnetic signal: the seismograph warns, the magnetometers confirm
and bear the wave.

**Transport per site**: the module that suits each run (`../galvani/README.md`). The cable length
and the sonde's depth site by site are `../gaia/bathy-per-site.csv`; their summary is
`../atlantis/README.md`'s (*How far out, and how deep*).

**Scope.** Research-grade, detection not metrology, strongest at the toe of the slope. It is
**tsunami, ocean flow and geomagnetics — not earthquake prediction**: piezomagnetic precursors are
unconfirmed; the co-seismic and motional-induction signals are real.
