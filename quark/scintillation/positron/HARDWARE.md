<div align="center">

# Positron: the block and the SiPM, and the board they land on

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Positron](README.md) · [NIC-Heimdall](../../../README.md)

</div>

---

**Positron is one quantity — beta, both signs — and one build, on the low-voltage board.** It needs
no high voltage, the −1200 V on its board are the photomultiplier's; on a station that runs tubes
the beta is the bare K1 tube against the β-stopped K2, 0.5–1 m over the plate, and the plate is in
every build (`../../tubes/HEADS.md`).

| part | what it is | lands on |
|---|---|---|
| **low voltage** | 25 mm plastic block + SiPM on the face | **`Quark-Neutron/Positron`** |

---

## One SiPM channel on `Quark-Neutron/Positron`

**A 25 × 25 × 25 mm plastic block — `EJ-240`, the SLOW plastic** — PTFE-wrapped, with the **SiPM
directly on the face opposite the window** and into **`THS4551`** alone — the anode on the
amplifier's inverting input, which its one feedback path holds as the virtual ground a SiPM requires
(`../photon/HARDWARE.md`, *The charge stage*). **There is no wavelength-shifting fibre**: a fibre
exists to collect from a thin tile's edge, and a 25 mm face takes a 6 × 6 mm SiPM directly. The
block's own 430 nm therefore reaches the SiPM's PDE peak with no shift to green to pay for.

**`EJ-240` and not the fast `EJ-200`, and the reason is cell saturation** (`WHY.md`). 6 300
photons/MeV, **decay constant 285 ns**, rise 19.5 ns, −60…+60 °C with the light output flat from
−60 to +20 °C and 95 % of it at +60 °C. A fast plastic hands the SiPM all its light inside one
microcell recovery, so the cell count is a hard limit; 285 ns spreads it, the cells recycle, and
**Rh-106 — the hardest release beta at 3 541 keV — falls from 28.5 % of the cells to 3.4 %**.

**Thickness is what makes this a spectrometer instead of a counter.** Plastic is 1.023 g/cm³, so
25 mm is **2.56 g/cm²**, and the electron ranges decide everything:

| | range | in 25 mm |
|---|---|---|
| Sr-90, 0.546 MeV | 0.18 g/cm² — 1.8 mm | contained |
| Kr-85, 0.687 MeV | 0.25 g/cm² — 2.5 mm | contained |
| **Y-90, 2.28 MeV** — the hardest beta this unit is built for | **1.1 g/cm² — 10.7 mm** | **contained** |
| full containment holds to | ~2.5 g/cm² | **~5 MeV** |

**A relativistic electron is minimum-ionising, ~2 MeV per g/cm²**, so anything that does *not* stop
leaves the same deposit whatever its energy — which is what a thin tile does to every beta above
its containment limit. This block has no such limit inside the band that matters.

**The cosmic muon is the veto, and 25 mm is what separates it.** A minimum-ionising particle
crossing 2.56 g/cm² leaves **~5.1 MeV**, cleanly a factor of two above Y-90's 2.28 MeV endpoint, so
it stands clear of the beta band. **It is inside the channel's range**, which ends at 7.1 MeV (`Cf`,
below): a muon is counted in the top band, and nothing a beta does lands there, the
hardest of them, Rh-106, ending at 3.54 MeV. Its energy scales nothing — the
channel's ruler is the one-cell step. On a fast plastic that deposit sat near 41 % cell occupancy,
past the ~30 % where the response begins to bend; on `EJ-240` it is near **5 %**, and a fully
contained **Y-90** beta near **2 %** (`WHY.md`, `../photon/SCINTILLATION.md`), so the whole beta
band is linear.

**What the thickness costs, and it is the only cost: gamma.** At 662 keV a 2.56 g/cm² block
interacts with **19.8 %** of the photons that cross it, and in low-Z plastic almost all of it is
Compton, a smeared continuum with no lines, lying right across the beta band. **It is subtracted and
not vetoed**: `Quark-Photon` looks down at the same 1 m × 1 m plate from the same height on the same
clock, so the gamma rate and its spectrum are measured beside this channel, second by second, and
taken off statistically. That is a handle a standalone beta counter does not have, and it is why the
thickness is affordable here and would not be elsewhere.

**The charge stage's tail is this board's own, set by `Rf · Cf` for the block and not inherited
from the gamma head** — this board has no PIN and no crystal, and `EJ-240` gives its light in
285 ns (`WHY.md`).

**The two ends are set by different things and are two independent knobs**: the **rise** by the
light collection plus whatever RC is added deliberately, the **tail** by `Rf · Cf`. What couples
them is the **ballistic deficit** — a **peak** under-reads the charge unless the tail outlasts the
collection:

| `τ_tail / τ_rise` | ballistic deficit |
|---|---|
| **10** | under 1 % — the safe choice |
| **5** | 2–3 %, calibrated out |
| under 3 | amplitude stops meaning energy |

**This channel is read by its area and not by its peak**, so the deficit costs it no charge, and
600 ns, twice the light's 285, is enough: what the ratio of two takes is half of the peak, and with
it the range and the threshold below are reckoned.

**`τ` everywhere below is a decay constant, not a duration.** At `1τ` an exponential is still at
37 % and has delivered 63 % of its charge; where a length is meant, this document says *to 95 %*
and gives the number. Both the amplifier's 600 ns and the scintillator's 285 ns are constants of
that kind.

| | value | |
|---|---|---|
| **`Cf`** | **3 nF** — 2× 1.5 nF C0G, with 15 Ω in series | the ruler — one microcell a step of **2.44 LSB**; the range — the slow light's peak is 0.49 of the full step, so it ends at **7.1 MeV**, with the muon's 5.1 MeV at 72 % of it and Rh-106's 3 541 keV at half |
| **`Rf`** | **200 Ω** | `τ = Rf·Cf` = **600 ns** |
| at the node, to ground | **4.7 Ω + 10 nF** C0G | the loop's margin (`../photon/HARDWARE.md`, *The charge stage*) |
| **window, events** | **61 samples after the crossing**, 1.4 µs | the optimum of `signal/√T` against this pulse, flat to 2 % from 1.25 to 1.9 µs |

**`Cf` is set by the ruler and `Rf` is the tail — two knobs, both set here.** The one-cell step
`2Q/Cf` must stand clear of the channel's noise, 1.9 LSB, for the dark stream's cumulants to
be read (`../photon/SCINTILLATION.md`, *The calibration chain*); 3 nF puts it at 2.44 LSB and
the ruler at 2 % a second at room temperature, ~2 % at −40 °C on the long running mean. The ruler
has no window: it is a statistic of
the stream and resolves no cell. The range follows from the light: ~960 cells an MeV, `EJ-240`'s
285 ns and a cell's own 95 ns ahead of the 600 ns tail
([`../photon/calc/charge_stage.py`](../photon/calc/charge_stage.py)).

**`THRESH` is set for `EJ-240`'s slow light.** The light arrives over 285 ns, so the same charge
makes a pulse whose **peak is 30 % lower** than a fast plastic's; the area is untouched, convolution
preserves it, but the trigger fires on amplitude and a threshold set for a fast plastic would count
from 1.4 times the energy.

**No pulse shape is read on this channel**: `EJ-240` carries no discriminating slow component and
the energy is the area of the digitised pulse, so nothing asks for a tail shorter than the light
(`WHY.md`).

**Low Z is kept, and it is not only about gamma.** Electrons backscatter off a surface in
proportion to Z — about 5 % off plastic against 40–50 % off a high-Z scintillator — so a crystal
would throw away half the betas before measuring any of them. Plastic thick is right; a crystal of
any thickness is not (`WHY.md`).

**It shares its board with the `Neutron` channel, on one topology with its own feedback values.**
The photomultiplier's anode and the block's SiPM both put a charge into an inverting input, and the
quantity is a scale factor in firmware; both channels are charge stages — the block's read for its
area, the screens' for each rise's peak (*`Quark-Neutron/Positron`*, below). **One box carries both
and answers as ONE NOD** — `Positron`, type 11, with `Neutron`'s two counts, thermal and epithermal,
in bytes 8–11 of the record (`../photon/BUS.md`): the screens and the peak sort give counts and no
energy, so four bytes are the whole channel. **Type 10 is reserved for `Neutron`.**

**No `LTC6268` and no guard ring on this board.** There is no PIN here, and one cell of the block's
SiPM alone is 2.8 million electrons, which swallows surface leakage whole
(*`Quark-Neutron/Positron`*, below).

**The head looks down at the 1 m × 1 m plastic deposition plate**, window down, 0.5–1 m above it.
The window budget (≤ 30 mg/cm²) and the isotope reach are `../photon/SCINTILLATION.md`'s.

## The entrance window — two builds, and the trade is service life, not physics

Beta range in a low-Z material is set by **areal density alone**, which is why a window is
specified in mg/cm² and never in µm. Aluminium is 2.70 g/cm³; a dried conformal coat is 1.0–1.2
g/cm³, and it is specified by its mass per area too.

| window | mg/cm² | betas cut below |
|---|---|---|
| aluminised Mylar | **0.8** | 22 keV |
| **50 µm aluminium** | **13.5** | 100 keV |
| 50 µm Al + coat 2 mg/cm² | **15.5** | 108 keV |
| 50 µm Al + coat 5 mg/cm² | **18.5** | 121 keV |
| 50 µm Al + coat 11 mg/cm² | **24.5** | 143 keV |

**Every build meets the ≤ 30 mg/cm² budget**, so the choice is service life. The Mylar reaches down
to 22 keV and is a **consumable**; the coated aluminium loses the band below ~150 keV and is
likely permanent. Nothing this instrument measures lives down there — Cs-137's 514 keV beta ranges
169 mg/cm², K-40's 1.31 MeV 576, Bi-214's 3.27 MeV 1614, all of them straight through. Only C-14
falls off (156 keV endpoint, 28 mg/cm², and its continuous spectrum averages a third of that), and
tritium was never in reach. **For an unattended outdoor head, take the robust window.**

50 µm settles light-tightness in the same part: aluminium foil below ~10 µm has pinholes and 50 µm
does not, so no second layer is needed.

### The coat — a class and a set of properties, not a product

**No product is named, because the station is built where it stands** and a coat bought in one
country is not sold in the next. The coat is any conformal coating of the classes below, in the
international class letters of IPC-CC-830 and IEC 61086, that meets every line of the table; the
builder takes what the local market carries and checks it against the table.

| class | | |
|---|---|---|
| **SR**, silicone | **the first choice** | the widest temperature range, elastic far below −40 °C, UV-stable |
| **UR**, polyurethane — **aliphatic only** | accepted | tough and flexible; an aromatic polyurethane yellows and chalks in sunlight and is not accepted |
| **AR**, acrylic | accepted | UV-stable and easy to strip and redo; harder when cold, so the bend test below decides it |
| ER, epoxy | not accepted | brittle on a 50 µm foil that flexes with every temperature swing, and chalks in UV |
| XY, parylene | not accepted | vapour-deposited in a vacuum chamber, not a builder's process |

| property | requirement | how the builder checks it |
|---|---|---|
| mass per area | **2–11 mg/cm²** dried — 2 stops Po-212, 11 keeps the window at 24.5 mg/cm² | a 10 × 10 cm piece of the same foil weighed before and after coating on a 0.01 g scale: 1 mg/cm² is 100 mg |
| temperature | rated over a range that contains **−40 … +80 °C** | the product sheet |
| sunlight | rated for outdoor exposure or UV-stable | the product sheet |
| flexibility | no crack when the coated foil is bent round a **3 mm mandrel at −40 °C** | ISO 1519, on the weighed piece after a night in a freezer at that temperature |
| adhesion | **class 0 or 1** in a cross-cut test on the foil | ISO 2409 |
| cure | **nothing acid released while curing** — an acetoxy silicone gives off acetic acid, which corrodes aluminium; neutral or alkoxy cure, or a solvent-borne coat | the product sheet; a vinegar smell while it cures rules it out |

**Condensation is kept out by bonding, not by the coat's chemistry.** Water vapour passes through
every polymer and leaves as freely as it came; what traps it is a patch where the coat does not
hold to the foil. So the foil is degreased and dry when it is coated, the coat goes on in two thin
crossed passes rather than one thick one, and it runs **continuously over the foil's edge onto the
frame**, so there is no open edge for water to creep under.

*(Ranges from the CSDA fit `R = 0.412·E^(1.265−0.0954·lnE)` g/cm², valid 0.01–3 MeV — computed,
not quoted.)*

## The beta head is a block, and nothing in it is glued

**A monolithic 25 × 25 × 25 mm block, PTFE-wrapped on four sides, the SiPM on top, the window
underneath** — the wrap white, unsintered PTFE thread-seal tape with no adhesive, at least 0.5 mm in
total, and the light-tight layer over it (`../photon/SCINTILLATION.md`). **The face to the plate has
no PTFE**: half a millimetre of it is 25–50 mg/cm² more in the beta's way than the whole window's
budget allows; the aluminium of the window lies on that face and is its reflector. On the SiPM's
face the tape goes round the chip, and between the chip and the block is a **silicone optical pad**
(`EJ-560` class), pressed by the bracket. Nothing is glued, so nothing delaminates over −40/+60 °C,
which is a real failure mode for a scintillator bonded to a window. 2.56 g/cm² contains every beta
the unit is built for — Y-90 ranges 1.1 g/cm² — and the thickness is the point (`WHY.md`, *The
25 × 25 × 2 mm tile*).

---

## The heads are on the board — its underside, and no head connector

**One PCB, horizontal, the heads under it, windows down** — the same construction as `Quark-Photon`
(`../photon/HARDWARE.md`, *The heads are on the board*). The block's SiPM is on the **bottom
layer** and the PTFE-wrapped block stands under it, its aluminium window toward the plate; the
block is held by the enclosure's floor bracket, the board on standoffs off the same bracket, so
the sensor bond carries no load. Its NTC is the 0603 beside the SiPM.

**The photomultiplier's socket is on the bottom layer too** — `FE2019` for the `XP3462`, the
`E678-14A` for the `R1307-01` — with **the whole base around it: the divider chain and the dynode
decoupling** (`../neutron/HARDWARE.md`, *The base*), in an **HV corner of the board**: milled slots
between the −HV nodes and everything else, the corner conformal-coated, no copper pour under it. The
tube hangs from the socket photocathode down, the stack against the plate, **inside its mu-metal
shield, and the shield is clamped to the enclosure** — 200 g of tube and the shield never hang on
the pins; the board's standoffs come off the same bracket so the pins meet the socket. **The 3 cm of
lead stand round the tube alone and on a frame of their own**, and the block hangs outside them
(`../neutron/HARDWARE.md`, *The lead shield*). **The kV source stays its own board**
(`../../tubes/helion/HARDWARE.md` §2): two wires, −HV and its return, from its terminal to a
terminal at the divider, and the clock's twisted pair from `HV CLK`; its 12 V is the unit's wire.
Nothing else joins the boards, and the one cable out of the unit is the Galvani data body's.

## `Quark-Neutron/Positron` — one channel Neutron, one channel Positron

**One front end, drawn once and copied — the topology; the feedback values are the channel's.** The
photomultiplier's anode and the block's SiPM each stand on the inverting input of a `THS4551` with
`Rf` ∥ `Cf` back to it from one output (`../photon/HARDWARE.md`, *The charge stage*), so the
quantity is a scale factor in firmware. **The signs are opposite and the outputs' pair takes it**:
the tube's anode delivers electrons, so `OUT+` goes to the converter's `VIN+`; the SiPM's drives
current in, so `OUT−` does — and every pulse is positive. Both
channels are charge stages; what differs is the time constant, the scale and the reading — the
block's **area**, the screens' **peak**: the neutron channel follows the photomultiplier's train
with **`Rf` 4.99 kΩ ∥ `Cf` 20 pF, τ 100 ns**, every rise an event read by its peak, the tube's gain
set by its HV (`../neutron/HARDWARE.md`, *The readout*); the beta block's channel is `Cf` 3 nF ∥
`Rf` 200 Ω, τ 600 ns. Two channels, one topology, one BOM line for the amplifier; a build that later
wants them on two boards moves a copy and changes nothing else.

| | |
|---|---|
| processors | **`STM32H523VET6`** and **ArmSoM `CM1`**, as on `Quark-Photon` |
| converter | **`AD9251BCPZ-80`**, both channels in turn straight into the module — **44.040192 MSPS** a channel |
| **channel 1 — Neutron** | **`THS4551`** — the photomultiplier's anode, the `⁶LiF/ZnS(Ag)` screen read by the tube on Helion's kV source (`../neutron/HARDWARE.md`) — the two-screen stack, thermal and epithermal; charge stage, `Rf` 4.99 kΩ ∥ `Cf` 20 pF, τ 100 ns, 33 pF at the node, on `VIN±A` — a threshold in photoelectrons takes the gamma out and two height windows tell epithermal and thermal apart |
| **channel 2 — Positron** | **`THS4551`** — the 25 mm plastic block, SiPM straight on the face, no fibre; charge stage, `Cf` 3 nF ∥ `Rf` 200 Ω, τ 600 ns, on `VIN±B` — one cell 2.44 LSB |
| **no `LTC6268`** | there is no PIN on this board. **The part is absent, not unpopulated** |
| **no guard ring** | nothing here needs one: a capture is ~10⁸ electrons at the photomultiplier's anode and a Y-90 beta ~6·10⁹ at the block's SiPM, which swallow surface leakage whole |
| at the converter's pins | the same RC network as `Quark-Photon`, unchanged |

**One box, ONE NOD.** A fitted board answers as **`Positron`, type 11**, and `Neutron`'s two counts,
thermal and epithermal, are bytes 8–11 of that record, ahead of its ten bands — the two-screen stack
and a threshold and two height windows give counts and no energy, so four bytes carry the channel
and an address of its own would have held 28 empty ones (`../photon/BUS.md`). **NodBus type 10 is
reserved for `Neutron`.** **Channel 1 is `Neutron`'s position**, drawn and kept: a build that
reworks the radiation side later plugs into it and does not redraw the board.

---

## The processor, the module and the sockets — `Quark-Photon`'s

**The converter with its port, the time marks, the module, the H523 with its pins and timers, the
sockets, the clock tree, the rails and the placement are `Quark-Photon`'s, net for net**, written
once on its board ([`../photon/HARDWARE.md`](../photon/HARDWARE.md)), and the firmware is one on
both ([`../photon/FIRMWARE.md`](../photon/FIRMWARE.md)). What differs is all in this table:

| | on `Quark-Photon` | here |
|---|---|---|
| PA0 | `NTC_X`, the crystal's thermometer | free: the plastic keeps 95 % of its light to +60 °C and has no thermometer of its own |
| PA2 | `NTC_P` at the PIN | `NTC_P` at the **photomultiplier's base**, on the board's underside by the socket — the leaded `NXFT15XH103FA2B` |
| PC6 | free | **`HV_CLK`**, `TIM3_CH1` (AF2): 2¹⁷ Hz to the kV source, 33 Ω; 100 kΩ to ground at the pin |
| PA5 · PE6 · PC2 | free | `BIAS_SET2`, `DAC1_OUT2` · `BIAS_EN2` · `IBIAS_MON2`, `ADC12_INP12` — a second bias supply's position, drawn and not fitted: the photomultiplier brings its own kV |
| PD10 · PD11 | `PD` of the SiPM's and the PIN's `THS4551` | `PD` of the photomultiplier's and the block's |
| the fitted `LT3571` | the crystal's SiPM, its `APD` pin also at the PIN | the block's SiPM, on the same pins; `APD` feeds nothing else |
| the PIN's amplifiers, their beads and the guard ring | fitted | absent |
| the sockets | `NB IN` · `PWR IN` · `12V` | the same and **`HV` · `HV CLK`** |
| the 12 V | 4.0 W on glass, 3.6 on copper | 3.5 and 3.1, and the kV source on its own wire (`../photon/calc/rails.py`) |

**41 GPIO used, 38 free, `PH1` unconnected**; with the second bias supply fitted, 44 and 35.

**`HV CLK`**, a 2-pin 2.54 mm header: `HV_CLK` and ground, a twisted pair to the kV source's board.
A header and not the 12 V's terminal, so that the 12 V cannot be put on it: `SYNC` takes 6 V.
**`HV`** is the two-pole terminal at the divider, −HV and its return (*The heads are on the board*).
