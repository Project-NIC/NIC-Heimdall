<div align="center">

# Marconi: the firmware, described

**The two programs of the board: what each does, in what order and with which numbers.**

↑ [Marconi](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**A concept: nothing is written in code or run on hardware.** The page says what the program does,
precisely enough to write it and to test it. The records are in [`BUS.md`](BUS.md), the band and
its stations in [`BAND.md`](BAND.md), the board in [`HARDWARE.md`](HARDWARE.md), the frames and
what every node has to do in [`../core/PROTOCOL.md`](../core/PROTOCOL.md). Where this page and one
of those differ, that one wins. Loads of the processor are estimates and are marked so.

## 1. Two programs

| | on the STM32H523 | on the RK3576J, under Linux |
|---|---|---|
| **does** | the network's time, the converter's clock, the time marks, the frames on the bus, the module's supply | everything that needs the samples: the spectra, the stations, the search, the sounders, the texts |
| **must never** | touch a sample | time anything by its own clock |
| **if it stops** | the unit is silent on the bus and its watchdog starts it again | the bus goes on with empty frames, and the H523 starts the module again |

**The rule between them:** the module says *what* and *at which sample*; the H523 says *when that
sample was*. The H523's program is the light board's
([`../tesla/FIRMWARE.md`](../tesla/FIRMWARE.md)) but for the converter, the marks, the relays and
`TIME OUT`, which is not here.

## 2. Starting

### The H523

| # | step | what happens | if it fails |
|---|---|---|---|
| 1 | reset | every line to the module low, `M_EN` low, `PDWN` high, `PD_AMP` low, the relays' lines low, `DE` low; the watchdog at 1 s | — |
| 2 | the stored values | on the internal oscillator; the cells read (§11), the tag computed | a bad set is no set: the node starts as fresh |
| 3 | the front ends | `PD_AMP` high; the relays set to the stored gain, first `K1` and `K2`, then `K3` and `K4`, one pulse of 20 ms each, never both lines of a pair | — |
| 4 | the boards and the supply | `ID_D` and `ID_P` read; the `INA237` at 0x40 set up | an unknown board or a silent `INA237`: `HEALTH`, `FAULT` up; the node runs |
| 5 | the module | `M_EN` high, `M_PG` within 10 ms, `M_UP` within 1 s, Linux's first block within 60 s | §10 |
| 6 | the bus | the node answers `DISCOVER` and is enrolled. It does not wait for step 5 | — |
| 7 | the converter | **only when the bus clock runs and the module is up**: MCO1 on, `PDWN` low, 1 ms; the chip's ID read, 0x23; the registers written, the transfer bit, read back | `PDWN` for 10 ms and once more, then `HEALTH` |
| 8 | the marks | `TIM1` starts on a second's edge | — |
| 9 | the test pattern | on the module's word: loop A all ones, loop B all zeros, then ones and zeros in turn on both; then off | §10 |

### The module

| # | step | what happens |
|---|---|---|
| 1 | the boot loader and Linux | from the eMMC; the graphics, the accelerator and the unused cores off; the system is one file, kept twice, the older one taken when the newer fails three starts (*The module's system*, below) |
| 2 | the settings | the table (§8), the stations' table, the sounders' table and the calibration read from the eMMC |
| 3 | the camera input | set to BT.1120, debug mode, a line of 8192 words and 2048 lines: a block of 32 MB, 1/8 s; four of them given to it in turn |
| 4 | the first block to the H523 | *I am up*, with the program's version; the H523 answers with the time and the settings |
| 5 | the lines | with the test pattern: all fourteen lines move, the level of `LOOP` that means loop A, the best of the delay's eight steps (`HARDWARE.md` §5) |
| 6 | the marks | the round and the second found; the first whole block after them is the first one used |
| 7 | running | the levels after the first second; sounders after 10 s; the search from its beginning |

**The boot log.** The H523 keeps NIC-SDK's boot log (`BOOTLOG.md` there), 64 B a start, the last 64
starts; the module's own steps go into it as one step with its result. **Open, as for every unit of
the station:** where it lies in the flash and how it is read out.

### The module's system

**It is Jansky's** ([§2 there](../jansky/FIRMWARE.md#the-modules-system)): one file with the kernel,
BusyBox, musl and our program, built by Buildroot, kept twice on the eMMC, unpacked into the memory;
the drivers built in, no loadable modules. The accelerator is not used, so its library, which wants
glibc, is not there. What is Marconi's own:

- **The kernel is Rockchip's 6.1**
  ([`develop-6.1`](https://github.com/rockchip-linux/kernel/tree/develop-6.1)), the line MYIR
  gives with the module. The mainline kernel, read at 7.4, takes only MIPI cameras on the RK3576;
  the parallel input is missing there (`rkcif-dev.c`).
- **Open: the camera input's debug mode** (`HARDWARE.md` §5). No name of it was found in the
  registers of Rockchip's driver (`cif/regs.h`), so it is likely ours to add. What starts the input
  waits on MYIR's answer.
- **The boot loader holds one closed part,** Rockchip's program that sets up the memory.

## 3. The states

They are the light board's ([§3 there](../tesla/FIRMWARE.md#3-the-states)): `RC`, `ENROLLED`,
`LOCKED`, `RUNNING`, `ENDED`. A unit whose module is down is on the bus, answers, and sends empty
frames with `status` 2. When the clock is lost, the H523 mutes the bus and stops MCO1, with it the
converter and the input; the module closes what it has and waits.

## 4. The bus

**Enrolment, `BUSCFG`, `SYNC`, `END`, the ranging and the return after a reset are the node's
contract** (`../core/PROTOCOL.md` §7). What is Marconi's own:

| | |
|---|---|
| type, slots | 4; **`GET slots` answers 4**, and the card gives three more NUMBERs and slots to the same tag |
| the timebase | `TIM2` at 2²⁷, never reset; a round is 2²⁰ ticks |
| the buffer | 192 rounds of four frames, 30.7 kB, sent `DELAY` rounds after they are made; `RESEND` is answered from it in the second frame-time of the asked slot's block, behind the data |
| the ranging | PB6 and PB7 go over to `TIM4`: the edge back after 256 ticks, 1.91 µs |

## 5. Time

**A sample's time is its number.** A second has exactly 2²⁶ samples of each loop, a round 524 288, a
block of memory 8 388 608, 16 rounds.

- **The marks stand at known words** (`HARDWARE.md` §6). There are 128 of them in a block, always
  at the same places once the first is found, so the program looks at 128 places and not at sixteen
  million.
- **A mark that is early by *n* words means *n* words lost** before it. The 1/1024 s it fell in is
  thrown away in everything that crosses it, `status` 2 goes up, and the blocks go on with the new
  count.
- **An odd loss turns the loops round.** The line `LOOP` shows it, and the program reads the loops
  the other way from there on.
- **`LAT`** is the converter's 9 clocks, 134 ns, and the filter's delay in the band. It is a
  constant of the board; the records need no more than a microsecond.

## 6. The samples and what is made of them

```
 camera input ─▶ four blocks of 32 MB, 1/8 s each
      │
      ▼  every block: 128 marks, the line LOOP, over-range counted
 1. THE COARSE LOOK   1024 points, both loops in one transform, each sample used twice
      │               ─▶ 512 channels of 65.5 kHz a loop, 131 072 values a second in each
      ├──▶ 2. the fine look     once a second, 1/8 s of every channel, 8 Hz ─▶ levels · spectrum
      ├──▶ 3. the search        1.5 MHz for 15 s, 200 Hz ─▶ stations in, stations out
      ├──▶ 4. the narrow places one or two channels each ─▶ time codes · texts · movement · fading
      └──▶ 5. the sounders      straight slanting lines across the channels ─▶ traces · results
```

**Only the first step has to keep up with the samples.** All the others work from its channels,
which stay in the memory for one second.

**The samples are never copied,** 268 MB a second of them. The camera input writes them into the
four blocks by itself, and our program reads the same memory, mapped to it (`mmap`, which Rockchip's
driver offers). The kernel's driver only gives the input the next empty block and says which one is
full.

- **The blocks lie in cached memory,** and the driver clears a block from the cache before it hands
  it over; read uncached, they would slow the first step. Rockchip's driver lets the program ask
  for such blocks (`allow_cache_hints` in `cif/capture.c`).
- **The cores are divided:** three A53 have the coarse look and nothing else, the fourth the system,
  its interrupts, the storage and the search, the A72 the rest (§12).
- **No real-time patch is needed:** three blocks wait while one is worked through, 3/8 s.
- **All the computing is in the program,** none of it in the kernel
  ([why](../jansky/WHY.md#the-modules-system)).

### 1. The coarse look

- Loop A is taken as the real part and loop B as the imaginary one of the same transform; the two
  are parted afterwards by their symmetry. 1024 points, a Hann window, a step of 512: **131 072
  transforms a second.**
- Of the 512 channels, 8 to 458 are kept, 0.5 to 30 MHz, both loops. In whole numbers of 16 bits
  with one scale for a channel that is 0.5 GB a second. **One second of them is kept;** the other
  steps take what they need while it is there.
- The front end's droop and the board's scale are taken out here, one number for a channel, one
  curve for each gain.

### 2. The fine look

- Once a second, over the last eighth of it, each channel is transformed with 16 384 points: steps
  of 8 Hz over the whole band, 902 transforms for the two loops.
- **The level of a station** is the power of its peak and its two neighbours, the two loops' powers
  added, so it does not depend on where the wave comes from. A broadcast's is its carrier's.
- **The shift:** the phase of the peak across the eighth of a second gives it to some 0.05 Hz; from
  one second to the next, while the station is steady, to some thousandths. Where neither holds it
  is −32768.
- **The spectrum:** 4096 parts of 8192 Hz, each the mean of its steps.
- **The noise:** in each tenth of the band the quietest place of 8 kHz with no station in it, its
  mean over 5 minutes.

### 3. The search

**The unit finds its stations itself; nothing has to be sent to it.** It goes round the band, 1.5
MHz at a time, 15 s in a place, 200 Hz a step.

| step | |
|---|---|
| **in** | 12 dB over its surroundings in three rounds of six, or keyed at a steady rate |
| **the board's own** | the harmonics of 1 and 2.5 MHz of the three converters are families that drift together; the unit marks them and does not list them |
| **a product of strong stations** | on twice or three times a strong one's frequency, or on `2f₁ − f₂`, **and** following their levels over an hour, two or three decibels for each of theirs: out |
| **a fold** | where a strong one between 37 and 60 MHz would land cannot be seen from within; a station above 27 MHz that is new is marked as unsure |
| **what it is** | by its signal: a time station by its seconds, `NAVTEX` by two tones at 100 Bd, a teletype by its two tones, Morse by its keying, a broadcast by its carrier and sidebands, a beacon by its frequency, its mark and its timetable. Where the code has a check of its own, reading it confirms the station |
| **out** | not heard for 30 days |
| **when 1024 are full** | the weakest unknown one makes room for a stronger |

**The main stations** are chosen from the table: in each tenth of the band the one best heard over
the last week whose carrier is steady. They change seldom and never without need.

### 4. The narrow places

Up to 32 at a time, each cut from one channel, or from two where it lies on their border, and
brought down to the width it needs.

| place | what is made of it |
|---|---|
| a time station | the carrier's phase against the network's clock without a pause: the movement in hundredths of hertz; the seconds and the minute, taken when two running minutes agree |
| a main station | the level a hundred times a second; each minute the depth and the rate of its fading |
| `NAVTEX`, the beacons, `WSPR` | the text; a beacon also its level at each of its four powers |

**The direction** of a main station: the wave's part common to both loops with the same phase gives
the angle from loop A's plane by the ratio of the two, the calibration taken in. Where the two
loops part in phase the wave is mixed from several, and the certainty falls; above the limit of the
loop's size (`CONSTRUCTION.md`) it is 0. It is a figure for a minute.

**Only what the search has recognised as public gets a place whose text is read.** A foreign script
is written in Latin letters by its pronunciation. No conversation is read and no speech is written
down.

### 5. The sounders

**A sounder draws a straight slanting line across the channels.** All of them are watched, so an
unknown one is found as well as a listed one.

1. **Found:** for the usual paces, 50 to 500 kHz/s, the channels' levels are added up along slanting
   lines; a line 10 dB over its surroundings across 2 MHz is a sweep.
2. **Read:** the channels it goes through are multiplied by the same sweep running backward, so the
   wave becomes a steady tone, and the tone's height is the delay: at 100 kHz/s a millisecond is
   100 Hz. Every half second one point for each way the wave came, at most four, to 20 µs.
3. **Known or not:** pace and start against the table. One that comes back with the same pace and
   the same start three times gets a number in it. Its place is written by hand; without it the
   trace has an unsure beginning and no length of path.
4. **The figures,** by a simple rule: the highest frequency at which the trace still stands is the
   path's `MUF`. With the length of the path come `MUF(3000)` and `foF2` by the secant law, and
   `h'F` from the least delay. A trace with fewer than 16 points gives none.

**A neural network later.** One published for this kind of trace has some 842 000 weights and tells
the F layer's presence right in 86 ± 7 % (`NOIRE-Net`, Kvammen et al., *Front. Astron. Space Sci.*
2024, 1289840). The traces read by the rule are kept as points, and one like it learns from them.
Then it reads and the rule watches; where they part, the figure goes out as unsure. Until then the
chip's accelerator is off, and nothing on the board depends on it.

## 7. From the module to the bus

**One exchange a round**, 160 B both ways on the SPI, 128 times a second, in the form of the light
board's ([§7 there](../tesla/FIRMWARE.md#one-exchange-a-round)): 8 B of head, four payloads of 32 B,
20 B spare, a CRC-32.

The records go into one queue and from it into the round's 16 places:

1. sounders' points and results, main stations, the noise;
2. the stations of the second just closed, eight records a round;
3. the spectrum, a whole payload each, one or two a round;
4. texts, a whole payload each.

**A station's record of a second already sent, or a line of a spectrum older than a second, is
dropped and counted.** An empty place is zeros.

**`status` of a frame:** 1 after a return to the bus · 2 no samples, a loss, or no module · 5 the
settings changed · 6 the converter full within the second. **The report frame** goes once a minute
in the first NUMBER's block (`../core/PROTOCOL.md` §5).

## 8. The settings

**The unit is delivered with everything on.** On the site three values are set: the gain, the
loops' diameter and the direction of loop A. Everything else is there for whoever wants to change
it.

**The table is Jansky's in its form and its rules** ([§8
there](../jansky/FIRMWARE.md#8-the-settings)): 256 values of one byte, pages of 16 taken whole or
refused whole. **A number both units have means the same on both.** What is off is not computed.

**The site**

| nr | value | range | delivered |
|---|---|---|---|
| 1 | the gain of S2, both loops: 0 = ×8, 1 = ×4, 2 = ×1 | 0–2 | 0 |
| 2 | the loops' diameter, cm, less 50: 90 is 1.4 m | 0–250 | 90 |
| 3 | the direction of loop A's plane, degrees from north | 0–179 | 0 |
| 4 | the loops in use: 1 = A, 2 = B, 3 = both. One alone only while the other is bad | 1–3 | 3 |

**The stations**

| nr | value | range | delivered |
|---|---|---|---|
| 64 | stations: 0 not measured, 1 measured | 0–1 | 1 |
| 65 | the most of them, 8 a step; those named by hand first, then the strongest | 1–128 | 128 |
| 66 | measured and sent every … s, each time over its last eighth of a second | 1–60 | 1 |
| 67 | the shift of its frequency | 0–1 | 1 |
| 80 | the search for stations: 0 off and the table stays as it is, 1 without a pause, 2 one hour a day | 0–2 | 1 |
| 81 | how far over its surroundings a station stands to be taken, dB | 6–40 | 12 |
| 82 | a station not heard is left out after … days | 1–250 | 30 |
| 83 | the band searched, from, 128 kHz a step | 4–235 | 4 |
| 84 | the band searched, to | 4–235 | 235 |

**The time and the texts**

| nr | value | range | delivered |
|---|---|---|---|
| 96 | time stations read | 0–1 | 1 |
| 98 | the sea weather and warnings, `NAVTEX` | 0–1 | 1 |
| 99 | the amateurs' beacons | 0–1 | 1 |
| 100 | `WSPR` | 0–1 | 1 |

**The module**

| nr | value | range | delivered |
|---|---|---|---|
| 112 | the A72 cores in use | 1–4 | 4 |
| 113 | the highest clock, 100 MHz a step; the module takes the nearest step it has | 4–16 | 16 |
| 114 | the A53 cores in use | 1–4 | 4 |
| 115 | how many times the coarse look takes a sample; once halves its work and costs the sounders and the narrow places some 2 dB | 1–2 | 2 |

**The band as a whole**

| nr | value | range | delivered |
|---|---|---|---|
| 128 | the spectrum; the hourly map's bands are made of it | 0–1 | 1 |
| 129 | sent every … s | 1–60 | 1 |
| 136 | the main stations, how many | 0–10 | 10 |
| 137 | their direction; needs both loops | 0–1 | 1 |
| 144 | the noise, in how many strips | 0–10 | 10 |
| 145 | each strip every … minutes | 1–60 | 5 |

**The sounders**

| nr | value | range | delivered |
|---|---|---|---|
| 160 | sounders: 0 off, 1 the listed ones, 2 all | 0–2 | 2 |
| 161 | the points of the traces sent; without them the results alone | 0–1 | 1 |
| 162 | how far a sweep stands over its surroundings, dB | 6–30 | 10 |

- **To save electricity,** the most is saved by 115 at 1, and more by leaving out the sounders and
  everything that has a narrow place (96 to 100, 136): then the coarse look takes the last eighth of
  a second alone, and only in the seconds that are sent (66, 129). After that the cores and the
  clock can go down. `HEALTH` says when what is left on does not fit into them.
- **With the search one hour a day** (80 at 2) the module takes all its cores and the full clock for
  that hour.
- How much electricity each of them saves is to be measured.

**The registers** stand as on Jansky; Marconi's own:

| register | r/w | what |
|---|---|---|
| `0x0010 SETTINGS` · `0x0012 STATIONS` · `0x0015 FOUND` · `0x0024 MODULE` | r/w | as on Jansky |
| `0x0013 SOUNDERS` | r/w | a line of the sounders' table: pace, start within the hour, first and last frequency, place |
| `0x0014 PLACES` | r/w | the place of a station: its latitude and longitude |
| `0x0019 LAT` | r/w | the board's delay, in 2⁻²⁷ s |
| `0x001A LOOPS` | r/w | the calibration of the direction: the turn, the ratio, the angle between the loops |
| `0x001C GAIN` | r/w | value 1 of the table under its old name |
| `0x0020 CALIBRATE` | w | begins the calibration of the direction on the station named by its number |
| `0x0023 SELFTEST` | w | §9 |
| `0x0025 HEADROOM` | r | how near to full the converter came in the last hour, day and week, dB |

`HARD_RESET` puts the table back as delivered but for the site's values, empties the tables and
keeps the calibration.

## 9. Health

| part | OK means | how it is told |
|---|---|---|
| the converter | its registers read back; both loops' floors where they belong | `SPI4`, once an hour; the module |
| the way of the samples | every mark at its place, `LOOP` changing with every word, no error of the input's queue | the module, every block |
| a loop | its floor within 6 dB of the calculated one and of the other loop's | the module, every minute |
| the module | a block in every round, a good check, its load under 90 %, its chip under 95 °C | the H523 |
| the headroom | full in less than one second of an hour | the module; more is `DEGRADED`, with the gain that would do |

**A bad loop shows at once:** with a broken ring the floor falls and the stations are gone; with a
shorted one the stations are gone and the floor rises.

**The self-test:** the converter's patterns through all the lines; the amplifiers off and on, the
floor has to move; each relay over and back, the levels have to change by its 6 and 18 dB on both
loops; a sweep made in the memory has to come out as a trace.

## 10. Faults

| fault | what happens |
|---|---|
| no block from the module for 5 s | the lines low, MCO1 off, `PDWN` high, `M_EN` low, 1 s, a new start |
| three such starts within an hour | the next one after an hour; `HEALTH`, `FAULT` up |
| `M_PG` or `M_UP` falls by itself | the lines to the module go low in the interrupt, then as above |
| the module over 95 °C | the clock down, then the sounders and the search off; over 105 °C it is shut down |
| the camera input stands | it is started again; after three times the module |
| a line that does not move in the test | `HEALTH` names it; the unit runs if it is one of the lowest four and stops if it is higher |
| the work falls behind the samples | the search stops first, then the sounders, then the coarse look takes each sample once; counted |
| one loop bad | the other goes on alone; no direction, the levels marked with `status` 2 |
| the converter full | `status` 6; nothing switches by itself, the gain is a person's to set |
| the clock lost | mute, MCO1 off, the return to the bus |
| `ALERT` | latched into `HEALTH`, `FAULT` up |

## 11. What outlives a power-off

| where | what | written |
|---|---|---|
| the H523's cells | the four NUMBERs and slots, `BUSCFG`; the settings' table; the calibration, `LAT` | at enrolment, on a change |
| the H523's flash | the boot log | at every start |
| the module's eMMC | the tables of the stations, the sounders and the places; the traces' points; two copies of the program | hourly, at the sweep's end, at `END` |
| nowhere | samples, channels | never |

Each file is written anew beside the old one and then renamed. **How a new program gets into the
module** over the bus is open; on the bench it goes in over the service header.

## 12. The budget

The H523 has less to do than on Jansky: four frames and one exchange a round, under 5 % and under
50 kB, an estimate.

| on the RK3576J, estimates | where | of one core |
|---|---|--:|
| the coarse look: 131 072 transforms of 1024 points a second | A53 | ~300 % |
| the window, the change to floating point, the parting of the loops | A72 | 100–150 % |
| the fine look | A72 | 20 % |
| the search | A53 | 10 % |
| thirty-two narrow places | A72 | 30 % |
| the sounders | A72 | 30–60 % |
| Linux, the network and the storage | A53 | 20 % |

**This is the figure of the unit that is least sure.** The first line is TI's 23 µs for 1024 points
on an A53 at 1.2 GHz (SPRAD45B, Table 2-3) and leaves the passes through the memory out. Together
it is about three of the four A53 and two to three of the four A72. **If it does not fit,** taking
each sample once halves the first two lines and costs the sounders and the narrow places some 2 dB;
the levels do not change.

**The memory:** the blocks 128 MB, a second of the channels 0.5 GB, the rest under 200 MB, of 4 GB.

## 13. What is tested

**On a computer, from made-up and recorded files:** the marks with a word, with two and with a
hundred lost; the loops parted, one under the other by 60 dB; 1024 stations at once, the level
within 0.1 dB; a product and a true station on the same frequency told apart by an hour of fading;
the direction from 0 to 180° and with two waves at once; sweeps of 50 to 500 kHz/s, known and
unknown, over a full band of broadcasts; the time codes, `NAVTEX`, the beacons and `WSPR`; a full
second packed into 512 frames; each function off by itself.

**On the module alone, before the board is ordered:** §12, from samples lying in its memory.

**On the finished board:** the input for 24 hours with no word lost; the eight steps of the delay
from −40 to +70 °C; the floor with the module off, idle and loaded; the clock's trembling
(`HARDWARE.md` §5); the direction of known broadcasts by day; the supply cut at a random moment a
hundred times.
