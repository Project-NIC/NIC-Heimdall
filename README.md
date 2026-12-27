<div align="center">

<img src="NIC-Heimdall.svg" width="200"/>

★ N.I.C. ★

# NIC-Heimdall

**English** · [Čeština](README.cs.md) · [Русский](README.ru.md)

**A fully modular measuring system for the ground, the air and the ionosphere** — one common base,
and only the measuring modules that the site needs.

[![License: MIT](https://img.shields.io/badge/License-MIT-red.svg)](https://opensource.org/licenses/MIT)
[![License: CERN-OHL-P v2](https://img.shields.io/badge/License-CERN--OHL--P%20v2-red.svg)](https://ohwr.org/cern_ohl_p_v2.txt)
![Version: 0.6.1 — concept](https://img.shields.io/badge/version-0.6.1%20concept-blue.svg)

</div>

> ⚠️ **Concept 0.6.1:** the architecture, the wire protocol and the archive are worked in depth, and
> the archive and the firmware's portable libraries are written and tested on a PC; nothing has been
> built or run on hardware: no board fabricated, no sensor calibrated, the boards' own firmware
> layer not written.

## What it is

**The base** is the head, a precise clock, the power and the buses. **The measuring modules**
connect to it: ground motion, lightning, weather, radiation, the magnetic field, the ionosphere, the
pressure on the sea floor.

- **Only what the site needs is fitted.** A module can be added, removed or replaced, and the rest
  of the station stays as it is.
- **One time.** The modules on the main bus share one clock to ±1 µs, so their data compare
  directly; the slow sensors, such as the weather's, are stamped when they are read.
- **From a small set to a network.** The same boards and the same program serve one station or
  hundreds.
- **Common parts, an open design.** The data go to the networks that already exist.

**A station is one enclosure and whatever fronts a site needs.** Inside the enclosure: the head
(Mayak), the clock (Kronos), one or more cards (Bifrost / Argus), the BMS/MPPT converter (Hermes), a
battery and a solar charger. Every cable that leaves the enclosure crosses a Galvani board —
isolation, surge protection and the feed. Outside: the units, each its own board in its own box,
hanging on a point-to-point spur (copper to 500 m, glass beyond), plus the bought sensors on
Palatine's ModBus arms. **Swap the fronts and it is a different instrument on the same bus and the
same code.** Membership of a network is a property of deployment, not of the station: data is
handed to the networks that already exist (`core/INTEROP.md`).

```
   sky
    │
    ▼
 ┌────────┐   PPS + label   ┌────────┐   4 trunks   ┌──────────────┐   4 spurs   ┌─────────┐
 │ KRONOS │────────────────▶│ MAYAK  │─────────────▶│ BIFROST ×4   │────────────▶│  UNITS  │
 │        │  network clock  │ store  │  point-to-   │ an ARGUS     │             │  Quake  │
 │ the    │                 │ uplink │  point       │ behind a port│             │  Gauss  │
 │ second │                 │        │              │ 1 up + 4 down│             │  Tesla… │
 └────────┘                 └───┬────┘              └──────────────┘             └─────────┘
      ▲                         │
   POLARIS or SPUTNIK           ▼  LP I²C        BIFROST and ARGUS are ONE BOARD, one firmware — a
   (the GNSS receiver)       HERMES ──▶ BMS · MPPT · battery · panel
                                                  card pressed on Kronos's time bus ribbon is a Bifrost

   Every cable that leaves the enclosure crosses a GALVANI board — isolation, protection and
   the spur's feed. Inside the enclosure a unit's link is a plain CABLE and no 485; Kronos's time
   bus to the cards is M-LVDS (kronos/HARDWARE.md).
```

The pages are written for experienced builders: they give the topology and the reasoning, not a
tutorial.

## Do you know this?

Nothing is built yet, so an answer can still change the design. One sentence is enough, “not worth
it” too. GitHub needs an account, e-mail does not.

- **Have you had electronics outdoors for five years or more?** What failed first?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Have%20you%20had%20electronics%20outdoors%20for%20five%20years%20or%20more%3F&body=Have%20you%20had%20electronics%20outdoors%20for%20five%20years%20or%20more%3F%20What%20failed%20first%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Have%20you%20had%20electronics%20outdoors%20for%20five%20years%20or%20more%3F&body=Have%20you%20had%20electronics%20outdoors%20for%20five%20years%20or%20more%3F%20What%20failed%20first%3F%0A%0AAnswer%3A%20)
- **Do you measure the ground's shaking?** A tube in a drilled hole 40 cm deep, or an instrument
  on a block of concrete: which will a volunteer really install at home?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Do%20you%20measure%20the%20ground%27s%20shaking%3F&body=Do%20you%20measure%20the%20ground%27s%20shaking%3F%20A%20tube%20in%20a%20drilled%20hole%2040%20cm%20deep%2C%20or%20an%20instrument%20on%20a%20block%20of%20concrete%3A%20which%20will%20a%20volunteer%20really%20install%20at%20home%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Do%20you%20measure%20the%20ground%27s%20shaking%3F&body=Do%20you%20measure%20the%20ground%27s%20shaking%3F%20A%20tube%20in%20a%20drilled%20hole%2040%20cm%20deep%2C%20or%20an%20instrument%20on%20a%20block%20of%20concrete%3A%20which%20will%20a%20volunteer%20really%20install%20at%20home%3F%0A%0AAnswer%3A%20)
- **Do you watch for frost in an orchard?** Is the temperature at 5 cm and 2 m every ten minutes
  enough, or do you need the wind and the dew point too?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F&body=Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F%20Is%20the%20temperature%20at%205%20cm%20and%202%20m%20every%20ten%20minutes%20enough%2C%20or%20do%20you%20need%20the%20wind%20and%20the%20dew%20point%20too%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F&body=Do%20you%20watch%20for%20frost%20in%20an%20orchard%3F%20Is%20the%20temperature%20at%205%20cm%20and%202%20m%20every%20ten%20minutes%20enough%2C%20or%20do%20you%20need%20the%20wind%20and%20the%20dew%20point%20too%3F%0A%0AAnswer%3A%20)

<details>
<summary><b>More questions</b></summary>

- **Do you have a box of electronics outdoors?** What really helps against condensation inside?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Do%20you%20have%20a%20box%20of%20electronics%20outdoors%3F&body=Do%20you%20have%20a%20box%20of%20electronics%20outdoors%3F%20What%20really%20helps%20against%20condensation%20inside%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Do%20you%20have%20a%20box%20of%20electronics%20outdoors%3F&body=Do%20you%20have%20a%20box%20of%20electronics%20outdoors%3F%20What%20really%20helps%20against%20condensation%20inside%3F%0A%0AAnswer%3A%20)
- **Do you run something outdoors on a small solar panel?** What fails first in winter: the
  battery in the frost, snow on the panel, or something else?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Do%20you%20run%20something%20outdoors%20on%20a%20small%20solar%20panel%3F&body=Do%20you%20run%20something%20outdoors%20on%20a%20small%20solar%20panel%3F%20What%20fails%20first%20in%20winter%3A%20the%20battery%20in%20the%20frost%2C%20snow%20on%20the%20panel%2C%20or%20something%20else%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Do%20you%20run%20something%20outdoors%20on%20a%20small%20solar%20panel%3F&body=Do%20you%20run%20something%20outdoors%20on%20a%20small%20solar%20panel%3F%20What%20fails%20first%20in%20winter%3A%20the%20battery%20in%20the%20frost%2C%20snow%20on%20the%20panel%2C%20or%20something%20else%3F%0A%0AAnswer%3A%20)
- **Do you have a long cable outdoors?** What has survived a lightning stroke nearby, and what has
  not?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Do%20you%20have%20a%20long%20cable%20outdoors%3F&body=Do%20you%20have%20a%20long%20cable%20outdoors%3F%20What%20has%20survived%20a%20lightning%20stroke%20nearby%2C%20and%20what%20has%20not%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Do%20you%20have%20a%20long%20cable%20outdoors%3F&body=Do%20you%20have%20a%20long%20cable%20outdoors%3F%20What%20has%20survived%20a%20lightning%20stroke%20nearby%2C%20and%20what%20has%20not%3F%0A%0AAnswer%3A%20)
- **Have you measured soil moisture for years?** What did the sensor in the ground die of?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Have%20you%20measured%20soil%20moisture%20for%20years%3F&body=Have%20you%20measured%20soil%20moisture%20for%20years%3F%20What%20did%20the%20sensor%20in%20the%20ground%20die%20of%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Have%20you%20measured%20soil%20moisture%20for%20years%3F&body=Have%20you%20measured%20soil%20moisture%20for%20years%3F%20What%20did%20the%20sensor%20in%20the%20ground%20die%20of%3F%0A%0AAnswer%3A%20)
- **Do you use data from other people's stations?** What must a station meet before you trust it?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Do%20you%20use%20data%20from%20other%20people%27s%20stations%3F&body=Do%20you%20use%20data%20from%20other%20people%27s%20stations%3F%20What%20must%20a%20station%20meet%20before%20you%20trust%20it%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Do%20you%20use%20data%20from%20other%20people%27s%20stations%3F&body=Do%20you%20use%20data%20from%20other%20people%27s%20stations%3F%20What%20must%20a%20station%20meet%20before%20you%20trust%20it%3F%0A%0AAnswer%3A%20)

</details>

## The parts

### The head, and what hangs off it

| | | MCU |
|---|---|---|
| **[Mayak](mayak/)** | the head — datalogger, uplink (the modem · Wi-Fi · BLE to the handset), the four trunk links every card hangs off; no bus ports of its own | ESP32-S31 |
| **[Kronos](kronos/)** | the timekeeper — TCXO disciplined to GNSS, the network clock at 2²² Hz, PPS and the second to every card on one M-LVDS ribbon | STM32H523 |
| **[Polaris](kronos/polaris/)** | Kronos's GNSS front, bought — a time-only receiver module and an active antenna on a carrier with one connector and two resistors; no processor. Fitted when the station has no Sputnik | — |
| **[Bifrost](bifrost/)** · **[Argus](bifrost/argus/)** | **one card, one firmware**: on Kronos's ribbon it is a Bifrost and formats 40 B NodBus spurs with the absolute second; off it, an Argus carrying four 16 B mini segments | STM32H523 |
| **[Hermes](hermes/)** | the BMS/MPPT converter — polls the pack and the panel on whatever bus they come with (485 Modbus RTU, TTL, I²C, CAN), hands the head one register block on I²C | STM32H523 |
| **[Galvani](galvani/)** | the transport layer — **eleven boards**, no populations: `G-I-N-025` (485, NodBus) · `G-I-M-005` (485, ModBus arm) · `G-O-10-10` (glass 10 Mb/s, 10 km) · `G-O-2-100` (glass 2 Mb/s, 1 m to 100 km) · `G-12-S` (isolated 12 V for a bought device) · `G-24-S` (the switched 24 V on Palatine's `PWR EXT`, for a load that is not a sensor — a pump) · `G-48-S` · `G-300-S` (the station's feed cells) · `G-48-U` · `G-300-U-6` · `G-300-U-40` (the unit end, 12 V out). Everything that leaves the enclosure crosses one | — |
| **[Daedalus](daedalus/)** | the station as a structure — mast, seat, vault, earthing, enclosure, cable routing; a build guide | — |
| **[Gaia](gaia/)** | the siting atlas — where stations go on the planet | — |
| **[Handset](mayak/handset/)** | the commissioning app — the phone at the open enclosure, over BLE | — |
| **[Mimir](mimir/)** (mini-Heimdall) | Mayak, Kronos, a Bifrost, an Argus, Palatine and Hermes on one PCB, each section as its document draws it, the ribbon taps and the crossed cables as traces; two NodBus ports, four mini segments, four arms, a spare MasterNOD, Ethernet and USB | ESP32-S31 + 5× STM32H523 |
| **[Proteus](proteus/)** | Mayak, Kronos, a Bifrost and Hermes on one small PCB, Polaris plugged in, an LTE-M modem on the backup cell, one copper NodBus run on the board, an isolated DC/DC brick at the input, Ethernet and USB-C — a whole station head in a 1-DIN slot | ESP32-S31 + 3× STM32H523 |
| **[Atlantis](atlantis/)** | the water build — the Galvani boards in their pressure build and a cable chosen for the environment; no unit of its own. Tier 1 (Pascal and Gauss a few hundred metres out) is built from the Galvani family; Tier 2 (a magnetometer 50–100 km out on 300 V) is **shelved** | — |

### The units — what it measures, and what it measures it with

**NodBus units** (40 B frame, 32 B payload, behind a Bifrost):

| | measures | the sensing part | MCU |
|---|---|---|---|
| **[Quake](quake/)** | ground motion and local events, plus tilt; one of its two builds the slow magnetic field, the other the faintest local quakes | two MEMS in both: the quiet `ADXL355`, and `SCH16T-K01` with ±8 g and a gyroscope. **The strip** — a narrow board in a tube in a drilled hole, beyond it an `RM3100` by population, on a small board of its own. **The plate** — three geophones and an `ADS127L14`, for quiet ground | STM32H523 |
| **[Tesla](tesla/)** | VLF sferics — lightning, the fast B-field, TGF timing; the same board is Pip and Steinmetz with their own programs | **three ferrite rods** at 120° on a frustum, a differential transimpedance front end, a 24-bit ΔΣ converter at 1.4 MSPS a rod (`ADS127L18`, two channels to a rod), and a Linux module that does the DSP | STM32H523 + `RK3506J` |
| **[Pip](tesla/pip/)** | the D-region — VLF/LF carrier levels (SID), and longwave time for a station without GNSS | **Tesla's board with its own program**; NodBus type 12. Held back by transmitter coverage, finished as a description | STM32H523 + `RK3506J` |
| **[Steinmetz](tesla/steinmetz/)** | line faults on power lines — arc, corona, partial discharge — from a vehicle at 80–100 km/h or a site | **Tesla's board with its own program**; NodBus type 13. In a vehicle it hangs on a Proteus in the cabin over one hybrid cable | STM32H523 + `RK3506J` |
| **[Jansky](jansky/)** | the longwave band, 5–512 kHz, all at once — lightning, arcs on power lines, up to 1024 carriers, time codes, open weather and warning texts | **Tesla's board with a stronger Linux module**, which does in one unit what Tesla, Pip and Steinmetz do one at a time | STM32H523 + `AM6254` |
| **[Marconi](marconi/)** | the E and F regions — the shortwave band, 0.5–30 MHz, all at once: up to 1024 stations, sounders, fading, direction, the whole spectrum once a second | two crossed loops of copper tube into direct sampling, `AD9251` at 2²⁶ a loop, and a Linux module | STM32H523 + `RK3576J` |
| **[Sputnik](sputnik/)** | the integrated ionosphere — Total Electron Content; and the station's time when fitted | `UM980` multi-band GNSS receiver; five node slots on one board | STM32H523 |
| **[Palatine](palatine/)** | the meteo base — air T/RH at 2 m and 5 cm above the grass, pressure, wind, solar radiation, UV, snow depth, rain, soil moisture and temperature, leaf wetness; and **[Chinook](palatine/chinook/)**, what the air is made of — bought air units on the same arms | **no sensor of its own** — four isolated ModBus arms, bought RS-485 probes specified by what they must meet, and the house MODs below | STM32H523 |
| **[Photon](quark/scintillation/photon/)** | γ / X-ray — count, energy sum, largest event, twelve energy bands, every frame, accumulated over the second | `Quark-Photon` board: CsI(Tl) cube + SiPM and a PIN diode as one measurement switched by energy, and a Linux module | STM32H523 + `RK3506J` |
| **[Positron](quark/scintillation/positron/)** | beta, both signs — and the two neutron counts of the same box | `Quark-Neutron/Positron` board: a 25 mm plastic scintillator block + SiPM; [`Neutron`](quark/scintillation/neutron/)'s `⁶LiF/ZnS(Ag)` screens read by a photomultiplier as its first channel — type 10 reserved for it; the same module | STM32H523 + `RK3506J` |
| **[Argus](bifrost/argus/)** | nothing — it carries four mini segments and tiles their 8 B records into its own | the card (above) | STM32H523 |

**NodBus mini units** (16 B frame, 8 B payload, behind an Argus):

| | measures | the sensing part | MCU |
|---|---|---|---|
| **[Gauss](gauss/)** | the slow geomagnetic field — the standalone form, when a station runs no Quake or one without the magnetometer | `RM3100` in a sealed tube, oil-filled in the sea build, the Barrel family's pipe | STM32H523 |
| **[Quark-Tubes](quark/tubes/)** | radiation by tubes — every tube channel counted on one board, counts only | `Quark-Tubes` board: the counting H523; the tube heads (Photon's GM tubes behind graded lead, Helion's He³/BF₃ tube, **Gadolin**'s Gd capture + GM tubes with **Rhodion**, Rh activation) carry no MCU and feed it pulses | STM32H523 |
| **[Pascal](pascal/)** | the water column above it — a tsunami gauge on the sea floor | a 30 bar piezoresistive depth gauge through the wall of an oil-filled tube | STM32H523 |

**ModBus house MODs** (on a Palatine arm, fed the arm's isolated 12 V, own `THVD1450` front):

| | measures | the sensing part | MCU |
|---|---|---|---|
| **[Pluvius](pluvius/)** | precipitation, weighed — grams in and grams drained | a 200 cm² catch into a vessel on a **30 kg load cell**, `ADS1235`, a counted 24 V peristaltic drain on Palatine's switched `EXT` body | STM32H523 |
| **[Ceres](ceres/)** | soil volumetric water content and the soil temperature at its depth, one unit per depth in a *patrona* | a comb reading through borosilicate glass, the board potted in a borosilicate bowl — built because no bought coating survives the dirt | STM32H523 |
| **[Sakura](ceres/sakura/)** | leaf wetness and the temperature at the plate | Ceres's board in the same bowl, hung in the canopy at 45°, glass to the sky | STM32H523 |
| **[Babel](babel/)** | any sensor not sold as RS-485 Modbus — converted at the sensor, so no foreign bus ever rides the station | I²C · SPI · UART · 1-Wire in, Modbus RTU out; up to four positions, each answering as its quantity's type | STM32H523 |

**Radiation, in two builds:** **[Quark](quark/)** is the radiation part, measuring the same
quantities two ways — **[Quark-Tubes](quark/tubes/)**, high voltage, every tube counted on one board
(Photon's GM tubes, **[Helion](quark/tubes/helion/)** and **[Gadolin](quark/tubes/gadolin/)** are
tube heads on it, not units of their own), and **[Quark-Scintillation](quark/scintillation/)**, low
voltage — Photon, Positron and its `Neutron` channel.

### Njord — the air part

**Midgard is the station on its cables and its glass; Njord is its air part** — slow units beyond a
cable's reach, on their own panel and cell, over LoRa at 868 MHz, a sample every ten minutes, to
Iris, to Huginn or over a LoRaWAN network ([`njord/`](njord/README.md)).

| | what it is | MCU |
|---|---|---|
| **[Iris](njord/iris/)** | the receiver at the station — on a Palatine arm, ModBus type 8, every field unit a multi-sensor behind its address | nRF54LM20A; two radios, Wi-Fi, Ethernet |
| **[Arke](njord/arke/)** | the large field unit — two ModBus arms of its own: bought sensors, Ceres, Sakura; its own 12 V pack and a GNSS | nRF54LM20A |
| **[Ratatoskr](njord/ratatoskr/)** | the small field unit — T/RH at 2 m and 5 cm, pressure, rain where Imber is fitted; one cell, a small glass panel | nRF54LM20A |
| **[Huginn](njord/huginn/)** | Iris's board in a plain box, where no station stands — out over Ethernet or Wi-Fi to any server | as Iris |

### What is bought

**The rule: a finished unit costs a few dollars more than the bare sensor inside it, and the sensing
element is the same part at every price — so nothing that can be bought is built.** The station's
own boards are the ones the market does not sell in a form that lasts: the head, the clock, the
card, the Galvani family, the units above. Everything else is a purchase, and it is specified by
what it must meet; where a document names a type, it is a recommendation a builder can start from,
never a requirement. What is bought, and what each must meet: [`PARTS.md`](PARTS.md).

## How it works

**Time comes from one place.** Kronos disciplines the network clock to GNSS and every node counts
*that*, never its own crystal. Remote units hang behind a card on point-to-point spurs, each spur
its own ranged timing domain; the delivered precision is **±1 µs** across the station.

**Three buses.** NodBus carries the full-size units behind a Bifrost card, 40 B frames in clocked
TDMA slots; NodBus mini the small clocked units behind an Argus, 16 B frames; ModBus every bought
sensor and the house MODs, polled on Palatine's four isolated arms. A unit's address is its
identity, one byte, never translated.

**Power.** The battery rail is the station's 12 V; a fed run leaves the enclosure at 48 V, or 300 V
where 48 does not carry the load that far, and the board at the far end converts it back to 12 V.
Copper to 500 m, glass beyond.

The buses, the addresses and the power in full: [`PRINCIPLE.md`](PRINCIPLE.md); the node core:
[`core/`](core/README.md).

## Why it matters

- **Seismic** — local ground motion and event detection; a dense grid is the basis of
  earthquake early-warning-style alerting.
- **Ionospheric TEC** — multi-frequency GNSS measures Total Electron Content directly: space
  weather, HF propagation, positioning correction, and the transients that shock the upper
  atmosphere.
- **Radiation & lightning** — cheap relative monitors: the statistics of many nodes, not one
  precise instrument.
- **Cross-coupling** — a big seismic event sends acoustic-gravity waves up into the ionosphere
  minutes later; running a Quake and a Sputnik at one site captures both ends.
- **Density is the instrument.** The satellites move and the air moves, so a network samples an
  evolving **4-D volume** rather than a set of static points — mesoscale spacing already resolves
  what a sparse net cannot.

## Why the elaborate node is the frugal one

The tempting "simple" station streams its raw signal out and lets a server think. It is a false
economy on the one budget that binds an unattended solar node: **power.** DSP at the edge costs a
few milliamps on a small processor, and a watt or two where a whole band is computed; the same band
sent raw is a hundred megabits a second and more and keeps the **radio** busy all day, and the radio
is the glutton. **So the complex node is the low-power node** — and power is not a battery-life
number, it is the price of the station, because consumption scales solar and storage linearly.

The same doctrine on the data: **store the change, not the raw** · **detection, not metrology** —
knowing *that* something happened is one threshold, absolute flux is where cost multiplies. **The
network is the instrument.** And because the edge already produces the finished per-station product,
joining an existing aggregator is a trivial insertion on their side, not a new pipeline.

## What it costs

> **Back-of-envelope, on purpose.** Order-of-magnitude figures meant to show a *ratio*. Station
> costs vary ±2×; the point survives the error bars by a wide margin.

**One rough model, parts only, and every other figure in the project is read against it:**

| what | about |
|---|---|
| the base — Mayak, Kronos, a card, Palatine, Hermes; the 8 kWh pack and the 690 W panel; the enclosure, the vault, the mast and the earthing; a bought weather set | **~$3–4 k**, half of it the pack, the panel and the structure |
| a unit with a Linux module — Tesla, Jansky, Marconi, a Quark-Scintillation board — with its Galvani pair and its cable | **~$0.5–0.8 k** each |
| an H523 unit — Quake, Gauss, Pascal, Pluvius — with its Galvani pair and its cable | **~$0.2–0.5 k** each |
| **a full station**, the base and five or six units | **~$6–9 k** |

| scope | stations | spacing | @ ~$4 k (base) … ~$8 k (full) | = of global military spend |
|---|---|---|---|---|
| one country (ČR) | 100 | ~28 km | ~$0.4–0.8 M | **~5–10 seconds** |
| Baltic–Adriatic corridor | 1 000 | ~28 km | ~$4–8 M | ~1–1.5 minutes |
| **all of Eurasia** | 65 535 | ~29 km | **~$0.26–0.52 B** | **~0.8–1.7 hours** |
| whole planet, mesoscale | ~178 000 | ~29 km | ~$0.7–1.4 B all-in | ~2.3–4.6 hours |

That Eurasia row is not a typo: 65 535 stations at mesoscale spacing blanket essentially the whole
landmass, putting **~2.7 million simultaneous rays** through the atmosphere at once. A planet-wide
civil geophysical instrument is **one large infrastructure project** — a metro line, a long bridge —
not a moonshot. *(Global military spending ≈ $2.7 T/year, SIPRI public figures. A yardstick, not a
political position.)*

**Not money, and not physics.** At continental scale the binding constraint is **cross-border
coordination**. NIC is architected to grow bottom-up: every station is autonomous, the network
assembles piece by piece, and you do not need permission from a continent to start with a hundred
stations in one.

## Where to find what

The pages are in English.

| page | what |
|---|---|
| **Start here** | |
| [`STATUS.md`](STATUS.md) | what is closed, what is open, what only a built board can tell |
| [`REQUIREMENTS.md`](REQUIREMENTS.md) | what a station must do, in ranges |
| [`PRINCIPLE.md`](PRINCIPLE.md) | how a station works: the time, the buses, the addresses, who is a NOD and who a MOD, the power |
| [`PARTS.md`](PARTS.md) | what the station builds, what it buys, and what each must meet; the processors and the thermometers |
| [`NAMES.md`](NAMES.md) | the names and where they come from |
| **The station** | |
| [`core/`](core/README.md) | the node core: the bus, the frame, the clock |
| [`core/COMMS.md`](core/COMMS.md) | what talks to what, over what: every link in one table |
| [`core/INTEROP.md`](core/INTEROP.md) | who takes the data, and in what format |
| [`core/archive/`](core/archive/MLF.md) | the archive: MLF, the container, and NRC, the codec |
| [`core/archive/EXPORTERS.md`](core/archive/EXPORTERS.md) | the exporters: every format the world takes, written from the archive |
| **The build** | |
| [`daedalus/`](daedalus/README.md) | the station as a structure: mast, seat, vault, earthing, enclosure, cable routing |
| [`gaia/`](gaia/README.md) | where stations go on the planet |
| [`schematics/`](schematics/README.md) | the drawings to come, one folder a board |
| **Behind it** | |
| [`WHY.md`](WHY.md) | what was considered and set aside, part by part |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | how a change comes in, and what helps most |

Every part's folder holds its `README.md` and, as it needs, `HARDWARE.md`, `FIRMWARE.md`,
`CONSTRUCTION.md` and `WHY.md`. **There is no schematic yet — the description is the schematic.** A
concept this size moves in the documents, not in EDA: every board's `HARDWARE.md` carries its parts,
values, pins and the arithmetic behind them. Schematics belong to the step from concept to build,
and [`schematics/`](schematics/) is waiting for them. Whoever draws the first board starts from a
finished description, not a blank page — and if that is you, the folder is yours. There is no
station-wide numbering; a board is found under its project by its name.

### Code

**The firmware's portable layer is written; the boards' own layer is not.** A unit's firmware is
described in its `FIRMWARE.md` — boot, states, the bus, time, registers, faults. What sits above the
pins — the bytes, the stream, a card's data path, the archive, and **the head's whole portable
layer**: its ingest, the uplink with its windows and live packet, the two cards in a circle, the
mirror, the ModBus tunnel, the modem's values frame, the handset's GATT side, the power and the
console — is portable C, unit-tested on a PC and built for the H523's Cortex-M33 and the head's
RISC-V; what touches pins, timers and DMA is written once a board's `HARDWARE.md` has settled: the
board first, that layer second.

| | |
|---|---|
| the protocol's core | [`core/proto/`](core/proto/) — the frames, the addresses, CONTROL and the roster; `LOAD`, the stream and the trial boot; a card's data path; the head's ingest, uplink, live packet, its two cards, the mirror, the ModBus tunnel, the modem's values frame, the handset's GATT side, the power and the console — C99, `make check`, `make cross` |
| the archive's reference library | [`core/archive/ref/`](core/archive/ref/) — MLF and NRC, the recording and send rules, the uplink session, in Python and in C writing the same bytes (`core/archive/ref/tests/test_c.py`), NRC measured on open recordings |
| the exporters | [`core/archive/export/`](core/archive/export/) — Heimdall's glue to NIC-SDK's miniSEED + StationXML and IAGA-2002; CSV and SQL; read from the archive after the fact |
| the calculations behind the documents | [`gaia/tools/`](gaia/tools/) the siting maps · [`gauss/models/`](gauss/models/) the shallow-water siting model · [`tesla/design/`](tesla/design/) the rod worksheet, its field solve and the chain's clip and floor · [`njord/calc/`](njord/calc/) Njord's power and reach · [`quark/tubes/calc/`](quark/tubes/calc/) a GM tube's pulse at its transistor · [`quark/scintillation/photon/calc/`](quark/scintillation/photon/calc/) a scintillator's charge stages and their energy scale |

### The tree

Every project is a folder, and a part that belongs to another sits in a subfolder of it. The
right-hand column is the bus and the type.

```
NIC-Heimdall/
├── mayak/              Mayak — the head: datalogger and uplink           NodBus 1
│   └── handset/        Handset — the commissioning app, over BLE
├── kronos/             Kronos — the clock
│   └── polaris/        Polaris — Kronos's GNSS front, bought
├── hermes/             Hermes — the BMS/MPPT converter
├── bifrost/            Bifrost — the card, NodBus master                 NodBus 2
│   └── argus/          Argus — the same card, NodBus mini master         NodBus 3
├── galvani/            Galvani — the eleven transport boards
├── mimir/              Mimir — mini-Heimdall, the station on one board
├── proteus/            Proteus — the smallest whole station head
├── quake/              Quake — seismograph                               NodBus 5
├── tesla/              Tesla — lightning and sferics                     NodBus 7
│   ├── pip/            Pip — longwave carriers: SID and time             NodBus 12
│   └── steinmetz/      Steinmetz — line faults on power lines            NodBus 13
├── jansky/             Jansky — longwave, all of it at once              NodBus 14
├── marconi/            Marconi — shortwave: the ionosphere               NodBus 4
├── sputnik/            Sputnik — GNSS TEC, and the station's time        NodBus 8
├── palatine/           Palatine — the meteo base, ModBus master          NodBus 6
│   └── chinook/        Chinook — air quality, bought units
├── quark/              Quark — the radiation part
│   ├── tubes/          Quark-Tubes — high voltage                        mini 2
│   │   ├── helion/     Helion — He³ / BF₃ neutron head
│   │   └── gadolin/    Gadolin — Gd neutron head, with Rhodion
│   └── scintillation/  Quark-Scintillation — low voltage
│       ├── photon/     Photon — γ / X-ray                                NodBus 9
│       ├── positron/   Positron — beta                                   NodBus 11
│       └── neutron/    Neutron — the photomultiplier channel             type 10 reserved
├── gauss/              Gauss — the magnetometer sonde                    mini 1
├── pascal/             Pascal — the pressure sonde, tsunami              mini 3
├── pluvius/            Pluvius — the weighing rain gauge                 ModBus 5
├── ceres/              Ceres — soil moisture                             ModBus 6
│   └── sakura/         Sakura — leaf wetness                             ModBus 7
├── babel/              Babel — any sensor → Modbus                       ModBus 4 bare
├── njord/              Njord — the air part, LoRa at 868 MHz
│   ├── iris/           Iris — the receiver at the station                ModBus 8
│   ├── arke/           Arke — the large field unit, two ModBus arms
│   ├── ratatoskr/      Ratatoskr — the small field unit
│   └── huginn/         Huginn — the gateway to the internet
├── atlantis/           Atlantis — the water build
├── daedalus/           Daedalus — the station as a structure
├── gaia/               Gaia — the siting atlas
├── schematics/         the drawings to come, one folder a board
└── core/               the node core — bus, frame, clock, archive
```

## Open

What is closed, what is open and what only a built board can tell is in [`STATUS.md`](STATUS.md). A
concept this size will contain mistakes, and consistency between pages is not correctness: found
one, check it against the record and fix the record ([`CONTRIBUTING.md`](CONTRIBUTING.md)).

The software under the MIT licence, see [LICENSE](LICENSE); the hardware design, the pages and the
pictures, under the CERN-OHL-P v2, see [LICENSE-HW](LICENSE-HW).

## Acknowledgements

To the AI assistant Claude (Anthropic), for its great help with this project.

Vive la résistance ! ✊
