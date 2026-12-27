<div align="center">

# Pip: the firmware, described

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Pip](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

> **This document is the deliverable, not a description of code.** It says everything the unit's
> firmware does, in the order it does it, with the numbers it uses — enough to write the build from,
> and enough to test the build against. What the unit *is*: [`README.md`](README.md); the band, the
> transmitters and the gating: [`CARRIERS.md`](CARRIERS.md); the board — Tesla's, identical:
> [`../HARDWARE.md`](../HARDWARE.md); the STM32H523's program, the converter's start, the ring and
> the ladder, which are Tesla's: [`../FIRMWARE.md`](../FIRMWARE.md); Kronos's side of the second
> socket — the source rank, the handover, the heartbeat:
> [`../../kronos/FIRMWARE.md`](../../kronos/FIRMWARE.md) §4; the frames, the opcodes and the node
> contract: [`../../core/PROTOCOL.md`](../../core/PROTOCOL.md). Where this document and one of those
> differ, that one wins and this one is corrected.

## 1. What the firmware is

**Tesla's board, another program in its module, two sockets.** Pip is a NodBus unit of **type 12**
on `NB IN` — it enrols, takes the station's clock, and ships the levels of the VLF and LF carriers
it tracks as carrier records, eight to a frame: the **SID channel**, the D-region rung of the
station's ionosphere ladder (Marconi carries the E and F regions, Sputnik the TEC). On the same
carriers it decodes the time — the time-code stations' minute frames, eLoran's pulse groups — and on
**`TIME OUT`**, where a Kronos is on the other end, it presents itself as a GNSS receiver: **PPS on
the wire, NMEA on the UART**. The two jobs are one signal path: a carrier whose level is a science
product is the same carrier whose phase is the time.

**It learns while the station stands on GNSS, and places the second all the time.** The unit's grid
is the station's clock, which Kronos holds to GNSS while it has one. In that state Pip measures
every carrier's phase against a GNSS-true grid and learns the path — the offset per carrier, its
daily shape. The second on `TIME OUT` always stands where the carriers and the learned paths put it.
When Kronos loses GNSS it disciplines to that edge, and Pip stops learning. Pip has no oscillator of
its own to learn: its grid is the wire.

| the firmware does | on | how often |
|---|---|---|
| streams the three rods | the module's FlexBUS, as Tesla | 1.398 MSPS, always |
| scans the band, tracks the carriers | the module, the 2¹⁸ stage, flat to 110 kHz | a spectrum a second, looked at by the median of sixty; each carrier's level and phase once a second |
| ships carrier records | the module makes them, the H523 sends them, one TIM2 compare a round | once a second a level and a phase of each carrier, and the floor: seventeen records with eight carriers |
| decodes the time | the module, the tracked carriers | a minute frame per time-code station; eLoran's GRI continuously |
| places PPS, sends NMEA | the H523, by what the module reckoned: TIM2 CH1 (PA15) · USART6 on `TIME OUT` | once a second, while `TIME OUT` is served |
| watches `TIME OUT` | the H523: `ID_T`, Kronos's heartbeat | at boot and every second |

**The H523's program is Tesla's**, the same file: by the board's TYPE it takes one NOD, Pip's
registers and the care of `TIME OUT` (`../FIRMWARE.md` §1). What is Pip's own runs in the module.

## 2. Boot

Both of Tesla's tables (`../FIRMWARE.md` §2) are Pip's: the converter found and configured, the
clock validated and not taken until `BUSCFG`, the marks, the thermometers, the module. What differs:

| # | step | what happens | if it fails |
|---|---|---|---|
| the H523's 2 | the stored values | besides Tesla's: the carrier list, the transmitter table's site subset, the learned path offsets, the position (§11) | a set that fails its check is no set: the node boots as fresh, the learning empty |
| the H523's 4 | the boards | `ID_T` at 1.00 is **no `TIME OUT`**: the unit is SID-only and the next row is skipped. **0.40, 0.50 or 0.55 — a communication board with a channel B — arms `TIME OUT`**; any other window is a board `TIME OUT` does not take | 0.00 is a shorted pin, reported; a ratio in no window, or a board `TIME OUT` does not take, is *unknown board*; `TIME OUT` is not armed either way |
| after it | `TIME OUT` | USART6 at 115 200 8N1 listening, `DE_T` (PE5) low, the PPS compare off; the unit waits for Kronos's heartbeat `$PNIC,HELLO*hh` (§8). Heard within **30 s**: `TIME OUT` is **served** — `DE_T` high, the PPS compare armed, NMEA from the next second the module has a sentence for. Not heard: `TIME OUT` is **timed out** — everything on it stays off, `HEALTH` *`TIME OUT` unanswered*, `FAULT` up, and the unit runs SID-only; a heartbeat arriving later serves it | — |
| the H523's 8 | enrol | §4, type 12, `GET slots` 1 | — |
| the module's 6 | running | the carriers of the kept list are tracked at once, the first scan after a minute | — |

**The boot log.** The unit keeps NIC-SDK's boot log (`BOOTLOG.md` there): a record of 64 B a start,
the last 64 starts kept through power-off, its steps Tesla's with the rows above. **Open, until the
station's units are settled:** where it lies in the flash and how it is read out, which the node's
contract (`../../core/PROTOCOL.md` §7) will carry.

**Nothing on `TIME OUT` can hang the unit.** The socket is served only by the heartbeat and dropped
by its absence; the NodBus side never waits for it.

## 3. The states

The NOD state machine of Tesla's §3 — `RC` → `ENROLLED` → `LOCKED` (the converter set up, nothing
sent) → `RUNNING` · `ENDED` · the clock-loss fault — with one state beside it for the socket:

```
   TIME OUT:  ABSENT (ID_T 1.00) · ARMED (a board, no heartbeat yet) · SERVED (heartbeat within 30 s) · TIMED OUT (30 s without one)
```

`SERVED` → `TIMED OUT` on 30 s without a heartbeat: `DE_T` low, the PPS compare off, NMEA stopped,
`HEALTH`, `FAULT` up. `TIMED OUT` → `SERVED` on the next heartbeat. The NodBus states run
regardless; on an `END` the trackers stop and the PPS with them, the sentence says `V` (§8), and the
socket goes with the feed.

## 4. The bus — the unit's side

The node contract as Tesla's (`../FIRMWARE.md` §4), with one NOD: `DISCOVER` at 38 400 with the tag,
`ASSIGN_ADDR`, `GET slots` **1**, `BUSCFG`, `SYNC` setting the grid `ROUTE` early, the marks and the
converter started on it, the slot, the echo, the gaps, ranging and the rejoin. Pip's own `TIME OUT`
is ranged by Kronos: `$PNIC,RANGE` on USART6 arms TIM3 on PC6/PC7 for 500 ms in one-pulse mode, the
return at 256 ticks of 2²⁷ (`../../kronos/FIRMWARE.md` §7).

## 5. Time on the node

**The grid is the wire.** Every sample has its place in bit-clocks from the marks, and the marks
stand on the grid `SYNC` set (`../FIRMWARE.md` §5); a carrier's phase is measured against that
place. While Kronos is `LOCKED` on GNSS the grid is true to the station's ±1 µs, and a carrier's
phase against it is the path's phase plus nothing. Without GNSS the grid drifts at the TCXO's rate,
and the same measurement is the grid's error against the carrier — which is exactly what Pip hands
back as PPS. **`LOCKED` alone does not say which it is:** Kronos is locked on Pip's own second too.
So the head writes both bytes of Kronos's `0x04` into `QUALITY` (§9), the state and the source, and
Pip learns only under `LOCKED` with the source 1, GNSS.

**The second on `TIME OUT` is a compare on TIM2 CH1 (PA15)**, one rising edge a second, 100 ms wide,
its position computed by §7 and handed over a second ahead — never a GPIO write.

## 6. The carriers — the SID channel

**The band scan** runs on the 2¹⁸ stage of Tesla's ladder, flat to 110 kHz, where eLoran ends
(`../DETECTION.md`): once a second a transform of 4096 points over 15.6 ms, in bins of 64 Hz, and
for each bin **the median of the last sixty**. A line is held against the floor round it, the median
of 25 bins on either side. A transmitter of the site's table (§7) goes onto the carrier list as soon
as it stands **6 dB** over that; a line the table does not know has to stand **20 dB** over it for
**1 h** at a frequency stable to ±1 bin. The list holds **eight**, the table's first; one not heard
for a day leaves it. A candidate on `2f` or `3f` of a listed carrier is rejected as a product.

**Each carrier is brought down to 1024 samples a second** round its exact frequency, the table's:
77 500 and 68 500 Hz are no multiple of the record's 8 Hz, which only names the carrier. A line
outside the table is first measured to 1 Hz by one second's transform round its bin; one whose
strongest 3 Hz hold under a half of the power within ±130 Hz is keyed, and is measured as a naval
one is. From there its level and its phase go by what the transmitter does to it (`CARRIERS.md`,
*The band*):

| the carrier | its level, once a second | its phase against the grid |
|---|---|---|
| **a time station** | the mean over the part of the second its code leaves at full power: DCF77 the last 0.8 s, MSF the last 0.5, WWVB the last 0.2, JJY the first 0.2; RBU and BPC the whole | a loop of **1 Hz**; **WWVB's at twice its phase**, because it turns its carrier by 180° with its bits (NIST, since 2012), which would throw the loop: doubled, the turn is a whole one and drops out, and the phase is known to half a turn |
| **a naval one**, MSK of 200 baud | the power over the ±130 Hz it fills, less what the same width beside it holds | a quarter of the sum of the phases of the squared signal's two lines, at −100 and +100 Hz, each over the second; known to a quarter of a turn, and sent while both stand 8 times over the rest beside them |
| **any other** — eLoran's, a line out of no table | the mean over the whole second | a loop of 1 Hz |

The level is a 14-bit log in 2⁻⁶ dB, absolute, on the station's one dB scale, corrected by the
rod's µ(T) curve as Tesla's amplitudes are.

**The trackers coast across impulses.** An envelope detector on the 5–50 kHz product of the 2¹⁷
stage, Tesla's without the evening and without its emission, arms on a needle above **6 × the
background**, the carriers' input mutes until it is under 1.5 × and the loops carry on across the
hole (`CARRIERS.md`, *The noise floor is impulsive*). **A stroke that clips the chain arms it as
well** — the detector needs to know that something is far above the background, not how far — **and
then the mute runs until the chain has recovered** — the recovery time measured on the bench
(`../HARDWARE.md` §0.4).

**A periodic source is blanked by prediction, not by detection.** Tesla's count over the mains cycle
(`../FIRMWARE.md` §7) runs on what the same envelope has over 4 × and gives the cycle's length and
the parts of it a source fires in. Once they hold for a few seconds the gate is **scheduled** on the
next firing instead of armed by it: the mute opens before the front arrives, so nothing leaks past
the detector's own latency. The reactive path keeps running underneath for everything aperiodic, and
the scheduled gate is dropped when the count no longer finds the source. **This matters because an
arc goes on all day:** what leaks past a late gate comes a hundred times a second and more, a floor
under every carrier (`CARRIERS.md`, *An arc is the opposite case*).

**Blanking costs neither level nor phase.** The gate is real and non-negative, so a gated carrier is
scaled by the gate's mean, and its sidebands land a whole comb spacing off, outside a 1 Hz bin. The
program made the gate, so it takes every mean over the samples let through.

**The gated fraction rides the header.** A second in which the blanker muted more than **a tenth of
the time** — twice what a night full of strokes takes — carries **`status` 6 CLIPPED** on that frame
where the chain railed, and **`status` 7 DISTURBED** where it did not (`../../core/PROTOCOL.md` §1)
— the unit reports that its input was not the signal and never reports what the source was
(`../../core/README.md`, *The second load-bearing principle*). It exists because **a storm and a SID
both move a level**: what slips past the gate adds to the carrier, and without the flag a
thunderstorm overhead could be read as a solar flare, which is the whole quantity.

**Records.** One carrier record per carrier per second — word A the frequency in steps of **8 Hz**
(2¹⁹ Hz / 2¹⁶, as on Tesla; a record is read in the context of its host type), word B the level,
type 2 — and the floor record at frequency 0 once a second, Tesla's (`../FIRMWARE.md` §7): the noise
between 5 and 50 kHz, here out of the scan's median. **And one phase record per carrier per second**
— word A the frequency as in its level record, word B the phase against the grid at the second's
edge in 2⁻¹⁴ of a turn (0.022°; 3 ns at 20 kHz), type 3, read in Pip's context, where no impulsive
record is emitted. An atomic carrier read against the GNSS-held grid moves only with its path, so
the phase is the reflection height and its waves where the level is the absorption; the server
unwraps it, WWVB's by half a turn and a naval transmitter's by a quarter. Up to eight records fill a
frame; eight carriers, their phases and the floor are seventeen records a second, three frames, and
the other 125 are zeros. The record's shape and its dB scale are Tesla's (`../BUS.md`).

**The crosstalk matrix and the µ(T) curves are Tesla's**, measured and written the same way
(`../FIRMWARE.md` §6, §8).

## 7. The time — decoding, the path, the second

**Which transmitters.** The program carries the table of `CARRIERS.md`: for each, its frequency, its
coordinates, its modulation — DCF77's AM/PM minute frame, MSF's, WWVB's, JJY's, BPC's, RBU's;
eLoran's GRI, coding delays and phase codes per chain — and the naval transmitters' frequencies, for
the SID channel alone. The **site subset** is what the scan finds on the listed frequencies; the
head may pin or exclude a transmitter by `SET`.

**The date and the second — from a time-code station.** The carrier's envelope, off its 1024 samples
a second by ten, 9.8 ms, is sliced against the station's format: DCF77's 100/200 ms reductions,
MSF's, WWVB's pulse-width code, JJY's, BPC's four-bit symbols; the missing 59th mark names the
minute's start; the frame is decoded with its parity and taken only when **two consecutive minutes
agree**. That gives the calendar and the minute; the second is counted from the minute mark. **The
mark is good to about a millisecond and a period of the carrier lasts 10 to 25 µs:** which of them
the second falls on, GNSS says once, and the count holds while the carriers are tracked. A station
that has never had GNSS has the second to a millisecond and the rate in full. eLoran names its own
period and gives no date (`CARRIERS.md`): a station with eLoran alone recovers the second's phase
and holds the date it last had.

**The path.** For each transmitter the great-circle distance from `POSITION` — written by the head,
from the station's own GNSS or typed once — divided by the groundwave velocity, **3.33 µs per km**,
is the nominal delay; it is subtracted from the received second mark, and so is the chain's own
latency **`LAT`** — the converter's 2.71 µs at sinc4, OSR 12 (the sinc4's group delay, the datapath
pipeline and the input buffers, from its datasheet, `../FIRMWARE.md` §5), plus the front end's group
delay at the carrier's frequency from the computed chain in `../HARDWARE.md` §2, a constant per
carrier held in the program, no bench (`../../core/PROTOCOL.md` §7). What the nominal misses —
ground conductivity, the skywave's share — is what the learning holds.

**Learning, while the station stands on GNSS** (`QUALITY`, §5). For every time carrier, every
second, the phase against the grid minus the nominal delay is the path residual; it is averaged over
**15 min** and stored per hour of day, **24 × int16** per carrier in 2⁻²⁰ s, and its long-term mean.
The daily shape is the ionosphere's day/night move, repeatable; the mean is the conductivity term
geometry cannot predict. Both go to the H523's cells once a day (§11).

**Placing the second, always.** For every time carrier the residual is measured as before and the
learned value for this hour subtracted; what remains is the **grid's error against that carrier**.
The carriers vote: the median of the usable ones, and from three up a carrier more than **3 × the
spread** from it dropped as a dissenter and counted; two give their mean, one is taken as it comes.
The PPS compare is moved to the grid instant that the median names as the true second — by **slew,
1 µs per second at most**, never a step while any consumer counts on it; the first placement after a
boot is the one step. So the edge Kronos captures is the station's error against the caesium
carriers. While Kronos stands on GNSS it keeps the mean of it as Pip's own bias (`PIP_OFFSET`,
`../../kronos/FIRMWARE.md` §4); without GNSS its loop takes it out.

**What the second is worth** is said on `TIME OUT`, not hidden: near a transmitter the residual is
constant and the second is inside the microsecond; far from it the skywave breathes and the
tens of µs of wander are the truth of the path. `$PNIC` carries the spread.

## 8. `TIME OUT` — Kronos's socket

**Served only under the heartbeat.** Kronos sends `$PNIC,HELLO*hh` on both its sockets every
**second** (`../../kronos/FIRMWARE.md` §4); **30 s** without one drops the socket as §3 says. A
socket at `ID_T` 1.00 is never armed and never waited for.

**Out, every second, while served:**

| what | content |
|---|---|
| PPS | the rising edge on `PPS_T`, placed by §7; 100 ms wide |
| `$GPRMC` | the decoded UTC time and date, status `A` once it has the date (§7) and while a time carrier is tracked, `V` otherwise; the position from `POSITION` |
| `$GPGGA` | fix quality 1 while status is `A` and the vote's spread within 100 µs, 0 otherwise; satellites used = the carriers in the vote; HDOP = the vote's spread in µs ÷ 10 |
| `$PNIC,…*hh` | per carrier: the transmitter's id, the level in 2⁻⁶ dB, the residual in 2⁻²⁰ s, in the vote or dropped; then the hours since it last learned, and the spread |

**In:** `$PNIC,HELLO`, `$PNIC,RANGE` (§4). Nothing else on the UART is parsed.

**Who does what.** The module reckons the second a second ahead and hands over its place in ticks,
its spread and the sentences in the exchange of each round (`../FIRMWARE.md` §7, *One exchange a
round*); the H523 sets the compare and sends the text. **A module that has gone quiet is said, not
covered up:** with no new second from it the PPS stops, `$GPRMC` goes out with `V`, and the
heartbeat keeps the socket.

The socket always carries a communication board — Pip is never in the box. Each end's own socket
sets channel B: **`TIME OUT`'s `B_DIR` is tied to 3.3 V on Pip's side**, so the board there drives
the PPS outward, and Kronos's socket ties its `B_DIR` to ground and receives it
(`../../galvani/README.md`, *The reversed channel*). `LINE_EN` is 10 kΩ to 3.3 V on `TIME OUT` and
follows no pin: the line side is up before the first heartbeat, which is what lets the heartbeat
arrive. **Pip never takes a clock off `TIME OUT`** — its clock is `NB IN`'s, off the spur, on
`OSC_IN`.

## 9. The control plane

The house table of every unit (`../FIRMWARE.md` §8), with these registers:

| register | r/w | what |
|---|---|---|
| `0x0002 STATUS` | r | the node state, the clock state, the module's state, the `TIME OUT` state (§3), the converter's `CLK_CNT`, the ranging width |
| `0x0010 CARRIERS` | r/w | the carrier list, 8 × uint16 frequency in 8 Hz steps — the name of the carrier; the exact frequency is the table's or the measured one (§6) —, `kind` 5; a scan's promotions written on the head's `SET`, or on their own when `SWEEP` bit 1 is set |
| `0x0011 SWEEP` | r/w | bit 0 the scan on (default 1) · bit 1 promotions take effect without the head (default 1) |
| `0x0012 SOURCES` | r/w | per transmitter of the table: 0 auto · 1 pinned · 2 excluded |
| `0x0013 POSITION` | r/w | latitude, longitude in 10⁻⁷ °, int32 each; the head writes it at every enrolment and rejoin |
| `0x0014 QUALITY` | w | both bytes of Kronos's `0x04`, the quality and the source; the head writes them at every enrolment and rejoin and on every change, and until then nothing is learned |
| `0x0015 LEARN` | r | per carrier: the mean residual, the 24 hourly values, the age of the learning, `kind` 5 |
| `0x0016 TIME` | r | the decoded UTC, its source, the minute's agreement count, the vote's members and spread |
| `0x0017 XTALK` · `0x001C GAIN` · `0x0020 CALIBRATE` | r/w · r/w · w | as Tesla's |
| `0x0021 RANGE` | w | the `NB IN` turnaround, the value the width |
| `0x0023 SELFTEST` · `0x0024 MODULE` | w · r/w | as Tesla's |
| `0x0038 REPORT` · `0x003A HEALTH` | r | as Tesla's — the `REPORT` frame, `kind` 6, with `NTC_PCB` as its thermometer; the `HEALTH` frame, `kind` 8, with `TIME OUT`'s state among the counters |
| `0x0039 FLOOR` | r | as Tesla's |
| `0xFF00`–`0xFF10` | r | `VERSION` · `IDENT` · `TAG` · `slots` 1 · `HEALTH` (echo/CRC misses, resends, clock losses, IWDG resets, converter faults, lost bytes, late and bad blocks, the module's restarts; carriers promoted and dropped, dissenters, minutes decoded and rejected, heartbeats missed, `TIME OUT` drops) · `SENSORS` (as Tesla's, plus bit 9 `TIME OUT` served) · `ID` (the three codes) |
| `0xFF0A VIN_WINDOW` · `0xFF0B REPORT_INTERVAL` | r/w | the house registers — the supply window, and seconds between `REPORT` frames, default 60 |
| `0xFF11 ROUTE` | r/w | the run's delay in ticks of 2²⁷, signed, ranged and written by the card, persisted (`../../core/PROTOCOL.md` §7) |
| `0xFF12 SKEW` | r | the board's own delays in the unit's ticks, an image constant (`../../core/PROTOCOL.md` §7) |
| `0xFF13 DELAY` | r/w | the frames the unit holds before it sends — written by its parent at floor-up, 32 on a Bifrost port, and persisted; never below 8, the image's floor; the buffer is 192 frames deep whatever it says, and `RESEND` is answered from it (`../../core/PROTOCOL.md` §7) |

`HARD_RESET`: the NUMBER to 15, the carrier list and the learning cleared, `SOURCES` to auto, `GAIN`
to 0; the µ(T) curves and the crosstalk matrix kept. **Up the link unasked:** `ACK` after a critical
command and the `REPORT` frame once a minute — nothing else. `ERROR` only answers a command that
failed; a fault is the header's `FAULT` flag, and its detail waits in `HEALTH` for the head's `GET
HEALTH` (`../../core/PROTOCOL.md` §1, §5, §7). The entries: the converter, the rods, the module,
`TIME OUT`.

## 10. Faults

| trigger | action | reported |
|---|---|---|
| no heartbeat on `TIME OUT` for 30 s | the socket dropped (§3) | `HEALTH` *`TIME OUT` unanswered*, `FAULT` up |
| no time carrier tracked | `$GPRMC` status `V`; with no carrier at all the unit ships the floor only | after 10 min `HEALTH` DEGRADED *no carriers* |
| the vote's spread over 100 µs | `$GPGGA` quality 0; the PPS still placed | `HEALTH`, `$PNIC` |
| two consecutive minutes disagree | the decode discarded; the last date held | `HEALTH` |
| the module's faults, the converter's, the CSS, the ring | as Tesla's §10; on `TIME OUT` as §8 | as Tesla's |

## 11. Persistence

The H523's cells: the TYPE from the bench · the set at enrolment · `ROUTE`, `DELAY`, `CARRIERS`,
`SWEEP`, `SOURCES`, `POSITION`, `GAIN` on `SET` · the learning — per carrier the mean and the 24
hourly residuals, 400 B with eight — once a day while it learns · the crosstalk matrix and the µ(T)
curves as Tesla's, kept by `HARD_RESET`. The learning comes over in the free part of the round's
block, behind Pip's one payload, and goes back to the module at its start. No time is stored: a boot
decodes the date again.

## 12. The two processors' budget

The H523's is Tesla's (`../FIRMWARE.md` §12), with one NOD and with USART6 and TIM3 on `TIME OUT`,
TIM2 CH1 the PPS compare. In the module:

| on the RK3506J, three cores at 1.2 GHz | of one core |
|---|--:|
| the lanes' bits put together into words, the crosstalk matrix | 10 % |
| the ladder with its step of four to three | 28–30 % |
| eight carriers brought down, their levels and phases | 11 % |
| the count over the mains cycle, for the gate | 3 % |
| the scan, the decoders, the blanker, Linux and the port | 19–43 % |
| **together, of the three cores' 300 %** | **72–96 %** |

Reckoned as Tesla's are and not measured. The strips are not cut and no classifier runs. **No
interrupt sits in a timing path**: a carrier's phase is counted from the marks, the PPS is a
compare.

## 13. What is tested, and where

**On a PC, with the pins replaced by callbacks:** the scan and the promotion against a synthetic
band; the level and the phase against a synthetic DCF77 with a stepped path delay and a burst of
impulses across it, the level not moving with the code's bits; the same against a synthetic naval
transmitter, and against the four in the recordings of `../design/noise.py`, where the program has
to give the script's levels and phases; the DCF77, MSF, WWVB and JJY decoders against recorded
minute frames including a parity failure; eLoran's GRI correlation and the third-zero-crossing pick
on a synthetic chain; the path delay from four test positions; the learning's hourly table, and
nothing learned while Kronos stands on Pip; the vote with one dissenter; the slew and the one step;
the NMEA sentences and the heartbeat's 30 s; the register map; the cells.

**On the bench:** the unit at a site that hears DCF77 — the PPS within ±1 µs of GNSS on a counter
over a day after a day of learning; the same with GNSS pulled from Kronos, the station's second held
inside the path's wander for 24 h; with nothing on `TIME OUT`, `DE_T` low for 24 h; a Kronos plugged
in after boot served within 2 s of its first heartbeat; `TIME OUT` dropped 30 s after Kronos's cable
is pulled, the NodBus frames unbroken through it, and served again within 2 s of the first heartbeat
once it is back; the module's supply cut while `TIME OUT` is served, the PPS gone and the sentence
at `V` within a second; eight carrier records, their phases and the floor a second on the spur for
24 h with zero fillers.
