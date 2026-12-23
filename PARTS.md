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
| air temperature + humidity | 2 — at 2 m in a shield, at 5 cm above the grass without one | ≤ ±0.3 °C, ≤ ±2 % RH, stainless IP6x probe, in a radiation shield |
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
| battery | the enclosure | LiFePO4, 2P4S of 314 Ah, 8.0 kWh — the ceiling; charged between 20 and 80 %, ~5 days of the full load — the station does not save power |
| BMS and MPPT | behind Hermes | any pair that speaks 485 Modbus RTU, TTL, I²C or CAN; the BMS must switch itself back on when the pack recharges |
| solar panel | the mast | sized by the site (`gaia/`) |
| data cable | every fed run | outdoor UTP Cat 6, all four pairs: data TX · clock · ground · data RX — full duplex |
| power cable | every fed run | 2-core, 2× 1.5 or 2.5 mm², 300/500 V class, on its own on land — a hybrid cable the option, the data cable's own jacket under water |
| optical modules | `G-O-10-10` · `G-O-2-100` | the 10 Mb/s DC-coupled class to 10 km; `OPT2-55A03STR` (1550 nm, 1 m to 100 km) on the 2 Mb/s board |
| transformers | the Galvani feed cells | six catalogue windings — `750310988` · `750311607` · `750310349` · `11328-T078` · `11338-T195` · `750311592` |
| enclosure, mast, earthing | Daedalus | `daedalus/CONSTRUCTION.md` |
| the internet gateway | Huginn | Iris's board in a plain box: Fanstel's `WM02C20C` with Wi-Fi, two SX1262 at 868 MHz, Ethernet, on 5 V USB or 12 V (`njord/huginn/`) |
| Njord's cells, packs and panels | Ratatoskr, Arke | open — what they must meet is in `njord/` |

## The processors

**MCUs, and there are three in Midgard**; Njord's units carry the one more, Nordic's `nRF54LM20A`
(below). `ESP32-S31` at the head · `STM32H523` (LQFP100, the one footprint in Midgard)
on nodes, Kronos, the card and every slave module · `STM32H7A3IIT6` (LQFP176) on the DSP
tier — Tesla/Pip and the two scintillation boards. **The three H7A3 boards share one digital
half**: the same LQFP176, the `APS25608N-OBR-BD` position on OCTOSPI1 port 2 on the same eleven pins
(fitted where the image wants it — Tesla for the classifier, Photon for the burst
records, Positron open), the same Galvani output. What differs is the analogue front and the
converter's data path — the `ADS127L14`'s frame-sync port on SAI on Tesla/Pip, a parallel port on
PSSI on the other two.

**Two bought modules under Linux compute beside an H523** where a whole band is taken at once:
MYIR's `MYC-YM6252` with TI's `AM6252` on Jansky, `MYC-LR3576J` with Rockchip's `RK3576J` on
Marconi (`jansky/HARDWARE.md`, `marconi/HARDWARE.md`).

### MCU assignment — right-sized

**Two MCU tiers below the head** (the head itself is the ESP32-S31): the **H523** — every node,
card and slave module — and the **H7A3** DSP tier — Tesla and the two
scintillation boards (Photon and Positron). **The H523 is the slave tier too**: the
capacitive sensors read on a synchronous-detector front that wants a timer at 2²⁷ Hz and two
differential ADCs (`ceres/HARDWARE.md`), the ranging return wants a fast timer on every unit
(`bifrost/HARDWARE.md`, *Ranging*), and one part number across the station is one firmware base
and one set of tooling (`core/WHY.md`, *A slave-class MCU*).

- **STM32H523 — the station nodes** (need RAM/buffers/compute; have **CORDIC + FMAC**):
  - **Palatine** — buffer memory for the meteo node and the ModBus master for the bought sensors.
    Radiation is not its job — **Quark-Tubes** counts the detector heads (its own row below).
  - **Quake** — seismic recomputations (filtering / STA-LTA / baseline).
  - **Sputnik** — memory to buffer the GNSS epoch across frames.
  - **Jansky and Marconi** — the network's time, the converter's clock, the bus; the module
    computes.
  - **Argus** — six serial ports in the job, which forces the bigger body whichever part is
    chosen; the H523 is that body and is the MCU every other node already runs (its row below).
- **STM32H523 — the sensor modules too, in LQFP100, the house footprint on every H523 in Midgard
  (`core/HARDWARE.md`); LQFP100 for the H523 and LQFP176 for the H7A3.** **Njord is the exception,
  and the one:** all its units carry Nordic's **`nRF54LM20A`** in Fanstel's modules — `WM02C20C`
  with Wi-Fi on Iris and Huginn, `BM20C` on Arke and Ratatoskr — because a unit on one cell sleeps
  with its RAM at 4.3 µA where the H523's Stop draws 150–270 µA (`njord/iris/WHY.md`). One part
  covers the whole slave job, and the same one covers the nodes:
  - **Pluvius** — ADS1235 over **SPI** + Modbus over **UART** + drain logic.
  - **Sakura** — leaf wetness: the synchronous-detector capacitive front on the timer, the FDA and
    the two ADCs (`ceres/HARDWARE.md`, the same electronics) + Modbus.
  - **Ceres** — soil moisture, the same front, its own electrode + Modbus.
  - **Pascal** — the `Bar30XT` pressure gauge + a thermometer and nothing else.
  - **Hermes** — two faces: I²C slave to the Mayak, Modbus master to the BMS and the MPPT.
  - **Babel** — the protocol converter, one slave per fitted position.
  - **Argus** — six serial ports in the job forced the bigger body before the tier merged;
    now it is simply the house part. Argus's work is unchanged: it relays values that arrive a
    sample a minute.
  - **Gauss** — RM3100 over **SPI**, the thermometers on I²C and the ADC, and one serial port, the
    mini link behind an Argus. The pod does no analysis — a temperature correction and a baseline
    subtraction — and the one non-trivial thing on it, the grid interpolation, costs ~1 % of the
    core. The H523 is there for the family, not for the arithmetic.
- **No MCU — passive tube heads:** the tube builds of **Photon / Helion** are tube + HV +
  pulse-shaping boards. Their pulse outputs go to **Quark-Tubes**, on the same assembly, and land on
  its **hardware timer inputs** — counted without the core noticing. They are **not** in the MCU
  question at all.
- **Own H523 — Quark-Tubes, the HV-tube counting unit (mini-NOD, NodBus mini type 2):** it counts
  every tube and answers on an Argus segment, where the clock arrives with the bus. **The two jobs
  split by hardware:** the **13 Gadolin/Rhodion tubes take EXTI**, because merging them means
  comparing arrival times so that one particle lit across several tubes counts once; **everything
  else takes a timer input**. **A slave-class part would be too slow** for the burst counting. The
  tubes ride Quark-Tubes' four published channels — **beta · soft γ · hard γ · neutron**
  (`quark/tubes/BUS.md` owns the layout).
- **Own H7A3 — TWO scintillation boards**, and the `AD9251-80` on the PSSI is what asks for the part
  on both: **`Quark-Photon`** (SiPM + PIN, sampled simultaneously, guard ring populated) and
  **`Quark-Neutron/Positron`** (one SiPM channel and the photomultiplier's, one front end copied,
  **no `LTC6268` and no guard ring**). `quark/scintillation/photon/HARDWARE.md` owns the board
  layer. **`Quark` alone is the radiation part and its folder — never a unit and never a board**:
  the tube counter is `Quark-Tubes`, NodBus mini type 2, and the scintillation side is
  `Quark-Scintillation`.
- **Tesla — one board, and its MCU is the STM32H7A3IIT6** (the DSP tier — Tesla and the two
  scintillation boards): the sferic receiver (3 ferrite rods + THS4551 + **ADS127L14**) and the
  **H7A3** that runs its DSP are a **single PCB** in one box on the antenna frame. There is no
  inter-board link and no connector but the Galvani socket, so the fastest signals in the unit stay
  on inner layers instead of crossing a cable under the antenna. The NodBus (RS-485 + clock) runs up
  to the enclosure → the node is **bus-powered and network-synced like any other**, no separate bus
  or sync glue. (Separation is by layout — the digital corner behind a ground moat, the Galvani
  socket at the opposite edge from the front-ends.)

**The H523 covers the slave tier as it covers the nodes** — one part, one firmware base; a slave
uses a corner of it.

## Temperature sensors — station-wide

The station carries a **pool** of temperature sensors — above-ground and **buried** (e.g. the
**SHT45**, ±0.1 °C, picked as the cheapest *clean* temp source that isn't bundled with extras;
buried units sit at the soil depths). Internally the station holds **~3× more sensor values than it
reports** externally, so temperatures are **selected from the pool** as needed, not duplicated.

**Rule — add a local temperature sensor to a board only when the module needs it *locally* for its
own internal compensation / power-up calibration to output a clean value** (a proper
self-calibrating MOD; re-calibrating it externally would make it "botched", not clean). **Otherwise
take temperature from the pool** — don't add a redundant sensor.

- **Two thermometer parts across the station, and where the sensor sits decides which.** On a board,
  or on a wall the board touches, a **digital part on I²C — `TMP117` or `STS35`, two makers, one
  fitted** (TMP117: ±0.1 °C max over −20…+50 °C, ±0.15 to +70, 16 bit, 3.5 µA at 1 Hz, WSON 2×2;
  STS35: ±0.1 °C typical over 20…60 °C, 0.01 °C, −40…+125 °C, DFN-8; addresses 0x48 and 0x4A, so one
  driver tells them apart) — Quake's and Gauss's wall, Kronos's TCXO, Pascal's tube wall, Pluvius's
  cell — and Ceres's and Sakura's plate, on the board under the glass, because there the temperature
  is a product and the front end is off while it is read. **Inside a sensing volume, or at the end
  of a lead that only corrects, an NTC on the board's ADC** — 10 kΩ, 1 %, ratiometric against the
  ADC's own reference so the reference cancels, the divider switched from a GPIO for the conversion
  only: Tesla's rods, between Gauss's and Quake's coils, in Pluvius's vessel, **on `Quark-Tubes` and
  its four heads, five of one kind** — a board that spends its pins on inputs and whose temperature
  only corrects (`quark/tubes/HARDWARE.md`) — **and on every H7A3 measuring board: Photon's crystal,
  SiPM and PIN, Positron's block and photomultiplier base, Tesla's rods**, where
  nothing asks for a digital part's 0.1 °C and a resistor puts no bus edge beside a front end
  (`quark/WHY.md`). Two order codes: `NCP18XH103F03RB` on a board, `NXFT15XH103FA2B` at the end of a
  lead; 3 kΩ + 100 nF at the ADC pin. It is 0.3–0.5 °C absolute uncalibrated and 0.1 °C after one
  point, which every correction in the station is content with, and it puts no current pulse and no
  bus edge where a sensor would hear it — a 1-Wire part's 1.5 mA conversion is tens of nT between a
  magnetometer's coils. **No `DS18B20` anywhere** (`core/WHY.md`). Neither is a bought unit's job.
- **Sakura** (leaf wetness) — **a `TMP117`/`STS35` beside the plate**: the compensation and the
  input calibration of the wetness read, and the temperature at the plate reported beside it on
  `0x0001` — one unit, two values.
- **Ceres** (soil moisture) — **a `TMP117`/`STS35` beside the electrode, same reason as Sakura**
  (the capacitive read needs temperature compensation at the probe — water permittivity is
  temperature-dependent), and **Ceres is the soil thermometer of its depth**: the temperature
  rides `0x0001` beside the moisture, one unit, one address, the shape a bought T/RH pod has —
  always fitted, always reported; no bought soil thermometer in the base, and a thermometer at
  another depth or height is the site's own bought unit on an arm (`ceres/README.md`).
- **Ratatoskr** (`njord/ratatoskr/`) — **an `SHT45` on each probe**: the air's temperature and
  humidity are its product, as a bought T/RH pod's are, not a correction; no other thermometer on
  the unit.
- **Gadolin** — **none**: Geiger-plateau counting is temperature-stable; classic dosimeters omit
  it, correctly.
- **Photon's GM tubes and Helion** — **one NTC on each head's board**, K1 · K2 · K3 on the GM
  shaper boards and K4 on the He³ preamplifier, read on `Quark-Tubes` and applied there per channel,
  never transmitted (`quark/tubes/HARDWARE.md`). Helion's pulse-height discrimination (the 764 keV
  peak against gamma) feels a gain drift even in a sealed tube, and the correction is digital.
- **Modbus environmental sensors** (pressure / humidity / VOC) — **none extra**: temperature is
  built into the sensor IC and self-calibrated, so Modbus already delivers a clean value.
