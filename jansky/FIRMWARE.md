<div align="center">

# Jansky: the firmware, described

**The two programs of the board: what each does, in what order and with which numbers.**

↑ [Jansky](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**A concept: nothing is written in code or run on hardware.** The page says what the program does,
precisely enough to write it and to test it. The records are in [`BUS.md`](BUS.md), the board and
its pins in [`HARDWARE.md`](HARDWARE.md), the frames and what every node has to do in
[`../core/PROTOCOL.md`](../core/PROTOCOL.md). Where this page and one of those differ, that one
wins. Loads of the processor are estimates and are marked so.

## 1. Two programs

| | on the STM32H523 | on the AM6254, under Linux |
|---|---|---|
| **does** | the network's time, the converter and its clock, the time marks, the frames on the bus, the second to Kronos, the module's supply | everything that needs the samples: the impulses, the carriers, the search, the codes, the texts |
| **must never** | touch a sample | time anything by its own clock |
| **if it stops** | the unit is silent on the bus and its watchdog starts it again | the bus goes on with empty frames, and the H523 starts the module again |

**The rule between them:** the module says *what* and *at which bit-clock*; the H523 says *when that
was*. A late Linux costs nothing while its memory lasts, because the time lies in the samples.

**The H523's program is the light board's**, one for Tesla, Pip, Steinmetz and Jansky, and by its
TYPE it knows which of them the board is ([§1 there](../tesla/FIRMWARE.md#1-two-programs)). This
page has of it only what is Jansky's own; the module's program is here whole.

## 2. Starting

**The H523 starts as on the light board**, step by step ([§2 there](../tesla/FIRMWARE.md#2-boot)):
the stored values, the range, the boards and the supply, the thermometers, the module, the clock,
the enrolment, the converter with its registers, the marks. The boot log is there too.

### The module

| # | step | what happens |
|---|---|---|
| 1 | the boot loader and Linux | from the eMMC; the graphics and what is not used stay off; the system is one file, kept twice, the older one taken when the newer fails three starts (*The module's system*, below) |
| 2 | the tables | the stations and the learned values read from the eMMC |
| 3 | the first block to the H523 | *I am up*, the TYPE and the program's version; the H523 answers with the time, the settings (§8), the temperatures and which converter it is |
| 4 | the port | `MCASP0` with its DMA, started once the H523 says that the converter runs: the port's control register takes a value only while the bit clock comes (SPRUIV7D, §12.1.1.5.1.2.2) |
| 5 | the samples | the first round mark found; from there on every mark is where it is reckoned to be |
| 6 | running | impulses after the first second, which gives the noise; carriers after the first whole second of the network's time; the search from its beginning |

### The module's system

**One file holds all of it:** the kernel, and packed in it (an initramfs) BusyBox, the C library
musl and our program. The boot loader reads it from the eMMC and it unpacks into the memory. There
is no system on a partition of its own and nothing writes into the file while it runs, so a cut
supply does not harm it. It is built by [Buildroot](https://buildroot.org).

| on the eMMC | |
|---|---|
| the boot loader | on its own |
| the system | two files, the newer and the older; an update writes one of them |
| the data | what §11 lists |

- **The kernel is the mainline one,** the long-term 6.18, with the drivers the board needs built in
  and loadable modules switched off (`CONFIG_MODULES=n`). It knows the AM62x with its `MCASP0`
  (`k3-am62-main.dtsi`) and the PocketBeagle 2 of 512 MB, the one without the eMMC
  (`k3-am62-pocketbeagle2.dts`).
- **Ours to add:** the Industrial's 1 GB and its eMMC in the board's device tree, the console on
  `UART0` in the place of the maker's `UART6`, and the port (§6).
- **The size,** an estimate: 10–15 MB.
- **It gets into the eMMC first from a card** (`HARDWARE.md` §4).

## 3. The states

**They are the light board's** ([§3 there](../tesla/FIRMWARE.md#3-the-states)): `RC`, `ENROLLED`,
`LOCKED`, `RUNNING`, `ENDED`. A unit whose module is down is on the bus, answers, and sends empty
frames with `status` 2.

**When the clock is lost** the converter stops, the module sees the samples end, closes what it has
and stops the port. It is not restarted for that; the port starts again with the converter.

## 4. The bus

**The unit's side is the light board's** ([§4
there](../tesla/FIRMWARE.md#4-the-bus--the-units-side)): the enrolment, `BUSCFG`, `SYNC`, the start
of the marks and of the converter, the ranging, the return after a reset, `END`. What is Jansky's
own:

| | |
|---|---|
| type, slots | 14; **`GET slots` answers 5**, and the card gives four more NUMBERs and slots to the same tag |
| the buffer | 192 rounds of five frames, 38.4 kB, sent `DELAY` rounds after they are made; `RESEND` is answered from it in the second frame-time of the asked slot's block, behind the data |
| Kronos's ranging | as on the bus, on PC6 and PC7 with `TIM3` |

## 5. Time

**A sample's time is counted from the marks**, in bit-clocks of 2⁻²⁵ s, as on the light board ([§5
there](../tesla/FIRMWARE.md#5-time-on-the-node)). A sample takes 24 of them, a round has 262 144, a
second 1 398 101⅓ samples; so it is the marks that stand on the grid, and not the samples.

- **Where a mark stands, the port says to a bit:** the word beside the three lanes in which its edge
  lies, and the place in that word (`HARDWARE.md` §3). The longest mark begins a second, the middle
  one a round. Which second it was comes over the SPI, half a second ahead.
- **Every mark is checked.** Two of them stand 32 768 bit-clocks apart, 1365 samples and 8 bits. If
  it is anything else, samples were lost: what crosses the hole is thrown away, `status` 2 goes up,
  and the counting starts again from the next round mark.

**An event's time** is the light board's arithmetic: in bit-clocks, less **`LAT`**, the delay of the
converter and the front end, 108 by default, rounded to a tick once at the end. The board is the
same, so the number is the same. The record gives the time backward from the start of its frame, up
to 16 s.

**Which frame.** The module packs the payload of round *r* when the last sample of round *r* − 1 has
come and been worked through. The H523 sends it `DELAY` rounds later, so the module has some 200 ms
to spare.

## 6. The samples and what is made of them

```
 MCASP0, 4 words a sample ─▶ DMA ring, 256 periods of 64 KB = 0.75 s
        │
        ▼  each period, 2.9 ms:  the marks checked, each lane given to its rod,
        │                        the crosstalk matrix, the thermometers' correction
        ├──▶ A. the impulses: ladder ─▶ the noise evened ─▶ detector ─▶ edge ─▶ class ─▶ source table
        │
        ▼  THE WHOLE BAND, four samples to three: 2²⁰ a second, to 512 kHz
        ├──▶ B. the carriers: one second of each rod ─▶ transform ─▶ up to 1024 levels and phases
        ├──▶ C. the search: the same transforms, averaged ─▶ stations in, stations out
        └──▶ D. the narrow places: a carrier with its sidebands, on its own ─▶ time codes · texts
```

**The port and Linux.** 22.4 MB and 341 interrupts a second. TI's driver for the port is written for
sound: it declares 8 to 192 kHz and takes two slots a frame at the least (`davinci-mcasp.c`). It has
to be extended to the converter's rate and to one slot, with the clock and the frame taken from
outside. That is the one change in the kernel's drivers. One period of its DMA is 64 KB at the most
(`udma-pcm.c`), 4096 samples.

**The samples are never copied.** The DMA writes them into the ring by itself, and our program reads
the same memory, mapped to it (`mmap`, which TI's driver offers). The kernel only says that a period
is full. The program's thread that takes them goes before everything else on the module. It may come
late by almost the whole ring, so the kernel needs no real-time patch. All the computing is in the
program, none of it in the kernel ([`WHY.md`](WHY.md#the-modules-system)).

**The whole band is brought to 2²⁰ samples a second**, so that a second holds a whole number of
them, which the transforms of B need. The filter is the light board's of 180 taps: flat to 512 kHz
within 0.04 dB with the converter's droop lifted, 78 dB down from 536.6 kHz
(`../tesla/design/filters.py`). There it runs only round an event, here all the time, and the edges
of A are timed in it too.

### A. The impulses

The path is the light board's ([§6
there](../tesla/FIRMWARE.md#6-the-always-on-path--from-the-lanes-to-the-event),
[`DETECTION.md`](../tesla/DETECTION.md)), in floating point: the ladder of halving filters; the
noise evened all the time by a filter made anew every second from the site's own spectrum; an
impulse where the envelope of an evened rod stands 4 times over its background; its direction out of
the evened rods; its time at half of its first high peak, on the whole band where the middle or the
high strip has an edge and on 5–50 kHz where neither has; its amplitude along that direction. **What
is different: one impulse is found once and gets one class.** Tesla's and Steinmetz's classes come
out of one decision:

| question, in this order | if yes |
|---|---|
| does it come from the direction of a source in the table, in its part of the mains cycle or at its turn in the row — and not as a far stroke does, in the low strip alone where the source is heard higher up too? | the source's class: **arc 25, corona 26, partial discharge 27**, or **interference 65** |
| has it the rise and the decay of a stroke, in the low strip alone, as after a long way, or in all three? | **stroke, 1** |
| is it the eighth of a row at even intervals, its strips together, and the interval no part of the grid's cycle? | **interference, 65** |
| none of these | **unknown, 255** |

- **The source table has eight places** and the light board's rules ([§7
  there](../tesla/FIRMWARE.md#7-emission--what-goes-on-the-wire-and-in-which-slot)): once a second
  the impulses of the last ten are counted over the cycles of 50, 60, 25 and 16.7 Hz, and a train
  that stands 4 times over the background gets a place. The arc, the corona and the discharge are
  told apart by how their groups lie in the cycle and which way each points ([*The
  classes*](../tesla/steinmetz/FIRMWARE.md#the-classes)); a train that fits none of the three is 255
  until it does.
- **A source off the mains** — an ignition, a machine — gets one with its eighth impulse in a row:
  of one direction to 15°, one height to 3 dB, at intervals even to a tenth. Laid over recorded
  nights, rows of 14 to 100 a second were found every time, of 6 eight times of ten, of 3 three
  times; by itself the lightning made none (`../tesla/design/noise.py`). A row at a part of the
  grid's cycle is left to the count, so an arc is not taken for a machine.
- **An impulse belonging to a source is not sent by itself.** The source is, four times a second, as
  one real pulse of it.
- **1024 impulses a second are the ceiling.** Above it the strokes go first, then arcs, discharges,
  corona, unknown, interference; the dropped are counted.

### B. The carriers

- **One transform a second, 2²⁰ points, for each rod,** over exactly one second of the network's
  time, so a step is 1 Hz. The strokes are cut out of the samples before it by Pip's gate ([§6
  there](../tesla/pip/FIRMWARE.md#6-the-carriers--the-sid-channel)): what stands 6 times over the
  background of the plain 5–50 kHz, and not of A's evened ones. Every mean is taken over what was
  let through; a second with more than a tenth cut out sends `status` 7.
- **For each station of the table:** the power around its peak, the three rods put together into the
  field's strength, the range and the thermometer in it; the phase at the start of the second; the
  frequency from the phase of two seconds, to 2⁻⁵ Hz.
- **A time station's level** hops with its own code, so it is taken over the part of the second the
  code leaves at full power, out of D ([Pip's
  table](../tesla/pip/FIRMWARE.md#6-the-carriers--the-sid-channel)). `WWVB` turns by 180° with its
  bits, so its phase is taken doubled, to half a turn.
- **A naval transmitter** (MSK of 200 Bd) has no line at its own frequency. Its level is the power
  over the ±130 Hz it fills, and its phase, to a quarter of a turn, comes from the two lines of its
  squared signal: both are sums over the bins of the same transform.
- **Any other keyed carrier** has the mean of the second for its level and −32768 for its phase.
- **The noise floor** is the light board's, the noise between 5 and 50 kHz, once a second.

An estimate: the three transforms are 0.3 thousand million operations a second, about a fifth of one
core. The work does not grow with the number of stations.

### C. The search

**The unit finds its stations itself; nothing has to be sent to it.** The transforms of B are
averaged over 60 s and a tone 12 dB over its surroundings is a candidate.

| step | |
|---|---|
| **in** | seen in 10 averages running, ±1 Hz, or keyed at a steady rate. One on twice or three times a strong station's frequency, or on a mix of two, whose level follows theirs, is the unit's own distortion and stays out |
| **its own noise** | what the board's four converters leave in the band is a family that drifts together; the unit marks them and does not list them |
| **what it is** | by its signal: a time code by its seconds, `NAVTEX` by two tones at 100 Bd, a teletype by two tones and its rate, Morse by its keying, a broadcast by its sidebands. Where the code has a check of its own, reading it confirms the station |
| **out** | not heard for 30 days |
| **when 1024 are full** | the weakest unknown one makes room for a stronger |

The table is written to the eMMC once an hour and at `END`.

### D. The narrow places

Up to 16 carriers are followed on their own, each a strip of 100 to 4000 Hz, taken from the ladder
up to 110 kHz and from the whole band above it.

**The time codes** — `DCF77`, `MSF`, `WWVB`, `RBU`, `RTZ`, `ALS162` and others the search
recognises: the envelope at 10 ms, or the phase where the code is in it. A minute is taken only when
two running minutes agree. It goes out as text, 145.

**The time for Kronos** is Pip's method ([§7
there](../tesla/pip/FIRMWARE.md#7-the-time--decoding-the-path-the-second)): the path of each carrier
is learned while the station stands on GNSS, hour by hour of the day, and the second is placed by it
all the time. The usable carriers vote and one that parts from the rest is left out. The stations
are chosen from those that are heard.

**The texts** — `NAVTEX` on 490 kHz, the sea weather of `DDH47` on 147.3 kHz, `SAQ` on 17.2 kHz.
Marks other than ASCII are written in Latin letters by their pronunciation. **Only what the search
has recognised as one of these is read.** Every other station gives its level and its phase and
nothing more; no conversation is read and no speech is written down.

## 7. From the module to the bus

### One exchange a round

**It is the light board's** ([its form there](../tesla/FIRMWARE.md#one-exchange-a-round)): 192 B
both ways on the SPI, 128 times a second. Here all five payloads are filled, and so is the second
for `TIME OUT` with its sentence; what a `GET` has asked of the module takes the fifth one's place
for a round.

### The queue

The records go into one queue and from it into the next free place of the round's 20:

1. impulses and sources;
2. carriers and the noise floor, spread evenly over the second, eight or nine records a round;
3. texts, a whole payload each, at most one in eight rounds.

**An impulse that would be older than 15 s, or a carrier of a second already closed, is dropped and
counted.** An empty place is zeros.

**`status` of a frame:** 1 after a return to the bus · 2 no samples or no module · 5 the settings
changed · 6 a rod clipped · 7 more than a tenth of the second cut out. **The report frame** goes
once a minute in the first NUMBER's block (`../core/PROTOCOL.md` §5).

### `TIME OUT`

**The edge is the H523's**, a compare of `TIM2` on PA15, so no program stands in its way. The
module gives the offset for the next second. It is moved by at most 1 µs a second; only the first
placing is a step. The sentences are Pip's ([§8
there](../tesla/pip/FIRMWARE.md#8-time-out--kronoss-socket)): `$GPRMC`, `$GPGGA` and `$PNIC` with
the carriers. The socket is served only while Kronos's `HELLO` comes, and 30 s without it silence
it. **With the module down the edge stops at once.** A second that nobody watches is not sent.

## 8. The settings

**The unit is delivered with everything on, and it works as it comes.** On the site one value is
set, the range. Everything else is there for whoever wants to change it.

**One table of 256 values, one byte each.** A number that Marconi has too means the same there, but
for 67 and 99. The module works by the table, the H523 keeps it. **What is off is not computed.**

**The site**

| nr | value | range | delivered |
|---|---|---|---|
| 1 | the range, the relays: 0 = 690 nT, 1 = 7.0 µT | 0–1 | 0 |

**The impulses**

| nr | value | range | delivered |
|---|---|---|---|
| 16 | strokes: 0 not sent, 1 sent | 0–1 | 1 |
| 17 | arcs, corona and discharges of power lines | 0–1 | 1 |
| 18 | interference of machines | 0–1 | 1 |
| 19 | impulses that are none of these | 0–1 | 1 |
| 20 | how many times over the background an impulse stands; more means fewer and surer ones | 2–20 | 4 |
| 21 | the same for a source that goes on | 2–20 | 4 |
| 22 | the lowest rate of a source on the mains or a railway, Hz: 33 counts over the railways' 16.7 and 25 Hz too, 100 over 50 and 60 Hz only | 20–250 | 33 |
| 23 | a source is sent so many times a second | 1–4 | 4 |
| 24 | the middle of the low strip, 4 kHz a step | 4–126 | 4 |
| 25 | the middle of the middle strip | 4–126 | 64 |
| 26 | the middle of the high strip | 4–126 | 126 |
| 32–47 | eight notches for strong transmitters near by: two values each, low byte first, 8 Hz a step, 0 none | 0–255 | 0 |

**The stations**

| nr | value | range | delivered |
|---|---|---|---|
| 64 | stations: 0 not measured, 1 measured | 0–1 | 1 |
| 65 | the most of them, 8 a step; those named by hand first, then the strongest | 1–128 | 128 |
| 66 | measured and sent every … s, each time over one second | 1–60 | 1 |
| 67 | the phase | 0–1 | 1 |
| 80 | the search for stations: 0 off and the table stays as it is, 1 without a pause, 2 one hour a day | 0–2 | 1 |
| 81 | how far over its surroundings a station stands to be taken, dB | 6–40 | 12 |
| 82 | a station not heard is left out after … days | 1–250 | 30 |
| 83 | the band searched, from, 4 kHz a step | 1–128 | 1 |
| 84 | the band searched, to | 1–128 | 128 |

**The time and the texts**

| nr | value | range | delivered |
|---|---|---|---|
| 96 | time stations read | 0–1 | 1 |
| 97 | the second from them on `TIME OUT`; needs 96 | 0–1 | 1 |
| 98 | the sea weather and warnings | 0–1 | 1 |
| 99 | `SAQ` | 0–1 | 1 |

**The module**

| nr | value | range | delivered |
|---|---|---|---|
| 112 | the cores in use | 1–4 | 4 |
| 113 | the highest clock, 100 MHz a step; the module takes the nearest step it has | 4–13 | 13 |

- **The numbers not listed are free and read zero.** Values 1 to 15 belong to the site.
- **A page of 16 is taken whole or refused whole**, `ERROR` 5: a value out of its range, a free
  number that is not zero, the strips or the ends of the band the wrong way round.
- A change takes effect at the next whole second and marks the frame with `status` 5; the head
  writes it into the archive.
- **To save electricity,** take off what is not wanted, send less often (66), search one hour a day
  (80), and then lower the cores and the clock (112, 113). `HEALTH` says when what is left on does
  not fit into them. For the hour of the search the module takes all its cores and the full clock.
- **The time stations and the texts are read only where the search has recognised them** or the
  station is named by hand.
- How much electricity each of them saves is to be measured.

**Constants that could only break the unit are not in the table:** `LAT`, the crosstalk matrix, the
thermometers' curves. They are characterisation and have registers of their own.

### The registers

The station's own registers stand where they do on every unit (`../core/blocks/modbus.md`, *The
house map*). Jansky's:

| register | r/w | what |
|---|---|---|
| `0x0002 STATUS` | r | the state, the clock, the module's state, the last ranging |
| `0x0010 SETTINGS` | r/w | the table, a page an entry: index 0–15 · 16 values, `kind` 5 |
| `0x0012 STATIONS` | r/w | the stations named by hand, up to 32: index · frequency · kind · name, `kind` 5. They are never left out, and each has a row of its own in the hourly map (`../core/archive/MLF.md`) |
| `0x0013 POSITION` · `0x0014 QUALITY` | r/w · w | as on [Pip](../tesla/pip/FIRMWARE.md#9-the-control-plane), written by the head: where the station stands, and whether it stands on GNSS |
| `0x0015 FOUND` | r | the same for the stations the unit has found, up to 1024 |
| `0x0017 XTALK` · `0x0019 LAT` · `0x001D MU_T` | r/w | as on the light board |
| `0x001C GAIN` | r/w | value 1 of the table under its old name |
| `0x0020 CALIBRATE` · `0x0023 SELFTEST` · `0x0024 MODULE` | | as on the light board |

**A `GET` of a register with entries names the entry's index** in the bytes of the value.
`HARD_RESET` puts the table back as delivered but for the site's values, empties the stations'
tables and keeps the characterisation. The program of the table is `../core/proto/nic_settings.c`,
whose test holds this page against it.

## 9. Health

**The converter, the thermometers, the self-test and the watchdogs are the light board's** ([§9
there](../tesla/FIRMWARE.md#9-health-and-self-test)). What is Jansky's own:

| part | OK means | how it is told |
|---|---|---|
| the way of the samples | every mark at its place, no error of the port | the module, every period |
| the rods | none 6 dB under the board's own floor, none more than 6 dB over both the others; none on its stop | the module, every second |
| the module | a block in every round, a good check, its load under 90 %, its chip under 100 °C | the H523 |

## 10. Faults

**What the H523 does is on the light board's page** ([§10 there](../tesla/FIRMWARE.md#10-faults)): a
module that is silent, its supply gone, a converter that does not answer, the clock lost, `ALERT`.
What is Jansky's own:

| fault | what happens |
|---|---|
| the module over 100 °C | it lowers its clock, then leaves out the search and the interference; over 105 °C it is shut down for ten minutes |
| samples lost | §5: thrown away to the next round mark, `status` 2, counted |
| a rod dead | the azimuth is computed from the other two and the frame has `status` 2 |

## 11. What outlives a power-off

| where | what | written |
|---|---|---|
| the H523's cells | the TYPE; the five NUMBERs and slots, `BUSCFG`; the settings' table; `POSITION`; the crosstalk matrix, `LAT`, the thermometers' curves | at enrolment, on a change |
| the H523's flash | the boot log | at every start |
| the module's eMMC | the stations' table, the paths learned for each hour, two copies of the system's file | hourly and at `END` |
| nowhere | samples | never |

**The eMMC loses nothing by a cut supply:** each file is written anew beside the old one and then
renamed.

**How a new program gets into the module** over the bus is open. On the bench it goes in from a
card, as at the first time (`HARDWARE.md` §4).

## 12. The budget

The H523's is the light board's ([§12
there](../tesla/FIRMWARE.md#12-the-two-processors-budget)), its buffer of 38.4 kB counted in.

| on the AM6254, four cores at 1.25 GHz | of one core |
|---|--:|
| the samples taken in, the crosstalk matrix | 0–1 % |
| the ladder with its step of four to three | 4–13 % |
| the strips, where they are by default · anywhere in the band | 5–21 % · 7–30 % |
| eight notches a rod | 8–24 % |
| the whole band brought to 2²⁰ | 19–81 % |
| the noise evened, the envelopes | 1–3 % |
| the count over the grid's cycle and the railway's | 2–8 % |
| the carriers' transforms | 22 % |
| the edges and the classes at 1024 impulses a second | 6 % |
| the search | 3 % |
| sixteen narrow places, the codes and the texts | 6 % |
| Linux and the port | 11 % |
| **together, of the four cores' 400 %** | **80–208 %** |

**These loads are reckoned and not measured.** The filters are compiled and counted on a model of
the core: the first figure is the least its units allow, the second what the compiled code takes,
both with the memory never late. The rows with one figure are estimates. The first sum is the
defaults with no notch, the second everything at once.

The memory: the ring 16.8 MB, one second of three rods in floating point 12.6 MB, the tables and the
averages under 100 MB, of 1 GB.

## 13. What is tested

**On a computer, from files:** the light board's tests of the detector, the edge and the times, the
recorded lightning among them; one impulse gives exactly one record; a stroke, an arc, corona and a
discharge laid over each other come out each with its own class; 1024 carriers at once, level within
0.1 dB and phase within 1°, time stations and naval transmitters keyed as they are; a second with a
tenth cut out; a lost sample found and its place told; the search on a day of made-up band, in and
out of the table; the time codes at the edge of being heard; the packing of a full second into 640
frames; each function off by itself.

**On the finished board:** the port at its full rate for 24 hours with every mark at its place; the
time of an impulse from a generator against the station's second; the floor with the module off,
idle and loaded; the module's supply cut at a random moment a hundred times; a frozen Linux; the bus
for 24 hours with no frame lost.
