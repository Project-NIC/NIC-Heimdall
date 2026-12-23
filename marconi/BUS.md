<div align="center">

# Marconi: the bus

**Marconi's records on the NodBus, byte by byte.**

↑ [Marconi](README.md) · [NIC-Heimdall](../README.md)

</div>

---

Marconi is NodBus **type 4**, four NUMBERs and four slots on one board, `0x41`–`0x44`, one 40 B
DATA frame a slot at 128 frames/s: 512 frames a second. The frames and the node contract are the
station's (`../core/PROTOCOL.md`); this page gives the 32 B payload.

## The payload

**The payload is records and nothing else, in the same form as
[Jansky's](../jansky/BUS.md#the-payload), with the same table of codes.** The first byte is the
code; the code gives the length and the layout.

- A record is **8 B, four to a payload**. One of codes 145–176 is 32 B and takes the whole payload.
- Code 0 is an empty place, the rest of its 8 B zeros. A reader skips a code it does not know by its
  length.
- The four slots are one queue. A record never crosses from one frame to another.
- Values are little-endian. **A frequency is a uint24 in steps of 2 Hz**, 0 to 33.55 MHz.
- **A level** is a uint16, 1–16383, 2⁻⁶ dB a step, the field's RMS under a top of 10 µT, the
  station's one scale (`../core/PROTOCOL.md` §5).

| code | record | length |
|---|---|---|
| 106 | the noise of a strip | 8 B |
| 107 | a station | 8 B |
| 108 | the state of a main station | 8 B |
| 121 | a point of a sounder's trace | 8 B |
| 122 | a sounder's result | 8 B |
| 145 · 146 · 147 | text: time · weather and warnings · a beacon's or a Morse station's mark | 32 B |
| 148 | a line of the spectrum | 32 B |

## A station — 107

| byte | field | format |
|---|---|---|
| 0 | code | 107 |
| 1–3 | frequency | as above |
| 4–5 | level | both loops together |
| 6–7 | the shift from the frequency, against the network's clock | int16, 2⁻¹⁰ Hz a step, ±32 Hz; −32768 where it cannot be told |

- One record a second for each station, up to 1024. It belongs to the last whole second that ended
  before its frame's start; one that is late is dropped.
- **The shift means something where the transmitter's own clock is good**, as a time station's.
  There it is the movement of the reflecting layer.

## The state of a main station — 108

One a minute for each of the ten main stations, the best heard in each tenth of the band.

| byte | field | format |
|---|---|---|
| 0 | code | 108 |
| 1–3 | frequency | as above |
| 4 | the depth of the fading | uint8, 0.25 dB a step: the standard deviation of the level over the minute |
| 5 | its rate | uint8, 0.05 Hz a step: how often a second the level falls through its mean |
| 6 | the direction | uint8, 0–254 over 180° from loop A's plane, clockwise from above; 255 where it cannot be told. Front and back are not told apart |
| 7 | how sure the direction is | uint8, 0 none to 255 full |

## The noise of a strip — 106

Ten strips, each once in 5 minutes, on a place where no station is.

| byte | field | format |
|---|---|---|
| 0 | code | 106 |
| 1–3 | frequency | the place it was measured on |
| 4–5 | level | the mean, turned to a width of 1 Hz |
| 6–7 | zeros | |

## A sounder — 121 and 122

**A sounder is a transmitter that sweeps through the band at an even pace.** A point is one
frequency and how late the wave came; the points of a sweep make the trace.

| byte | 121, a point | 122, a result |
|---|---|---|
| 0 | 121 | 122 |
| 1 | frequency, bytes 1–3 | the sounder's number in the unit's table, 0 an unknown one |
| 2 | | which figure: 1 `MUF` of the path, 2 `MUF(3000)`, 3 `foF2`, 4 `h'F`, 5 the sweep's pace |
| 3 | | how sure it is, 0–255 |
| 4–5 | the delay, uint16, 1 µs a step, to 65 ms | the value, uint16: 1 to 3 in kHz, 4 in km, 5 in steps of 10 Hz/s |
| 6–7 | level | zeros |

- Some two points a second while a sounder sweeps, one every 50 kHz at 100 kHz/s. The results come
  after the sweep.
- **The delay of an unknown sounder** is counted from the whole second that fits its start, so its
  trace has the right shape and an unsure beginning. `h'F` and `foF2` need the length of the path
  and are not given for it.

## The text — 145 to 147

As on Jansky ([*The text*](../jansky/BUS.md#the-text--32-b)): the code, the frequency in bytes 1–3,
then 28 characters. Only what is sent openly to everybody becomes text: the time stations' minutes,
`NAVTEX` on 4209.5 kHz, the mark, place and power of the amateurs' beacons and of `WSPR`.
Conversations and speech do not.

## A line of the spectrum — 148

| byte | field | format |
|---|---|---|
| 0 | code | 148 |
| 1–3 | where the first part begins | as a frequency |
| 4–31 | 28 levels, one for each part of 8192 Hz | uint8, 0.5 dB a step, 255 the top of the scale, 0 at or under its bottom |

The whole band is 4096 parts and goes out once a second in 147 lines, 0 to 33.55 MHz. A level is the
mean of its part.

## The load

| | a second | frames |
|---|--:|--:|
| stations, 1024 | 1024 | 256 |
| the spectrum | 147 | 147 |
| main stations, noise, traces and results | under 8 | 2 |
| texts | about 3 | 3 |
| **together, of 512** | | **408, 80 %** |
