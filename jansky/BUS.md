<div align="center">

# Jansky: the bus

**Jansky's records on the NodBus, byte by byte.**

↑ [Jansky](README.md) · [NIC-Heimdall](../README.md)

</div>

---

Jansky is NodBus **type 14**, five NUMBERs and five slots on one board, `0xE1`–`0xE5`, one 40 B DATA
frame a slot at 128 frames/s: 640 frames a second. The frames and the node contract are the
station's (`../core/PROTOCOL.md`); this page gives the 32 B payload.

## The payload

**The payload is records and nothing else. The first byte of a record is its code; the code gives
the record's length and layout.**

- Every record is **8 B, four to a payload**, at bytes 0, 8, 16 and 24. A record of codes
  145–176 is 32 B and takes the whole payload.
- Code 0 is an empty place; the rest of its 8 B is zeros.
- The five slots are one queue: a record goes into the next free place. A record never crosses from
  one frame to another, so a lost frame costs only its own records.
- Values are little-endian.

## The codes

| code | group | assigned | record |
|---|---|---|---|
| 0 | empty | | — |
| 1–16 | lightning | 1 stroke | impulse |
| 17–24 | free | | 8 B |
| 25–56 | power lines | 25 arc · 26 corona · 27 partial discharge | impulse |
| 57–64 | free | | 8 B |
| 65–96 | industrial interference | 65 unspecified | impulse |
| 97–104 | free | | 8 B |
| 105–136 | stations and sounders | 105 carrier · 106 noise floor; 107, 108, 121 and 122 are the shortwave unit's | carrier |
| 137–144 | free | | 8 B |
| 145–176 | texts and lines | 145 time · 146 weather and warnings · 147 Morse; 148, a line of the spectrum, is the shortwave unit's | 32 B |
| 177–254 | free | | 8 B |
| 255 | unknown impulse | | impulse |

**An assigned code never changes its meaning, and a free one keeps the length given here.** A
reader that does not know a code skips it by its length and reads on.

## The impulse — 8 B

| byte | field | format |
|---|---|---|
| 0 | code | uint8 |
| 1–3 | time | uint24, ticks of 2⁻²⁰ s backward from the frame's start; 16 s of reach |
| 4–5 | amplitude | bit 15 the sign, bit 14 zero, bits 13–0 the level on the station's scale: 2⁻⁶ dB a step, the top 10 µT (`../core/PROTOCOL.md` §5) |
| 6 | azimuth | uint8, 0–255 over 180°, in the frustum's own frame; the sign gives the half circle |
| 7 | delay | int8, the high strip's edge minus the low strip's, in ticks; ±121 µs; −128 where one of them has no edge |

- The time of the impulse is the frame's start minus the time field, to ±0.48 µs.
- Independent impulses are sent one by one. A persistent source is sent as one impulse four times a
  second for as long as it lasts, with the time of a real pulse.

## The carrier — 8 B

| byte | field | format |
|---|---|---|
| 0 | code | uint8 |
| 1–3 | frequency | uint24, steps of 2⁻⁵ Hz, 0 to 2¹⁹ Hz |
| 4–5 | level | uint16, 1–16383 on the same scale, RMS |
| 6–7 | phase | int16, 2⁻¹⁶ of a turn, against the network's clock; −32768 where it cannot be told |

- One record a second for each carrier, up to 1024, measured over one whole second of the network's
  time.
- **The record belongs to the last whole second that ended before its frame's start.** It is sent
  within the second that follows; one that is late is dropped.
- The noise floor is sent once a second under its own code, frequency 0 and phase −32768; its level
  is the noise between 5 and 50 kHz.

## The text — 32 B

| byte | field | format |
|---|---|---|
| 0 | code | uint8 |
| 1–3 | frequency | as in the carrier record |
| 4–31 | text | 28 characters of ASCII, zeros after the last |

- Only what is sent openly to everybody becomes text: time, weather, warnings, `SAQ`'s Morse.
  Conversations and speech do not. A foreign script is transcribed into Latin letters by its
  pronunciation.
- A longer text goes on in the next record of the same code and frequency. Its time is the frame's.
- A time station's decoded minute is sent as text, `DCF77 2026-12-23 14:05`. The precise second goes
  to Kronos on `TIME OUT`, not over the bus.

## The load

| | a second | frames |
|---|--:|--:|
| impulses, the ceiling | 1024 | 256 |
| persistent sources, eight | 32 | 8 |
| carriers, 1024, and the floor | 1025 | 257 |
| texts | about 3 | 3 |
| **together, of 640** | | **524, 82 %** |
