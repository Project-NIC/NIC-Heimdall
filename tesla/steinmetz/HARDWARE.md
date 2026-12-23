<div align="center">

# Steinmetz: what differs from Tesla's build

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Steinmetz](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**The board is Tesla's to the last part and is not described here**: `../HARDWARE.md` is the board.
This document is what stands around it — the range it is set to, the run, the feed, the vehicle's
supply and the antenna.

## The range, closed

**Steinmetz stands with the range relay closed, 20 dB down**, on a vehicle and under a line: the
relay at the first amplifier, its values and its stability are Tesla's (`../HARDWARE.md` §2, *The
range*), and `GAIN` 1 is what the image starts with. **A static site away from the line may open
it** and hear with Tesla's floor. What the closed range gives here:

| | open | closed |
|---|---|---|
| clipping field | ≈ 690 nT | **≈ 7.0 µT** |
| a 400 kV flashover's restrike, 820 A, clips at | 225 m | **22 m** |
| a 110 kV restrike, 225 A, clips at | 62 m | **6.1 m** |
| a 30 kA return stroke clips at | 2.9–4.3 km | **290–420 m** |

A line's arcing — tens to a few hundred amperes re-striking under the vehicle at 20 m — sits inside
the range instead of on the rail; a full flashover at 400 kV still clips at the roadside, and its
time survives the clip.

## The link to the roof

**Copper, two-pair 485 at both ends — the communication board in the unit's `NB IN`, the same parts
on the Proteus's own board — on one hybrid cable: four 100 Ω pairs and two 0.75 mm² cores in a PUR
jacket, shielded, drag-chain rated, −40…+80 °C, through one gland on each enclosure.** The pairs
carry data TX, the clock at 2²², ground and data RX, full duplex at the rung `BUSCFG` hands down —
2²⁰, the one unit on its port — as on every NodBus run; the cores carry the 12 V. The shield lands
on the station enclosure's ground at the station end only; the roof end floats, as every unit end
does. In a vehicle the run is 3–5 m: 15–25 ns of cable against a 954 ns bit, on 100 Ω pairs the
boards terminate at ~100 Ω.

**At a static site the same two boards carry the run to 500 m**, on the ~100 Ω UTP Cat 6 data
cable the family names; past 50 m the feed is a source cell at the station and a unit power
board at the unit's `PWR IN`, by the station's own run rules (`../../galvani/README.md`).

**Glass never stands on Steinmetz.** The copper board is already isolated and its common-mode
window covers a vehicle; a fibre's weak points — the gland, the bend, the connector — are exactly
where a vehicle flexes.

## The feed to the roof

**The isolated 12 V board in the Proteus's one power socket**: the board's 12 V across a barrier,
0.4 A, ~5 W, its `INA237` reading the whole run. **The unit takes it on its own `12V`
terminals** and makes its 5.4 V, 1.8 V and 3.3 V from it as it does behind any feed; no power
board stands on the roof and no converter switches beside the rods. The load is the measuring
unit's ~3 W and the communication board's ~0.3 W, against the cell's 5 W.

## The vehicle supply

**The Proteus is fed from the vehicle through the isolated DC/DC brick on its own board** —
9–36 V in, 12 V out, 10 W, off below 7 V (`../../proteus/HARDWARE.md`) — and sees the brick's output
as the 12 V wire, the way a station sees its pack. The vehicle's body is the brick's input ground
and nothing of the station's. The brick rides through a cranking dip down to its ~7 V cut; below
it the Mayak's backup cell writes, reports and lets go, and the station boots when the engine runs.
A small LiFePO4 pack ahead of the brick is the build where the unit must not reboot at every start.

## The antenna

**Polaris sits on Kronos in the cabin; only the antenna is remote.** In a vehicle the bought
active antenna is glued to the windscreen inside the cabin, its coax to Polaris's bias tee; at a
site it stands on the mast on its insulating bracket, as `../../kronos/polaris/README.md` draws it.
Nothing of the GNSS is on the roof.

## The enclosure

**Tesla's** (`../CONSTRUCTION.md`): the frustum of three rods, the board behind its sockets, and
**one penetration — the hybrid cable on its gland**; no connector outside, no antenna.
