<div align="center">

# Gaia: the siting rules and the computed first wave

**The rules for where stations go, and the first wave they compute.**

↑ [Gaia](README.md) · [NIC-Heimdall](../README.md)

</div>

---

## The siting rules

1. **Do not pile on where networks already exist.** Countries with dense national networks —
   JP · TW · US · NZ · IT · CH · CL · MX · GR · IS — get only major hubs, for the cross-sensor
   value, not for coverage. The rule governs the computed global first wave, the ordering by global
   blindness; it does **not** restrict local densification — a station is built by whoever wants
   one, where they are.
2. **A station goes only where someone can build and keep it.** Every site is a **named real
   town**, or a real coastal or arc site — never a lattice point in the wilderness. The community is
   the infrastructure; a grid cell with nobody in it gets no station.
3. **One simple algorithm, not a hundred criteria.** Towns × hazard proximity, and a sparse backbone
   fills what is left. Refinement comes from real deployments, not from more rules.
4. **Instrument the threat sector only — the source map is closed.** *(The subsea arm, Tier 2,
   shelved — below.)* On a 50-year horizon tsunami sources are the known subduction arcs, so every
   island site's threat bearing is computable from trench geometry now, and the sondes go **only on
   the source-facing sector**: the lee shore of an island sees diffraction, not a wave front. **A
   4–5-sonde sector fan** — 5 the magnetometer array's minimum (common-mode reference and bearing)
   plus margin, 4 where a DART buoy already watches the deep-water leg upstream. Seas already cabled
   by national tsunami networks (S-net, DONET and N-net off Japan, ONC NEPTUNE off Cascadia) keep
   only every third site, as an interop hub; the Kurils, the Ryukyus and Hikurangi, which GeoNet
   watches with DART buoys, are not among them. **An island within reach of two arcs**
   — threat bearings more than 90° apart, Taiwan and Luzon between the Manila and Ryukyu trenches —
   **keeps the ring**, eight sondes, two fans back to back. **The radar sea-gauge goes only where a
   real town within ~100 km can host and keep the mast**; on a bare exposed islet the wave takes the
   mast, and the slope-toe **magnetometer is the gauge** — it reads transport (velocity × depth)
   potted on the seafloor and needs no surface structure. **847 sondes, and 121 of 177 sites need
   no surface gauge.** The shallow Tier 1 pods off an islet stand in a ring of 4, 8 or 12
   (`../atlantis/README.md`, *The ring*).
5. **The electromagnetic environment.** A station stands **as far as practical from substations,
   industrial plants, electrified rail and tram corridors, buried cable loops and dense utility
   runs** — or the loadout follows the site. Urban soil carries stray and return currents, and
   buried grounding loops make local field distortions that reach full scale on a magnetometer: a
   station sited there measures the grid, not the Earth — the reason observatories enforce
   clean-EM perimeters. Heavy industrial premises are not a candidate for the EM-sensitive fronts
   at all. Where a town site cannot escape the environment, the magnetometer and the other
   EM-sensitive fronts leave that site's loadout and the rest stays.
6. **Longwave reception, where the station runs Pip.** What decides is **not the transmitter's
   distance but the receiver's surroundings** — nominal coverage circles are drawn for free field,
   and a building can cost more signal than a thousand kilometres of path:
   - **Reinforced concrete is a Faraday cage** — the rebar mesh attenuates LF hard; brick, timber
     and old masonry are transparent by comparison.
   - **The ferrite rod is directional** — a figure-8 with a deep null, responding to the magnetic
     component, which is horizontal and **perpendicular** to the direction of travel. A single rod
     laid wrong can hear nothing; **Pip carries three at 120°, so every bearing has a rod that hears
     it** and nothing is turned towards a transmitter.
   - **Night beats day** — atmospheric noise falls after dark and the code needs a run of clean
     minutes, so a site is judged by its overnight behaviour, not by a daytime attempt.

   Pip stands outside, its place decided before the mast is up; the rods' bearing is only written
   down at commissioning.

## Two deployment roles

They differ only in the local density of existing stations, and both are valid:

| role | condition | example |
|---|---|---|
| **complement** | no site within reach | Africa, South America, India, the ocean basins |
| **densify** | sites exist, at large spacing | ~100 km between professional sites leaves room for a local group of stations |

## The two tiers — what NIC builds and what is shelved

- **Tier 1 — built: the land and shore network.** The seismic towns, the backbone, and the coastal
  sites as **shore stations** — borehole seismometer, sea gauge, barometer, and GNSS/TEC where
  fitted. Every part installs from a boat ramp or a rooftop, and it carries most of the sensing
  ladder: P-waves, GNSS displacement, TEC, coastal sea level. The short wet hop to a near-shore
  pressure gauge is `../atlantis/README.md`'s.
- **Tier 2 — the subsea arm: a worked concept, shelved for cost.** The slope-toe magnetometer fans,
  the offshore sondes, the hybrid submarine cables, the cable and depth budget — all of it stands in
  `../atlantis/README.md` as a complete, costed reference, and none of it is a build target: 50–100
  km of armoured submarine cable a sonde and up to 500 km a site, ship-laying, permits and 170–470
  bar hardware is government or international-programme scale. The ocean is watched by Tier 1 and
  the world's existing deep systems — DART and the cabled networks — that rule 1 defers to.

## Density is per phenomenon, loadout is per site

- **Where — the density — follows the correlation length of the field.** Ground motion changes
  over kilometres near a fault, so dense (the early-warning argument); the geomagnetic field is
  smooth over hundreds of kilometres inland, so sparse; VLF lightning is heard across a continent,
  so a handful of receivers. The information lives on gradients, boundaries and active zones.
- **What — the loadout — follows the place.** No snow radar in the tropics, no lightning front at
  sea, no rain gauge on an uninhabited islet, cosmic-ray heads only at high latitude or altitude.
  The station finds its own fit-out at boot; the map records the intended loadout per site.

## The computed first wave — `proposed-network.geojson`

Placement is **computed from real data** — GeoNames towns ≥ 20 k population × the hazard lines —
not hand-drawn:

| class | sites | units | loadout |
|---|---|---|---|
| **seismic** — towns ≤ ~400 km from an active belt or arc | 2 084 | 2 235 | seismometer + barometer and weather (+ snow radar ≥ 45°, + air quality in real cities); big cities get extra units for early-warning aperture, +1 per ~1 M, at most 6 |
| **coastal, tsunami arrays** — along the subduction arcs *(Tier 2)* | 177 | 847 sondes | slope-toe magnetometer + borehole seismometer + barometer as a **4–5-sonde fan on the source-facing sector** (rule 4); radar sea-gauge at the 56 sites a town can keep the mast; 8 two-arc sites keep the ring; 9 sites are interop hubs on cabled seas |
| **backbone** — the biggest town in each otherwise-empty ~800 km cell | 195 | 195 | magnetometer + GNSS-TEC + regional seismometer (+ neutron ≥ 60°) |
| **total** | **2 456** | **~3 300** | |

The seismic top ten falls out of the data: **India 271, Turkey 244, Indonesia 123, Iran 112,
Philippines 107, Algeria 100, Pakistan 97…** — the under-instrumented populated hazard belt.

**The scale.** ~2.5 k sites is the first wave — every real town on a hazard, once. **~10 k units**
is the whole-planet, all-layers build: about as many as the world's live professional seismic
stations, ~8× INTERMAGNET, ~4× IGS for TEC, ~10× DART, for ~$40–90 M of hardware (the root README's
model, $4–9 k a station). Japan-grade ~20 km early-warning spacing everywhere worth having runs to
~100 k — the ceiling, not the plan. Each added station improves the network, and joining the world's
networks (`../core/INTEROP.md`) is the plan, not a parallel one.

**Magnetometer units for the whole network: 1 042** — 847 array sondes *(Tier 2)* and 195 backbone
singles; the seismic towns carry none.

## The islet-first rule

**Where a real islet sits seaward on the slope, the shore station goes on the islet, not the
mainland.** The haul is shorter by as much as the islet stands out, and the islet is the natural
cluster hub, gateway and power in one place (`../gauss/ARRAY.md`). It exists where the expensive
tail is: **Isla Mocha**, on the 1960 Valdivia segment, and **Isla Santa María**, off Concepción,
both ~32 km out, for south-central Chile, and **Islas Marías**, ~120 km out, for the Mexican stretch
of Middle America. The Java south coast, Cascadia and Hikurangi have no usable islet, and Peru's
Lobos de Afuera failed the slope test below (`WHY.md`).

**An islet must sit on the slope, not on the shelf.** Islas Marías measures 30 km to the full toe,
the shortest haul in the network, over 2 905 m of water already at 20 km; Isla Mocha measures 48 km
and Isla Santa María 76. A shelf-locked islet puts the toe hundreds of kilometres out. The islet
buys cable, not pressure: the toe off it is still kilometres down. The numbers site by site are
`bathy-per-site.csv`, their summary `../atlantis/README.md`'s.

## The storm network — variant 1, computed against what each instrument sees

**What it is for.** A hurricane is seen by the station's existing units, each at its own range:
Sputnik's GNSS (the ionosphere and the precipitable water), Palatine's and Pascal's pressure, Pip's
or Jansky's longwave paths, Marconi's HF reflections and Tesla's strokes. **The network covers the
seven basins** — the North Atlantic and the Caribbean, the north-east and north-west Pacific, the
North Indian Ocean, the south-west Indian Ocean, around Australia, the south-west Pacific — **and a
500 km margin round them, where storms are born and die; nothing elsewhere.** Layers:
`storm-network.geojson` and `cyclone-basins.geojson` (the basins outlined with a typical track
each), both written by `tools/gen_storm.py`; the run takes about a minute.

**What each instrument asks of a station:**

| instrument | what it sees of a storm | the rule |
|---|---|---|
| **GNSS** | the ionosphere pierced at ~350 km — 1 200 km from the station at 10° of elevation, ~500 km at 30° — and the water in the column over it; with all four systems tracked the sky is always full | every point of a basin and its margin within **500 km** of a station, at worst within **1 200 km** |
| **Pressure** | a hurricane's fall to ~300–500 km from its centre; the surge only on the coast | a **coastal** station on each of a basin's eight sides, within 300 km of its edge or inside it |
| **Marconi** | the ionosphere where the path reflects — one hop to ~3 500 km, the reflection at its midpoint | per basin, **four paths** in each of four orientations whose reflection lies over the basin or its margin |
| **Pip, Jansky** | the D-region along the whole path, in the Earth–ionosphere waveguide | per basin, four paths in each orientation through it |
| **Tesla** | a stroke, located by its arrival at stations round it | one station on each of a basin's eight sides within 5 000 km |

**Tesla's 5 000 km is a site where nothing but the sky is heard** (`../tesla/HARDWARE.md` §0.4.2).
Where a site detects at 1 nT, four stations hear a strong stroke, 100 kA, over 22–85 % of a basin
and its margin by day and 63–99 % by night, and an ordinary one, 30 kA, over next to nothing. So
over the open sea Tesla gives the strong strokes only; the storms themselves are in WWLLN already
(`WHY.md`).

**The transmitters** are the four HF time stations (WWV, WWVH, RWM, BPM), thirteen HF broadcast
sites, all of them on the air in the EiBi schedule for the winter of 2026/27 (`B26`), fourteen VLF
transmitters and the longwave layer's own. The broadcasters' curtain antennas are aimed, and their
azimuths are not in the model yet: their paths count as if they radiated all round.

**The selection.** From 135 candidates — places with people, a road and power — a greedy pass takes
the one that adds most and keeps 500 km between stations, until a station adds less than one target.
A station inside a basin or within 300 km of its edge is reached by storms and is built for the
worst (`../core/POWER.md` §2); so are Hilo, Ponta Delgada and San Pedro Mártir, further out, for a
tropical storm or a hurricane has passed within 100 km of each — Iselle in 2014, Gordon in 2012,
Hilary in 2023 (NHC, *Tropical Cyclone Reports*). **The place is chosen for the geometry, people or
none**: rule 2 holds for the first wave; a storm station brings its own infrastructure.

**The uplink follows what the place has.** Where the local network reaches — fibre, a mobile
network, Wi-Fi — it carries the station. Where nothing reaches, **Starlink switched per session**
(`../core/UPLINK_TRANSPORT.md`, *the exception*), with the sun and the pack sized for it.

**The result — 50 stations.** The GNSS and the pressure want them within a few hundred kilometres
of the storms, so 42 stand there, all but Tonantzintla on islands and coasts:

- **31 inside a basin:** Papeete · Rarotonga · Apia · Nuku'alofa · Nouméa · Honiara · Pohnpei · Guam
  · Koror · Naha · Tokyo · Busan · Hong Kong · Da Nang · Manila · Darwin · Broome · Townsville ·
  Dili · Cocos (Keeling) · Colombo · Mumbai · Port Louis · Toamasina · Praia · Bermuda · Cape
  Hatteras · Nassau · Cancún · Bridgetown · Cabo San Lucas;
- **11 within 300 km of an edge:** Brisbane · Nuku Hiva · Chennai · Chittagong · Muscat · Beira ·
  Mahé · Nouakchott · Halifax · Willemstad · Tonantzintla;
- **8 outside:** Hilo · Tarawa · Addu · Nairobi · Perth · Hobart · Ponta Delgada ·
  San Pedro Mártir.

| basin | GNSS within 500 km | within 1 200 km | path orientations | Tesla sides | pressure sides |
|---|--:|--:|--:|--:|--:|
| North Atlantic and Caribbean | 23 % | 74 % | 4/4 | 8/8 | 8/8 |
| North-west Pacific | 23 % | 75 % | 4/4 | 7/8 | 6/8 |
| North-east Pacific | 15 % | 50 % | 4/4 | 6/8 | 1/8 |
| North Indian Ocean | 28 % | 83 % | 4/4 | 7/8 | 5/8 |
| South-west Indian Ocean | 14 % | 63 % | 4/4 | 6/8 | 3/8 |
| Australian region | 26 % | 85 % | 4/4 | 8/8 | 5/8 |
| South-west Pacific | 21 % | 78 % | 4/4 | 7/8 | 4/8 |

**What no fixed station can add.** With every candidate built, GNSS within 500 km stops at 14–37 %
of a basin and its margin (14 % the south-west Indian Ocean, 37 % the North Atlantic and the North
Indian Ocean); the rest is open ocean, a buoy's.
The north-east Pacific has one coast, Mexico's, so its pressure is watched from one side.

## Why it can be placed at all

A ground sensor can be placed on someone else's land only if it threatens no one. **Open, civilian,
life-safety** — earthquake and tsunami early warning, geomagnetism and space weather — is what makes
the network deployable across borders; a classified or surveillance build cannot be sited abroad at
all. The same posture lets the data flow into the world's systems — FDSN, SuperMAG, IOC — instead of
beside them.
