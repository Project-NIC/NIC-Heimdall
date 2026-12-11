<div align="center">

# The parts

**What the station builds, what it buys, and what each must meet.**

↑ [NIC-Heimdall](README.md)

</div>

---

**Part numbers on our own boards are worked reference points, not a mandate.** The documents fix the
topology and the target values; the exact vendor part is whoever builds it's choice. **Bought
sensors are never named by type at all** — a named part is the one a builder in another country
cannot get. Every bought unit is specified by what it must meet (below).

## The rule

**The rule: a finished unit costs a few dollars more than the bare sensor inside it, and the sensing
element is the same part at every price — so nothing that can be bought is built.** The station's
own boards are the ones the market does not sell in a form that lasts: the head, the clock, the
card, the Galvani family, the units above. Everything else is a purchase, and it is specified by
what it must meet; where a document names a type, it is a recommendation a builder can start from,
never a requirement.

## What is bought

**Bought sensors — on Palatine's ModBus arms** (`palatine/SENSORS.md`). All of them **RS-485
Modbus RTU, 9 600 or 19 200 8N1, powered from the arm's 12 V (10–30 V input), rated to −40 °C**,
in one housing with a cable:

| quantity | qty | what the unit must meet |
|---|---|---|
| air temperature + humidity | 2 — at 2 m in a shield, at 5 cm above the grass without one | ≤ ±0,3 °C, ≤ ±2 % RH, stainless IP6x probe, in a radiation shield |
| soil temperature | the Ceres depths | **Ceres reports it**, always — the second value of every Ceres; a thermometer at any other depth or height is the site's own bought RS-485 unit on an arm, not the base |
| pressure | 1 | absolute 300–1100 hPa, ≤ ±1 hPa; on an arm like everything else |
| wind | 1 | speed + direction; mechanical or ultrasonic by climate |
| solar radiation | 1 | pyranometer 0–2000 W/m² |
| UV | 1 | UV index, 290–390 nm; UVA + UVB in W/m² where the unit gives them; no UVC |
| snow depth | 1 | 80 GHz FMCW radar level sensor, ≤ 3° beam, ±1 mm, blanking under ~10 cm, IP67, solids-rated, −40 °C standard |
| soil moisture | 2, two depths | **Ceres is the house build** — the moisture and the soil temperature from one unit; a bought capacitive RS-485 probe only where nobody builds it |
| air quality (optional) | as wanted | none in the base — a site fits by setting (forest CO at fire level, city PM/NO₂/O₃, industry its own gas), every one a finished RTU unit and a consumable (`palatine/chinook/`) |

**Bought parts elsewhere in the station:**

| what | where | what it must meet |
|---|---|---|
| GNSS receiver, time-only | Polaris, on Kronos's socket | a bought u-blox NEO-M8N, the one typed kind, with an active antenna on the mast; typed, never detected, and configured by Kronos at every boot |
| GNSS receiver, TEC + time | Sputnik | `UM980`, multi-band |
| battery | the enclosure | LiFePO4, 2P4S of 314 Ah, 8,0 kWh — the ceiling; charged between 20 and 80 %, ~5 days of the full load — the station does not save power |
| BMS and MPPT | behind Hermes | any pair that speaks 485 Modbus RTU, TTL, I²C or CAN; the BMS must switch itself back on when the pack recharges |
| solar panel | the mast | sized by the site (`gaia/`) |
| data cable | every fed run | outdoor UTP Cat 6, all four pairs: data TX · clock · ground · data RX — full duplex |
| power cable | every fed run | 2-core, 2× 1,5 or 2,5 mm², 300/500 V class, on its own on land — a hybrid cable the option, the data cable's own jacket under water |
| optical modules | `G-O-10-10` · `G-O-2-100` | the 10 Mb/s DC-coupled class to 10 km; `OPT2-55A03STR` (1550 nm, 1 m to 100 km) on the 2 Mb/s board |
| transformers | the Galvani feed cells | six catalogue windings — `750310988` · `750311607` · `750310349` · `11328-T078` · `11338-T195` · `750311592` |
| enclosure, mast, earthing | Daedalus | `daedalus/CONSTRUCTION.md` |
| the internet gateway | Huginn | an ESP32-S3 with an SX1262 at 868 MHz and Wi-Fi, on 5 V USB (`njord/huginn/`) |
| Njord's cells, packs and panels | Ratatoskr, Arke | open — what they must meet is in `njord/` |

## The processors

**MCUs, and there are three in Midgard** — Njord's Ratatoskr the one more, an STM32U535
(`NAMES.md`). `ESP32-S31` at the head · `STM32H523` (LQFP100, the one footprint in Midgard; Njord's
in LQFP48) on nodes, Kronos, the card and every slave module · `STM32H7A3IIT6` (LQFP176) on the DSP
tier — Tesla/Pip, Marconi and the two scintillation boards. **The four H7A3 boards share one digital
half**: the same LQFP176, the `APS25608N-OBR-BD` position on OCTOSPI1 port 2 on the same eleven pins
(fitted where the image wants it — Marconi always, Tesla for the classifier, Photon for the burst
records, Positron open), the same Galvani output. What differs is the analogue front and the
converter's data path — the `ADS127L14`'s frame-sync port on SAI on Tesla/Pip, a parallel port on
PSSI on the other three.
