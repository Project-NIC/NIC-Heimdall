<div align="center">

# Photon and Positron: the firmware, described

**The two programs: starting, the bus, time, the pulses, registers and faults.**

↑ [Photon](README.md) · [NIC-Heimdall](../../../README.md)

</div>

---

> **This document is the deliverable, not a description of code.** It says everything the programs
> of the two scintillation boards do, in the order they do it, with the numbers they use — enough
> to write the build from, and enough to test it against. What the units *are*:
> [`README.md`](README.md), [`../positron/README.md`](../positron/README.md); the record on the
> wire: [`BUS.md`](BUS.md); the boards, their pins and timers: [`HARDWARE.md`](HARDWARE.md),
> [`../positron/HARDWARE.md`](../positron/HARDWARE.md); the physics, the handover, the calibration
> chain and the dose duty: [`SCINTILLATION.md`](SCINTILLATION.md); the frames, the opcodes and the
> node contract: [`../../../core/PROTOCOL.md`](../../../core/PROTOCOL.md). Where this document and
> one of those differ, that one wins and this one is corrected. `Quark-Tubes`' firmware is
> [`../../tubes/FIRMWARE.md`](../../tubes/FIRMWARE.md).

---

## B1. Two programs

| | on the STM32H523 | on the `CM1`, under Linux |
|---|---|---|
| **does** | the network's time, the converter and its clock, the time marks, the bias, the frames on the bus, the thermometers, the module's supply | everything that needs the samples: the pulses, the ladder, the energies, the records, the bursts |
| **must never** | touch a sample | time anything by its own clock |
| **if it stops** | the unit is silent on the bus and its watchdog starts it again | the bus goes on with empty frames, and the H523 starts the module again |

**The rule between them:** the module says *what* and *at which sample*; the H523 says *when that
sample was*. **Both programs are one for the two boards.** Which of them it is stands in the H523's
cells as its TYPE, a value from the bench, and the module learns it with the first answer; nothing
on the board is read for it. The H523's program is the light board's
([`../../../tesla/FIRMWARE.md`](../../../tesla/FIRMWARE.md)) but for the converter, the bias and the
pins.

**What the module does here:** both channels run into its memory without end, 88 080 384 words a
second, **44 040 192 samples a channel**. It finds every pulse on a decimated view, integrates it at
the full rate, converts its area to keV — the screen channel sorts its peak instead — against the
single-photoelectron ladder it keeps from the SiPM's own dark counts, and makes one 32 B record a
frame, every field an accumulator reset on the second, or, in list mode, every energy. It corrects
the crystal's light yield by temperature, watches the SiPM/PIN ratio on the gamma board, and in a
burst reads the PIN as an ion chamber. It computes no dose rate in sieverts and no spectrum leaves
unasked. **The H523 holds each SiPM's bias** by a servo on the one-cell step the module reads.

| | `Quark-Photon` | `Quark-Neutron/Positron` |
|---|---|---|
| NODs | one — **Photon**, type 9 | one — **Positron**, type 11: channel 1 the two neutron counts, channel 2 the beta energy, one record; type 10 reserved for `Neutron` |
| channel A | the CsI(Tl) crystal's SiPM | the photomultiplier's anode — the two-screen stack, thermal and epithermal (`../neutron/HARDWARE.md`) |
| channel B | the crystal's PIN, through the `LTC6268` | the 25 mm plastic block's SiPM, on the face |
| the energy | the SiPM's to 2 700 keV, the PIN's from 2 900, blended between; one number leaves | each channel its own quantity, its own ladder |
| the ratio check | SiPM/PIN = the persisted constant, ~62 in areas, 306 000 in charge | none |
| the dose duty | the PIN in current mode during a burst | none — a burst is counted as it comes |
| bias servos | one | one — the block's SiPM; the photomultiplier's HV is Helion's kV source, built for `Neutron` |

## B2. Boot

### The H523

| # | step | what happens | if it fails |
|---|---|---|---|
| 1 | reset | the lines to the module and PC9 low, `M_EN` low, `PDWN` high, the amplifiers' `PD` low — off, the `THS4551`'s `PD` being active-low (SBOS778) — `BIAS_EN` low, the DAC at 0, `HV_CLK` low, `DE` low; the IWDG at **1 s** | — |
| 2 | the stored values | on the HSI; the flash cells read (§B11): the TYPE, the set, the settings, the bench set; the tag | a set that fails its check is no set: the node boots as fresh |
| 3 | the boards and the supply | `PGOOD` read; ADC1 reads `ID_D` and `ID_P` once, ratiometric; the `INA237` at 0x40 configured, `ALERT` (PC8) an EXTI on the rising edge | `PGOOD` low: `HEALTH` *rail*, `FAULT` up. A ratio in no window is *unknown board*; the node runs |
| 4 | the thermometers | `NTC_EN` high, 10 ms, the dividers read once against `VREF+`, low again | a divider at either rail — open or shorted: `HEALTH` NO_RESPONSE *thermometer*; the tempco correction held at 1, the bias window at its value for 20 °C |
| 5 | the module | `M_EN` high, `M_PG` within 10 ms, `M_UP` within 1 s, Linux's first block within 60 s | §B10 |
| 6 | enrol | §B4. It waits neither for the module nor for the converter | — |
| 7 | the converter, awake — **once `M_UP` is high** | `PDWN` low, 1 ms for its reference and `VCM`; its ID read over `SPI4`, 0x23 | no answer: `PDWN` pulsed and repeated once; then `HEALTH` DEGRADED and the node runs the bus alone |
| 8 | the amplifiers, the bias | `PD` high; `BIAS_EN` high with the DAC at the persisted setpoint; `IBIAS_MON` read every 100 ms until it is inside the window, **2 s**. **The window is the persisted one × 2^((T − 20)/10)**, `T` the SiPM's own thermometer; where that puts the expected current under 250 nA, the monitor's floor, there is no lower limit | out of window: `BIAS_EN` low, `HEALTH` NO_RESPONSE *SiPM n*; the other channel runs |
| | **on the way into `LOCKED`** | **`BUSCFG` is taken, and from here the converter has its clock** | |
| 9 | the clock | the data body's `CLK` on `OSC_IN` validated at 2²² before `BUSCFG` and taken with it; PLL2 and MCO2 start **with `M_UP` high**, because PC9 drives a pad of the module too, and never off the HSI; on Positron's board `TIM3` starts with it, 2¹⁷ Hz on `HV_CLK` to the kV source, which runs in Burst Mode until then | no clock: RC, silent |
| 10 | the converter, configured | the table in `HARDWARE.md` (*The converter's port*), **then the transfer bit, `0xFF` = 1**: nothing written to `0x08`–`0x18` acts before it (AD9251, Rev. B); read back | a mismatch: `PDWN` pulsed and repeated once; then `HEALTH` DEGRADED and the node runs the bus alone |
| 11 | the port, tried — **after the module's first block** | channel A at the positive end of its range (`0x05` = 01, `0x0D` = 2) and channel B at the negative one (`0x05` = 10, `0x0D` = 3), so every line turns with every word; the eight delays of `0x17` in turn, 10 ms each, and the module counts the wrong words. The middle of the clean ones stays, the patterns are cleared and `0x05` is back on both channels | no clean step: the outputs' strength (`0x15`) one up and again; then `HEALTH` DEGRADED *port*, no records |
| 12 | the marks — **at `SYNC`** | as on the light board (`../../../tesla/FIRMWARE.md` §4) | — |

**Steps 7 to 11 wait for the module and are done again after every start of it.** Where `SYNC` comes
first, the unit is on the bus with empty frames and `status` 2, and the marks start at the first
round edge after step 11.

### The module

| # | step | what happens |
|---|---|---|
| 1 | the boot loader and Linux | from its flash; the system is the light board's ([*The module's system*](../../../tesla/FIRMWARE.md#the-modules-system)), with this program in it |
| 2 | the port | sixteen lines, blocks of one round, 1 376 256 B; it waits for the clock |
| 3 | the first block to the H523 | *I am up* and the program's version; the answer brings the TYPE, the time, the settings, the bench set and the temperatures |
| 4 | the lines | with the patterns of step 11: which level of `CHAN` means channel A, and whether all fourteen lines move |
| 5 | the marks | the round and the second found; the first whole block after them is the first one used |
| 6 | the ladder | 16 s of the dark stream read (§B6), 128 s with the SiPM under −20 °C, a minute of the photomultiplier's own pulses; **until then the persisted `N` stands in for the measured one**, and the frames carry `status` 4 WARMUP. No ladder by then — a third cumulant at zero: no dark counts, a dead SiPM or no bias — is `HEALTH` DEGRADED *ladder* for that channel |

**The boot log** is kept as on the light board (`../../../tesla/FIRMWARE.md` §2), the steps of the
H523's table its steps, the module's start one of them with its result.

## B3. The states

They are the light board's ([§3 there](../../../tesla/FIRMWARE.md#3-the-states)): `RC` → `ENROLLED`
→ `LOCKED` (with the module up MCO2 runs, the converter is configured and the port tried; nothing
sent) → `RUNNING` (`SYNC` loaded the grid; records go up) · `ENDED` on `END`: `PD` low and `PDWN`
high, the bias off, the module shut down and its 5 V off, the buffer flushed and answered, the USART
listening. A unit whose module is down is on the bus, answers, and sends empty frames of `status` 2.
On a lost clock the CSS's interrupt puts `PD` low and `PDWN` high first, then mutes the bus; the
rejoin and steps 7–12 follow. **`Quark-Neutron/Positron` is one NOD** — one board, one clock, one
converter, one NUMBER, one slot and one ring of records; the neutron channel is four bytes of that
record (`BUS.md`).

## B4. The bus — the unit's side

**Enrolment, `BUSCFG`, `SYNC`, `END`, the ranging and the rejoin are the light board's** ([§4
there](../../../tesla/FIRMWARE.md#4-the-bus--the-units-side)), with **`GET slots` answering 1 on
either board**: one NUMBER, one `TIM2` compare a round, one circular buffer, one frame (`BUS.md`).

**One exchange a round**, in the light board's form
([there](../../../tesla/FIRMWARE.md#one-exchange-a-round)), 192 B both ways, here at 5 MHz
(`HARDWARE.md`, *The module*):

| bytes | to the H523 | to the module |
|---|---|---|
| 0–7 | the kind, the round it is for, the payload's `status`, the module's state | the kind, the round now, the unit's state |
| 8–39 | **the record, 32 B** | the second now and at the next mark; the temperatures; `IBIAS_MON`; what the bias is doing |
| 40–187 | once a second `N` of each channel with the blocks behind it, and the counters of `HEALTH`; in the other rounds the page of a spectrum or a burst that a `GET` has asked for | a part of the settings when one has changed; the `GET` for what the module holds |
| 188–191 | CRC-32 | CRC-32 |

## B5. Time on the node

**A pulse's time is a sample's number and nothing else.** The marks stand in the words themselves
(`HARDWARE.md`, *The time marks*): **344 064 samples of each channel to the round, 44 040 192 to the
second**, and the number is counted from the mark of the second. Which second it was comes over the
SPI, half a second ahead. The time of an event is the number of the sample where its leading edge
crosses half its peak — **±1 sample = ±23 ns**, far inside the µs the station delivers, which is
what puts a TGF against Tesla's sferic on one clock (`SCINTILLATION.md`, *What a TGF is*).

- **In ticks of 2²⁷ it is the number × 64 ÷ 21**, exactly.
- **`LAT` is taken off it**: the converter's pipeline, **9 clocks**, 204 ns — its 1.0 ns of aperture
  delay is under a tick — and the front end's delay to the half-peak crossing, **one constant a
  channel, `LAT`, in samples, measured on the bench (§B13) and persisted**.
- **Every mark is checked.** They are 86 016 words apart, always at the same places in a block, so
  the program looks at eight places a round. A mark that comes *n* words early means *n* words lost:
  the 1/1024 s it fell in is thrown away, an odd loss turns the channels round and `CHAN` shows it,
  and `status` 2 stays up to the end of that second, because its sums are short.

No interrupt is in that path. The ring holds half a second and the thread that takes the blocks may
come late by almost the whole of it.

## B6. Acquisition — from the ring to the energy

```
   the ring, 64 blocks of a round ──▶ THE SCAN: every 16th sample of each channel, less its baseline, against the threshold
                                            │  (a pulse's 1.5 µs tail is ~66 samples; every 16th still sees it 4 times)
                                            ▼  on a crossing:
                                     THE PULSE: the full-rate samples from 32 before to 128 after the crossing,
                                       61 after on the block;
                                       baseline = the mean of the 32 before, the PIN's the channel's own;
                                       area = Σ(sample − baseline)
                                       over the tail; peak; the half-peak crossing interpolated to the sample;
                                       width at half peak — the pile-up cut
                                            │
                                            ├──▶ THE LADDER (SiPM channels): the scan's every-16th samples, in 256 µs blocks
                                            │      with no crossing in them, summed over the second as Σd, Σd², Σd³, Σd⁴;
                                            │      κ₃, κ₄ averaged over 64 s; N = (4/3) × κ₄/κ₃ — the one-cell step in LSB,
                                            │      no cell resolved
                                            │
                                            ├──▶ THE ENERGY: E = (area / N) × k, keV — k per channel from the bench (the cells);
                                            │      PIN: E = area × k_PIN; Photon: blended by the handover band
                                            │
                                            ├──▶ THE CRYSTAL'S LIGHT: E ÷ L, L what the area holds of it at this temperature,
                                            │      1 at 20 °C (`TEMPCO`, `SCINTILLATION.md`); 1 on the screens and the block
                                            │
                                            └──▶ THE RECORD: (index, E) into the NOD's event queue; the second's accumulators
                                                   updated — the count, the energy sum, the largest event, its band
```

**The threshold** is per SiPM channel, in photoelectrons, converted to amplitude by the ladder: **20
p.e.** by default, 73 LSB on the crystal and 49 on the block, which their slow light reaches at ~31
and ~41 keV at 20 °C. **Where 6 × the dark stream's own scatter is more, that is the threshold**: at
+60 °C the stream swings by 14 LSB, with a chip at the sheet's maximum by 24, and 73 LSB would then
be crossed thousands of times a second. So dark singles never open an event. **The PIN has no
threshold**, because its events are the SiPM's (*The handover*): its own noise crosses any useful
one thousands of times a second.

A pulse whose width at half peak exceeds the channel's clean width by 50 % is **piled up**: counted
in `HEALTH`, its energy recorded with `status` 6 CLIPPED on the frame that carries it, not dropped —
a burst is exactly the case where pile-up is the data. The clean width is 1.0 µs on the block and
3.0 on the crystal, there by its thermometer up to 3.9 at −40 °C
([`calc/energy.py`](calc/energy.py)), so two pulses of a height show as two from 2.1 and from 0.7 µs
apart; closer ones are one event of their sum, at 10³ events a second two in a thousand.

**The threshold stands on the channel's baseline, not on zero.** The channels are coupled DC, so a
chip's dark current is an offset on every sample: ~10 LSB at 25 °C, ~110 at +60 °C, ~320 with a chip
at the sheet's maximum, against a threshold of 73 LSB; the PIN's leakage is ~70 at 25 °C. The
baseline is the mean of the channel's last **64 quiet blocks** of the ladder below, 16 ms. At the
start, and after 100 ms without a quiet block, it is the least block mean of those 100 ms, so no
step of the offset can hold the scan above its own threshold. A SiPM's area is taken from the 32
samples before the pulse, which take an earlier one's tail out; the PIN's from this baseline,
because 32 samples of its noise are more than the noise of the whole area.

**The ladder** is the energy scale and the servo's sensor (`SCINTILLATION.md`, *The calibration
chain*). It is a statistic of the dark stream between events and resolves nothing: the scan
already reads every 16th sample, and every **256 µs block** of them with **no threshold crossing**
goes into four accumulators — the sample less the block's mean, to the first four powers. Once a
second the cumulants are formed, `κ₃ = m₃` and `κ₄ = m₄ − 3m₂²`, **and each goes into a running mean
of 64 seconds, 512 with the SiPM under −20 °C**; the one-cell step in LSB is the ratio of the two
means, **`N = (4/3)·κ₄/κ₃`**, never a mean of the seconds' ratios, which leans where the seconds
scatter. The converter's and the amplifier's noise are Gaussian and enter neither, and
no offset and no noise floor is subtracted. That holds `N` to 1 % over most of the weather and to
2–3 % at its two ends (`SCINTILLATION.md`, the table there). At 10³ events/s
three blocks in four are free of an event and a burst leaves none, so in a burst `N` is held. No
known line, no reference. `N` is reported in `LADDER`, and a channel whose `N` moves in a minute by
more than 5 % and by more than four times its scatter is `HEALTH` DEGRADED.

**The bias servo** holds `N` — the one-cell step in raw LSB — at the persisted target. The module
hands `N` over once a second and the H523 steps the DAC once a minute by one code toward it; the
loop's gain is one code a minute, so it follows temperature and never hunts. **It keeps the DAC
between 1.50 and 1.80 V**, codes 1862 to 2234, the supply's window (`HARDWARE.md`, *The SiPM bias
supply*): over it the supply takes a reference of its own and the chip would stand at 34 V. At an
end it stays there, `HEALTH` DEGRADED *bias*. With no `N` — a burst, no ladder, no module — the
setpoint stays. `IBIAS_MON` is telemetry: read every second, its rolling mean reported, and a rise
by ×4 over the mean in one second is counted in `HEALTH` as a bias excursion (`SCINTILLATION.md`,
*the SiPM's own bias current*). The dark current at the fixed `N`, corrected for temperature by
`2^((T − 20)/10)`, is the ageing figure in `DARK` — a diagnostic, never a correction.

**The handover, on `Quark-Photon`.** The SiPM's crossing opens the event and both channels are
integrated on it; a crossing of the PIN alone opens nothing — it is noise, or a muon through the
silicon beside the crystal. The energy is the SiPM's up to **2 700 keV**, the PIN's from **2 900
keV** and wherever the SiPM's samples touched the end of their range, and between them a linear
blend by energy (`SCINTILLATION.md`, *The gamma head has two sensors*). The **ratio** of the two
areas, summed over the events between 1 000 and 2 700 keV, is taken once a minute and compared with
the persisted constant: a departure by more than **10 %** is `HEALTH` DEGRADED *handover* —
something moved and no reference was needed to see it. The PIN's own ruler is the cosmic muon at ~14
MeV: the daily histogram's peak above 10 MeV is compared with the bench value and reported in
`MUON`, never applied.

**The dose duty, on `Quark-Photon`.** The PIN channel's baseline — the mean of the every-16th
samples per microsecond, two or three of them — is a current-mode reading at 1 µs resolution and
runs always; a running 100 ms mean of it is the leakage baseline and is subtracted. The node is *in
a burst* when the SiPM's channel **stands over a tenth of its range for 40 µs without a break**,
which no single event does, a muon being under it again within 28 µs even at −40 °C; when it brings
**eight events within 200 µs**, a weaker flash, which chance hardly ever does; or when it counts
**more than 50 events in a frame**, the slower glow. The onset is the crossing that began it. The
current-mode waveform from **10 ms before to 50 ms after** the onset — 60 000 × int16 at 1 µs,
stamped by the onset's number — is the **burst record**. It is cut out of the ring once the 50 ms
are in, each point the mean of all the samples of its microsecond. The module keeps the last **256**
in its memory, 31 MB, for `GET`; what lasts opens one record and no other until it has been gone for
a second. The frames meanwhile carry the counts as they come. Nothing on the wire changes shape.

**The capture window, on `Quark-Photon`.** The burst that starts the dose duty also opens a
**photonuclear window**: the event stream from **10 ms to 60 ms** after the onset is histogrammed on
its own, 256 bins over the unit's range, and kept beside the burst record for `GET`; a second
histogram accumulates **60 s** from the onset for the 511 keV line, whose source — `¹³N`'s β⁺ — has
a 9.97 min half-life and is a slow excess rather than a pulse. Nothing is decided on the node: both
histograms go out as they are and the lines are found downstream (`SCINTILLATION.md`, *The
photonuclear reaction has four signatures*). **The channel must be counting again by 10 ms after the
onset** — the recovery is the requirement the whole window rests on.

**The block**, on `Quark-Neutron/Positron`: the same pipeline as a SiPM channel, with its own
ladder and its own `k`.

**The screens**, channel 1 of the same board: **the photomultiplier's anode through a charge stage
with τ 100 ns**, so each capture's ~200 ns prompt is a rise of its own on the output. **The scan
runs every 4th sample on this channel** — a rise is ~200 ns, nine samples, and every 4th still sees
it twice. **Every rise is an event**: its peak is taken above the level the stage stood at in the
samples just before the rise — the baseline when the channel was quiet, the previous capture's tail
when it was not — and that peak, in ladder units, is the event's one number. The ladder is the
tube's **single-photoelectron peak** — a `9390B` quotes a peak-to-valley of 2, so it resolves — and
it tracks temperature, ageing and the HV's own drift through the `FBX` divider's tempco, as the
SiPM's ladder does. **It is read directly**: the rises between a quarter of the last `N` and three
times it go into a histogram — the tube's own dark counts bring thousands a second — and once a
minute the place of its peak is the new `N`. In a flood, or with no peak, the last one holds. **The
peak sorts the event**: under the **threshold**, in photoelectrons, it is noise or a gamma — a gamma
in a thin screen, the window glass or the PMMA is a few photoelectrons — counted in `HEALTH` and not
in the record; between the threshold and the edge it is the **thermal** screen's, whose light has
the other screen to pass, and above the edge the **epithermal** one's, which lies against the window
(`../neutron/HARDWARE.md`, *The readout*). The threshold and the edge are bench values in ladder
units, persisted, and the only tunables in the path.

**Pile-up on the screen channel is counted, not flagged away.** A rise on a falling tail is an event
of its own and is measured from that tail. Two captures closer than ~300 ns are one rise, ~3 % of
the events at 100 kcps, and stay one: the light of a single capture spreads by two to three already,
so a double cannot be told from a bright one. The loss follows from the rate and is put back
downstream. A peak above any single capture's range is counted in `HEALTH` as *over range* and
emitted with `status` 6 CLIPPED, never dropped: a near stroke is exactly the case where pile-up is
the data. The photomultiplier's gain sags with rate on the rule that one percent of divider current
costs one percent of gain — at ~28 pC a capture on the 100 µA divider, 0.1 % at 3 600 events/s, 1 %
at 36 000/s, 3 % at 100 kcps (`../neutron/HARDWARE.md`, *The base*) — far under the windows' width,
so nothing is corrected. **In a TGF's gamma flood the tube is in deliberate gain collapse behind its
lead (`../neutron/HARDWARE.md`, *The lead shield*) and this channel is not measuring at all**; what
it owes there is to say so, and to be counting again within milliseconds.

## B7. Emission — what goes on the wire

**One 32 B record a frame, one NUMBER a unit** (`BUS.md`).
Little-endian; **every field is an accumulator reset on the second boundary**, so frame 127 carries
the second and the difference of two frames gives one frame.

| bytes | content | Photon | Positron |
|---|---|---|---|
| 0–1 | the count since the second began, `uint16` | ✓ | ✓ |
| 2–5 | the sum of those events' energies in keV, `uint32` — mean, median and dose all follow from it downstream | ✓ | ✓ |
| 6–7 | the largest single event of the second, keV, `uint16` | ✓ | ✓ |
| 8–9 | the thermal neutron count, `uint16` — the `⁶LiF/ZnS(Ag)` screen | — | ✓ |
| 10–11 | the epithermal neutron count, `uint16` — the second screen | — | ✓ |
| the rest | the energy bands, counts, `uint16` each; Σ must equal the count | **12** | **10** |

**On Photon the energy of each event is the handover's** — the SiPM's up to 2 700 keV, the PIN's
from 2 900, a linear blend between (*The handover*, §B6) — so the two channels leave as one number.
Positron has no PIN and no handover.

**No flags in the payload.** The frame header's `status` byte carries the unit's state at the
instant of the frame, and `6 CLIPPED` — *a value hit its range* — is what pile-up makes of a count;
the codes are `../../../core/PROTOCOL.md` §1's.

**List** — calibration and commissioning only:

| bytes | content |
|---|---|
| 0–31 | up to **16 energies** in keV, `uint16`, in order of arrival; zeros behind the last; a 17th and later in a frame are dropped and counted — a ceiling of 2048 particles/s |

**No mean, no median, no minimum, no separate dose accumulator and no histogram leave the unit.**
Each is either not addable across frames or already implied by the sum, the count and the bands;
the reasons are in `../../WHY.md`.

**Optional, not the base build:** a second NUMBER carrying 16 further bands, for 28 on Photon and
26 on Positron (`BUS.md`).

## B8. The control plane

The house table of every unit (`../../../tesla/FIRMWARE.md` §8): **the H523 keeps every setting and
the module works by them.** What the module holds — a spectrum, a burst — it hands over page by page
in the exchange, and the unit answers when it has come. The registers:

| register | r/w | what |
|---|---|---|
| `0x0002 STATUS` | r | the node state, the clock and converter state, the module's state; per channel: bias in window · ladder valid · in a burst; the ranging width |
| `0x0010 MODE` | r/w | **0 the record** · 1 list |
| `0x0011 THRESH` | r/w | per SiPM channel, the threshold in p.e. |
| `0x0012 K` | r/w | per channel, `k` in 2⁻²⁰ keV, `uint32`: on a SiPM channel for a unit of area ÷ `N`, on the PIN for a unit of area; beside it the cells' saturation, the part a MeV in 2⁻¹⁶, `kind` 5 — the bench writes them |
| `0x0013 RATIO` | r/w | `Quark-Photon`: the SiPM/PIN ratio of the areas in 2⁻¹⁶, `uint32`, the bench writes it |
| `0x0014 BIAS` | r/w | per SiPM: the servo target for `N`, the DAC's setpoint as last settled, the `IBIAS_MON` window at 20 °C, `kind` 5 |
| `0x0015 TEMPCO` | r/w | `Quark-Photon`: what the area holds of the crystal's light at −40 · −20 · 0 · 20 · 40 · 60 °C, in 2⁻¹⁵, a straight line between them, `kind` 5; a finished head's measurement, until then the reckoned 0.65 · 0.82 · 0.95 · 1 · 1.02 · 1.06, the last of them 50 °C's |
| `0x0016 WINDOWS` | r/w | `Quark-Neutron/Positron`: the screen channel's threshold and the edge between the two windows in ladder units, which of them is the thermal screen's, and the `N` to start from; the bench writes them |
| `0x0017 HANDOVER` | r/w | the two energies of the blend band, keV, default 2 700 · 2 900 |
| `0x0018 LADDER` | r | per channel: `N`; on a SiPM channel the second's third and fourth cumulants and the blocks that went in, on the photomultiplier's the pulses in the minute's histogram |
| `0x0019 DARK` | r | per SiPM: `IBIAS_MON`'s mean, the temperature-corrected dark current |
| `0x001A MUON` | r/w | the PIN's daily muon peak in area counts, and the bench value; a write sets that |
| `0x001B SPECTRUM` | r | per channel, the second's 256-bin histogram, `kind` 5, paged |
| `0x001C BURST` | r | the headers of the last 256 bursts (the onset's number, length, peak current), and by index a waveform or the two spectra behind it, `kind` 5, paged |
| `0x001D LAT` | r/w | per channel, the front end's delay to the half-peak crossing, in 1/16 of a sample; the bench writes it |
| `0x0021 RANGE` | w | the ranging turnaround, the value the width in ticks |
| `0x0023 SELFTEST` | w | 1 runs the self-test (§B9) |
| `0x0024 MODULE` | r/w | read: its program's version, its load, its temperature; write 1: restarts it, 2: shuts it down |
| `0x0038 REPORT` | r | answers with the `REPORT` frame itself, `kind` 6: `VBUS` · `CURRENT` raw · `NTC_X`, the crystal's NTC — on `Quark-Neutron/Positron` `NTC_S`, beside the block's SiPM — int16 in 0.01 °C · 0 |
| `0x003A HEALTH` | r | answers with the `HEALTH` frame, `kind` 8: the die temperatures of the H523 and of the module, the SiPM's NTC and the PIN's, on Positron the photomultiplier base's, the bias monitors, the error counters |
| `0xFF00`–`0xFF10` | r | `VERSION` · `IDENT` · `TAG` · `slots` 1 · `HEALTH` (echo/CRC misses, resends, clock losses, IWDG resets, lost words, late and bad blocks, the module's restarts; events, pile-ups, list drops, bursts, ladder resets, bias excursions; the screens' rises under the threshold and over range) · `SENSORS` (bit 0 the converter · 1 channel A's amplifier · 2 channel B's · 3 the thermometer · 4 SiPM A biased · 5 SiPM B biased · 6 the module) · `ID` |
| `0xFF0A VIN_WINDOW` | r/w | the supply window, the SUPPLY flag outside it — the house register (`../../../quake/FIRMWARE.md`) |
| `0xFF0B REPORT_INTERVAL` | r/w | seconds between `REPORT` frames, default 60; 0 disables |
| `0xFF11 ROUTE` | r/w | the run's delay in ticks of 2²⁷, signed, ranged and written by the card, persisted (`../../../core/PROTOCOL.md` §7) |
| `0xFF12 SKEW` | r | the board's own delays in the unit's ticks, an image constant (`../../../core/PROTOCOL.md` §7) |
| `0xFF13 DELAY` | r/w | the frames the unit holds before it sends — written by its parent at floor-up, 32 on a Bifrost port, and persisted; never below 8, the image's floor; the buffer is 192 frames deep whatever it says, and `RESEND` is answered from it (`../../../core/PROTOCOL.md` §7) |

**Up the link unasked:** `ACK` after a critical command and the `REPORT` frame once a minute —
nothing else. `ERROR` only answers a command that failed; a fault is the header's `FAULT` flag, and
its detail waits in `HEALTH` for the head's `GET HEALTH` (`../../../core/PROTOCOL.md` §1, §5, §7).

## B9. Health and self-test

`HEALTH` per position, the house vocabulary, on `GET HEALTH`; the `FAULT` flag up while any entry is
not OK. The watchdogs and what makes the module healthy are the light board's
([§9 there](../../../tesla/FIRMWARE.md#9-health-and-self-test)); the way of the samples is good
while every mark is at its place, `CHAN` changes with every word and the port reports no overflow.

**Self-test on `SET SELFTEST`**: the converter's own pattern through every data line, checked word
by word — its register `0x0D`, the pseudo-random sequence PN 23 for a second (`HARDWARE.md`, *The
converter's port*); each amplifier's `PD` toggled and the channel seen to leave its baseline and
come back to it; each bias switched off and the dark stream's third cumulant seen to fall and to
come back — the capacitor at the chip empties through the chip alone, 15 s at 25 °C and twenty
minutes at −40. Every hour on its own: the converter's registers read back, the ladder's validity,
the handover ratio, the bias windows.

## B10. Faults

What concerns the module and the bus is on the light board's page
([§10 there](../../../tesla/FIRMWARE.md#10-faults)): a module that is silent, too hot or without its
supply, the clock lost, `ALERT`. The unit's own:

| trigger | action | reported |
|---|---|---|
| the module down or restarted | the off order of `HARDWARE.md` (*The module*); empty frames until its first record, energies by the persisted `N` until its ladder stands; the bias comes back at the last setpoint | `status` 2, then 4 WARMUP |
| `IBIAS_MON` out of its window at that temperature (§B2 step 8) for 1 s | `BIAS_EN` low for that SiPM, 5 s, back on; three in an hour and it stays off until `SET BIAS` | `HEALTH` NO_RESPONSE *SiPM n*, `FAULT` up |
| the bias servo at an end of its window (§B6) | it stays there | `HEALTH` DEGRADED *bias n* |
| the ladder lost — a third cumulant at zero for 10 s | the last `N` held, energies flagged `status` 4 WARMUP | `HEALTH` DEGRADED *ladder* |
| the handover ratio off by > 10 % for a minute | flagged; energies still ship | `HEALTH` DEGRADED *handover* |
| a list frame overflows | the 17th and later dropped | `HEALTH` |
| the port reports an overflow, a mark is off its place, `CHAN` breaks its step | §B5: thrown away, the counting goes on from the next mark | `status` 2 to the end of the second; counted |
| the converter's read-back mismatches | reconfigured; a second mismatch is `DEGRADED` | `HEALTH` *converter registers*, `FAULT` up |
| the CSS fires | the interrupt: `PD` low, `PDWN` high, `HV_CLK` low — the HSI's rate is outside the kV source's window — HSI, mute; the rejoin and steps 7–12 of §B2 | `status` 1 REJOINED |

## B11. Persistence

**What the unit is and how it is set lies in the H523's flash**, in the node contract's cells: the
TYPE · the set (one NUMBER, its slot, `BUSCFG`, one check) at enrolment · `ROUTE`, `DELAY`, `MODE`,
`THRESH`, `HANDOVER` on `SET` · **the bench set — `K`, `RATIO`, `TEMPCO`, the bias targets and
windows, the muon bench value, `LAT`, `WINDOWS` — on `SET` at characterisation, kept by
`HARD_RESET`** · the last settled DAC setpoint per SiPM, once a day.

**The module's flash holds its system, twice, and Linux's journal.** The bursts and the histograms
are in its memory and end with its supply. How a new program gets into it over the bus is open, as
on the light board.

## B12. The two processors' budget

| on the H523 | used | of |
|---|---|---|
| processor, reckoned | under 5 %: one frame and one exchange a round | 2²⁷ |
| memory | the circular buffer 192 × 40 B = 7.7 kB, the exchange's two blocks, the settings, the state: under 25 kB | 272 kB |
| serial ports | `USART1` the link · `USART3` the echo · `USART2` the module's console | 6 |
| SPI | `SPI2` the module · `SPI4` the converter's registers | 4 |
| `I2C1` · `ADC1` · `DAC1` · MCO2 | the `INA237` · the dividers, the `ID`s and `IBIAS_MON` · the bias setpoint · the converter's and the port's clock | |
| DMA | 7 — `USART1` TX, `USART3` RX, `SPI2` both ways, `ADC1`, `TIM1`'s table of lengths, the console | 16 |
| timers | `TIM1` the marks · `TIM2` timebase (CH2 the capture; one slot compare) · `TIM3` `HV_CLK`, on Positron's board · `TIM4` ranging · `TIM6` the housekeeping second | |
| interrupts, by priority | 0 the RXD capture · 1 the slot compare · 2 the module's supply · 3 `SPI2` · 4 the USART idle lines · 5 `SPI4` · 6 `ALERT` · 7 `ADC1` · 8 `TIM6` | |

| on the RK3506J, three cores at 1.2 GHz | Photon | Positron |
|---|--:|--:|
| the scan and the ladder, of one core | 5 % | 10 % |
| the words read from the memory, 176 MB a second | 25–52 % | 25–52 % |
| Linux, the port and the rest | 19–43 % | 19–43 % |
| **together, of the three cores' 300 %** | **49–100 %** | **54–105 %** |

**These loads are reckoned and not measured.** The loops are compiled and their instructions taken
one a cycle; the memory is read at the speeds measured on other boards with this core, the slower
and the faster; the last row but one is carried from the budget of
[Jansky](../../../jansky/FIRMWARE.md). A pulse is an integration of 160 samples, 93 on the block:
at 10³ a second under 1 % of a core.

**The memory:** the ring 64 blocks, 88 MB; the bursts 31; the rest under 50, of 512. The port writes
176 MB a second and the scan reads as much, 352 of the 3000 the memory could give at its full rate.

**No interrupt sits in a timing path.** An event's time is a sample's number; a late handler cannot
move it, it can only run out of ring, and the ring is half a second.

## B13. What is tested, and where

**On a PC, from files:** the scan and the integration against a synthetic ring — a 1 µs pulse at 300
p.e., a 95 ns single cell, two pulses 2.5 µs apart on the crystal and 0.8 on the block, piled up,
two 400 ns apart, one event; a flash of 100 µs, dense and thin, which opens a burst, and a muon at
−40 °C, which does not; a glow of 200 pulses a frame, which opens one; **the peak sort on the screen
channel — a gamma under the threshold, a thermal capture, an epithermal one, a capture on the
previous one's tail measured from that tail, two 200 ns apart counted as one, each landing in its
window or over range**; the ladder from a synthetic dark stream at 10⁵ and at 10⁷ cells a second,
with crosstalk, an offset and the converter's noise, `N` over 64 seconds within 3 % of the step put
in; the servo's one-code step; the handover blend and the ratio alarm; the dose baseline and a burst
cut out of the ring, across its end too; words lost, an even and an odd number of them, found and
their place told; the record's accumulators and Σ(bands) equal to the count; the list packing and
the frame-0 layout; the NOD's queue and slot; the register map; the cells; the exchange with bad and
late blocks.

**On the bench, against `HARDWARE.md` and `SCINTILLATION.md`:** the pseudo-random pattern through
every line for 24 h with every mark at its place while the memory is kept busy; the noise of both
channels with the module off, idle and loaded; the module's supply cut at a random moment a hundred
times and a frozen Linux, the bus going on through both; `N` read on each SiPM at the bench bias and
stable to 1 % over an hour at constant temperature, and equal within 2 % to the step seen directly
in a histogram of single cells at −20 °C in the chamber, where cells are seen alone; `k` measured
against a known source per built head and written; the SiPM/PIN ratio measured and written; the muon
peak seen on the PIN in a day; a burst of pulses from a pulsed LED into the crystal recorded as a
current-mode waveform at 1 µs; the delay constant per channel from the LED pulse's number against
its trigger's, written; each NOD in its slot at 128 Hz for 24 h with zero fillers on a bench spur.
