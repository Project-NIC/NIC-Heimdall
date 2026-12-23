<div align="center">

# Marconi: the loops and the mast

**The two crossed loops, how they are held and where they stand.**

↑ [Marconi](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**Computed, not built.** The electrical side is in [`HARDWARE.md`](HARDWARE.md) §2.

## Two standing loops, crossed

**Each loop is one turn of copper tube standing on edge, the two at a right angle.** One loop hears
best along its own plane and nothing across it. Two leave no blind side, and from how the wave
divides between them follows where it came from. Both hear from the horizon to straight overhead.

**The direction has an ambiguity of 180°:** two loops do not tell front from back.

| diameter | 1 m | **1.4 m** | 1.8 m |
|---|---|---|---|
| **choose it for** | little room, the best direction | **everything; start here** | a quiet place and the weakest signals |
| a direction can be trusted to about | 20 MHz | **14 MHz** | 10 MHz |
| worse than a receiver with no noise, a rural site by day, 5 · 10 · 20 · 30 MHz | 4.4 · 2.1 · 1.7 · 4.0 dB | **1.6 · 0.7 · 1.4 · 3.5** | 0.7 · 0.4 · 1.2 · 3.0 |
| one ring weighs | 1.9 kg | **2.6 kg** | 3.3 kg |
| wind at 40 m/s on one ring | 80 N | **115 N** | 145 N |
| it sags by its own weight | 0.4 mm | **1.5 mm** | 4 mm |

**Why the direction ends:** a ring fed at one point is also a little of a wire antenna, the more
the larger it is. Above the frequency in the table a wave lying flat from 30° above the horizon
misleads it. An upright wave is read to 2° up to 30 MHz by all three.

## A ring

| | |
|---|---|
| the tube | copper, **22 × 1 mm**, a plumber's; soft, bent on a former, or hard and rolled |
| its length | 3.1, 4.4 or 5.7 m |
| the gap | at the foot, some 40 mm, both ends going into the box to `LOOP A` or `LOOP B` |
| the ends | flattened and drilled for an M5, tinned |
| a joint, where the tube is not in one piece | a soldered sleeve, opposite the gap; none by a screw: a joint that goes bad over the years is what ends such an antenna |
| the finish | a paint for copper, white, or a sleeve of PPR 40 mm; a PPR 32 × 5.4 has a bore of 21 mm and does not take the tube |

**The tube is thick because a thick one has less inductance,** which gives 0.7 to 1.8 dB at 20 and
30 MHz over one of 10 mm. The metal's own resistance does not matter.

**The two rings are the same size,** because 1 % in the diameter is half a degree of direction. One
is set 25 mm lower than the other, so it passes under it at the top and again at the foot; it is
threaded through the other's gap before both are fixed.

## How they stand

```
                   ___
                /   |   \        the two rings cross at the top and at the foot,
               |    |    |       insulated from one another
               |    |    |
               |    |    |
                \   |   /
                 ‾‾[box]‾‾       the board, right at both feet
                     ║
                     ║           an insulating piece, 0.5 m
                     ║
                     ║           the mast
```

- **They hold one another,** crossed at the top and at the foot in blocks of a hard plastic, PA6 or
  POM, black. With the 1.8 m a glass-fibre rod through the middle carries the top. **Never a metal
  one:** it would be a third antenna in the middle of two.
- **The rings do not touch,** 3 mm of plastic between them at each crossing.
- **The box** is plastic, at the foot, the board's two loop screws straight above the feet, the
  leads under 50 mm and both loops' the same length.
- **The first half metre of the mast is not metal**, and the mast ends under the box. Neither the
  box nor the rings are connected to it. Everything on the board floats together, so a stroke
  nearby lifts all of it at once and finds nothing to drive a current through; connected to the
  mast it would.
- **The cable goes straight down** from the box along the mast, away from both rings.

## Where

- **Loop A's plane lies north and south,** by a compass and the local deviation, to 2°. The rest is
  taken out by calibration.
- **3 m or more over a roof or the ground,** and its own height away from gutters, wires and other
  metal: a large piece of it bends the direction and does nothing much to the level.
- **As far from the house's electronics as the cable allows,** solar inverters and switched
  supplies above all. At a noisy site they set the floor and not the board.
- **The gain is set once** after it stands (`FIRMWARE.md` §8). The unit says after a week of
  listening how near to full the converter came.

## The calibration

**The direction,** once: a time station or a broadcast with a known place, under 5 MHz by day,
where the wave runs along the ground. The program compares what it reads with the true bearing at
two or three of them and keeps three figures: the turn of loop A, the ratio of the two loops, and
the angle between them.

**The level** needs none: it follows from the loop's diameter, which is typed in, and the parts'
values.

## Lightning

**It is the unit of the station most open to a stroke.** The clamp takes one of 30 kA from 30, 50
or 70 m away by the loop's size. One that is nearer, or hits it, ends the board. It has a spur of
its own, so the others stay; a spare board is the remedy.
