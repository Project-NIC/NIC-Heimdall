<div align="center">

# Jansky: why not

**What was weighed and set aside, and why.**

↑ [Jansky](README.md) · [NIC-Heimdall](../README.md)

</div>

---

What concerns the front end, the converter, the rods and the filters is the light board's:
[`../tesla/WHY.md`](../tesla/WHY.md). This page has what is Jansky's own.

## The unit

**Everything on the light board's H7A3.** Tesla, Pip and Steinmetz are one board with one of three
programs, because the H7A3 has the strength for one of them and not for all three at once. A
station that wants the strokes, the carriers and the arcs together would carry three boards and
three sets of rods. The light board stays, for a station that wants one of them and little power.

**A slot for each task.** Strokes, sources, carriers and texts each with a slot of their own leave
one overflowing in a storm while the others are empty. One queue over five slots gives the room to
whoever needs it.

**The records of Tesla, Steinmetz and Pip taken over.** Their type is the two lowest bits of a word,
four kinds in all, and the same bits mean something else on each board. A first byte with a code has
room for 255 kinds and one meaning for each.

**Eight slots.** The bus at 2²⁰ gives a slot four frame-times, and five of them fit it. Eight want
2²¹, and a unit alone on its port runs at 2²⁰, on copper and on glass alike.

**The samples kept, or sent, for an unknown impulse.** The unit measures; it keeps no recordings. An
unknown impulse goes out with its time, strength and direction like every other, under its own code.

**The texts of everything that can be read.** Only what is sent openly to everybody is read: time,
sea weather, warnings, `SAQ`. Private traffic gives a level and nothing more.

**The stations' table sent from the server.** It would have to be kept for every place on Earth. The
search finds what is heard at the site.

**A neural network for the classes.** What tells a stroke from an arc is a handful of figures that
are measured directly: the parting of the strips, the rise, the decay, the phase in the mains
cycle. Rules over them can be read and tested.

## The processor

| weighed | why not |
|---|---|
| **AM62L** (`MYC-YM62LX`) | the same port with the same figures and some 0.3 W less. For about the same price it has half the memory, and the module on offer has no eMMC. **It is the next in line** should the AM6252's pads or supply fail |
| **RK3506J** (`MYC-YR3506J`) | cheaper. Its port takes 3.3 V only, so a translator is needed; the 50 MHz of its clock is given for its sister parts and not for this one, and no timing is given. It is the third in line |
| **RK3576J, RK3568J** | the same port, with no highest clock in their papers, and far more strength than is needed |
| **T536** | its audio port ends at 24.576 MHz, under the converter's 33.6 |
| **STM32V8** | too weak for everything at once, and not out. It suits the light board, in the H7A3's place |
| **STM32N657** | an input clock of 16 MHz at the least against the wire's 4.19, no flash of its own, only ball packages |
| **RA8M2** | a main clock of 8 MHz at the least, and two audio ports where the converter has more lines |

**One processor with Linux and no H523.** Linux answers late when it is busy, its clock is the
module's own crystal, and a restart takes tens of seconds. The bus wants a frame every 1/640 s and
the network's time to a microsecond. The H523 is small, always ready, and is the same on several
units.

## The module's system

**Debian or Alpine.** Both stand on packages and loadable modules, for a computer whose use changes.
Here one program runs for years.

**Yocto.** It builds the same small system, with far more to learn and to keep, for a few boards.

**The kernel of the module's maker,** a 6.1. The mainline one knows the chip and the port, and is
mended for years without waiting for the maker.

**A system on a partition of the eMMC.** One file in the memory cannot be harmed by a cut supply,
and an update is one file written.

**The filters and the transforms in the kernel.** The program reads the very memory the DMA writes,
so nothing would be faster. A mistake in the kernel stops the whole module; a mistake in the program
only starts the program again.

## The way of the samples into the module

**Through the H523.** It has no port for three serial lines at 33.6 MHz with one clock, and it would
have to hand on 16.8 MB a second for nothing.

**Through the H7A3 as an interpreter.** The light board's processor takes the lines into its audio
port and gives them on over a parallel one. It works, and it is one more processor, one more program
and one more place where a sample can be lost.

**Over SPI, the converter as the slave.** The module would have to ask for every sample 2²⁰ times a
second. Linux cannot, and its SPI does not follow a foreign clock.

**A parallel converter, `ADS8422` or `ADS8686S`.** One has a single channel, the other 16 bits at 1
MSPS. Both are noisier than the `ADS127L14` the front end is built for.

**`MCASP0`.** Its pads stand at 3.3 V on MYIR's module and the converter's at 1.8. `MCASP1` is the
same port with its pads at 1.8 V.

**A level translator in the six lines,** for a module whose pads stand at 3.3 V. Its delay is
0.5–6 ns with no limit on the difference between two lines, and of the 7.9 ns of setup 2.4 could be
left. Should `MCASP1` not be free, another module is the way.

**The converter's clock from the module.** It has its own 25 MHz crystal, so the samples would drift
against the network's time, and a restart of Linux would stop the converter.

## The time marks

**A start of the port on the second and a count from then on.** One lost sample would shift every
time after it and nothing would tell. The marks show a loss within a millisecond.

**A mark on the module's own input pin.** Linux sees it tens of microseconds late, and never the
same. A mark in the data stands beside its sample however late the program reads it.

## The supply

**A reset line to the module.** A hung module is started again by taking its 5 V away. That needs
the switch that is there anyway, and works in every state the module can fall into.

**The module fed from the 5.4 V of the front end.** Its current moves by an ampere as it computes,
and the three analogue regulators would stand beside it.

**A second converter for the four-core module.** The one fitted gives 3 A and carries both.
