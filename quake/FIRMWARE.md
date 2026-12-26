<div align="center">

# Quake: the firmware, described

**The firmware: boot, states, the bus, time, registers and faults.**

↑ [Quake](README.md) · [NIC-Heimdall](../README.md)

</div>

---

## 1. What the firmware is

**One image for both boards, whatever is populated on them.** It probes the SPI buses and the I²C at
boot, keeps what answers, and runs the same acquisition, the same packing and the same bus contract
on the strip and on the plate (`HARDWARE.md`, *The two boards*). No configuration switch, no
recompilation, no jumper.

**The node is dumb on purpose.** It owns no wall clock, no storage, no policy. What it does is
bounded and small: it locks to the wire clock, samples its sensors on that clock, brings the fast
ones down to 128 a second, levels the motion through one matrix, packs 32 B, and fires one frame per
period in its slot. Its arithmetic is two low-pass filters, one 3×3 matrix multiply a sample and one
mean a minute, the still zero (§7). The trigger's assessment, the recording rule and the compression
are the head's; the temperature correction and the joining of the accelerometers and the geophones
are the server's.

| | |
|---|---|
| bus | NodBus, type **5**, one slot; 40 B DATA at 128 frames/s, 12 B CONTROL in the gaps, `SUB` 0 |
| clock | the spur's 2²² on `OSC_IN`, PLL to 2²⁷; every sensor clock a division of it |
| sensors | both boards: ADXL355 (SPI1) · SCH16T-K01 (SPI2) · TMP117/STS35 (I3C1 in I²C legacy, option). The strip: RM3100 (SPI3) and an NTC between its coils (ADC), option. The plate: three geophones on an ADS127L14 (SPI3 its registers, SPI4 its samples) |
| payload | 32 B, fixed, one map a board (`BUS.md`), zeros where a sensor is absent; the trigger and the supply are the header's flags |
| report frame | `kind` 6, once a `REPORT_INTERVAL` (60 s), in the fourth frame-time of its own block behind the data: `VBUS` · `CURRENT` raw, 0 on the strip, which has no meter · the TMP117 · the coil NTC, int16 in 0.01 °C, positions 1–3 zeros; a reply owed goes first. `GET HEALTH` answers a `kind` 8 frame — the die temperatures, the sensors' verdicts, the error counters (`BUS.md`) |
| rates | the ADXL355 at 128 Hz, phase-locked; the SCH16T read 1024 times a second on the node's pulse and brought down 8:1; the geophones 8192 a second, 64:1; the RM3100 polled at 32 Hz and interpolated onto the grid as Gauss's is; the still zero once in 64 s; the supply and the board's temperatures in the `REPORT` frame once a minute, the dies' on `GET HEALTH` |
| load | under 5 % of the M33 at 2²⁷: the SCH16T's seven answers 1024 times a second, ~230 000 products a second in the two filters, one matrix per axis set, one CRC, one DMA transmit per period |

## 2. Boot

| # | step | what happens | if it fails |
|---|---|---|---|
| 1 | reset | every `CS` high, `DE` low, `START_ADC` and `RST_ADC` low; IWDG started at **1 s** and fed from the main loop only | — |
| 2 | RC | HSI; the flash cells read (§11): the persisted set (NUMBER, slot, `BUSCFG`), the levelling matrix, the geophones' matrix and poles, the settings, the present-mask; the two tags computed — CRC-16-CCITT over the whole 96-bit UID, as it is and turned (§4) | a set that fails its check is no set: the node boots as fresh |
| 3 | probe | 250 ms after the reset, the SCH16T's turn-on time. SPI1: ADXL355 `DEVID_AD` = 0xAD, `PARTID` = 0xED · SPI2: SCH16T `ASIC_ID` = 0x21, `COMP_ID` = 0x23, the K01 · SPI3, `CS_ADC`, `RST_ADC` raised before it: ADS127L14 `DEV_ID` = 0x04, answered off its own oscillator, its state after a reset · SPI3, `CS_RM`: RM3100 `REVID` = 0x22 · I3C1 in I²C legacy: TMP117 at 0x48, `DEVICE_ID` = 0x117, or the STS35 at 0x4A · the coil NTC: a divider reading off the rails. What answers is present; what does not is absent and skipped for the whole run | **a present-mask that differs from the persisted one forces a fresh enrolment** — population is identity; the node stays on 38 400 and waits for a sweep |
| 4 | seismic source | ADXL355 present → it is the seismic and the levelling source; absent → the SCH16T's accelerometer is both | neither present: the node enrols and streams the slow sensors alone, `HEALTH`, `FAULT` up says why |
| 5 | configure | every sensor written from scratch — no sensor keeps NV state (§6): ADXL355 its range, `DRDY`→`INT1`, external clock and sync; SCH16T reset on `EXTRESN`, its filters, its outputs on, its status read clean and its start-up closed; ADS127L14 its `STATUS` cleared, the filter, the buffers, the port; RM3100 its cycle counts and continuous-measurement off; TMP117 continuous, 1 s | a sensor that does not take its configuration (read-back mismatch) is reset once and then marked `NO_RESPONSE` |
| 6 | which board, its rails and IDs | `STRIP` (PE3) low is the strip: no `ID` is read and no `INA237` polled, `SKEW` is 0. High is the plate: ADC1 reads `ID_D` and `ID_P` once, ratiometric, 16× oversampled — the communication board and the power board on its sockets — and the power board's `INA237` is set: `ADCRANGE` 1, `APOL` 1, 4.12 ms × 128 averages (`../galvani/HARDWARE.md`, *Feed telemetry*). `PGOOD` (PD14) is read, on the plate `PGOOD_A` (PD15) too | a ratio in no window is *unknown board*; that, a low `PGOOD` or a silent `INA237`: `HEALTH`, `FAULT` up; the node runs anyway — the boards are the port's business |
| 7 | the clock | the arriving `CLK` on `OSC_IN` validated — N clean periods at 2²² against the HSI — but **not taken**: a fresh node stays on RC at 38 400 until `BUSCFG`; a node with a persisted set locks HSE and listens on its persisted rung (§4) | no clock: RC, silent, waiting |
| 8 | the sensor clocks | TIM1 (`EXT_CLK` 2²⁰), TIM3 (`SYNC` 128 Hz), TIM15 (`SYNC_SCH` 1024 Hz) and TIM8 (`CLKIN` 2²⁴) are started **only once HSE is locked** — a sensor clocked off the HSI would latch a phase that is ±1 % off the grid and keep it. The converter then takes `CLKIN` for its own oscillator, `CLK_SEL` 1, hears no `START` for 150 µs after it, has the checksum of its settings written and switched on (§6), and gets its `START` (§5) | — |

**The boot log.** The unit keeps NIC-SDK's boot log (`BOOTLOG.md` there): a record of 64 B a start,
the last 64 starts kept through power-off, the steps of this table its steps. **Open, until the
station's units are settled:** where it lies in the flash and how it is read out, which the node's
contract (`../core/PROTOCOL.md` §7) will carry.

The 30-minute thermal settling is not the node's: it streams from `SYNC`, and whoever reads the
archive counts the 30 minutes from its first frame after the start (`../core/PROTOCOL.md` §4).

## 3. The states

```
   RESET ──▶ RC (38 400, silent) ──▶ ENROLLED ──▶ LOCKED (HSE on the wire) ──▶ RUNNING
                 ▲    │                 ▲                 │                       │
                 │    └─ DISCOVER heard ┘                 └─ SYNC ────────────────┘
                 │                                                   │
                 │◀── clock lost (CSS) ─────────────────────────────┤
                 │◀── IWDG reset ───────────────────────────────────┤
                 └── ENDED (END: the parts stop, the buffer is flushed and answered; then the
                            clock and the feed go)
```

`RC` — the HSI, the USART at 38 400, transmitting nothing; a DATA frame does not exist off the clock
(the mute rule). `ENROLLED` — the node has answered `DISCOVER` and taken `ASSIGN_ADDR`; it holds a
NUMBER and a slot and is still at 38 400. `LOCKED` — `BUSCFG` received, HSE switched onto the wire,
the sensor clocks started, the USART still at 38 400 for `SYNC`; no frame has left. `RUNNING` —
`SYNC` loaded the index and put the USART on the rung, the sensors are phase-locked, the node fires
every period. `ENDED` — on `END`: the sensors go to standby, the ring is flushed and answered, the
clock stays and the node listens for as long as it lasts. **Clock lost** is a fault, not a state:
the CSS raises an NMI, the node drops to the HSI, mutes, stops the sensor clocks, and comes back
through the rejoin (§4).

## 4. The bus — the unit's side

**The enrolment.** A `DISCOVER` broadcast at 38 400 is answered once by a node not in a running
round: the CONTROL frame `tag.0 · tag.1 · TYPE|NUM · 0 · DISCOVER · 0 · 0 · 0 · tag2.0 · tag2.1 ·
CRC`, the second tag the CRC-16 over the UID turned left by six bytes, after **tag × 10 µs**, having
listened first on `RXD_ECHO` — an edge seen while waiting restarts the wait; a bad CRC on its own
echo is a collision and the node waits a new delay, CRC-16 over the UID turned left by 1 + (attempt
− 1) mod 11 bytes (`../core/PROTOCOL.md` §2). `ASSIGN_ADDR` with both the node's tags, the first in
the time bytes and the second in the reserve, gives it its NUMBER (`arg0`) and slot (`arg1`); the
node writes both to the cells, answers `ACK` and keeps them. `GET slots` is answered **1** — a Quake
takes one slot. A `DISCOVER` heard at 38 400 wins over the clock: a node with a persisted set
answers with the name it holds and lets the sweep validate it.

**`BUSCFG`** arrives as three broadcasts — `NODE_COUNT`, `FRAME_RATE` (the code; 7 is 128 Hz),
`RUNG` (2²⁰ alone, 2²¹ chained). On the third the node validates the clock it has been hearing (N
clean periods at 2²²), switches HSE onto it, locks PLL1 to 2²⁷, starts the sensor clocks (§5), and
computes its deadline: **round start + (slot − 1) × width**, the width `4 × 40 B × 10 bits / rung` —
763 µs at 2²¹, 1.53 ms at 2²⁰. The set is written to the cells under one check. **The USART stays at
38 400**: `SYNC` still comes at it.

**`SYNC`**, the last frame at 38 400, fired by the card on a second's boundary: its start-bit edge
is captured on TIM2 CH2 (PB3) — no CPU in the path — and the node loads `unix.0` from its header and
`frame` = 0 at that capture **less `ROUTE`** — the origin is placed the written route early, in
ticks of 2²⁷, so the grid is the card's and not the delayed one (`../core/PROTOCOL.md` §7). With the
frame in, the USART moves to the rung. From that origin TIM2 counts the period, 2¹⁶ ticks of 2²³ =
2²⁰ ticks of 2²⁷ = 7.8125 ms, and `frame` increments on every period, `unix.0` on every 128th. **The
sensors' pulses are started from the same origin, each with its own offset** (§5), so that what a
sample describes falls exactly on a frame boundary.

**The slot.** A TIM2 compare fires the transmit: the frame is already assembled in the DMA buffer,
`DE` (PE2, a GPIO) goes up, the USART starts at the compare, `DE` drops on the USART's
transmission-complete after the last stop bit — so the driver's current into the termination flows
only while the node talks. The spur is point-to-point and full duplex: the node is the one talker on
its pair and waits on nobody. **The echo:** the node's own frame arrives on `RXD_ECHO` (USART3,
DMA); its CRC is checked when it ends; a miss counts `NIC_ERRC_BUS` in `HEALTH` and holds the frame
in the circular buffer for the `RESEND` the card will send.

**The gaps.** CONTROL frames addressed to the node arrive in its own block's third frame-time and
are answered in the fourth — `GET` under `GET`, `SET` with `ACK`, `RESEND frame · unix.0` with the
buffered frame from the 192-frame circular buffer, in the block's second frame-time, behind the
data: a repeat never takes a sample's place (`../core/blocks/nodbus.md`). A broadcast (0xFF) is
taken by every node. `TICK` is ignored by a running node.

**Ranging.** `SET` of the ranging register arms the turnaround for the next DATA frame's block; at
floor-up, where there is no DATA frame yet, it begins at once, the card firing 1 ms after the
command (`../bifrost/FIRMWARE.md` §4). The node switches PB6/PB7 from USART1 to TIM4, raises `DE`,
and TIM4 runs one-pulse mode — CH2's capture of the incoming edge starts the counter, CH1 raises the
return at `CCR` = **256 ticks** (1.91 µs, past the incoming pulse's tail and the driver's
turnaround) and drops it at `ARR` = `CCR` + the width the card asked for; CH2 captures both edges,
the first starts the counter and the second reads the incoming pulse's width, which goes up on `GET
STATUS`. Then the pins go back to the USART. No interrupt is in the path; the constant is 256 ticks
by construction.

**The rejoin.** After any reset the node reads three things: is the clock there, does it hold a set,
has it heard the phase. Clock and set → HSE locked, the USART on the persisted rung, listen; any
frame with a good CRC proves the rung, a second of nothing tries the other one. The phase comes from
the card's `TICK`, valid at its start-bit edge, which TIM2 CH2 captured. The node fires in the next
round with `status` 1 REJOINED on its first frame. **The sensors are phased anew** at that point —
the ADXL355 and the SCH16T by their pulse trains, the converter by its `START` — and until both
filters are full, 8 frames, the frames carry `status` 4 WARMUP. No clock → RC, silent, wait for a
sweep. Clock and no set → 38 400, silent, wait for a sweep.

**`END`.** The sensors at rest (ADXL355 `POWER_CTL` standby, the converter's `START` low, the SCH16T
no longer read, RM3100 idle), the ring flushed and the answer sent, the sensor clocks
kept running, the USART kept listening; the next CONTROL frame addressed to the node wakes it, the
sensors are reconfigured from scratch and re-phased on the next `SYNC`-equivalent — the node waits
for a `TICK` and restarts its sensor clocks at that edge. `END` takes no argument: what follows it
is the card's `PORT_CLK` 0 and then `PORT_PWR` 0, and the returning feed is a boot
(`../core/PROTOCOL.md` §7). No rail is switched (`../galvani/README.md`, *`ENABLE`, `LINE_EN` and
the three states*).

## 5. Time on the node

**One 32-bit timer, never reset.** TIM2 counts 2²⁷ from PLL1 and is read as differences.
Three things hang on it: CH2's capture of every start-bit edge on `RXD` (the phase source), a
compare that fires the transmit at the slot deadline, and a compare every 2²⁰ ticks that
advances `frame`. The sub-second position of a sample is `frame` — 7 bits — and nothing finer
rides the wire: the sample instants are on the grid by construction, because the sensors are
clocked off the same PLL.

**128 Hz**: six times the ~20 Hz seismic band, a quarter of the traffic of 500 Hz, and 2⁷, so the
sub-second index is a clean 7-bit field.

**The sensor clocks, all integer divisions of 2²⁷:**

| | timer | division | value | into |
|---|---|---|---|---|
| ADXL355 `EXT_CLK` | TIM1 CH1, PWM 50 % | ÷128 | **2²⁰ = 1.048576 MHz** | pin 13 `INT2` |
| ADXL355 `SYNC` | TIM3 CH4, prescaler 16, `ARR` 65535, `CCR` 33; the counter preloaded so the first pulse lands **35 389 prescaled ticks = 4.219 ms** after the origin | ÷2²⁰ | **128 Hz**, a 3.9 µs pulse, **0.54 frame after each frame boundary** | pin 14 `DRDY` |
| SCH16T `SYNC` | TIM15 CH1, prescaler 2, `ARR` 65535, `CCR` 8192; the counter preloaded so a pulse lands **38 483 prescaled ticks = 0.573 ms** after the origin | ÷2¹⁷ | **1024 Hz**, a 122 µs pulse | pin 20 `DRY_SYNC` |
| ADS127L14 `CLKIN`, plate | TIM8 CH1, `ARR` 7, PWM 50 % | ÷8 | **2²⁴ = 16.777216 MHz** | pin 16 |

**One frame carries one instant.** Every field of frame `N + 4` describes the start of frame `N`: a
fixed lag of four frames, Gauss's, and a constant the archive subtracts. Four is what the two
filters below need; the channels that come sooner wait in the ring. It costs nothing, because the
node holds its frames for `DELAY` anyway, never under 8 (§8).

**The ADXL355** runs in full external-clock mode (`EXT_SYNC` 01, `EXT_CLK` 1): its ODR tap ÷8192
lands on 2²⁰ / 8192 = **128 Hz exactly**, and the `SYNC` pulse pins each sample's phase to the frame
boundary; the 2.4 % above the part's nominal 1.024 MHz is inside its working tolerance — the part's
own internal clock is guaranteed across ~±2.6 %, and its whole grid scales with `EXT_CLK`. **Its
filter delays what a sample describes** by 1.54 ODR cycles (`LAT`, `../core/PROTOCOL.md` §7) — Table
10 of its datasheet (Rev. B), the 125 Hz row, in the external-sync mode without interpolation the
data "represents a sample point group delay earlier in time"; at our 128 Hz that is **12.03 ms**.
The delay is in cycles, so it does not move with the clock. With the `SYNC` train 0.54 frame after
the boundary, what the sample taken at a pulse describes is `boundary + 0.54 − 1.54` frames = **the
start of the previous frame, exactly on the grid**; the 0.005-cycle rounding of the table is 40 µs.

**The SCH16T has no clock input, and it is told when.** It runs on its own 23.6 kHz and interpolates
its outputs to sixteen times that, so they are never older than 3 µs, and one pulse on its `SYNC`
gives all six axes one instant. The node gives the pulse 1024 times a second and reads the six
straight after its edge. The chip's filter `LPF5` puts what it reads 1.5 ms (gyroscope) and 1.6 ms
(accelerometer) back, typical (Table 9 of its sheet), so the pulses stand 1.55 ms after the instants
they are for; the 0.05 ms left are 0.4° at 20 Hz. **Its own low filters are not used**: they leave
their delay open by 2–8 ms between typical and maximum, `LPF5` by 0.5–1 ms, and the rest is done by
the node's filter, whose delay is exact.

**The geophones' converter samples on `CLKIN`**: sinc4 at OSR 1024, 2²⁴ / 2048 = **8192 a second**.
`START` rises at an instant that puts the edges of `FSYNC` on the grid of 1/8192 s counted from the
frame boundary; EXTI11 times one `FSYNC` against TIM2, and `START` is given again if it missed by
more than 1 µs. The sinc4 takes two samples, 0.244 ms, the amplifier's `R_F` · `C_F` 0.365 ms:
**0.609 ms, five samples**, so the sample that comes five after the boundary describes the boundary.
That is the electronics alone: the coil's own response stays in and is the server's to take out
(`HARDWARE.md`, *The geophones*).

**Two filters from one formula bring both to 128 a second**: `h(t) = sinc(128 t) · I₀(6 √(1 −
(t/T)²)) / I₀(6)` inside `T` = 30/1024 s, its sum 1 — 59 taps at 1024 a second for the SCH16T's six
axes, 479 at 8192 for the three geophones, made by the image at boot. Flat to 30 Hz within 0.02 dB,
−6 dB at 64 Hz, −63 dB from 98 Hz up; what folds into the band under 20 Hz comes from above 108 Hz
and is 68 dB down. The filter is symmetric, so it delays every frequency alike, and it is centred on
the boundary it is for: the last sample it needs comes 3.82 frames after it, and that makes the lag
four.

**The strip's RM3100 is Gauss's channel and is read Gauss's way** (`../gauss/FIRMWARE.md` §4):
`POLL` on a TIM2 compare every 4th frame, **32 Hz**; `DRDY` on PD10 (EXTI10) timestamps TIM2 in its
handler — the handler's microseconds against a 6.8 ms conversion; the sample's instant is `DRDY`
less 3.41 ms — the middle axis's middle — the three axes as one instant; and the frame at grid
instant `g` carries the field at **`g − 4 frames`**, interpolated linearly between the two samples
that bracket it — the same fixed lag as Gauss and as the rest of this frame.

## 6. Acquisition — one period

Every period is the same sequence, driven by the sensors' pulses and one timer compare, with the
processor asleep in `WFI` between them.

```
   t = 0        the frame boundary; the sensors' phases from it are §5's
   8 times      TIM15 SYNC edge ─▶ SPI2: 7 × 48 bits, the six axes of the SCH16T, ~45 µs
   always       SPI4 DMA, circular: the geophones, 16 B a sample, 64 samples a period
   t = 4.2 ms   TIM3 SYNC edge ─▶ the ADXL355 samples
   t ≈ 4.3 ms   INT_ADXL (PB0, EXTI0) ─▶ SPI1 DMA: 9 B, X/Y/Z 20-bit
   after it     nq-detect on this sample ─▶ the ALARM flag; an axis at its range ─▶ status 6
   t ≈ 6.5 ms   both filters, centred three boundaries back ─▶ the levelling ─▶ pack ─▶ DMA buffer
   every 4th    strip, SPI3: the RM3100 — POLL written on the compare, DRDY (PD10) timestamped,
                9 B read; interpolated to g − 4 frames (§5)
   every 128th  plate, I2C1: the INA237's voltage and current ─▶ VIN, the SUPPLY flag outside the
                window; both, I3C1: the TMP117 (2 B) ─▶ the REPORT frame
   every 128th  the QC verdict ─▶ status 2 + FAULT, the detail in HEALTH
   every 8192nd the still zero (§7) ─▶ the payload
   at the slot  TIM2 compare ─▶ DE up ─▶ USART1 DMA, 40 B ─▶ DE down ─▶ the echo checked
```

**The SCH16T answers one frame late**: each 48-bit frame asks for one output and brings the one
asked for before it, so six axes take seven. SPI2 runs at 2²³ Hz, `CS` rises for at least 450 ns
between frames, and every answer's CRC-8 and status bits are checked.

**The sensors' configuration**, written at boot and after every wake, never trusted to survive:

| sensor | setting | value | why |
|---|---|---|---|
| ADXL355 | range | **±2 g** (`CFG` 0: ±2 / ±4 / ±8) | 3.9 µg per step under 22.5 µg/√Hz — noise-limited, not step-limited (`HARDWARE.md`) |
| | ODR / filter | ÷8192 tap, LPF ~32 Hz, no HPF | 128 Hz at 2²⁰ |
| | clock | `EXT_SYNC` 01, `EXT_CLK` 1; `DRDY` on `INT1`, `INT2` = clock in, `DRDY` pin = sync in | phase-locked to the grid (§5) |
| | mode | measurement; standby for a range write and on `END` | a range write needs standby — one or two samples perturbed, `status` 5 CHANGED |
| SCH16T | accelerometer | ±80 m/s², 20 bits, 0.3125 mm/s² a step | twice the strongest recorded ground acceleration; the ADXL355 owns everything under 2 g |
| | gyroscope | ±300 °/s, 20 bits, 0.625 mdps a step | |
| | outputs | the interpolated ones, read on `SYNC` | §5 |
| | filter | `LPF5` on all six — 235 Hz the gyroscope, 210 Hz the accelerometer | the delay is known best, and what folds from around 1024 Hz is small |
| | start | `EXTRESN` low for 2 ms, 250 ms, the filters, the sensors on, 250 ms, the status read, the start-up closed (`EOI`), the status read twice and clean | the order of PX4's open driver, `SCH16T.cpp` |
| ADS127L14, plate | clock | `CLK_SEL` 1, the high-speed mode | 2²⁴ lies over the mid-speed mode's 12.8 MHz and under this one's 25.6 |
| | filter | sinc4, OSR 1024 | 8192 a second |
| | inputs | 1×, `CHn_BUFP` and `CHn_BUFN` on, channel 3 powered down | a steady microampere on the amplifiers, whatever the signal |
| | reference | the low range, `REFP_BUF` on | 2.5 V; 3 µA a channel off the `REF3425` |
| | port | one lane, `DP_TDM` 01b; the status byte on; `DCLK` = `CLKIN` ÷ 8 = 2²¹ | four slots of 32 bits in `FSYNC`'s high half, taken by SPI4 as a slave with `FSYNC` its select, active high (`SSIOP` 1; RM0481 Rev 6, §58.4.7): it starts on a rise of `FSYNC`, so its first word is channel 0's |
| | watch | `SPI_CRC_EN`, `CLK_CNT_EN` on; the CRC-16 of the settings, 08h–50h, written into 05h and 06h, then `REG_CRC_EN` | a flipped bit in the settings, a stopped clock |
| RM3100, strip | cycle counts | **200 per axis**, as Gauss — 2.27 ms an axis, 6.8 ms the three, 13 nT a count, from the manual's 440 Hz single-axis maximum | the LR timebase is `REXT`; the count sets resolution against time |
| | mode | single measurement on `POLL`, `DRDY` on PD10 | no continuous mode — the chip idles between polls |
| TMP117 | mode | continuous, 1 s, 8× averaging | the board's temperature — the report frame's third word |
| the coil NTC, strip | the divider | switched on for the conversion only, once a minute | the coils' temperature — the report frame's fourth word |

**The levelling.** Every motion vector — the ADXL355's, the SCH16T's two, the geophones' — and the
RM3100's is multiplied by the one stored matrix `R_level` (§7) before packing: the board's
orientation is one thing. The geophones pass their own matrix `M_geo` first, which makes three coils
one sensor on the ADXL355's axes (§7). The products are summed in 64 bits, a few hundred cycles a
period.

**The packing** is the board's map in `BUS.md`, little-endian throughout: the ADXL355 to **int16**
by dividing off its low 4 bits toward zero (`drop_bits` 4, the surviving noise ~2 LSB — the dither
that keeps averaging honest), the SCH16T's accelerometer to int16 by dividing by 8, its gyroscope to
int16 as it is, the geophones to **int24** as the converter gives them, the still zero at its latest
value — then every field **saturated** at its end, so an axis at its range clips and never wraps,
and the frame says so in its `status`, 6 CLIPPED (§9). An absent sensor's bytes are zeros.

**The supply** is, on the plate, the `INA237`'s voltage and current on the power body, read once a
second over I2C1 into `VIN`; outside `VIN_WINDOW` the node sets the **SUPPLY flag** in its own
header and holds it while it lasts — no byte is streamed (`../core/PROTOCOL.md` §5). The strip has
no meter; the source end of its run has.

**The ALARM flag** in the header is **`nq-detect`** on both boards alike: a short-term / long-term
average ratio on the ADXL355's vertical axis after levelling, its newest sample — STA **0.5 s**, LTA
**30 s**, trigger at the ratio in `ALARM`, **4** by default, release at **1.5** — set while the
condition lasts; the node holds no window and sends no event, the head decides what an alarm is
worth (`../core/PROTOCOL.md` §9, `EVENT`). The LTA is not valid for its first 30 s after `SYNC` and
the flag stays 0 until it is. The QC verdict is `status` 2 SENSOR, the `FAULT` flag and `HEALTH`
(§9), as on every unit; nothing of it rides the payload.

## 7. Calibration — the levelling matrix and the still zero

On `SET CALIBRATE` from the head (a register write; the head sends it in a quiet window after
the 30-minute settle):

1. the node averages the seismic source's raw vector over **2¹³ samples — 64 s** at 128 Hz;
2. if the variance of the window exceeds **(10 mg)²** the average is rejected, `ERROR` code
   *calibration noisy*, and the head retries later;
3. the mean of an accelerometer at rest points straight up: normalised it is the new Z, away from
   the core; Z crossed with the old X, normalised, is the new Y; Y crossed with Z is the new X —
   three vectors, one 3×3 matrix, no trigonometry. The old X is the axis across the board, never
   upright (`HARDWARE.md`, *The two boards*);
4. the SCH16T's accelerometer is averaged over the same window and levelled; what its mean differs
   by from the ADXL355's, axis by axis, is the two chips' own difference and is kept;
5. the matrix and the difference are written to the flash cells, `ACK` goes up in the node's slot,
   and the first frame levelled with the new matrix carries `status` 5 CHANGED.

**Vibration does not disturb it.** Gravity is DC and ground motion is zero-mean about its
equilibrium, so a long average leaves gravity; the quiet window and the variance bound keep an
event out of it. **One exact path**: the full rotation matrix, never a small-angle shortcut, and it
rotates the gyro's vector like the rest — at rest the gyro has no gravity of its own and inherits
the board's orientation.

**The matrix also says how the unit stands.** A lean of more than 3° is set right by hand and the
unit calibrated again (`CONSTRUCTION.md`): the coils of the geophones hang off their middle by then,
and a MEMS' drift of sensitivity begins to look like tilt.

The matrix persists across resets and is applied from boot; `HARD_RESET` puts it back to the
identity. Recalibration is needed only if the node has moved.

**The still zero.** The node goes on averaging: every 8192 frames, 64 s, it has the levelled mean of
both accelerometers. A window whose variance exceeds (10 mg)² is thrown away and the last value
stays. From the others come five bytes of the payload:

- **the lean since the calibration**, of the X and of the Y axis: `asin(x/g)` and `asin(y/g)` of the
  ADXL355's mean, `g` its length, positive where the axis's end has risen — int16 in steps of
  0.0005°, ±16°;
- **the disagreement**: the largest over the three axes of what the two means differ by now less
  what they differed by at the calibration — uint8 in steps of 0.125 mg, 254 for 31.75 mg and more.

**Read together they say whose move it was.** A tilt with the disagreement at rest is the ground's,
because both chips felt it; a disagreement that grows is a part's. Before the first quiet window the
tilts read 0x8000 and the disagreement 0xFF; with one accelerometer alone the tilt is that one's and
the disagreement stays 0xFF. The average leaves 0.0001° of the ADXL355's noise; what limits the tilt
is the drift of the part, up to 0.7° over 85 K and ~0.1–0.2° in ten years, and that is what the
second chip is there to show.

**The geophones' own matrix, `M_geo`**, puts three coils on the ADXL355's axes and scale: which way
each one's marked terminal swings, the ±7 % of its sensitivity, how square the three stand. It is
found by laying the geophones, their coils' response taken out, over the ADXL355 in 1–20 Hz on one
good shake — a few jumps beside the block are enough — on the server or on the bench, and written
once by `SET`; until then it is the identity.

## 8. The control plane

| op | what the node does |
|---|---|
| `DISCOVER` | answers with its tag, §4 — only when not in a running round |
| `ASSIGN_ADDR` by tag | takes NUMBER and slot, writes the cells, `ACK` |
| `BUSCFG` | takes the item; on the third, locks and computes the deadline (§4) |
| `SYNC` | loads the index at the captured edge, starts the sensor phase, starts streaming |
| `TICK` | ignored while running; the phase source on a rejoin |
| `END` | §4 |
| `LOAD` · `APPLY` | an image or a table into the second flash slot, and its trial boot (`../core/PROTOCOL.md` §7) |
| `HARD_RESET` | the NUMBER to 15, both matrices to the identity, the settings to their defaults, the present-mask cleared; then a reset — the node comes up fresh at 38 400 |
| `RESEND frame · unix.0` | the frame from the circular buffer, in the second frame-time of the slot's block, behind the data (`../core/blocks/nodbus.md`) |
| `GET reg` | up to 24 bits under `GET`; a wider register as a DATA frame, `kind` 5, the register number first |
| `SET reg · value` | up to 24 bits in `arg2` and the two reserve bytes; a wider one — a matrix — arrives as a `kind` 5 frame, the register number first; written, applied, `ACK`; a setting that reaches the sensor marks the first affected frame `status` 5 CHANGED |

**The registers** — the house block and the house positions are the house map's
(`../core/blocks/modbus.md`, *The house map*):

| register | r/w | what |
|---|---|---|
| `0x0002 STATUS` | r | the node state (§3), the clock state, the present-mask, the ranging width last measured |
| `0x0003 RAW` | r | one unlevelled sample of every present sensor, the payload's fields in their order without the still zero — 24 B on the strip, 27 on the plate, `kind` 5 |
| `0x0010 CFG 0` | r/w | ADXL355 range: 0 ±2 g · 1 ±4 g · 2 ±8 g |
| `0x0012 ALARM` | r/w | the trigger's ratio in tenths, from 20, default 40 (§6) |
| `0x0014 R_LEVEL` | r/w | the levelling matrix, nine int16 in steps of 2⁻¹⁴, by rows; `kind` 5 |
| `0x0015 M_GEO` | r/w | plate: the geophones' matrix, the same form |
| `0x0016 RESPONSE` | r/w | plate: the geophones' response, the two poles of each, 6 × uint16 in 0.01 rad/s, `kind` 5 — 3.53 and 226.47, reckoned from the sheet, until written; the head puts it into the archive (`../core/INTEROP.md`, *No field calibration*) |
| `0x0020 CALIBRATE` | w | 1 starts §7 |
| `0x0021 RANGE` | w | arms the ranging turnaround (§4), the value the width in ticks |
| `0x0023 SELFTEST` | w | 1 runs the self-test in the next quiet window (§9) |
| `0x0038 REPORT` | r | answers with the `REPORT` frame itself, `kind` 6 |
| `0x003A HEALTH` | r | answers with the `HEALTH` frame, `kind` 8: the die temperatures, the present-mask, the board's bits, the sensors' verdicts, the error counters (`BUS.md`) |
| `0xFF00 VERSION` | r | firmware version |
| `0xFF01 IDENT` | r | the house code |
| `0xFF02 TAG` | r | the CRC-16 of the UID, then the second tag, 4 B, `kind` 5 |
| `0xFF03 slots` | r | 1 |
| `0xFF04 HEALTH` | r | the counters of the `HEALTH` frame alone, `kind` 5 |
| `0xFF09 SENSORS` | r | the present-mask: bit 0 ADXL355 · 1 SCH16T · 2 the geophones' converter · 3 RM3100 · 4 TMP117 · 5 the coil NTC |
| `0xFF0A VIN_WINDOW` | r/w | the supply window — minimum and maximum voltage in 0.1 V, maximum current in 0.1 mA; the SUPPLY flag outside it. The house register every unit with a power body carries, the plate among them. It judges the feed as it arrives, before the converter, so its defaults go by the power board's `ID`: 36.0–52.8 V on a 48 V board, 225–330 V on a 300 V one, for the longest run leaves three quarters of the feed (`../galvani/README.md`, *Where the watts go*); 0.7 and 0.2 A, their shunts' highest trips, until the run's own load is measured and written with margin |
| `0xFF0B REPORT_INTERVAL` | r/w | seconds between `REPORT` frames, default 60; 0 disables. The house register every unit carries |
| `0xFF10 ID` | r | the two `ID` codes read at boot; on the strip, which has no bodies, the code of nothing plugged in |
| `0xFF11 ROUTE` | r/w | the run's delay in ticks of 2²⁷, signed, ranged and written by the card, persisted (`../core/PROTOCOL.md` §7) |
| `0xFF12 SKEW` | r | the board's own delays in the unit's ticks, an image constant (`../core/PROTOCOL.md` §7) |
| `0xFF13 DELAY` | r/w | the frames the unit holds before it sends — written by its parent at floor-up, 32 on a Bifrost port, and persisted; never below 8, the image's floor; the buffer is 192 frames deep whatever it says, and `RESEND` is answered from it (`../core/PROTOCOL.md` §7) |

**Up the link unasked:** `ACK` after a critical command and the `REPORT` frame once a minute —
nothing else. `ERROR` only answers a command that failed; a fault is the header's `FAULT` flag, and
its detail waits in `HEALTH` for the head's `GET HEALTH` (`../core/PROTOCOL.md` §1, §5, §7).

## 9. Health, QC and self-test

**`HEALTH` per sensor**, one vocabulary: OK · SELFTEST_FAIL · NO_RESPONSE · DEGRADED, and the
present-mask — read on `GET HEALTH`; an entry other than OK of a sensor the mask holds raises the
header's `FAULT` flag until it clears. Held for every position from boot — *not fitted* is
`NO_RESPONSE` with its bit clear: it raises nothing and is never taken for a fitted sensor reading
zero.

**Self-test, in quiet windows**, when the head asks (`SET SELFTEST`) and `nq-detect` is quiet:

- **the ADXL355's own** — a known internal force, the datasheet-bounded delta on each axis;
- **the geophones' step**, on the plate: `CAL` is driven low for 1 s, 15.5 mV push 41 µA through
  each coil and move it by 0.13 mm; let go, it returns with a time constant of 0.29 s. The height of
  the step gives the coil and the amplifier, the time the spring and the magnet; both are compared
  with the first test after the installation, kept in the cells, and 20 % off is `SELFTEST_FAIL`;
- **the SCH16T needs none**: it watches itself and says how it is in the status bits of every
  answer (Doc.No. 11624 Rev. 6, *Features*).

The stream carries the disturbed samples with `status` 4 WARMUP for the test's duration; they are
recorded like any other, and the server leaves them out by that code.

**An axis at its range is no fault.** A strong shake takes the geophones past their amplifier's
swing at 0.2 g and the ADXL355 past ±2 g by design, and the SCH16T carries the peak. A frame with an
axis at the end of its scale — the sensor's own reading there, the amplifier's swing, or the
levelled value at its last step — carries `status` 6 CLIPPED and raises nothing.

**Value QC looks for a sensor that fails, once a second and never per sample.** *Dead*: an axis that
reads one constant for a second, at the end of its scale or anywhere on it — its noise moves it by a
step or two, and no ground holds an axis past its range for a second. *Inconsistent*: the SCH16T's
levelled vertical more than 5 % of g from the ADXL355's for a second, the two chips' own difference
(§7) taken off and neither at its range; judged from the first calibration on, for before it the
ADXL355's zero alone may stand 75 mg off. *By its own word*: an error in the status bits of the
SCH16T, in the converter's status byte or on its `ERROR` pin. Each is `status` 2 SENSOR and the
header's `FAULT`, the detail in `HEALTH`. A sensor found dead is reset once, reconfigured, and its
next frames carry `status` 4 WARMUP; a second failure within a minute is `DEGRADED` in `HEALTH`,
`FAULT` up. **Flag, never fake**: the raw value always goes up.

**Watchdogs.** The IWDG at 1 s, fed from the main loop after each period's packing; a hang is a
reset and a rejoin (§4), counted in `HEALTH`. The CSS on HSE loss: NMI, HSI, mute, sensor clocks
stopped, rejoin on the returning clock.

**I²C recovery.** A slave holding `SDA` low (the TMP117 or the `INA237` after a glitch) is
released by nine `SCL` pulses and a STOP, then the bus is reinitialised; counted in `HEALTH`.
No rail is cycled for it.

## 10. Faults

| fault | what the node does |
|---|---|
| a sensor absent at boot | skipped; its bytes zero; `HEALTH` NO_RESPONSE; the present-mask records it |
| a sensor stops answering in operation (its identity read every minute fails, or 8 periods bring no `DRDY`, no answer with a good CRC or no `FSYNC`) | reset — the ADXL355 by register, the SCH16T by `EXTRESN`, the converter by `RESET` — reconfigure, `WARMUP`; on a second failure `DEGRADED`, zeros in its fields, `HEALTH`, `FAULT` up |
| the converter's slots out of order — the status byte before each sample names its channel | SPI4 stopped and started, which waits for a rise of `FSYNC`; `status` 2 SENSOR for the frames it cost; counted in `HEALTH` |
| the ADXL355 lost | the SCH16T's accelerometer becomes the seismic and levelling source until the next boot; `HEALTH`, `FAULT` up |
| the clock lost | CSS → mute → rejoin; no frame leaves off the clock |
| a frame's echo fails CRC | `HEALTH` counts; the frame waits in the circular buffer for `RESEND` |
| on the plate, the supply outside `VIN_WINDOW` | the SUPPLY flag in the header until it clears; the node changes nothing — the source end decides |
| on the plate, the `INA237`'s `ALERT` high (PC8) | latched into `HEALTH`, `FAULT` up |
| `PGOOD` low, on the plate `PGOOD_A` too, read once a second | noted: `HEALTH`, `FAULT` up |
| brownout | the BOR resets the node under 2.61 V, typical, and lets it go at 2.70 (DS14540, `VBOR3`); a reset is a rejoin |
| a `SET` to a register the node does not have | `ERROR` *no such register* |
| population changed since the persisted set | full enrolment forced — 38 400, silent, waiting for a sweep |

**Nothing on the node is switched to clear a fault**: a part with no reset pin is cleared by the
source end's `ENABLE`, which is a cold restart of the whole node (`../galvani/README.md`,
*`ENABLE`, `LINE_EN` and the three states*).

## 11. Persistence

The H523's own flash, in the fixed append-only cells of the node contract
(`../core/PROTOCOL.md` §7): a cell is id, value, check; writes append; the reader keeps the last
good cell per id; from a full 8 KB sector the live set is copied to the second, and once a year
on its own.

| cell | content | written |
|---|---|---|
| the set | NUMBER, slot, `BUSCFG` (count, rate code, rung), one check over all; `ROUTE`, `DELAY` | at enrolment; on `SET` |
| the matrix | `R_level`, nine floats; the two chips' difference, three | at calibration |
| the geophones | `M_geo`, nine floats; `RESPONSE`; the first test's step and time | on `SET`; at the first self-test |
| the settings | `CFG` 0, `ALARM`, `VIN_WINDOW`, `REPORT_INTERVAL` | on `SET` |
| the mask | the present-mask | at every boot where it changed |
| the mount | `M_mount`, nine floats, the identity by default — for a board laid out differently | never in the base build |

No sensor keeps NV state; the node writes every sensor from these cells at every boot. A set
that fails its check is no set.

## 12. The processor's budget

| resource | used | of |
|---|---|---|
| USARTs | 2 — USART1 the link, USART3 the echo | 7 |
| SPI | 4 — SPI1 the ADXL355, SPI2 the SCH16T, SPI3 the RM3100 or the converter's registers, SPI4 the converter's samples | 4 |
| I²C | 1 — I2C1: the plate's `INA237` | 3 |
| I3C | 1 — I3C1 in I²C legacy: the TMP117 | 2 |
| DMA channels | 11 — SPI1/2/3 RX+TX, SPI4 RX, USART1 RX+TX, USART3 RX, ADC1 | 16 |
| timers | TIM2 timebase · TIM4 ranging · TIM1 `EXT_CLK` · TIM3 `SYNC` · TIM15 `SYNC_SCH` · TIM8 `CLKIN` · TIM6 housekeeping | |
| interrupts, by priority | 0 the RXD capture (TIM2 CH2) · 1 the slot compare · 2 `INT_ADXL`, TIM15's pulse, the RM3100's `DRDY` · 3 the SPI DMA completions · 4 the USART idle line · 5 I2C1, I3C1, `ALERT`, the converter's `ERROR` · 6 TIM6; `FSYNC`'s once, at the converter's `START` | |
| SRAM | circular buffer 192 × 40 B = 7.7 kB · the filters' samples, 6 × 64 and 3 × 512 words, 7.7 kB, and their halves of coefficients, 1.1 kB · DMA buffers, 2 kB of them the converter's · STA/LTA state · ~2 kB | 272 KB |
| flash | the image · the cells 2 × 8 KB | 512 KB |
| CPU | < 5 %; `WFI` between interrupts | 2²⁷ |

**No interrupt sits in a timing path.** The frame's transmit starts on a timer compare, the
`SYNC` edge is a timer capture, the sensors' clocks and pulses are timer outputs, the converter's
samples come by DMA, the ranging turnaround is a timer alone.

## 13. What is tested, and where

**On a PC, with the pins replaced by callbacks:** the enrolment state machine against a recorded
sweep; the deadline arithmetic for every rung and slot; the packing at every range with railed and
negative inputs, both boards' maps; the two filters on a sweep, their band and their delay at each
rate; the levelling matrix against a synthetic gravity at 20 orientations; the still zero on a tilt
both chips feel and on a drift of one; the STA/LTA on a recorded event and on quiet noise; an axis
at its range sent as CLIPPED and no fault, the QC on a stuck axis and on a diverging pair; the cells
with a torn write and a full sector; the rejoin from a `TICK`.

**On the bench, against `HARDWARE.md`:** `EXT_CLK` at 2²⁰, `SYNC_SCH` at 1024 Hz and `CLKIN` at 2²⁴,
± 0 on a counter; the ADXL355's `DRDY` within one `EXT_CLK` cycle of the `SYNC` edge; the board
shaken at 5 and 20 Hz and every channel of a frame at one instant within 0.5 ms; the geophones' step
against its reckoned height and time; the frame's start bit within ±1 tick of the slot
deadline; the ranging turnaround at 256 ticks ± 1 over a hundred launches; a power-cycle rejoin
in under 4 s; 24 h at 128 Hz with zero fillers on a bench spur; the IWDG reset and rejoin after a
forced hang.
