<div align="center">

# Tesla: the firmware, described

**The two programs of the board: boot, states, the bus, time, registers and faults.**

↑ [Tesla](README.md) · [NIC-Heimdall](../README.md)

</div>

---

> **This document is the deliverable, not a description of code.** It says everything the node's
> firmware does, in the order it does it, with the numbers it uses — enough to write the build from,
> and enough to test it against. The record and the wire rule: [`BUS.md`](BUS.md); the timing, the
> strips and the classes: [`DETECTION.md`](DETECTION.md); the chain, the converter, the clock, the
> pins: [`HARDWARE.md`](HARDWARE.md); the other programs of this board's module:
> [`pip/FIRMWARE.md`](pip/FIRMWARE.md) and [`steinmetz/FIRMWARE.md`](steinmetz/FIRMWARE.md); the
> frames, the opcodes and the node's contract: [`../core/PROTOCOL.md`](../core/PROTOCOL.md); the
> clock and the bus start: [`../core/blocks/nodbus.md`](../core/blocks/nodbus.md). Where this
> document and one of those differ, that one wins and this one is corrected.

## 1. Two programs

| | on the STM32H523 | on the `CM1`, under Linux |
|---|---|---|
| **does** | the network's time, the converter and its clock, the time marks, the frames on the bus, the thermometers, the range, the module's supply | everything that needs the samples: the filters, the detector, the edge, the class, the records |
| **must never** | touch a sample | time anything by its own clock |
| **if it stops** | the unit is silent on the bus and its watchdog starts it again | the bus goes on with empty frames, and the H523 starts the module again |

**The rule between them:** the module says *what* and *at which bit-clock*; the H523 says *when that
was*. A late Linux costs nothing while its memory lasts, because the time lies in the samples.

**The H523's program is one for four units** — Tesla, [Pip](pip/README.md),
[Steinmetz](steinmetz/README.md) and [Jansky](../jansky/README.md) — because what it does is the
same on all of them. Which one the board is, is its TYPE, a value from the bench
(`../core/PROTOCOL.md` §2); by it the program knows its registers and its number of NODs. **The
module's program is the unit's own.** It names its TYPE in its first block, and one that differs is
a fault: no records.

**What the module does here:** three rods at 1.398 MSPS, a filterbank, a detector on the evened
noise, a constant-fraction timer and a classifier, producing 4 B event records eight to a frame.
**The SID channel is not in it**: the same board under Pip's program tracks the carriers
(`pip/FIRMWARE.md`), and the one type 2 record Tesla emits is the floor. **`TIME OUT`, the second
data body, is populated on every board and Tesla leaves it idle** — `DE_T` low, `USART6` closed.

**The node is dumb where it counts and a DSP where it must be.** It ships candidates, not
answers: a signed log amplitude, a backward offset in ticks and a 2-bit type per event, and —
where the supplement NOD is armed — four bytes of **raw** geometry beside it (`BUS.md`, *The
supplement record*). **Polarity, flash grouping, true SNR and the location are the server's**, and
so is every correction to that geometry: the node measures a bearing in its own mechanical frame
and calibrates nothing. What the node decides it
decides because only it can: whether an impulse is locally generated, from the raw stream and
the mains cycle underneath it.

| | |
|---|---|
| bus | NodBus, type **7**; **one slot, two, or three** — NOD 1 the event records, **NOD 2** the persistent-source states and the floor record, **NOD 8** the per-event supplement (`BUS.md`, *The supplement record*). **A supplement NOD is its base's NUMBER + 7**; `GET slots` answers 1, 2 or 3 |
| clock | the spur's 2²² on `OSC_IN`, PLL1 to 2²⁷; the converter's `CLKIN` 2²⁵ off MCO1; every bit-clock on the network's grid |
| the converter | ADS127L18, two channels to a rod, or ADS127L14; sinc4, OSR 12, `CLK_DIV` 1 → **2²⁵/24 = 1 398 101.33 SPS**, 19 bits in a 24-bit word (SBASAM0B, Table 7-4) |
| the samples | three lanes, the frame and the time marks into the module's FlexBUS, one byte a bit-clock (`HARDWARE.md` §8) |
| the record | 4 B, eight per 32 B payload, 128 frames/s — **1024 events/s, the ceiling** |
| thermometers | four NTCs on the H523's ADC, for the µ(T) amplitude correction; the board's rides the `REPORT` frame, the rods' leave only in `HEALTH` |
| load | reckoned, **1.2 to 2.1 of the module's three cores** at the 1024 events/s ceiling; the H523 under 5 % (§12) |

## 2. Boot

### The H523

| # | step | what happens | if it fails |
|---|---|---|---|
| 1 | reset | `ADC_CS` high, `START` low, **`RESET` held low** — the converter leaves reset 104 `CLKIN` cycles after the rise and `CLKIN` is not running yet, so the pin stays low until `LOCKED` — `DE` and `DE_T` low, `M_EN` low, the four lines to the module low; the range relays' `GAIN_SET` and `GAIN_RST` low; the IWDG at **1 s** | — |
| 2 | the stored values | on the HSI; the flash cells read (§11): the TYPE, the persisted set, the unit's settings, `GAIN`; the tag computed — CRC-16-CCITT over the 96-bit UID | a set that fails its check is no set: the node boots as fresh |
| 3 | the range | the relays driven to the stored `GAIN` by one 20 ms pulse, on `GAIN_SET` to close or `GAIN_RST` to open, never both | — |
| 4 | the boards and the supply | ADC1 reads `ID_D`, `ID_P` and `ID_T` once, ratiometric — the boards on `NB IN`, `PWR IN` and `TIME OUT`; into `HEALTH`. Then I2C1: the `INA237` on `PWR IN`'s board at 0x40 configured — `APOL` = 1, `ALERT` high on alarm and latched; PC8 on EXTI, rising edge | a ratio in no window is *unknown board*, `FAULT` up; the node runs. No answer where `ID_P` names a power board: `HEALTH` *no telemetry*, `FAULT` up |
| 5 | the thermometers | the four NTC dividers read once, 256× oversampled over 100 ms; the module gets them with its first block | an open or shorted divider (full scale or zero) is `HEALTH` DEGRADED for that rod; the correction for it holds its last value |
| 6 | the module | `M_EN` high, `M_PG` within 10 ms; `M_UP` within 1 s; its first block on the SPI within 60 s | §10 |
| 7 | the clock | the data body's `CLK` on `OSC_IN` validated — N clean periods at 2²² against the HSI — and **not taken** until `BUSCFG`; the converter's `CLKIN` is not started off the HSI: a ΔΣ clocked off a ±1 % source would run a phase the grid cannot place | no clock: RC, silent, waiting |
| 8 | enrol | §4. It waits neither for the module nor for the converter | — |
| 9 | the converter, found — **at `LOCKED`, once `MCO1` drives `CLKIN`** | `RESET` released, 104 cycles waited; SPI4, mode 1: `DEV_ID` (00h) read — **04h** is the ADS127L14, **06h** the ADS127L18; the module is told which, for the order of the lanes | anything else: `HEALTH` NO_RESPONSE for the front; the node runs the thermometers and the bus alone |
| 10 | the converter, configured — **before `START`** | the table below | a read-back mismatch: `RESET` pulsed, the sequence repeated once, then `HEALTH` DEGRADED, the bus and the thermometers alone |
| 11 | the marks and the start — **at `SYNC`** | §4 | — |

**The converter's registers** (SBASAM0B §8), in the order they are written:

| register | value | what it says |
|---|---|---|
| `STATUS` 02h | 7Fh | **cleared first**: `ALV_FLAG` and `POR_FLAG` reset to 1, and `SPI_ERR` blocks every write but this one while set |
| `CLK_CFG` 0Dh | 08h | `CLK_SEL` 1, the clock from `CLKIN` and not from the part's own oscillator; `CLK_DIV` 1. Then **150 µs of quiet**, in which it obeys neither `START` nor `RESET` |
| `GEN_CFG1` 08h | 07h | `VCM` on — the front ends take their middle from it — the `REFP` buffer on, `REF_RNG` the high range for the external 4.096 V |
| `GEN_CFG2` 09h | 07h; the ADS127L18 47h | max speed, `START` as a plain start and stop, standby while stopped; `AVG_MODE` 01b, the pairs, on the ADS127L18 |
| `DP_CFG1` 0Bh | 30h | one lane a channel; no status byte and no CRC, for the frame has no room for them |
| `DP_CFG2` 0Ch | 00h | `DCLK` undivided |
| `CHn_CFG1` | 03h | the input's two precharge buffers on, for each channel in use |
| `CHn_CFG2` | 08h · 28h | sinc4 at OSR 12; the same and powered down for channel 3 of the ADS127L14, 6 and 7 of the ADS127L18 |
| `GEN_CFG3` 0Ah | 22h | full drive on the outputs, which the port's timing stands on; `CLK_CNT_EN`, `SPI_CRC_EN` |
| `CRC_MSB` 05h, `CRC_LSB` 06h | computed | the CRC-16 over 08h–50h of what was read back, `GEN_CFG3` counted as the 23h it is about to be |
| `GEN_CFG3` 0Ah | 23h | the same with `REG_CRC_EN` |
| `STATUS` 02h | 7Fh | cleared once more; PE7's EXTI armed, so `ERROR` is high from here on |

### The module

| # | step | what happens |
|---|---|---|
| 1 | the boot loader and Linux | from the module's flash (below) |
| 2 | the settings | read from the module's own copy, then replaced by what the H523 sends |
| 3 | the port | the FlexBUS set up and waiting: it counts by the converter's clock, and there is none before `START` |
| 4 | the first block to the H523 | *I am up*, the TYPE and the program's version; the H523 answers with the time, the settings, the temperatures and which converter it is |
| 5 | the samples | the first round mark found and the frame's place in the bytes; from there on every sample is where it is reckoned to be |
| 6 | running | events after the first second, which gives the noise (§6) |

**The boot log.** The H523 keeps NIC-SDK's boot log (`BOOTLOG.md` there): a record of 64 B a start,
the last 64 starts kept through power-off, the steps of its table its steps, the module's start one
of them with its result. The module keeps Linux's own journal of the last starts in its flash.
**Open, until the station's units are settled:** where the log lies in the H523's flash and how it
is read out, which the node's contract (`../core/PROTOCOL.md` §7) will carry.

### The module's system

**It is built as Jansky's is** ([*The module's
system*](../jansky/FIRMWARE.md#the-modules-system)): one file with the kernel, BusyBox, musl and our
program, unpacked into the memory, written twice, never written into while it runs. Two things
differ:

- **The kernel is Rockchip's 6.1**, because the FlexBUS's driver is there. It takes one block and
  stops; **ours to add** are the two buffers in turn, which the port itself offers (RK3506 TRM Part
  1, §37.3.3.2), and the ring mapped into our program.
- **It lies in SPI NAND**, 512 MB, in volumes of UBI, which moves the writing about and skips bad
  blocks: the boot loader, the system twice, and the data of §11.

## 3. The states

```
   RESET ──▶ RC (38 400, silent) ──▶ ENROLLED ──▶ LOCKED (HSE, CLKIN, the converter set up) ──▶ RUNNING
                 ▲                                          │                                    │
                 │◀── clock lost (CSS) ─────────────────────┴────────────────────────────────────┤
                 │◀── IWDG reset ────────────────────────────────────────────────────────────────┤
                 └── ENDED (END: the parts stop, the buffer is flushed and answered; then the clock and the feed go)
```

`RC` — the HSI, transmitting nothing. `ENROLLED` — NUMBER and slot(s) held, still at 38 400.
`LOCKED` — `BUSCFG` taken, PLL1 at 2²⁷, MCO1 driving `CLKIN` at 2²⁵, the converter out of reset,
found and configured (steps 9 and 10 of §2, every register written before `START`, because a write
to 08h–50h restarts the channels), no frame sent yet. `RUNNING` — `SYNC` loaded the grid, the marks
and the converter started on it (§4); events go up. **It does not wait for the module**: a unit
whose module is down is on the bus, answers, and sends empty frames with `status` 2. `ENDED` — on
`END`: the converter in standby (`START` low, and its bit clock stops with it), the module shut down
and its 5 V off, the buffer flushed and answered, the rung kept, the USART listening for as long as
the clock lasts.

**Clock lost** is a fault: the CSS raises an NMI, the node drops to the HSI, mutes, stops `CLKIN`
(`START` low first, so the converter is not clocked by a dying PLL), and comes back through the
rejoin (§4). The module sees the bytes end, closes what it has and waits; it is not restarted for
that.

## 4. The bus — the unit's side

**The enrolment** is the node contract, as on every unit: `DISCOVER` at 38 400 answered once with
the tag in the time bytes after `tag × 10 µs`, listening first on `RXD_ECHO`, backing off on a bad
echo; `ASSIGN_ADDR` by tag gives NUMBER and slot, `ACK`; **`GET slots` answers 1, 2 or 3** — 2 when
the second-NOD bit is set, 3 when the supplement bit is set too, and the card then gives the further
NUMBERs and slots to the same tag. **The supplement's NUMBER is not negotiated: it is the base's +
7** (`BUS.md`, *The supplement record*), so the card allocates the slot and the NUMBER follows from
the arithmetic. `BUSCFG` (count, rate code 7, rung) locks HSE onto the wire, PLL1 to 2²⁷, MCO1 on,
the converter set up, the USART still at 38 400; the deadline is `round start + (slot − 1) × width`
for each slot the node holds. `SYNC`, on a second's boundary, is captured on TIM2 CH2 (PB3) and
loads `unix.0 · frame` at that edge **less `ROUTE`** — the written route in the timebase's own ticks
of 2²⁷ before it, so the grid is the card's and not the delayed one (`../core/PROTOCOL.md` §7).
With the `SYNC` frame in, the USART moves to the rung.

**The marks start on the grid, the converter at any moment, and both wait for the module** (`M_UP`).
At the node's next round edge a compare of `TIM2` starts `TIM1` through the timers' inner trigger
(RM0481 Rev 6, Table 456), so no program and no interrupt stands between them: from there a mark
begins every 2¹⁵ bit-clocks and every eighth of them on a round's edge, the start a few ticks late
by a constant of the image. Then `START` goes high by the program. A second has 1 398 101⅓ samples,
so no origin of theirs could hold on the grid, and none is needed: the module reads off the bytes
where each sample lies between the marks. The same after every rejoin and reconfiguration.

**The slot.** A TIM2 compare starts USART1's DMA transmit of the 40 B frame (§7); `DE` up for the
frame, down after the last stop bit; the echo on USART3 checked when it ends; a miss counted in
`HEALTH`. The frame comes from a circular buffer of 192 rounds. **Each NOD is one compare a round,
one buffer, one frame** — three NODs are three of each, on the one USART.

**The gaps:** `GET`, `SET`, `RESEND` and `HARD_RESET` in the node's block, as §8. `TICK` ignored
while running; the phase source on a rejoin. **Ranging** on `SET RANGE`: after the next DATA
frame PB6/PB7 switch to TIM4, `DE` up, one-pulse mode — CH2's capture starts the counter, CH1
raises the return at `CCR` = **256 ticks** of 2²⁷ (1.91 µs) and drops it at the width the card
asked for; CH2 captures the falling edge too, the incoming pulse's width for the `STATUS`
register; the pins go back. No interrupt in the path.

**The rejoin** after any reset: clock and a persisted set → HSE locked, the USART on the rung,
listen; a good CRC proves the rung, a second of nothing tries the other; the phase from a
neighbour's frame or the card's `TICK`, captured on TIM2 CH2; the node fires in the next round with
`status` 1 REJOINED. **The marks and the converter start at the next round edge** as after `SYNC`.
No clock → RC, silent. No set → 38 400, silent, a sweep.

**`END`**: `START` low, the module told to close its files, what it has flushed and the answer sent,
then its 5 V off. The USART keeps listening until the clock goes, so a CONTROL frame addressed to
the node brings it back if the shutdown is called off; otherwise the node stops on its watchdog when
the clock drops and **the returning feed is a boot**. No other rail on the board is switched
(`../galvani/README.md`, *Three states*). If the node is brought back instead, the module boots
anew and the converter starts at the next round edge.

## 5. Time on the node

**One counter and one count of bytes.** TIM2 at 2²⁷ (7.5 ns a tick) is never reset; CH2 captures
every start-bit edge on `RXD`, compares fire the slots and advance `frame`. The samples carry no
time of their own: **the module counts bit-clocks from the marks** (`HARDWARE.md` §8), 2⁻²⁵ s each,
off the same PLL — the longest mark is the start of a second, the middle one the start of a round.
Which second it was comes over the SPI, half a second ahead.

**Every mark is checked, and every sample.** Two marks stand 32 768 bytes apart, and the frame's
edge comes at every 24th byte. If either is off, bytes were lost: what crosses the hole is thrown
away, `status` 2 goes up, and the counting starts again at the next round mark. One byte more and
one less by turns is no loss: the mark changes where the port reads, the module says so in its
state, and the H523 moves `TIM1` by a count (`HARDWARE.md` §8).

**An event's time is a backward offset**, not a stamp: the CFD gives the event's place as a sample
and a fraction (§6), the sample's place in the bytes is known to a bit-clock, and the emission turns
it into **ticks of 2⁻²⁰ s backward from the start of the frame that carries the record**. The
**16-bit field spans 8 frames**; the rounds the unit holds a finished frame, `0xFF13 DELAY`, do not
count, because the frame keeps the number of the round it was made for.

**The arithmetic is done in bit-clocks and rounded once, at the end.** `LAT` and the CFD's fraction
are both known to better than a tick, and rounding either one first would throw away a correction
that is free. So the emission stage works in **2⁻²⁵ s** — `fine = frame_start − t_event + LAT` — and
the field is `offset = (fine + 16) >> 5`, one round-to-nearest at the very end. That single rounding
is the ±0.48 µs the budget carries (`../core/blocks/gps-pps.md`, *The precision contract*); nothing
upstream of it rounds at all.

**`LAT` — the chain's own delay, a constant of the image.** A sample describes the rods as they were
`LAT` earlier: **the converter's 91 bit-clocks** — the sinc4's group delay 44, its pipeline 39, its
input buffers 8 (`HARDWARE.md` §5), 2.71 µs — **and the front end's 17**, its group delay in the
band the CFD times the edge in, from the computed chain (`HARDWARE.md` §2 — about 0.5 µs above
250 kHz, where a sferic's onset has its energy). **108 by default, 3.22 µs, from the datasheet and
the worksheet, no bench**; `0x0019 LAT` is writable if a bench ever refines it — a step on the input
and a count of conversions to settle is the check, and the pipeline is the term it would move. The
sheet's *latency time* is longer, from the start to the first settled conversion, and is not the
delay of an edge. What `LAT` cannot remove is the curve's slope across the band — an edge whose
energy sits lower is timed later by up to the curve's spread, ±0.25 µs, and that is the term in the
budget (`../core/blocks/gps-pps.md`, *The precision contract*). An edge read on 5–50 kHz comes about
a microsecond later still; that goes with the delay of the way, which the server takes off
(`DETECTION.md`, *Timing*). A record older than 8 frames when its frame comes up is dropped and
counted.

**Two clocks the node checks.** `CLK_CNT` (03h) advances 2²⁰ counts a second; read one second
apart on the PPS-aligned frame boundary it returns to the same byte within the program's own delay,
a count for each 0.95 µs. A difference over 64 counts, 61 µs, is `HEALTH` *converter clock*, `FAULT`
up with the two values. The PLL's lock is the CSS's business.

## 6. The always-on path — from the lanes to the event

```
   the FlexBUS, one byte a bit-clock ──▶ THE RING — 64 rounds of 262 144 B in the module's memory,
        │                                 0.5 s; two buffers in turn, one interrupt a round
        ▼  each round, 1/128 s:
   the marks and the frame checked (§5); the lanes' bits put together into 24-bit words, one a rod;
   a code within 0.1 % of full scale is the sample's clip
        │
        ▼  the crosstalk matrix — 3×3, measured at commissioning, inverted once; identity by default
        │
        ├──▶ THE LADDER — halfband decimators, one octave a stage, and one step of four to three that
        │        makes the rates binary: 1398 · 699 · 350 kSPS · 2¹⁸ · 2¹⁷ · 2¹⁶ · 2¹⁵ · 2¹⁴
        │        └─ the 2¹⁷ stage (0–65 kHz) feeds the evening, the amplitude and the low strip
        │
        ├──▶ THE STRIPS — three 16 kHz cuts by mixing and decimation: 8–24, 248–264, 496–512 kHz
        │       by default, each anywhere in 5–512 kHz by SET; the notches — up to 8 biquads per rod on
        │       the site's notch list — sit ahead of the strips and of the whole band
        │
        ├──▶ THE EVENING — the three rods at 2¹⁷ through one filter of 513 taps, laid over each round in
        │       transforms of 2048 points, one-sided on the way back, so each rod's envelope comes with
        │       it; the filter is made anew every second from the site's own spectrum, below
        │
        ├──▶ THE DETECTOR — each evened rod's envelope over its rolling background (a 30 s median,
        │       updated every second), and of the three the largest: above × 4 it arms an event; the
        │       event closes when it falls under × 1.5 or after 2 ms
        │
        ├──▶ THE DIRECTION — the axis with the most energy in 33 samples, 0.25 ms, of the evened rods
        │       round the event's largest swing
        │
        ├──▶ THE CFD — the first peak over a half of the event's largest and over 4 × the floor, and the
        │       time where its rising edge crosses a half of it, less LAT (§5). With an edge in the
        │       middle or the high strip it is read on the whole band: a filter of 180 taps takes 64
        │       samples of each rod round that peak to 2²⁰, lifts the droop and ends the band at 512
        │       kHz, and a 16-tap windowed-sinc interpolator reconstructs the edge. With none it is
        │       read on the 5–50 kHz product along the event's direction. The same per strip whose
        │       envelope passes 4 × its background, so up to three edge times per event and their
        │       differences
        │
        ├──▶ THE AMPLITUDE — the largest swing of the 10–50 kHz product along that direction, each rod
        │       corrected by its µ(T) curve and its range's gain, and the sign the field has at the
        │       peak the time is read by; then a 13-bit log magnitude in 2⁻⁶ dB under 10 µT
        │
        └──▶ THE CLASSIFIER — per event: the features below → type 0 lightning · 1 interference ·
                3 UFO; then the source tracker (§7)
```

**The samples are never copied by a program on their way in.** The port writes them into the ring
by itself and our program reads the same memory, mapped to it; the kernel only says that a round is
full and gives the port the next address. The thread that takes the rounds goes before everything
else on the module and may come late by almost the whole ring, so the kernel needs no real-time
patch.

**The evening's filter.** Once a second the power spectrum of 4096 samples at 2¹⁷ is taken under a
Hann window, in 2049 bins of 32 Hz, the mean of the three rods. For each bin the median of the last
thirty is the site's noise; one over its root between 5 and 50 kHz, back in time and cut to
513 taps, is the filter. After a start the first second gives the thirty at once, and the detector
arms from there on. Why the noise is evened and what it brings is in `DETECTION.md` (*The evened
noise*).

**The features the classifier reads**, and nothing else: which of the three strips have an edge and
how far apart the edges lie (a far stroke has one in the low strip alone, a source close by in all
three at once); the rise time from the CFD; the decay envelope over the next 200 µs; the spectral
slope from the ladder; and whether the event falls into a source's part of the mains cycle, from its
direction (§7). The first cut is a rule set on those features: what belongs to a source is type 1;
of the rest type 0 has the rise and the decay of a stroke, in the low strip alone or in all three,
and type 3 has not. A learned classifier drops in behind the same 4 B contract, its model in the
module's flash. **Nothing steady reaches the classifier**: mains harmonics, switchers and carriers
are turned down by the evening, and what is left of them sits in the background and never arms the
detector.

**Levels.** The detector's multiple and the release ratio are registers (§8), the longest event is
the program's; the site's own noise sets the rest. Its floor goes up once a second as a carrier
record at frequency 0 (§7).

**The thermometers.** Every 10 s the H523 reads the four NTC dividers, 256× oversampled across 100
ms, whole periods of 50 and 60 Hz, and hands them to the module; the three rod temperatures update
the µ(T) amplitude correction from the per-unit curve; the fourth watches the electronics. No
temperature rides the data: the board's rides the `REPORT` frame, the rods' the `HEALTH` frame.

**The converter's status**, on the falling edge of `ERROR` (PE7, EXTI) and never polled: the H523
reads `STATUS` over SPI4, clears it and hands it to the module with the round it fell in; the
module marks every record of that round — `ALV_FLAG` and `ADC_ERR` set `status` 2 SENSOR on the
frame. `REG_ERR` triggers a full reconfiguration (step 10, the checksum with it), which restarts the
channels, so `START` goes low for it and high again (§4), and `HEALTH` *converter registers*,
`FAULT` up.

## 7. Emission — what goes on the wire, and in which slot

**The rule** (`BUS.md`, *What goes on the wire*): independent events ship one by one; a
persistent source ships as a state, one record every 32 frames for as long as it lasts.

**The source tracker.** The times of the last **10 s** of events are kept, 10 240 at most, whatever
class they have: a weak pulse alone does not say what it is. Once a second they are counted over the
mains cycle in **36 parts of 10°**, a part once in a cycle, so that a burst of a near stroke weighs
no more than one pulse. The cycle's length is searched with the count: ±0.1 Hz round the last one
found by 2.8 mHz, each with a drift of −4.4, 0 and 4.4 mHz a second; at the start ±0.5 Hz round 50
and round 60, and the first train in a cycle or its half says which of the two the grid is. The 36
parts are read four ways:

| folded onto | the fullest | over the rest | a source from |
|---|---|---|--:|
| the cycle | two neighbouring parts | the middle two | 8 |
| its half — 100 · 120 Hz | two neighbouring parts | the middle two | 8 |
| its sixth — 300 · 360 Hz | one part of six | the middle one | 8 |
| its twelfth — 600 · 720 Hz | one part of three | the least | 12 |

The last column counts how many times the root of the rest the fullest stands over it. What it finds
and how seldom chance gets there is in `DETECTION.md` (*What the classifier sees*).

**An event in those parts and from their direction is the source's, type 1**, unless its strips say
a far stroke: an edge in the low one alone, where the source's own pulses have one higher up too.
The direction is the median of the last second's events in the parts, ±30°. A source that stands **8
times above the background** (a second, higher multiple than the detector's 4, which is what keeps
wet corona out) earns a slot in the source table: **eight slots**, keyed by the fold, the part of
the cycle and the direction; a ninth source is counted in `HEALTH` and not slotted. A slotted source
emits one record every 32nd frame, its latest pulse, offset and amplitude, and its type; where none
has come in the last 8 frames the next one goes instead. It is dropped after **2 s** without a
pulse. One under the multiple keeps its single records, behind the strokes. A one-off UFO keeps its
own record. Lightning is never slotted.

**The 100 Hz floor on the envelope rate.** A gap fires twice a cycle, so the envelope's rate is
twice the cycle's, and `SRC_FMIN` 100 Hz means the cycles of 50 and 60 Hz; a gap that fires only
once in one of them is a mains source all the same. A train on a slower cycle — AC traction at 16.7
and 25 Hz, envelopes at 33 and 50 Hz — is not slotted and ships as **UFO**, records and all: it is
not discarded, only not tracked. DC traction's ripple is at 300 or 600 Hz and stays. The reasoning
is in `DETECTION.md` (*What the classifier sees*).

**One NOD, two, or three.** With *one NOD* everything shares the eight slots under the priority
**lightning · arcing · UFO**, the floor behind them, and **there is no supplement**. With *two*, NOD
1's payload carries the single events, by the same priority, and NOD 2's the source states and the
floor record. With *three*, **NOD 8 carries the supplement** — its payload is position-parallel to
NOD 1's, slot for slot, in the same frame, and a slot whose NOD 1 counterpart is empty is emitted as
zeros. NOD 8 is never populated with one NOD set.

**Filling the payload**, once a round, when the last sample of the round before has come and been
worked through: records are taken from the event queue in time order, converted to backward offsets
against the round the payload is for, packed as two little-endian 16-bit words — **word A the whole
16-bit offset**, word B `sign << 15 | magnitude << 2 | type` — eight to the payload, zeros in empty
slots. Nothing straddles the word boundary. A record whose offset would exceed 2¹⁶ − 1 ticks is
dropped and counted. **No count, no overflow flag, no `Vin` byte**: an empty slot is zero, eight of
eight is the overflow flag, and the supply rides the `REPORT` frame.

**Filling the supplement**, in the same pass and from the same queue entry, so the two payloads
cannot drift: per event, four stores — the azimuth, the direction of §6: the three rods' squares and
products summed over the 33 samples, a Clarke transform and one `atan2`; the rise time from the CFD,
logged; and the two strip deltas, `t(mid) − t(lo)` and `t(hi) − t(lo)`, **saturated to int8** at
±127 ticks rather than wrapped, and **−128 where a strip has no edge**. A row carries no type tag —
`NUMBER > 7` is what says it is a supplement, and the slot index is what says whose (`BUS.md`, *The
supplement record*). **Nothing about NOD 1's payload changes**, and a supplement is never emitted
for a slot NOD 1 left empty.

**NOD 1's amplitude is the field along the same axis**, computed for every event, supplement or not.
The `cos θ` that the rods' slant takes from a horizontal field is in the crosstalk matrix; the sign
is the half circle the field points into at the peak the time is read by (`BUS.md`).

**The floor record.** Once a second, a carrier record at frequency 0, type 2: word B the site's
noise between 5 and 50 kHz as 14-bit log in 2⁻⁶ dB, effective and in the field's units. It is the
root of the sum of the median spectrum before the evening, each bin divided by ln 2, which is what
the median of a noise's power is of its mean. It is the one type 2 record this unit emits; the
carriers themselves are Pip's (`pip/FIRMWARE.md` §6), in the same record shape.

### One exchange a round

**192 B both ways on the SPI, 128 times a second**, 123 µs each at 12.5 MHz, one form for the four
units. The module begins one when `M_RDY` is high.

| bytes | to the H523 | to the module |
|---|---|---|
| 0–7 | the kind, the round it is for, how many payloads, the state code of each in 4 bits, the module's state | the kind, the round now, the unit's state |
| 8–167 | **up to five payloads of 32 B**, the NODs in their order; behind them what a `GET` has asked of the module | the second now and at the next mark, `ROUTE`, the range, the four temperatures, which converter it is and its `STATUS` with the round it fell in, on Pip and Jansky the position and `QUALITY`; a part of the settings when one has changed; the `GET` for what the module holds |
| 168–187 | the second for `TIME OUT`: its offset, its spread, valid or not; the sentence in parts — zeros on Tesla and Steinmetz | zeros |
| 188–191 | CRC-32 | CRC-32 |

A block with a bad check is asked for again in the next exchange. One that comes after its round has
gone is thrown away and counted.

**The H523 sends a round's frames `DELAY` rounds after they are made**, 32 of them on a Bifrost
port, a quarter of a second: the module has that long to be late, and `RESEND` is answered from the
same buffer. Where no payload has come it sends an empty frame with `status` 2.

**The report frame.** Once a `REPORT_INTERVAL`, 60 s, NOD 1's block carries the `REPORT` frame
behind its data: `VBUS` · `CURRENT` raw from the `INA237` · `NTC_PCB`, int16 in 0.01 °C · 0
(`../core/PROTOCOL.md` §5). It is the H523's own.

## 8. The control plane

| op | what the node does |
|---|---|
| `DISCOVER` · `ASSIGN_ADDR` · `BUSCFG` · `SYNC` · `TICK` | §4 |
| `END` | §4 |
| `LOAD` · `APPLY` | an image or a table into the second flash slot, and its trial boot (`../core/PROTOCOL.md` §7); a table that is the module's goes on to it from there over the SPI (§11) |
| `HARD_RESET` | NUMBER to 15, the strips, the thresholds and `GAIN` to the image's own, the task bits to *emission on, one NOD, no supplement*, the notch list and the source table cleared; the crosstalk matrix, `LAT` and the µ(T) curves stay — they are characterisation; then a reset |
| `RESEND frame · unix.0` | from the circular buffer, in the second frame-time of the slot's block, behind the data (`../core/blocks/nodbus.md`) |
| `GET reg` | a byte under `GET`; wider as `kind` 5 |
| `SET reg · value` | written, `ACK`; a change that moves a strip, a threshold or `GAIN` marks the first affected frame `status` 5 CHANGED, and the head writes the new settings into the unit's archive from that frame |

**The H523 keeps every setting and the module works by them**: a `SET` is written into the cells
(§11), answered, and handed over in the next exchange; what the module needs at its start it gets
the same way. So a new module knows its station after its first block, and nothing has to be set in
Linux.

**The registers** — the house block and the house positions are the house map's
(`../core/blocks/modbus.md`, *The house map*):

| register | r/w | what |
|---|---|---|
| `0x0002 STATUS` | r | the node state, the clock state, the module's state, `CLK_CNT`'s last two reads, the ranging width |
| `0x0010 STRIP_LO` · `0x0011 STRIP_MID` · `0x0012 STRIP_HI` | r/w | strip centres in kHz, anywhere in 13–504 (the strip stays inside 5–512), default 16 · 256 · 504 |
| `0x0013 DET_MULT` | r/w | the arming multiple over the evened noise's background, default 4 |
| `0x0014 DET_REL` | r/w | the release ratio × 10, default 15 |
| `0x0015 SRC_MULT` | r/w | the source-slot multiple, default 8 |
| `0x0016 TASKS` | r/w | bit 0 lightning emission · bit 1 the second NOD (states + floor) · **bit 2 the supplement NOD** — bit 2 without bit 1 is refused, since a supplement has nothing to hang on |
| `0x0017 XTALK` | r/w | the 3×3 crosstalk matrix, 9 × int16 in 2⁻¹⁴, `kind` 5 |
| `0x0018 NOTCHES` | r/w | the notch list for the strips and the whole band, up to 8 × 16-bit frequency in steps of 8 Hz, `kind` 5; under 50 kHz the evening does it by itself |
| `0x0019 LAT` | r/w | the chain's latency in **bit-clocks, 2⁻²⁵ s** — a finer unit than the record's field on purpose, because the constant is known to better than a tick and is applied before the one rounding (§5); default 108 from the datasheet and the worksheet; persisted |
| `0x001A SRC_FMIN` | r/w | **the envelope-rate floor in Hz, default 100** — a source on a cycle slower than its half is not slotted and ships as UFO (§7). A railway build works it down to 33, counts over 25 and 16.7 Hz too and gets its own archive epoch for it |
| `0x001C GAIN` | r/w | **the range, the relays at S1** (`HARDWARE.md` §2, *The range*): **0** open, the clip at ≈ 690 nT; 1 closed, ≈ 7.0 µT, for a board under a power line, on a vehicle or under a strong transmitter. Default 0; persisted. A write gives the coils one 20 ms pulse, holds the detector off for a second and begins the site's spectrum, the background and the source table anew. The amplitude keeps its scale: the node divides by the gain of the range it stands in |
| `0x001D MU_T` | r/w | the rods' µ(T) curves, three × (a, b, c) as §11 has them, `kind` 5 |
| `0x0020 CALIBRATE` | w | the crosstalk calibration, 1, 2 or 3 the rod: a few turns of wire slipped over it carry a clean tone in the band, and the node records 10 s of it on all three rods, one column of the matrix. After the third it reports the matrix as `kind` 5 for the head to confirm and write back |
| `0x0021 RANGE` | w | arms the ranging turnaround, the value the width |
| `0x0023 SELFTEST` | w | 1 runs the self-test (§9) |
| `0x0024 MODULE` | r/w | read: its program's version, its load, its temperature; write 1: restarts it, 2: shuts it down |
| `0x0038 REPORT` | r | answers with the `REPORT` frame itself, `kind` 6: `VBUS` · `CURRENT` raw · `NTC_PCB`, the board's NTC, int16 in 0.01 °C · 0 |
| `0x0039 FLOOR` | r | the noise between 5 and 50 kHz as the floor record has it (§7), 14-bit log |
| `0x003A HEALTH` | r | answers with the `HEALTH` frame, `kind` 8: the H523's die temperature and the module's, the three rods' NTCs, the converter's `STATUS`, the error counters |
| `0xFF00 VERSION` · `0xFF01 IDENT` · `0xFF02 TAG` · `0xFF03 slots` · `0xFF04 HEALTH` · `0xFF09 SENSORS` · `0xFF10 ID` | r | as every unit: version, house code, tag, **1, 2 or 3**, the counters (echo misses, resends, clock losses, IWDG resets, converter faults by flag, lost bytes, late and bad blocks, the module's restarts, dropped records, unslotted sources), the present-mask (bit 0 the converter, 1..3 rods, 4..7 NTCs, 8 the module), the three `ID` codes |
| `0xFF0A VIN_WINDOW` | r/w | the supply window, the SUPPLY flag outside it — the house register (`../quake/FIRMWARE.md`) |
| `0xFF0B REPORT_INTERVAL` | r/w | seconds between `REPORT` frames, default 60; 0 disables |
| `0xFF11 ROUTE` | r/w | the run's delay in ticks of 2²⁷, signed, ranged and written by the card, persisted (`../core/PROTOCOL.md` §7) |
| `0xFF12 SKEW` | r | the board's own delays in the unit's ticks, an image constant (`../core/PROTOCOL.md` §7) |
| `0xFF13 DELAY` | r/w | the frames the unit holds before it sends — written by its parent at floor-up, 32 on a Bifrost port, and persisted; never below 8, the image's floor; the buffer is 192 frames deep whatever it says, and `RESEND` is answered from it (`../core/PROTOCOL.md` §7) |

**Up the link unasked:** `ACK` after a critical command and the `REPORT` frame once a minute —
nothing else. `ERROR` only answers a command that failed; a fault is the header's `FAULT` flag, and
its detail waits in `HEALTH` for the head's `GET HEALTH` (`../core/PROTOCOL.md` §1, §5, §7). `ERROR`
*calibration noisy* is such an answer; a converter clock or register fault is `FAULT`.

## 9. Health and self-test

**`HEALTH`**, on `GET HEALTH`, the `FAULT` flag up while any entry is not OK: OK · SELFTEST_FAIL ·
NO_RESPONSE · DEGRADED, for the converter (its `DEV_ID`, its `STATUS` flags, its `CLK_CNT`), the way
of the samples (every mark and every frame's edge at its place), each rod's thermometer, and the
module: a block in every round, its check good, its load under 90 %, its chip under 110 °C.

**Self-test on `SET SELFTEST`**: the converter's register CRC re-verified; **each channel in turn
switched to the converter's own full-scale test** (`CHn_MUX` 110b, SBASAM0B, Table 8-20), which must
come out on that rod's lane and on no other; each rod's noise floor: 6 dB under the board's own is
an open winding, and more than 6 dB over both the other rods, which no field from outside makes, a
local fault; either is `DEGRADED` for that rod and the classifier weights it out; and an impulse
made in the module's memory, which must come out as one record at the right time. The board's own
floor is one value for each `GAIN` and each of the two converters. A relay that did not change over
shows as its rod reading 20 dB off the other two.

**QC at the write cadence:** a rod railed for a frame — a raw code within 0.1 % of the converter's
full scale (`HARDWARE.md` §4) — marks `status` 6 CLIPPED on that frame: the blind circle is
intentional and the record still goes up; a rod without its noise floor for a second is *dead* and
`HEALTH`, `FAULT` up.

**Watchdogs.** The H523's IWDG at 1 s, fed from the round's work in the program and never from an
interrupt; the CSS on HSE loss. The H523 watches the module by its blocks (§10); in the module
Linux's own watchdog watches the program.

## 10. Faults

| fault | what the node does |
|---|---|
| no block from the module for 5 s, or no first one within 60 s of its start | the marks, `START` and the lines to the module low, `M_EN` low, 1 s, a new start; empty frames with `status` 2 until its first payload |
| three such starts within an hour | the next one after an hour; `HEALTH`, `FAULT` up |
| `M_PG` or `M_UP` falls by itself, or does not come in its time (§2) | the marks, `START` and the lines to the module go low in the interrupt, then as above |
| the module over 110 °C | it lowers its clock, as far as its work allows; over 120 °C it is shut down for ten minutes — the chip is allowed 125 (`HARDWARE.md` §8) |
| the port reports an overflow, a mark or a frame's edge off its place | §5: thrown away to the next round mark, `status` 2, counted |
| the converter absent or wrong | `HEALTH` NO_RESPONSE; the node enrols and answers `GET REPORT` and `GET HEALTH` for the thermometers; no records |
| `REG_ERR` | full reconfiguration; `FAULT` up; the round's records dropped |
| `ALV_FLAG` | the round's frames `status` 2; the supply behind the 5 V is the station's to look at, in the `REPORT` frame |
| `POR_FLAG` in operation | the converter reset itself: reconfigure, start again (§4), `FAULT` up |
| `CLK_CNT` disagrees | `HEALTH` *converter clock*, `FAULT` up; the node keeps running, the head decides |
| a rod's NTC open or shorted | its µ(T) correction frozen at the last value; `HEALTH`, `FAULT` up |
| the clock lost | CSS → `START` low → mute → rejoin |
| a record older than 8 frames | dropped, counted |
| the classifier's model absent or bad | the rule set runs; `HEALTH` says so |
| `ALERT` on PC8 (EXTI) | the `INA237`'s reading latched into `HEALTH`, `FAULT` up; nothing to switch on this board — the source end acts on its own `ALERT` |

But for the module's 5 V nothing on the node is switched to clear a fault; the source end's `ENABLE`
is the cold restart.

## 11. Persistence

**What the unit is and how it is set lies in the H523's flash**, in the node contract's append-only
cells (`../core/PROTOCOL.md` §7): a cell is id, value, check; the last good cell per id wins; from a
full sector the live set is copied to the second, and once a year on its own.

| cell | content | written |
|---|---|---|
| the TYPE | which of the four units the board is | on the bench |
| the set | NUMBER(s), slot(s), `BUSCFG`, one check; `ROUTE`, `DELAY` | at enrolment; on `SET` |
| the strips | three centres | on `SET` |
| the thresholds | `DET_MULT`, `DET_REL`, `SRC_MULT`, `SRC_FMIN` | on `SET` |
| the tasks | the three bits | on `SET` |
| the range | `GAIN` | on `SET` |
| the crosstalk matrix | 9 × int16 | on `SET` after the head confirms it |
| the notch list | up to 8 frequencies | on `SET` |
| the rest | `LAT`, `VIN_WINDOW`, `REPORT_INTERVAL` | on `SET` |
| the µ(T) curves | three × (a, b, c), one a rod, of a second-order fit in 2⁻¹⁶ | at characterisation, by `SET MU_T`; `HARD_RESET` keeps them |

**The module's flash holds what is large**: its system, twice; the classifier's model and training
records, which come down from the head by `LOAD`, a table into slot 1 (`../core/PROTOCOL.md` §7),
and from the H523's second slot over the SPI; Linux's journal. Each file is written anew beside the
old one and then renamed, so a cut supply loses nothing. **How a new program gets into the module
over the bus** is open, as on Jansky; on the bench it goes in over the module's own USB socket.

## 12. The two processors' budget

| on the H523 | used | of |
|---|---|---|
| processor, reckoned | under 5 %: up to five frames and one exchange a round | 2²⁷ |
| memory | the circular buffers, one a NOD, 192 × 40 B each — 23 kB with three, 38.4 with Jansky's five — the exchange's two blocks, the settings, the state: under 55 kB | 272 kB |
| serial ports | `USART1` the link · `USART3` the echo · `USART2` the module's console · `USART6` `TIME OUT`, closed on Tesla. **Three NODs are three TIM2 compares a round, three circular buffers, three frames — one USART** | 6 |
| SPI | `SPI1` the module · `SPI4` the converter's configuration port | 4 |
| DMA | 7 — USART1 TX, USART3 RX, SPI1 both ways, ADC1, `TIM1`'s table of lengths, the console | 16 |
| timers | TIM2 timebase — CH2 the capture, **CH4 the slot compare, one channel re-armed per slot whatever the NOD count**, CH3 the converter's `FSYNC`, CH1 the second to Kronos · TIM1 the marks · TIM4 `NB IN`'s ranging · TIM3 `TIME OUT`'s · TIM6 the housekeeping second | |
| interrupts, by priority | 0 the RXD capture · 1 the slot compares · 2 the module's supply · 3 the SPI · 4 the USART idle lines · 5 `ERROR` (EXTI7) and SPI4 · 6 `ALERT` · 7 ADC1 · 8 TIM6 | |

| on the RK3506J, three cores at 1.2 GHz | of one core |
|---|--:|
| the lanes' bits put together into words | 7 % |
| the three rods taken in, the crosstalk matrix | 2–3 % |
| the ladder with its step of four to three | 28–30 % |
| the strips, where they are by default · anywhere in the band | 28–30 % · 39–42 % |
| eight notches a rod | 38–41 % |
| the noise evened, the envelopes | 7 % |
| the whole band round each of 1024 events a second | 14–15 % |
| the count over the mains cycle, 10 240 events | 3 % |
| the edges, the classes, Linux and the port | 29–64 % |
| **together, of the three cores' 300 %** | **118–212 %** |

**These loads are reckoned and not measured.** The filters are compiled and their instructions
counted through a model of the core that takes them one after another, with the memory never late;
the last row is carried from the budget of [Jansky](../jansky/FIRMWARE.md) by the measured speeds of
the two processors. The lower figure is the defaults with no notch, the upper one everything at
once. The memory: the ring 16.8 MB, the rest under 50, of 512.

**No interrupt sits in a timing path.** An event's time is a count of bit-clocks; a late handler
cannot move it, it can only run out of ring, and the ring is half a second.

## 13. What is tested, and where

**On a PC, from files:** the ladder and the strips against synthetic tones (flatness, the folds
through the step of four to three, the notches' depth); the detector, the direction and the CFD on
the recordings of `design/noise.py`, where the program has to give the script's numbers, and against
synthetic damped-sine sferics in recorded noise — the edge time on the whole band within 0.3 µs at
20 dB SNR, no time-walk over 60 dB of amplitude; the backward-offset conversion at frame edges
including the borrow into the second; the classifier's rule set on a labelled set of recorded
events; the source tracker on a synthetic 100 Hz train (slotted), on a 300 Hz train (slotted) and on
a **33 Hz train, which must NOT be slotted and must come out as UFO**, on a train of 1.4 times the
noise, found within ten seconds, and on a near storm's bursts, which must give no source; the
emission rules — priority under 1024 events/s, the quarter-second states, the drop of an over-old
record; a lost byte found and its place told; the cells; the exchange with bad and late blocks.

**On the bench, against `HARDWARE.md`:** `CLKIN` at 2²⁵ ± 0 on a counter and `CLK_CNT` within 64
counts a second apart; the three lanes told apart by the full-scale test; no line of the board's
converters more than 3 dB out of the floor; a strike simulator's edge timed to ±1 tick against a
reference capture; the crosstalk calibration reproducing a known matrix; one field read alike in
both positions of `GAIN`, and the relays found where they were left after a power-off; the rods'
floor with the module off, idle and loaded; the port for 24 h with every mark at its place while the
memory is kept busy; the module's supply cut at a random moment a hundred times and a frozen Linux,
the bus going on through both; 24 h at 128 Hz with zero fillers.
