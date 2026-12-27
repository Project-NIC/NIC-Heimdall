<div align="center">

# The principle

**How a station works: the time, the buses, the addresses and the power.**

↑ [NIC-Heimdall](README.md)

</div>

---

Each block in short; the node core, [`core/`](core/README.md), holds them in full, with every
link in [`core/COMMS.md`](core/COMMS.md), the protocol in [`core/PROTOCOL.md`](core/PROTOCOL.md)
and the power in [`core/POWER.md`](core/POWER.md).

## Two principles

- **A node depends only on the NodBus:** it is a thing that speaks NodBus, and what it senses is a
  detail of its front's glue; it runs on any NIC bus, mixed freely with any other node, behind any
  master ([`core/`](core/README.md#the-load-bearing-principle--a-node-depends-only-on-the-nodbus)).
- **A unit survives interference without knowing what it is:** no unit in the station ever
  identifies the interferer, and none needs to
  ([`core/`](core/README.md#the-second-load-bearing-principle--a-unit-survives-interference-without-knowing-what-it-is)).

## Time

**Time comes from one place.** Kronos disciplines the network clock to GNSS and every node counts
*that*, never its own crystal. Remote units hang behind a card on point-to-point spurs, each spur
its own ranged timing domain; the delivered precision is **±1 µs** across the station.

## The three buses

| bus | frame | who carries it | who hangs on it |
|---|---|---|---|
| **NodBus** | 40 B frame, 32 B payload, TDMA, clocked | a **Bifrost** card: one trunk up, four spur ports down | the full-size units — Quake, Tesla, Jansky, Marconi, Sputnik, Palatine, Photon, Positron, Pip, Steinmetz, Argus |
| **NodBus mini** | 16 B frame, 8 B payload, TDMA, clocked | an **Argus** card: one link up, four segments down | the small clocked units — Gauss, Quark-Tubes, Pascal |
| **ModBus** | Modbus RTU, polled, 9 600 or 19 200 | **Palatine**, four isolated arms and `PWR EXT`, one rate per arm | every bought sensor, and the house MODs — Pluvius, Ceres, Sakura, Babel, Iris |

## Types and addresses

**The address IS the identity: `TYPE«4 | NUMBER`, one byte.** Quake #2 is `0x52`, Gauss #2 is
`0x12`, Pluvius #2 on ModBus is `0x16` — three units numbered 2 collide with nothing and **nothing
is ever translated** (`core/PROTOCOL.md` §2).

**The three buses keep separate type spaces and never share one.** A module's code never appears
on another bus's frame — a host converts its modules' values into its own payload as records, and
a record is read in the context of the host that carried it.

| **NodBus** — 40 B, `TYPE«4 \| NUMBER` | | **mini** — 16 B, `TYPE«4 \| NUMBER` | | **ModBus** — `TYPE«2 \| NUMBER` | |
|---|---|---|---|---|---|
| 1 | Mayak | **1** | **Gauss** | 4 | **Babel**, bare |
| 2 | Bifrost | 2 | Quark-Tubes | 5 | Pluvius |
| 3 | Argus | 3 | Pascal | 6 | Ceres |
| 4 | **Marconi** | | | 7 | Sakura |
| 5 | Quake | | | 8 | **Iris** — the radio gateway (`njord/iris/`) |
| | | | | 9..25 | a quantity at a position each (`core/PROTOCOL.md` §2) |
| | | | | 26..61 | **free — one per quantity at a position** |
| 6 | Palatine | | | | |
| 7 | Tesla | | | | |
| 8 | Sputnik | | | | |
| 9 | **Photon** | | | | |
| 10 | *reserved — `Neutron`* | | | | |
| 11 | **Positron** | | | | |
| 12 | **Pip** | | | | |
| 13 | **Steinmetz** | | | | |
| 14 | **Jansky** | | | | |

**NodBus and mini stop at 14, ModBus at 61**, and for the same reason each: the packed address must
land above the hand-written `0x01..0x0F` and inside Modbus's legal 1..247. **ModBus buys types with
the two bits it does not need for instances** — a type is a quantity at a position, and a plot
carries twenty kinds of sensor and four of any one, where a card's list is short and closed. **Gauss
is mini type 1 and nothing else** (`gauss/WHY.md`). **Bought sensors get
`0x01..0x0F`**, fifteen hand-written addresses against the eight a full weather station fits.

**No house module is hand-written, and a NUMBER is unique across the STATION** — never per ModBus
arm, because Palatine's arms are an electrical division and not an address space.

The station's COMPOSITION lives in one small table on the MASTER, keyed by **(bus, TYPE,
NUMBER)** — adding a unit type never means touching node firmware.

## How a unit attaches — NOD / MOD

Two ways to hang a unit on the network:

| Class | spells | what it is | its bus | examples |
|---|---|---|---|---|
| **NOD** | **Nod**e | a unit that speaks NodBus itself | **NodBus** — RS-485 data + distributed clock (NIC proto, TDMA) | Quake · Palatine · Sputnik · Tesla · Pip · Steinmetz · Jansky · Marconi · Photon · Positron |
| **MOD** | **Mod**bus | a Modbus slave module, slow — its read interval is a setting, not a fixed rate | **ModBus** — the RS-485 Modbus-RTU leaf bus off a NOD, polled, no clock. **Palatine** carries the arms | Pluvius · Sakura · Ceres · Babel · Iris |
| **mini-NOD** | | a unit whose measurement is 8 B and which needs the clock | **NodBus mini** — the same framing, TDMA and clock as NodBus, one payload wide, behind **Argus** | Gauss · Quark-Tubes · Pascal |

**The class is the bus, not the MCU — and the MCU is the H523 either way**, but on Iris, which is
Njord's and carries Nordic's part. A NOD, a MOD and a mini-NOD all carry the house H523; what a slow
polled leaf does not use of it costs less than a second firmware base ([`PARTS.md`](PARTS.md), *MCU
assignment*). **No unit appears in two rows** — Gauss is a mini-NOD and nothing else
(`gauss/WHY.md`).

So: a **NOD** sits on the **NodBus**, behind a Bifrost; a **MOD** hangs on a **ModBus arm** — and
**Palatine** carries the ModBus arms — bought sensors and the slow house modules — and **Argus**
carries the NodBus mini segments. The master (**Mayak**) is the head-end — and it drives the NodBus
**through Bifrosts**: each of its four trunk UARTs is a **MasterNOD link** — a point-to-point,
NodBus-framed, in-enclosure link head ↔ Bifrost; the NodBus proper starts behind the Bifrosts.
Everything else is just a board *inside* a unit's enclosure — the passive tube heads inside
**Quark-Tubes** (the GM and proportional tubes, Gadolin/Rhodion included, all counted on
Quark-Tubes' own H523 on the same assembly). It is not a separate bus class.

**Why the ModBus is Modbus.** RS-485 **Modbus RTU** — chosen over I²C / I³C / 1-Wire because a
differential pair shrugs off the board-to-board noise that single-ended short-range buses don't, and
Modbus is universal (the cost is worth the robustness).

| Board / module | Name | Directory | Senses | Reports as |
|---|---|---|---|---|
| **Master / head-end** | **Mayak** | `mayak/` | — front-agnostic: datalogger + uplink + the roster (the clock is Kronos's) | own board (ESP32-S31 head-end, **NodBus type 1 `Mayak`**) — every unit hangs off it through the Bifrosts |
| **Station timekeeper** | **Kronos** | `kronos/` | — the precision heart: GNSS-disciplined TCXO/GPSDO → the network clock (`core/blocks/nodbus.md`) + PPS + coarse UTC | dedicated **STM32H523** clock board beside the Mayak — pure clock, not a Bifrost |
| **Kronos's GNSS front** | **Polaris** | `kronos/polaris/` | — a time-only GNSS receiver: lean NMEA + PPS to Kronos | **a carrier, not a unit** — a bought u-blox NEO-M8N with its own bias tee, a bought active antenna, and one Galvani data connector into Kronos's RX/TX + PPS socket — it takes 3.3 V over that connector and needs no power connector. No processor, no bus, no address, and **no code of its own**: it presents `GNSS` like the socket facing it, because the code names the interface and not the unit. Fitted where the station has no Sputnik |
| **Longwave carriers — the SID channel, and time** | **Pip** | `tesla/pip/` — **Tesla's board with its own program; held back by coverage, not shelved** | the VLF/LF carrier levels (the D-region SID channel), and from the 40–110 kHz time-code stations and eLoran → PPS + date, for a site where GNSS is not available | **NOD, NodBus type 12 `Pip`** — Tesla's board, both data bodies populated: `NB IN` the NodBus link, `TIME OUT` toward Kronos's second RX/TX + PPS socket, where it presents itself as a GNSS receiver (PPS + NMEA) and serves the socket only under Kronos's heartbeat. Tesla and Pip are one board as Bifrost and Argus are one card |
| **Line faults on power lines** | **Steinmetz** | `tesla/steinmetz/` — **Tesla's board with its own program** | the mains-locked impulsive sources of a line — arc · corona · partial discharge — from a vehicle at 80–100 km/h or a static site; Tesla's 4 B event with its own four classes, the floor and the source states | **NOD, NodBus type 13 `Steinmetz`** — Tesla's board; in a vehicle behind a Proteus over one hybrid cable |
| **The head, the clock, a Bifrost and Hermes on one small PCB** | **Proteus** | `proteus/` | — four sections on one PCB, Polaris plugged in, an LTE-M modem, one copper NodBus run on the board, an isolated DC/DC brick at the input, Ethernet and USB-C | **one PCB, no type** — ESP32-S31 + 3× STM32H523, each section its own document's processor and firmware |
| **The head, the clock, two cards, Palatine and Hermes on one PCB** | **Mimir** (mini-Heimdall) | `mimir/` | — six sections on one PCB: two NodBus ports, four mini segments, four arms, a spare MasterNOD, Ethernet and USB | **one PCB, no type** — ESP32-S31 + 5× STM32H523 |
| **BMS/MPPT converter** | **Hermes** | `hermes/` | — the bought power boards' bus (485 Modbus RTU, UART, I²C, CAN) → one register block on the Mayak's LP I²C | **house card, no bus type** — **STM32H523** at 16.8 MHz on the Mayak's power body, fed 3.3 V by the head, `ID` 0.90; not a NodBus node, not a ModBus slave |
| **Optical bridge card** | **Bifrost** | `bifrost/` | — the light-bridge: station trunk ↔ up to 4 spurs to remote units, copper or fibre (per-spur master, ranging, spur→network time mapping) | **NodBus type 2 `Bifrost`** — house **STM32H523** bridge card — **six USARTs of seven**, one trunk with its echo receiver + four spur ports; every unit hangs behind one. **The same board is Argus** |
| Seismograph node | **Quake** | `quake/` | ground motion — two MEMS accelerometers and a gyroscope, on one of its two builds three geophones | **NOD, NodBus type 5 `Quake`** |
| Base / meteo node | **Palatine** | `palatine/` | temp/RH, pressure, wind, solar, UV, soil | **NOD, NodBus type 6 `Palatine`** |
| Weighing rain gauge | **Pluvius** | `pluvius/` | precipitation by mass (load cell + ADS1235) | **MOD, ModBus type 5 `Pluvius`** — **STM32H523** |
| Leaf-wetness sensor | **Sakura** | `ceres/sakura/` | leaf surface wetness (capacitive) + the temperature at the plate | **MOD, ModBus type 7 `Sakura`** — **STM32H523** |
| Soil-moisture sensor (WMO depths) | **Ceres** | `ceres/` | soil volumetric water (capacitive) + the soil temperature at its depth | **MOD, ModBus type 6 `Ceres`** — **STM32H523** each; seated in the ground stacked in a **patrona** (`palatine/CONSTRUCTION.md`) |
| Magnetometer sonde | **Gauss** | `gauss/` — standalone remote unit (garden / well / borehole / sea) | geomagnetic field (RM3100) + ground temp (TMP117/STS35 on the wall, an NTC between the coils) — magnetometer-only, no tilt | **mini-NOD, NodBus mini type 1 `Gauss`** behind an Argus — a sonde is 6 B of measurement, which is a mini payload, so it never needed a 32 B slot or a Bifrost port of its own; the segment carries the clock, which is why the sonde is on it and not on ModBus. **STM32H523** — one sensor board, the port board wired beside it is what changes |
| Njord's receiver | **Iris** | `njord/iris/` | — the 868 MHz link's receiver at the station; every field unit a multi-sensor behind its address | **MOD, ModBus type 8, the radio gateway** — **`nRF54LM20A`**; one slave carrying the field units' records as blocks, each keyed by the unit's number and read by that unit's profile — **the one exception to "one quantity and a pair"** (`core/blocks/modbus.md`) |
| Njord's field arm | **Arke** | `njord/arke/` | — the large field unit: a ModBus master in the field, its own pack, a GNSS | **no address of its own on the station** — a unit number under its receiver; its sensors' ModBus addresses are its own, unique on that Arke only |
| Njord's small field unit | **Ratatoskr** | `njord/ratatoskr/` | air T/RH at 2 m and 5 cm, pressure, rain where Imber is fitted | **a unit number under its receiver** — **`nRF54LM20A`** |
| Njord's internet gateway | **Huginn** | `njord/huginn/` | — the field units' receiver where no station stands, LoRa in, Ethernet or Wi-Fi out | **not on the station's buses** — Iris's board |
| Universal Modbus bridge | **Babel** | `babel/` | — protocol converter: a sensor's native bus → Modbus RTU | **MOD, and it has NO type of its own** — **STM32H523**; each fitted position answers as its own slave on **the type of its quantity**, and `0xFF02 TAG`, the same on all of them, says they are one board; a board with nothing fitted answers once on ModBus type 4, bare (`babel/MODBUS.md`) |
| Carrier node | **Argus** | `bifrost/argus/` | — no sensor of its own: **four NodBus mini segments**, tiled **four 8 B mini payloads to a payload** and announced as **⌈minis/4⌉ NODs** (`bifrost/argus/README.md`). A mini segment costs a whole UART — that is what TDMA charges, and it is why a polled bus keeps the fan-out advantage | **NOD, NodBus type 3 `Argus`** — **the Bifrost board**, **STM32H523**, six USARTs of seven: one NodBus upstream with its echo receiver, and four mini segments. **No LPUART on a bus.** **Four is where the timer captures, the USARTs and the frame index meet** |
| Pressure sonde | **Pascal** | `pascal/` | water column above it — the `Bar30XT` pressure gauge + thermometer, in Gauss's oil-filled tube | **mini-NOD, NodBus mini type 3 `Pascal`** — **STM32H523**; the Tier 1 tsunami gauge where a site cannot keep a radar mast (`atlantis/README.md`) |
| HV-tube counting unit | **Quark-Tubes** | `quark/tubes/` | the tube assembly entire — three GM tubes of one type over the deposition plate — bare, β-stopped, behind Pb — and the neutron detector (Gadolin/Rhodion included), all counted on its own H523 | **mini-NOD, NodBus mini type 2 `Quark-Tubes`** — on a mini segment behind Argus. **Counts only, no energy** — a tube delivers none — so raw tubes are normalised and subtracted on the unit into **four published channels: beta · soft γ · hard γ · neutron, 16 bits each = the whole 8 B payload** (`quark/tubes/BUS.md`). It needs the clock, and a house unit that needs the clock is not a MOD. It carries five NTCs, one on the board and one on each head, but never sends them with the counts: the correction is applied on the counts here, which makes it tier C. **Quark-Tubes is not the scintillation side** — that is **Quark-Scintillation**, Photon and Positron on the NodBus (`quark/scintillation/`); `quark/` keeps the shared radiation physics both build on |
| Universal output block | **Galvani** | `galvani/` — the doctrine home, and the only place that lists the boards | — front-end: the ONE place the network makes a voltage — puts a remote run on **48 V**, or **300 V** where 48 does not carry the load, carrying **the hard-wired unidirectional clock pair + the data pairs** — full duplex on NodBus, one pair on a ModBus arm — so one universal module replaces per-case boards | not a sensor — the shared power/protection port board family. **Eleven boards, each named by what it does** — a power board makes the feed or takes it off the cable, a communication board carries the link; the class letters survive only inside a communication board's name (`G-I-N-025` · `G-I-M-005` · `G-O-10-10` · `G-O-2-100` · `G-12-S`; the 300 V unit boards carry their watts, `G-300-U-6` and `G-300-U-40`) |
| GNSS / ionosphere node | **Sputnik** | `sputnik/` | multi-GNSS → TEC | **NOD, NodBus type 8 `Sputnik`** |
| **Air-quality reference (Palatine's)** | **Chinook** | `palatine/chinook/` | the bought RS-485 air units — none in the base; particulates and gases fitted per site | **not a board** — the sensor prescription only; the units are bought Modbus slaves on **Palatine's** arms, each reply a block in its payload |
| **HF ionosphere monitor** | **Marconi** | `marconi/` | the E and F regions through the world's transmitters, 0.5–30 MHz all at once — up to 1024 stations, sounders, fading, direction, the whole spectrum | **NOD, NodBus type 4 `Marconi`**, four NUMBERs — two crossed loops of copper tube, one **`AD9251`** at 2²⁶ a loop, the **STM32H523** for time and the bus, and an **`RK3576J`** module under Linux that computes; on its own spur and its own 20 W supply |
| **Longwave receiver** | **Jansky** | `jansky/` | 5–512 kHz all at once — lightning, arcs on power lines, carriers, time codes, open texts | **NOD, NodBus type 14 `Jansky`**, five NUMBERs — Tesla's board with another module: the three rods, the front end and the converter, the **STM32H523** for time and the bus, and an **`AM6254`** module under Linux that computes; a second data body, `TIME OUT`, to Kronos |
| Lightning node | **Tesla** | `tesla/` | sferics / lightning / TGF | **NOD, NodBus type 7 `Tesla`** — a single board in one box on the antenna frame: **3 ferrite rods** + THS4551 + ADS127L18, two channels to a rod, + the **STM32H523** for time and the bus + an **`RK3506J`** module under Linux that runs its DSP; the two Galvani bodies and the two 12 V terminals. **One, two or three NUMBERs**: 1 the event records, 2 the source states and the floor, 8 the per-event supplement — **a supplement NOD is its base's NUMBER + 7** (`tesla/BUS.md`) |
| Gamma unit | **Photon** | `quark/scintillation/photon/` | photons — γ + X-ray, one quantity (they differ by origin, not by energy) | **two builds.** Scintillation: **NOD, NodBus type 9 `Photon`** — CsI(Tl) + SiPM + PIN, sampled simultaneously, on **`Quark-Photon`** (`quark/scintillation/photon/HARDWARE.md`) — an **STM32H523** and an **`RK3506J`** module — counts *and* energy. Tube: GM tubes behind graded Pb, feeding **Quark-Tubes'** banded channels |
| Neutron channel, photomultiplier | **Neutron** | `quark/scintillation/neutron/` | neutron | **a channel, type 10 reserved for it.** The two-screen `⁶LiF/ZnS(Ag)` stack read by a photomultiplier on Helion's kV source, on channel 1 of **`Quark-Neutron/Positron`**, published as **two counts, thermal and epithermal, in bytes 8–11 of `Positron`'s record, ahead of its bands** — a screen and a discriminator give a count and no energy, so four bytes carry it (`quark/scintillation/photon/BUS.md`); a build that wants it on a NUMBER of its own takes type 10 |
| He³ neutron head | **Helion** | `quark/tubes/helion/` | neutron | **no MCU** — the He³ / BF₃ proportional tube on **Quark-Tubes'** neutron channel `K4`, and the kV source it owns |
| Beta unit | **Positron** | `quark/scintillation/positron/` | beta, both signs — β⁻ and β⁺ ionise alike | **NOD, NodBus type 11 `Positron`** — a **25 × 25 × 25 mm plastic block** + SiPM on the face, no fibre, on **`Quark-Neutron/Positron`**, the same two processors, **the block only** — the beta the tubes see is `Quark-Tubes`'s derived K1 − K2 (`quark/scintillation/positron/HARDWARE.md`). One box carries the block with `Neutron`'s screens and answers as **ONE** NOD — the beta record with `Neutron`'s two counts in bytes 8–11. **The one eye on Sr-90/Y-90 and Kr-85** — pure beta emitters no gamma head sees |
| Gd/Rh neutron detector | **Gadolin** (Gd) / **Rhodion** (Rh) | `quark/tubes/gadolin/` | neutron — Gd capture → γ, or Rh activation → hard β | **no MCU** — the 13 tubes land on **Quark-Tubes' EXTI** on the same assembly and Quark-Tubes merges and counts them into its neutron channel **K4** |
| **Service companion (software)** | **Handset** | `mayak/handset/` | — the phone at the open enclosure: who enrolled, which sensor is failing by name, GO / NO-GO, and the provisioning commands | **not hardware** — a phone app (Android + iOS), described and not written, on the master's button-gated BLE service |
| **The radiation part** | **Quark** | `quark/` | what is measured and the two ways it is measured — **Quark-Tubes** (`quark/tubes/`) and **Quark-Scintillation** (`quark/scintillation/`) — and the neutron physics both share (`NEUTRONS.md`) | not a unit and not a board — the folder and the name of the whole radiation part |

## Power

The battery rail is the station's 12 V, a star from the enclosure's fuse field, one fuse a board;
every board makes its own low rails from it. A fed run leaves the enclosure at **48 V**, or **300
V** where 48 does not carry the load that far, made by a Galvani source cell and converted back to
12 V by the unit board at the far end. A run's trip point is measured at commissioning and
programmed into an `INA237` at the source end, under the cell's ceiling — ~25 W at 48 V, ~47 W at
300 V. Copper to 500 m, glass beyond. **The concept is built on what is normally on sale**: stock
outdoor Cat 6, not a specialist cable (`galvani/README.md`).
