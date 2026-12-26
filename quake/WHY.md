<div align="center">

# Quake: why not

**The graveyard: what was weighed and set aside, and why.**

↑ [Quake](README.md) · [NIC-Heimdall](../README.md)

</div>

---

Rejected alternatives and superseded states, with the reason. Nothing returns from here and
nothing is deleted from it.

## 125 SPS on an 8.192 MHz crystal — superseded by 128 Hz off the 2²³ timebase

Slot, round and timeout arithmetic stays exact only at **a 2ⁿ rate**, with no `/125` remainder.
Multiplying 8.192 MHz (2¹⁶ · 125) fails: the 5³ cannot be divided out of a 2²⁰ target, and
÷125 / ÷3125 after a PLL brings the arithmetic back. The sensors took ×128/125: 41.94304 kHz sits
mid the ICM-42688-P's 31–50 kHz `CLKIN`; the ADXL355's `EXT_CLK` at 1.048576 MHz is 2.4 % high,
**inside its oscillator's guaranteed ±2.6 %**. One timer cannot make both: one period, clocks
25× apart.

## 500 Hz with decimation on the node — rejected

No shared ODR below 500 Hz; decimating costs node arithmetic and **four times the bus traffic**.
The ADXL355 is clocked onto 128 Hz instead and gives one sample a frame; only what takes no such
clock is read faster and filtered down (`FIRMWARE.md` §5).

## Free running with no `SYNC`, the ICM–ADXL offset characterised once — superseded

`EXT_CLK` with no per-sample pulse, each sensor latching its phase at start. Now a pulse train to
each chip, 128 Hz to the ADXL355 and 1024 Hz to the `SCH16T`, and every filter's delay taken out.

## The SCL3300's mode as fixed configuration, with an auto-select at boot — superseded

Polled at ~10 Hz and averaged; then chosen at calibration from the gravity vector and read every
16th period, until the chip itself went (below).

## Or-equivalents weighed against the ICM and the SCL3300

- **LSM6DSV32X for the ICM-42688-P** — `INT2` sync, same gyro noise, worse accelerometer; the LSM
  disciplines toward the clock, the ICM's `CLKIN` **derives the ODR from it by construction**.
- **IIS2ICLX and IIS3DHHC for the SCL3300** — quieter or cheaper; the SCL3300 keeps its angle output
  and its lifetime drift stated from stress tests, ±4 mg typical.
- **IIS3DHHC as a cheaper seismic front** — no external clock input, so resampling.

## Two bucks and ten LDOs, an RC on the RM3100 — superseded

Two `LMR43610`s (3.3 V, 4.0 V), a `TPS7A2033` per sensor rail, an RC (22 Ω, then 33 Ω, into 10 µF)
on the RM3100. The MEMS regulate themselves; **an inductor into 10 µF removes buck ripple better
than an LDO at that frequency**. Now one `TPS629206` in forced PWM and a 2.2 µH branch to each
sensor, the RM3100 as on Gauss. The `MCP1700` cannot be sourced reliably.

## A 100 V input bulk — superseded

The board gets a regulated 12 V; every low-rail part is rated 50 V.

## The in-box Quake, the segment and the 3 W budget — superseded

An in-box Quake; up to eight nodes on one ≤ 3 W converter, a plug in the last free `OUT`. **A
measuring unit is never in the box**: one node per run, an 80.6 Ω jumper, the `INA237` trip at
that node's commissioned load.

## The half/full-duplex strap, the USART's hardware `DE`, `LINE_EN` on PE3 — superseded

Every NodBus run is full duplex; `DE` is a GPIO, the echo on `RXD_ECHO`. Nothing switches a
Galvani board at a unit end: `LINE_EN` is held in the socket.

## The supply and the temperature in the payload — superseded

Supply in the last payload byte, alarm in byte 30, die temperatures multiplexed, then queried.
Now SUPPLY and ALARM flags, `REPORT` for supply and board temperature, `HEALTH` for the dies.

## Low-power mode between samples, and a LoRa module on the node — deleted

Never parked; the node waits in `WFI`. **Every alert is the head's**, so the node has nothing to
say off its link.

## A rejoin phased off a neighbour's frame — superseded

A run carries one node, so the phase comes from the card's `TICK`.

## Hard potting in polyurethane — superseded

Now the station's silicone gel: it peels.

## DoubleBarrel 60 cm and QuatroBarrel 120 cm — superseded

30 / 60 / 120 cm, the long one hanging: **gel-filled, a hanging 50 cm tube rings at 24 Hz**. The
pipe took 25 cm steps after it, each lying full length, and is Gauss's now
(`../gauss/CONSTRUCTION.md`).

## A meltable fill, paraffin or gel-wax — superseded

Hot water re-opened it, but it shrinks as it sets and leaves voids at the sensors, and it was
Quake's alone. Now the station's two-part silicone gel, which cures without shrinking and peels.

## The SCL3300 as the drift reference — superseded

It rested on "< 0.05° over life", which the sheet does not give: its offset lifetime drift is
±4 mg typical, ±0.23° (SCL3300-D01, Doc.No. 4921 Rev. 4), of the order of the ADXL355's
ten-year repeatability. A second, independent tilt reading is what it could give, and the `SCH16T`
gives it now.

## The ICM's UI filter at its default `UI_FILT_BW` 1 — superseded

92.3 Hz at the nominal 100 Hz ODR, ~118 Hz at our `CLKIN`, above the 64 Hz Nyquist of 128 Hz:
64–118 Hz folded into the band. `UI_FILT_BW` 5 held it, until the chip itself went (below).

## MEMS alone, in one build — superseded

The best MEMS has 98 µg of its own noise in 1–20 Hz, a quiet hole 0.2: it hides every quake under
~M3 at 30 km. Three geophones hear them, but only where the ground is quiet, and they do not fit a
drilled hole. So two builds, and the MEMS stay in both for what a coil cannot carry.

## One board for both builds — rejected

The strip has to be 25 mm wide and carry its line and converter; the geophones' front wants a can,
a guard and rails of its own, and stands under the Galvani boards of any run. A common board would
have both boards' faults. What is common is the processor, its pins and the image.

## The strip as one board of 300 mm, the magnetometer on it — superseded

Ten centimetres of it carried nothing but the magnetometer's lines, and a strip without the
magnetometer paid for the empty end. Boards of that length are assembled one by one: a panel ends at
250 × 250 mm (JLCPCB, *PCB Assembly Capabilities*). Now the magnetometer has a small board of its
own on a ribbon.

## The `ICM-42688-P` and the `SCL3300` — superseded by the `SCH16T-K01`

One chip instead of two: a gyroscope five to seven times quieter than the ICM's, and an
accelerometer whose zero is stated over its life. The `SCL3300` read the tilt no better than the
ADXL355's own mean over a quiet minute does, and drifts by as much; with two accelerometers their
difference tells whose drift it is. Murata also forbids any coating on the `SCL3300` (Doc.No. 4921
Rev. 4, §7.2), and a tube is filled.

## Every sensor raw, one sample a frame — superseded

Good while each sensor made 128 samples a second itself. The `SCH16T` takes no clock, and its own
low filters leave their delay open by milliseconds; a sinc at so low a rate would sag through the
band of the geophones. Both are read fast and filtered by the node, with a delay known exactly.

## Choosing the sensor on the node, and sending only that one — rejected

A switch in the middle of a quake leaves a seam in the record and loses what the other one held. The
bytes are there for all of them; the server joins them afterwards and can do it again.

## Fewer bytes a geophone — rejected

In two bytes a step would be 6.4 µg, hundreds of times the channel's noise and thirty times a quiet
hole's: the third byte is what the geophone was bought for.

## Two geophones instead of three — rejected

A shear wave shakes the ground sideways, a compressional one along its path: with one horizontal
axis missing, a quake from that side is seen late or weak, and where it came from is not known.

## A geophone's voltage into an instrumentation amplifier — superseded

Its response to the ground's velocity falls by 12 dB an octave under 4.5 Hz, where strong quakes
have their energy. The same coil into a transimpedance amplifier is flat to acceleration from 0.55
to 37 Hz.

## A magnetometer on the plate — rejected

It would read the steel, the anchors and the geophones' magnets. The field is slow and wide, and a
few instruments serve a country: it is Gauss's, or the strip's.

## The `LT8303` straight to 3.3 V on the strip — rejected

One stage less, at several times the price. The `LM5017` makes 10 V and the house buck behind it the
3.3 V, so the sensors hear the same quiet supply on both boards.

## Quake in a Barrel, two boards in a 40 mm pipe — superseded

A sensor board and the Galvani boards in 25 to 100 cm of DN40 pipe, as Gauss still has. It wanted a
hole no hand drill makes, and from 50 cm up a pipe that is not held along its whole length rings
inside the band. The strip goes into a hole that a hammer drill makes.

## A bore of ~20 m with a liner and a cartridge — set aside

Quieter and steadier than anything near the surface, but the drilling costs more than the node, and
a network gains more from more nodes.

## Geophones in a tube of 63 mm — rejected

They fit one over the other, in a hole no hand drill makes, and what holds them upright and square
has to be machined. On a plate they stand on their own ends, level by three nuts.

## A square plate on four feet — rejected

A fourth foot never carries the same as the other three; the plate rocks or bends. And the corners
of a square of the same size stand empty.

## A plate of PVC, nylon or polyethylene — rejected

They creep under a nut for years, and the unit reads it as tilt. Glass laminate does not.
