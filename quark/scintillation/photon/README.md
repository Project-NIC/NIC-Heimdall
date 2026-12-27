<div align="center">

<img src="NIC-Photon.svg" width="200"/>

# Photon

**The gamma unit.**

↑ [Quark-Scintillation](../README.md) · [NIC-Heimdall](../../../README.md)

</div>

---

> The board and what both scintillation boards share: [`HARDWARE.md`](HARDWARE.md); the rails'
> parts are the family's (`../../../galvani/HARDWARE.md`). **The GM-tube build of Photon is the HV
> variant**, counted on `Quark-Tubes`: [`../../tubes/HEADS.md`](../../tubes/HEADS.md).

**Photon** watches the **gamma rays and X-rays** — the energetic light thrown off by radioactive
decay, by cosmic rays, and by the gamma flashes that ride on big lightning storms (TGFs). Gamma and
X-rays are **photons** — one quantity, separated by origin and not by energy — and Photon is the
unit that measures it, **in two builds**:

- **Scintillation — NOD, NodBus type 9 `Photon`, one NUMBER**: CsI(Tl) cube + SiPM + PIN on a board
  with the `AD9251` and a module under Linux, counts *and* energy per event. The design is
  [`SCINTILLATION.md`](SCINTILLATION.md); the bus contract is [`BUS.md`](BUS.md).

  **Every frame it publishes one 32 B record**, all of it accumulated since the second began so
  that frame 127 carries the second and the difference of two frames carries one frame: **count
  `uint16` · the sum of the events' energies `uint32` in keV · the largest single event `uint16` ·
  twelve energy bands**. The mean is that sum over that count, the median is interpolated in the
  band crossing 50 %, and the dose is the same sum × a constant — all downstream and exact.
  Nothing that cannot be added leaves the unit, and the flags are the frame header's `status`
  byte, not payload.

  **The SiPM and the PIN are ONE measurement, switched per event by its energy** — the SiPM's up to
  2 700 keV, the PIN's from 2 900, a linear blend between. Two instruments with overlapping windows
  give one reading and not two series: the SiPM is the finer one to the end of its range, and the
  PIN, coarse under it, goes on where the SiPM has no more. What watches the pair is the **ratio**
  of the two areas on the events between 1 000 and 2 700 keV, against a persisted constant — over
  10 % out is `HEALTH` DEGRADED, so a channel that has moved reports itself without costing an
  address.

- **Tubes — the HV variant**: GM tubes behind graded Pb, K1 · K2 · K3, counting on `Quark-Tubes` and
  riding its mini frame ([`../../tubes/HEADS.md`](../../tubes/HEADS.md)). Beside the scintillation
  build stand the neutron side (**`Neutron`**, a channel in Positron's record, type 10 reserved for
  it) and the beta unit (**Positron**).

## The converter and the two processors

**One `AD9251BCPZ-80` a board** — dual 14-bit, 80 Msps, with a clock divider inside, so **it takes
the clock the bus hands it** rather than making its own ([`HARDWARE.md`](HARDWARE.md) owns the part;
Marconi carries the same one, a channel a loop). Two channels is what **one head** wants: the gamma
crystal is read by a SiPM and a PIN together and their ratio only means anything on the same event,
so that pair owns a converter.

**Its samples run straight into the memory of a module under Linux**, ArmSoM's `CM1` with an
RK3506J, both channels in turn on one set of lines, and the module finds the pulses and measures
them. **An STM32H523 beside it** is the network's time, the converter's clock, the bias and the bus;
it touches no sample. All three stand at 3.3 V, so nothing is translated between them.

**The rate is `21 × 2²¹` = 44.040192 MSPS a channel**, 88.080384 million words a second on the pins.
Two channels in turn cost half the word rate, so the binary rung would be 2²⁵; this rate keeps an
integer sample count **per second and per frame**, is made by an integer PLL, and leaves the pins
12 % under the 100 MHz of the module's port.

**What it delivers, per channel:**

| channel | the pulse at half height | samples |
|---|---|---|
| CsI(Tl) gamma, its light on a 1.5 µs tail | 3.0 µs | **133** |
| plastic beta — `EJ-240`'s 285 ns on Positron's 600 ns tail | 1.0 µs | **45** |
| a single microcell's recharge | 95 ns | **4.2** |

The first two are what the energy is read from. **The third is not measured**: the calibration
ruler, the one-cell step, is a cumulant statistic of the dark stream between events
(`SCINTILLATION.md`, *The calibration chain*) and asks nothing of the sample count; the next rung
up would leave less than 8 % of margin on the port and nothing wants it.

**No high voltage is tracked on the scintillation side.** Nothing on the two boards exceeds ~36 V
but the photomultiplier's divider, −1200 V in its own corner under `Quark-Neutron/Positron`, fed
from Helion's kV source.

## Files

| File | Contents |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the `Quark-Photon` board — and what both scintillation boards share |
| [`FIRMWARE.md`](FIRMWARE.md) | the two programs, described — the same on this board and Positron's |
| [`SCINTILLATION.md`](SCINTILLATION.md) | the gamma head's physics and front end, the calibration chain, the reference tables, the bill of materials |
| [`BUS.md`](BUS.md) | the 32 B record, Photon's and Positron's |
| [`calc/charge_stage.py`](calc/charge_stage.py) | the charge stages' margin, noise and range, and the ruler read through them |
| [`calc/energy.py`](calc/energy.py) | how finely the SiPM and the PIN read an energy, and how long the pulses are |
| [`calc/port.py`](calc/port.py) | the converter's words into the module: the timing and the ground through the headers |
| [`calc/rails.py`](calc/rails.py) | what the two boards draw, rail by rail |

## Licence

Hardware: CERN-OHL-P v2 (`../../../LICENSE-HW`) · Software: MIT (`../../../LICENSE`) — Copyright (c)
2026 NIC — Native Intellect Community
