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

| | on the STM32H523 | on the AM6252, under Linux |
|---|---|---|
| **does** | the network's time, the converter's clock, the time marks, the frames on the bus, the second to Kronos, the module's supply | everything that needs the samples: the impulses, the carriers, the search, the codes, the texts |
| **must never** | touch a sample | time anything by its own clock |
| **if it stops** | the unit is silent on the bus and its watchdog starts it again | the bus goes on with empty frames, and the H523 starts the module again |

**The rule between them:** the module says *what* and *at which sample*; the H523 says *when that
sample was*. A late Linux costs nothing while its memory lasts, because the time lies in the
samples.

## 2. Starting

### The H523

| # | step | what happens | if it fails |
|---|---|---|---|
| 1 | reset | every line to the module and to the converter low, `M_EN` and `IOV_EN` low, `DE` and `DE_T` low; the watchdog at 1 s | — |
| 2 | the stored values | on the internal oscillator; the cells read (§11), the tag computed: CRC-16-CCITT over the 96-bit UID | a bad set is no set: the node starts as fresh |
| 3 | the range | the relays driven to the stored `GAIN` by one 20 ms pulse, set or reset, never both | — |
| 4 | the boards and the supply | `ID_D`, `ID_P` and `ID_T` read against the 1.8 V; the `INA237` at 0x40 set up, `ALERT` high on an alarm | an unknown board or a silent `INA237`: `HEALTH`, `FAULT` up; the node runs |
| 5 | the thermometers | the four read once | that rod's correction keeps its last value |
| 6 | the module | `M_EN` high, `M_PG` within 10 ms; `M_UP` within 1 s; Linux's first block on the SPI within 60 s | §10 |
| 7 | the bus | the node answers `DISCOVER` and is enrolled (§4). It does not wait for step 6 | — |
| 8 | the converter | **only when the bus clock runs and the module is up**: `IOV_EN`, 1 ms, `CLKIN`, `RESET` let go, 104 clocks; `DEV_ID` read, the registers written and read back, as on the light board ([§2 there](../tesla/FIRMWARE.md#2-boot), steps 4 and 5); `START` on a round's edge | the sequence once more, then `HEALTH` |
| 9 | the marks | `TIM1` starts on the same edge, so that every mark stands at a known sample | — |

### The module

| # | step | what happens |
|---|---|---|
| 1 | the boot loader and Linux | from the eMMC; the graphics and what is not used stay off; the system is one file, kept twice, the older one taken when the newer fails three starts (*The module's system*, below) |
| 2 | the settings | the table (§8), the stations' table and the learned values read from the eMMC |
| 3 | the port | `McASP1` with its DMA set up and waiting for the converter's clock |
| 4 | the first block to the H523 | *I am up*, with the program's version; the H523 answers with the time and the settings |
| 5 | the samples | a header that does not belong to its line, or a mark off its place, starts the port again |
| 6 | running | impulses after 30 s, once the background is known; carriers after the first whole second; the search from its beginning |

**The boot log.** The H523 keeps NIC-SDK's boot log (`BOOTLOG.md` there), 64 B a start, the last 64
starts. The module's own steps go into it over the SPI as one step with its result. **Open, as for
every unit of the station:** where it lies in the flash and how it is read out.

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
  and loadable modules switched off (`CONFIG_MODULES=n`). It knows the AM62x and its `McASP1`
  (`k3-am62-main.dtsi`).
- **Ours to add:** the board's device tree and the port's rate (§6). The module's own part of the
  tree comes from MYIR's kernel, a 6.1.
- **The size,** an estimate: 10–15 MB.

## 3. The states

```
   RESET ─▶ RC (38 400, silent) ─▶ ENROLLED ─▶ LOCKED (on the bus clock) ─▶ RUNNING
              ▲                                       │                        │
              │◀── the clock lost, the watchdog ──────┴────────────────────────┤
              └── ENDED (the buffer sent, the module shut down, its 5 V off) ◀─┘
```

`RUNNING` begins with `SYNC`. It does not wait for the module: a unit whose module is down is on the
bus, answers, and sends empty frames with `status` 2.

**When the clock is lost** the H523 falls to its own oscillator, mutes the bus and stops `CLKIN`;
the module sees the samples end, closes what it has and waits. It is not restarted for that.

## 4. The bus

**Enrolment, `BUSCFG`, `SYNC`, `END`, the ranging and the return after a reset are the node's
contract** (`../core/PROTOCOL.md` §7), as on every unit. What is Jansky's own:

| | |
|---|---|
| type, slots | 14; **`GET slots` answers 5**, and the card gives four more NUMBERs and slots to the same tag |
| the timebase | `TIM2` at 2²⁷, never reset; `CH2` captures the start edge on `RXD`; a round is 2²⁰ ticks |
| sending | one compare a slot starts the DMA of `USART1`; `DE` up for the frame; the echo on `USART3` checked |
| the buffer | 192 rounds of five frames, 38.4 kB, sent `DELAY` rounds after they are made; `RESEND` is answered from it in the second frame-time of the asked slot's block, behind the data |
| the ranging | PB6 and PB7 go over to `TIM4`: the edge back after 256 ticks of 2²⁷, 1.91 µs |
| Kronos's ranging | the same on PC6 and PC7 with `TIM3` |

## 5. Time

**A sample's time is its number.** The converter's clock comes from the same PLL as the timebase, so
a round has exactly 8192 samples and a second 2²⁰.

- **The H523 starts the converter on a round's edge** and captures `FSYNC` on `TIM2`, so it knows on
  which tick sample 0 of the second fell.
- **The module counts from the marks** (`HARDWARE.md` §4): the second mark is sample 0 of a second,
  a round mark sample 0 of a round. Which second it was comes over the SPI, half a second ahead.
- **Every mark is checked.** Between two of them lie 1024 samples; if there are fewer or more,
  samples were lost: what crosses the hole is thrown away, `status` 2 goes up, and counting starts
  again from the next round mark.

**An event's time** is the light board's arithmetic ([§5
there](../tesla/FIRMWARE.md#5-time-on-the-node)): the position in quarters of a sample, less
**`LAT`**, the delay of the converter and the front end, 14 quarter-ticks from the datasheet and
the calculation, rounded once at the end. The converter and the front end are the same, so the
number is the same. The record gives the time backward from the start of its frame, up to 16 s.

**Which frame.** The module packs the payload of round *r* when the last sample of round *r* − 1 has
come and been worked through. The H523 sends it `DELAY` rounds later, so the module has some 200 ms
to spare.

## 6. The samples and what is made of them

```
 McASP1, 4 words a sample ─▶ DMA ring, 131 072 B a round, 64 rounds = 0.5 s
        │
        ▼  each round, 1/128 s:  the header checked, the marks checked, the three rods taken out,
        │                        the crosstalk matrix, the thermometers' correction
        ├──▶ A. the impulses: ladder ─▶ detector ─▶ edge ─▶ class ─▶ source table
        ├──▶ B. the carriers: one second of each rod ─▶ transform ─▶ up to 1024 levels and phases
        ├──▶ C. the search: the same transforms, averaged ─▶ stations in, stations out
        └──▶ D. the narrow places: a carrier with its sidebands, on its own ─▶ time codes · texts
```

**The port and Linux.** 16.8 MB and 256 interrupts a second. TI's driver for the port is written for
sound: it declares 8 to 192 kHz (`davinci-mcasp.c`) and has to be extended to 2²⁰, with the clock
and the frame taken from outside. That is the one change in the kernel's drivers. One period of its
DMA is 64 KB at the most (`udma-pcm.c`), so a round is two periods.

**The samples are never copied.** The DMA writes them into the ring by itself, and our program reads
the same memory, mapped to it (`mmap`, which TI's driver offers). The kernel only says that a round
is full. The program's thread that takes the rounds goes before everything else on the module. It
may come late by almost the whole ring, 0.5 s, so the kernel needs no real-time patch. All the
computing is in the program, none of it in the kernel ([`WHY.md`](WHY.md#the-modules-system)).

### A. The impulses

The path is the light board's ([§6
there](../tesla/FIRMWARE.md#6-the-always-on-path--from-the-sai-to-the-event),
[`DETECTION.md`](../tesla/DETECTION.md)), in floating point: the ladder of halving filters, the
envelope of 5–50 kHz against a rolling background, the edge at half of the peak in three strips,
the amplitude and the azimuth from the three rods. **What is different: one impulse is found once
and gets one class.** Tesla's and Steinmetz's classes come out of one decision:

| question, in this order | if yes |
|---|---|
| is it locked to a source in the table? | the source's class: **arc 25, corona 26, partial discharge 27**, or **interference 65** |
| do its strips part as after a long way, its rise and its decay fit a stroke? | **stroke, 1** |
| is it regular, its strips together, with no lock to the mains? | **interference, 65** |
| none of these | **unknown, 255** |

- **The source table has eight places** and the light board's rules: 0.3 s of intervals, an
  envelope of at least 33 Hz, 4 times over the background. The arc, the corona and the discharge
  are told apart by their phase in the mains cycle and their height, from Steinmetz's histogram of
  36 bins ([*The classes*](../tesla/steinmetz/FIRMWARE.md#the-classes)).
- **An impulse belonging to a source is not sent by itself.** The source is, four times a second, as
  one real pulse of it.
- **1024 impulses a second are the ceiling.** Above it the strokes go first, then arcs, discharges,
  corona, unknown, interference; the dropped are counted.

### B. The carriers

- **One transform a second, 2²⁰ points, for each rod,** over exactly one second of the network's
  time, so a step is 1 Hz. The impulses are cut out of the samples before it, by the detector of A;
  a second with more than 1 % cut out sends `status` 7.
- **For each station of the table:** the power around its peak, the three rods put together into the
  field's strength, the range and the thermometer in it; the phase at the start of the second; the
  frequency from the phase of two seconds, to 2⁻⁵ Hz.
- **A keyed carrier:** where the keying is known, the phase is taken after it is removed — `WWVB`
  turns by 180° with its bits, so its phase is taken doubled, to half a turn, and its level is the
  mean of the second; otherwise
  the phase is −32768 and the level is the mean of the second.
- **The noise floor** is the detector's background, once a second.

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

Up to 16 carriers are followed on their own, each a strip of 100 to 4000 Hz taken from the ladder.

**The time codes** — `DCF77`, `MSF`, `WWVB`, `RBU`, `RTZ`, `ALS162` and others the search
recognises: the envelope at 10 ms, or the phase where the code is in it. A minute is taken only when
two running minutes agree. It goes out as text, 145.

**The time for Kronos** is Pip's method ([§7
there](../tesla/pip/FIRMWARE.md#7-the-time--decoding-the-path-the-second)): the path of each
carrier is learned while the station's clock is good, hour by hour of the day, and steers the
second when it is not. The usable carriers vote and one that parts from the rest is left out. The
stations are chosen from those that are heard.

**The texts** — `NAVTEX` on 490 kHz, the sea weather of `DDH47` on 147.3 kHz, `SAQ` on 17.2 kHz.
Marks other than ASCII are written in Latin letters by their pronunciation. **Only what the search
has recognised as one of these is read.** Every other station gives its level and its phase and
nothing more; no conversation is read and no speech is written down.

## 7. From the module to the bus

### One exchange a round

**192 B both ways on the SPI, 128 times a second**, 123 µs each at 12.5 MHz. The module begins one
when `M_RDY` is high.

| bytes | to the H523 | to the module |
|---|---|---|
| 0–7 | the kind, the round it is for, how many payloads, the module's state | the kind, the round now, the unit's state |
| 8–167 | **five payloads of 32 B** | the second now and at the next mark, `ROUTE`, the range, the four temperatures, what Kronos says of its quality; a part of the settings when one has changed |
| 168–187 | the second for `TIME OUT`: its offset, its spread, valid or not; the sentence in parts | zeros |
| 188–191 | CRC-32 | CRC-32 |

A block with a bad check is asked for again in the next exchange. One that comes after its round has
gone is thrown away and counted.

### The queue

The records go into one queue and from it into the next free place of the round's 20:

1. impulses and sources;
2. carriers and the noise floor, spread evenly over the second, eight or nine records a round;
3. texts, a whole payload each, at most one in eight rounds.

**An impulse that would be older than 15 s, or a carrier of a second already closed, is dropped and
counted.** An empty place is zeros.

**`status` of a frame:** 1 after a return to the bus · 2 no samples or no module · 5 the settings
changed · 6 a rod clipped · 7 more than 1 % of the second cut out. **The report frame** goes once a
minute in the first NUMBER's block (`../core/PROTOCOL.md` §5).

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

**One table of 256 values, one byte each.** A number that Marconi has too means the same there. The
module works by the table, the H523 keeps it. **What is off is not computed.**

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
| 22 | the lowest rate of a source, Hz: 33 finds one pulse in three half-waves of the mains, 100 every half-wave only | 20–250 | 33 |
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
| 112 | the cores in use | 1–2 | 2 |
| 113 | the highest clock, 100 MHz a step; the module takes the nearest step it has | 4–14 | 14 |

- **The numbers not listed are free and read zero.** Values 1 to 15 belong to the site.
- **A page of 16 is taken whole or refused whole**, `ERROR` 5: a value out of its range, a free
  number that is not zero, the strips or the ends of the band the wrong way round.
- A change takes effect at the next whole second and marks the frame with `status` 5; the head
  writes it into the archive.
- **To save electricity,** take off what is not wanted, send less often (66), search one hour a day
  (80), and then lower the cores and the clock (112, 113). `HEALTH` says when what is left on does
  not fit into them. For the hour of the search the module takes both cores and the full clock.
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
| `0x0015 FOUND` | r | the same for the stations the unit has found, up to 1024 |
| `0x0017 XTALK` · `0x0019 LAT` | r/w | as on the light board |
| `0x001C GAIN` | r/w | value 1 of the table under its old name |
| `0x0020 CALIBRATE` · `0x0023 SELFTEST` | w | as on the light board; §9 |
| `0x0024 MODULE` | r/w | read: its version, its load, its temperature; write 1: restarts it, 2: shuts it down |

**A `GET` of a register with entries names the entry's index** in the bytes of the value.
`HARD_RESET` puts the table back as delivered but for the site's values, empties the stations'
tables and keeps the characterisation. The program of the table is `../core/proto/nic_settings.c`,
whose test holds this page against it.

## 9. Health

| part | OK means | how it is told |
|---|---|---|
| the converter | its registers read back, `ERROR` high, the clock counter in step | `SPI4`, `ERROR` on PE7, as on the light board |
| the way of the samples | every header on its line, every mark at its place | the module, every round |
| the rods | the floor within 6 dB of its measured value; none on its stop | the module, every second |
| the module | a block in every round, a good check, its load under 90 %, its chip under 100 °C | the H523 |
| the thermometers | inside the scale | the H523, every 10 s |

**The self-test:** the converter's own check of its registers, the lines' headers, the rods' floor
against the measured value, and an impulse made in the module's memory that has to come out as one
record at the right time.

**Watchdogs.** The H523 has its own at 1 s. The H523 watches the module by its blocks. In the module
Linux's own watchdog watches the program.

## 10. Faults

| fault | what happens |
|---|---|
| no block from the module for 5 s | the lines low, `IOV_EN` low, 10 ms, `M_EN` low, 1 s, a new start |
| three such starts within an hour | the next one after an hour; `HEALTH`, `FAULT` up |
| `M_PG` or `M_UP` falls by itself | the lines to the module go low in the interrupt, then as above |
| the module over 100 °C | the module lowers its clock, then leaves out the search and the interference; over 105 °C it is shut down |
| the converter silent or wrong | set up once more, then `HEALTH`; no records, the bus runs |
| samples lost | §5: thrown away to the next round mark, `status` 2, counted |
| a rod dead | the azimuth is computed from the other two and the frame has `status` 2 |
| the clock lost | mute, `CLKIN` stopped, the return to the bus |
| `ALERT` | latched into `HEALTH`, `FAULT` up |

## 11. What outlives a power-off

| where | what | written |
|---|---|---|
| the H523's cells | the five NUMBERs and slots, `BUSCFG`; the settings' table; the crosstalk matrix, `LAT`, the thermometers' curves | at enrolment, on a change |
| the H523's flash | the boot log | at every start |
| the module's eMMC | the stations' table, the paths learned for each hour, two copies of the system's file | hourly and at `END` |
| nowhere | samples | never |

**The eMMC loses nothing by a cut supply:** each file is written anew beside the old one and then
renamed.

**How a new program gets into the module** over the bus is open. On the bench it goes in over the
service header (`HARDWARE.md` §5).

## 12. The budget

| on the H523 | used | of |
|---|---|---|
| processor, an estimate | under 5 %: five frames and one exchange a round | 2²⁷ |
| memory | the buffer 38.4 kB, the exchange's two blocks, the settings, the state: under 55 kB | 272 kB |
| serial ports | `USART1` the bus · `USART3` the echo · `USART6` Kronos · `USART2` the module's console | |
| interrupts, the first the highest | the slots · the module's supply · the SPI · the rest. No capture and no edge waits for one | |

| on the AM6252, two cores at 1.4 GHz, estimates | of one core |
|---|--:|
| the ladder, the strips and the detector for three rods | 15–25 % |
| the edge and the class at 1024 impulses a second | 5 % |
| the carriers' transforms | 20 % |
| the search | 3 % |
| sixteen narrow places, the codes and the texts | 5 % |
| Linux and the port | 10 % |
| **together, of the two cores' 200 %** | **~70 %** |

The memory: the ring 8.4 MB, one second of three rods in floating point 12.6 MB, the tables and the
averages under 100 MB, of 1 GB.

## 13. What is tested

**On a computer, from files:** the light board's tests of the detector, the edge and the times; one
impulse gives exactly one record; a stroke, an arc, corona and a discharge laid over each other
come out each with its own class; 1024 carriers at once, level within 0.1 dB and phase within 1°; a
second with 1 % cut out; a lost sample found and its place told; the search on a day of made-up
band, in and out of the table; the time codes at the edge of being heard; the packing of a full
second into 640 frames; each function off by itself.

**On the finished board:** the port at 2²⁰ for 24 hours with every mark at its place; the time of
an impulse from a generator against the station's second; the floor with the module off, idle and
loaded; the module's supply cut at a random moment a hundred times; a frozen Linux; the bus for 24
hours with no frame lost.
