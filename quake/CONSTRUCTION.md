<div align="center">

# Quake: construction

**How the strip and the plate are built and set in the ground.**

↑ [Quake](README.md) · [NIC-Heimdall](../README.md)

</div>

---

## What holds for both

- **Coupling is the pass/fail.** A seismograph measures the thing it is fixed to; one that can move
  against the ground makes the record worthless. Rock first, then a concrete that sits on firm
  ground; soft ground amplifies and carries the surface's noise.
- **Never on the mast, never on a wooden or upper floor**: those are what it would record. In a
  house it goes to the cellar or the foundation, away from the lift, the washing machine and the
  heating.
- **Within 3° of level** — a pocket spirit level is good to a fraction of that. The levelling matrix
  takes the rest (`FIRMWARE.md` §7). More than 3° leaves a geophone's coil off its middle by over
  0.6 mm of its 2, and turns a MEMS' drift of sensitivity into a tilt that is not there.
- **North comes from outside.** The unit cannot find it: the axes are laid by a line scribed on the
  body, against a map, a house wall whose direction is known, or left unknown where detection is the
  job. A compass lies beside iron.
- **Half an hour to settle, then the calibration** — one command, 64 s of quiet (`FIRMWARE.md` §7).
  In fresh concrete it is repeated when the concrete has hardened.
- **Which one where**: the plate where the ground is quiet — rock, a cellar on the edge of a
  village, a hole of its own; the strip where the street sets the floor anyway, or where all there
  is to drill is a hole.

## The strip — a tube in a drilled hole

```
  the hole, 35 mm ┌──────────────────────────────────────────────────────────────────────┐
     two cables ══╡ cap │ feed · line │ processor │ ADXL355 · SCH16T ├────┤ RM3100 │ cap │
                  └──────────────────────────────────────────────────────────────────────┘
                        0            100         130                160  265      300 mm
```

- **The hole**: 35 mm, ~40 cm deep — a masonry bit of 35 × 520 mm in a hammer drill — into rock, a
  foundation, a cellar's floor or a thick wall; **straight down or exactly level, never slanting**.
  Slanted, both of the sensor's axes carry gravity, and every drift of its sensitivity reads as
  tilt: at 10° half as much again as upright, at 45° nearly four times.
- **The tube**: pressure pipe of PVC-U, 32 × 1.6 mm, 28.8 mm inside, a glued cap at the far end. No
  metal: steel would bend the magnetometer's field.
- **The tube is grouted in along its whole length.** 1.5 mm all round is a thin gap: a fluid fine
  cement grout, or the injection mortar sold for rebar, pushed in from the bottom; the tube's
  outside is roughened first. Where there is nothing to drill, the tube stands in a block of
  concrete like the plate's.
- **The board rests in three plastic discs**, 28.5 mm across, at its ends and in the middle. Where
  it lies a disc is no wider than the board, so each is two pieces, one under the board and one over
  it. Between two discs the board bends at ~290 Hz; held at its ends alone it would at ~72, at the
  edge of the band. **The disc at the sensors is glued to the board and to the tube**, so they move
  with the ground and not with the gel; every disc has notches for the gel to pass.
- **The magnetometer's board has a disc of its own**, glued the same way. While the glue sets, the
  two boards are turned into one plane, each seen from its open end of the tube; the far cap goes on
  after. What is left between them turns the field and nothing else: the shaking and the tilt are
  read on the first board.
- **The cable is soldered on**, no connector: the Cat 6 for the data and two wires of 1.5–2.5 mm²
  for the feed, both let through the head cap and tied to the first disc, so a pull never reaches
  the pads. They end where the builder likes: run on unbroken to the station, or in a buried joint
  box filled with gel. The strip takes copper and 48 V, to 500 m, best under 250
  (`../galvani/README.md`, *Reach*).
- **Before the gel, a small cap goes over the SCH16T**, glued round its edge to the board: the gel
  is liquid when poured, and in under the chip's lid it would shift the reading.
- **The fill is the station's two-part silicone gel** (`../daedalus/CONSTRUCTION.md`), poured from
  the head with the tube upright, up to the cap. It keeps water and air off the board and holds
  nothing; it peels, but the board does not come out of its glued disc whole — **a finished strip is
  replaced, not mended**, so it runs for a day on the bench before it is closed.
- **The axes** are printed on the board, and the same cross is scribed on the head cap. In a level
  hole the tube is turned so that the one across the board lies level.

**What the tube leaves for parts.** The board, 25 mm wide, lies 6.5 mm under the middle of the bore;
over it a part 10 mm wide may be 18 mm high, 13 mm wide 17, 20 mm wide 15.

## The plate — three geophones on rock or concrete

**The block.** On bare rock the plate stands on the rock. Elsewhere on a block of concrete of 40 ×
40 × 30 cm, cast into the undisturbed ground, vibrated so no bubble stays, without reinforcement. In
a cellar the floor is cut out for it and the block touches neither the floor nor the wall: the gap
is filled with soft asphalt, so the house's steps stay in the house. Outdoors it lies at the bottom
of a concrete well ring with a lid, 10 m and more from the house and the trees.

**The plate**: a triangle with sides of 200 mm, a 13 mm hole in each corner, 30 mm from the tip, the
corners rounded.

| material | thick | weight | rings with 2 kg on it at | 10 K move a hole against the concrete by |
|---|--:|--:|--:|--:|
| **ordinary steel, zinc or paint** — the base | 10 mm | 1.4 kg | 1.1 kHz | 1.7 µm |
| **glass laminate, G10 or FR-4** — the other | 20 mm | 0.7 kg | 1.1 kHz | 3.4 µm |
| stainless A2 | 10 mm | 1.4 kg | 1.1 kHz | 5.1 µm |
| aluminium | 15 mm | 0.7 kg | 1.4 kHz | 11 µm |

All four are stiff enough, the band ends at 64 Hz. Steel moves with the concrete and is cut
anywhere; laminate never rusts and takes the earthing away. **No PVC, nylon or polyethylene**: they
creep under a nut, and a creeping foot is a slow tilt. **No paint under the nuts**, for the same
reason.

**The feet are three M10 rods** in expansion anchors in the block: a nut and a large washer under
the plate to level it, a washer and a nut on top to fix it, the gap under the plate at most 30 mm.
Three and not four, because three always stand. Levelled with a level of 0.5 mm/m, the upper nuts
are tightened last and the level read once more.

**The stack**, from the plate up:

1. **the geophones** — one upright, two lying square to each other along the scribed axes — each in
   two half shells of laminate or aluminium, 44 mm across and 22 mm along the body, bored to 25.4 mm
   and drawn together by M4 screws into the plate. So 5 mm of air is left between them, the posts
   and the cover; shells as long as the body would leave less than 1;
2. **three steel hex posts**, M3, 45 mm long, 78 mm apart, towards the corners, and on them **the
   sensor board**, round, 98 mm;
3. on the same posts, drawn out by 40 mm more, **a disc of 2 mm laminate**, 98 mm, and on its two
   faces **the two Galvani boards**, joined to the sensor board by their ribbons: the communication
   board under it, the power board on top, so its converter is farthest from the geophones. The
   power board on a 300 V run is the pod's, **`G-300-U-6`**, 30 × 90 mm (`../galvani/HARDWARE.md`),
   on a 48 V run `G-48-U`. Over the disc a board may be 80 × 55 mm; under it, between the posts, 68
   × 67 or 80 × 44.

~120 mm in all, and on its posts it rings at ~540 Hz. **Open until the boards are drawn:** whether
the sensor board stands over the geophones, as here, or beside them on the plate.

**The plate is earthed, the electronics float.** The anchors tie a metal plate to the ground, while
the unit's circuits hang free of it at the end of their run (`../galvani/README.md`, *The cable, the
ground and the termination*). So under every geophone lies 1–2 mm of glass laminate, and round each
post the board has no copper within 10 mm. A laminate plate needs neither.

**The board is lacquered, except the SCH16T**, which is masked first. The coating is for damp, and
it stops at the geophones' pads until their wires are soldered.

**The cover is a piece of sewer pipe**, KG DN110 of PVC-U, 110 × 3.2 mm, 13 cm of it below its
socket. It stands inside the three rods, so the nuts stay outside it. Its cut end is glued to the
plate all round with a neutral-cure silicone or an MS polymer — **never an acetoxy one, whose acid
would stay inside** — and three small angles hold it by screws besides. **The socket is up and the
pipe's own plug closes it**, on its rubber ring and by hand, so the boards can be reached. The cable
glands go through the plug; outside, the cables are tied down to the plate, inside they have slack
enough to lift the plug. A bag of silica gel goes in. **Over it all goes a box of polystyrene**, 5
cm thick, against draughts and the day's warmth, which tilt the plate.

**The cables** are the station's: the Cat 6 or the fibre and the feed's two wires, as the pair of
Galvani boards asks. The 80.6 Ω termination is a jumper on the communication board.

## Water

The strip is closed and filled, and half a metre of water over it is 0.05 bar; its place may be wet.
The plate's cover is tight against damp and drips, **not against standing water**: its hole has a
drain or its lid keeps the rain out.
