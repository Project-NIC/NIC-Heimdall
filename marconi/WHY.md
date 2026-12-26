<div align="center">

# Marconi: why not

**What was weighed and set aside, and why.**

↑ [Marconi](README.md) · [NIC-Heimdall](../README.md)

</div>

---

## The single loop and its burst — the unit before this one

**One loop of 1 m, 0.5 to 16 MHz, an `AD9265-80` of 16 bits read by an STM32H7A3 over its parallel
port.** Every 20 s it took a burst of 7.8 ms and worked it through in 0.3 s. It followed eight
carriers, the Doppler of four time stations by bursts of 1 ms, and the sounders written in its
table.

| what it could not | why |
|---|---|
| **hear all the time** | it listened for 0.04 % of it. The memory held one burst of 1 MB, and the transform took 38 times longer than the signal |
| find an unknown sounder | one that is not in the table sweeps past between two bursts |
| see the fading | it needs ten and more looks a second |
| tell a direction | one loop, one channel; the port takes 100 MHz and two loops want 134 |
| hear the upper bands | its filter closed at 16 MHz |

No program would have mended that: the memory, the core and the port each stop it. Its loop, its
clamp and its two amplifiers were right and carry over.

**What was tried on it for a longer record:** halving the rate on the way in wants a filter of some
65 taps, four times what its core can do; a second external memory gave 31 ms in place of 7.8, 6 dB
on the weakest stations and still a burst; a narrower band to 12 MHz would have lost `WWV` on 15
and `RWM` on 14.996 MHz.

**Its transform in whole numbers of 16 bits** left its rounding 89 dB under a full tone, where a bin
holds 103 to 129. Floating point took its place.

**A product test by frequency alone** threw `WWV` out: 10 and 15 MHz are exactly twice and three
times its 5. The level has to follow too.

## The processor

| weighed | why not |
|---|---|
| **Zynq 7020** (`MYC-Y7Z020-V2`, some USD 112) | **the reserve.** Surer in its input and its spectra, which would run in the gate array without a pause. But the array is a second language, and every change would need somebody who writes it. It comes in if the RK3576J's camera input stops between two blocks |
| **T536** (`MYC-LT536`, USD 97) | takes 14 bits by its papers, to 148.5 MHz. Its four A55 would be 51–85 % loaded by the spectra alone, and no paper says that its input takes a stream with no pause between lines |
| **T527** (`MYC-LT527`, USD 95) | stronger than the T536; its datasheet does not list 14 bits |
| **RK3506J** | its parallel input takes a converter's stream by design, to 100 MHz; three A7 cannot do the spectra of two loops |
| **the RK3576J's own FlexBus** | made for a converter, with no frames; ends at 100 MHz, so 47 million samples a loop and a band to some 16 MHz. It is the way back should the band go down |
| **AM5749** | its input is proven, to 165 MHz with every word stored; some USD 445 for a module, for less strength, and 3 W with nothing to do |
| **RK3588J** | stronger; no FlexBus, no debug mode of the camera input in its manual |
| **STM32N657, STM32V8, RA8M2** | their parallel ports stop at 120 MHz or are not known, and one core does not do two loops |
| **`MYC-CZU3EG`** | does everything, for USD 469 |

**A computer indoors and the raw samples sent to it.** 268 MB a second want fibre of several
gigabits, and a computer that takes tens of watts all the time.

**One processor with Linux and no H523.** Linux answers late when it is busy and a restart takes
tens of seconds; the bus wants a frame every 1/512 s and the time to a microsecond.

**The fourteen bits over a bridge to MIPI** (`TC9591XBG`): one more part with a program of its own
to set up, sold as not for new designs. It stays in mind while the camera input holds.

**A fine spectrum of the whole band without a pause.** Nothing that is measured needs it: the
sounders and the narrow places live from the 65.5 kHz channels, and the levels from one fine look a
second. It would cost three times the work.

**Channels of 16 kHz in place of 65.5.** A broadcast is 5 kHz from the next, so such a channel
still holds three. A fifth more arithmetic and four times the memory for nothing.

## The module's system

What was weighed for the system itself is Jansky's
([there](../jansky/WHY.md#the-modules-system)).

**The mainline kernel.** On the RK3576 its camera driver takes only MIPI; the parallel input, by
which the samples come, would be written anew. Rockchip's has it.

**Rockchip's newer kernel, 6.12.** It has the same drivers, but the module's maker gives the 6.1.

## The converter

**Its 16-bit sister `AD9269-80`,** on the same pads, 3 dB quieter for five to eight times the
price. All its bits would leave no line for the marks. In the whole unit it is worth 0.1 to 0.4 dB
by day.

**`ADC3643`** by TI, 79.0 dBFS: 65 million samples a second at the most, so the first fold onto 30
MHz comes from 32.9 in place of 37.1; other pads, some USD 90, none found in stock.

**`ADC3683`**, 18 bits, sends them in series over LVDS, which only a gate array takes.

**`SC1252`** by Simchip, a copy with the same pins and patterns: its false signals are 11 dB
stronger at 30 MHz. It fits if the price should ever ask for it.

**Two single converters `AD9265`** want 32 lines of an input of 16.

**12 bits,** the most of the camera input's ordinary modes: 0.9 dB worse in all, against 0.3 with
14.

**The loop's mark made by the H523.** Its delay against the converter's clock is in no sheet, and a
line that changes with every word has to be right within 2 ns. The converter's own `DCOA` changes
with the data to 0.1 ns.

## The filter

**The RC ladder of the unit before, moved up.** To 30 MHz it takes 12 dB where the coils take 5,
and it stops the fold from 37 MHz by 4 dB more.

**Coils had been left out** for the magnetic antenna beside them and for a resonance of their own
in the band. Neither holds here: twenty turns of 2 mm² catch some 90 dB less than the loop, what
they send back is some 60 dB down, and they resonate at 250 MHz.

**Coils on ferrite or in layers.** A core mixes strong stations.

## The gain

**The twelve decibels taken off at S1** cost 1.3 to 3 dB more than at S2, for S2's noise stays
while the signal falls, and S1's capacitor would have to be switched with it.

**×8 at S1.** 0.7 to 1.5 dB better at a quiet place, but S1's offset would take 1.76 V of the 2.8 it
swings.

**A third amplifier.** As a buffer it brings nothing; sharing the gain 4 · 4 · 2 it makes strong
stations some 8 dB cleaner at 10 MHz and costs 10 mA a loop. The relays do that where it is needed.

**The base at a lower gain and a relay that adds.** Most sites are quiet and most strong ones are
known beforehand. The unit is delivered at its most sensitive.

**A gain that switches itself.** Every switch would be a step in every level. The unit says how
near to full it comes, and a person sets it once.

**Two `ES2D` for the clamp.** The 1.4 m loop would survive a stroke from 30 m in place of 50, and
lose 0.8 dB at 20 MHz and 2 dB at 30 to their capacitance.

## The antenna

**One loop.** It has two blind sides and gives no direction; for six time stations around one site
the worst stood 6 dB down however it was turned.

**A third loop, lying flat.** It hears nothing of an upright wave, at any height above the horizon.

### No electric antenna: the station does not know where it will stand

A short vertical — whip, cross, ring, top hat, any height — has its null at the zenith, where a
near transmitter arrives. One hop off F2 at a 300 km virtual height:

| distance | elevation | short vertical |
|---|---|---|
| 8 000 km | 4.3° | −0.0 dB |
| 2 000 km | 16.7° | −0.4 dB |
| 1 000 km | 31.0° | −1.3 dB |
| 600 km | 45.0° | −3.0 dB |
| 200 km | 71.6° | −10.0 dB |
| overhead | 90° | **−∞** |

A vertical loop measures the horizontal `B`, independent of elevation, so it is flat in elevation
and sees the zenith, and two crossed ones have no blind side. A vertical's zenith null moves only
by standing further from the transmitter — backwards, since a near-vertical path measures `foF2`
directly, not through the secant law (`FIRMWARE.md` §6).

### Held, with the condition

| antenna | out because | comes back when |
|---|---|---|
| **vertical whip** | the zenith null; an E-field antenna — local electric noise a loop rejects, a counterpoise on a site deliberately not earthed | a fixed position known far from every transmitter used, **and** a site electrically quiet against a loop |
| **horizontal cross of half-dipoles, or a horizontal ring, as a capacitive top hat** | the same zenith null — the downlead is the antenna, not the ring; at 3–5 m it resonates **inside** the band, and `S1` is compensated for an inductive source | the same, **and** its resonance above 30 MHz, **and** a front end compensated for a capacitive source |
| **Adcock array** | the two loops give the direction; four rods on a roof are four lightning finials | a build that has to tell front from back |
| **a ferrite rod** | ~14 turns usable to 16 MHz, fewer to 30, against Tesla's ~150: 15.7 dB down where the loop has 11.2 dB over its own amplifier | never at this band top; Tesla's rod wins at 512 kHz for the same reason |

### Rejected on the loop itself

**Series R or series C on the loop.** A series element puts a corner that follows the coil — the
antenna-dependent response the virtual short exists to avoid: 36.5 Ω costs 16 dB at 300 kHz; the C
is second-order and inverts phase across its resonance.

**More turns, spread turns, a shunt resistor across the loop.** `L ∝ N²` tightens
`i_n < e_n/ωL` faster than it buys signal; a shunt across a virtual short carries almost no current
and steals frequency-dependently.

### The surge clamp

The figures are the 1 m loop's.

**`BAV199`, one or three in parallel — superseded by two `ES1D`.** It is rated for 4.0 to 4.5 A over
1 µs by its makers, 2.0 A by onsemi: one holds a 30 kA stroke from ~210 m out, three from ~85 m,
against the `ES1D` pair's ~30 m. Its 2 pF bought nothing behind a virtual short.

**A gas tube at the loop's terminals, ahead of the 2 Ω.** The loop's own inductance holds the EMF
back, and the terminals see only the drop over the 4 Ω and the clamp: 35 V at 100 m, 118 V at 30 m,
352 V at 10 m. The most sensitive tubes fire on a microsecond front at 350–600 V (Bourns 2035 and
2057, Shaoxin SXH8), so one would strike from ~10 m in at best, where the board is a repair anyway.

**A larger resistor in each leg.** 5 Ω instead of 2 Ω halves the current again and costs 3.4 dB at
0.5 MHz, with a corner that follows the loop (above).

## Front end

The figures are the single-loop unit's, to 16 MHz; the order they give holds to 30.

**`LMH5401` on S1 — superseded by the `THS4520`.** It is the quieter part: 3.4 · 1.5 · 0.6 dB of
signal-to-noise at 1 · 5 · 16 MHz at a rural site by day, 1.7 · 0.3 · 0.5 dB on a summer evening.
But S1 stands on a 4 Ω loop at dc and amplifies its own offset: ±5 mV at the most, and on TI's model
at 3.3 V, with all the gain in S1, a part at 5 mV stands against the end of its ±1.4 V swing and
passes nothing. Its sheet (SBOS710D) states no open-loop gain — the model (SBOM920) shows 56.9 dB,
flat to ~17 MHz, so the response below 2 MHz hangs on a figure nobody guarantees — and its
distortion curves start at 10 MHz. It takes 180 mW against 43. A 5 V rail for it alone would carry
the offset and leave the other two open.

**`THS4541` on S1 too.** Its open-loop gain is tested, 100 dB at the least, and its offset is ±0.7
mV over −40…+85 °C, a quarter of the `THS4520`'s; it is 0.7 dB noisier at 1 MHz. It allows only ±1 V
between its inputs, and the surge clamp's drop exceeds that in a near stroke (`HARDWARE.md` §2). It
stays on S2, behind a capacitor and the ladder.

**More of the gain in S1, S2 at ×2 or ×1.** S1 at 8× has twice the swing and half the loop gain — 12
dB more second harmonic from medium wave — and twice the offset, 1.8 V of the 2.8 it swings. It
would be worth 0.7 dB at 10 MHz and 1.8 dB at 16 MHz.

**Two single op-amps instead of one differential amplifier** (`OPA855`, `LMH6629`, `OPA847`).
Quieter, and the `OPA847`'s dc gain is tested, 90 dB at the least. The loop shorts their two inputs
together at dc, so the difference of two offsets is amplified instead of one; the `OPA855` allows 1
V and the `OPA847` 1.2 V between its inputs, and the `OPA847` wants ±5 V; they are stable only from
a gain of 4 to 12, which nothing sets for the signal common to both.

**`THS4509`.** 3 GHz and 4 V between the inputs, but 1.8 V<sub>PP</sub> of swing on 3 V, which S1's
offset would fill.

**`LTC6409`.** 1.1 nV/√Hz, but 8.7 pA/√Hz: at the `Rf1` of 4.7 kΩ it was weighed with, `i_n·Rf` =
41 nV swamps the band top — 1.4 dB behind the `THS4541`.

**`LMH3401`.** Fixed internal feedback — a few hundred ohms against the 1.18 kΩ needed.

**Tuning to one place at a time, a mixer in quadrature.** It needs a slower converter and bears
strong stations better, but it sees 512 kHz at once, and a sounder crosses that in five seconds: a
slice and not a sweep.
