<div align="center">

# Quake: the bus

**Quake's frames on the NodBus: the payload of the strip and of the plate, the report and its
health.**

↑ [Quake](README.md) · [NIC-Heimdall](../README.md)

</div>

---

Quake is NodBus **type 5**, one slot, one 40 B DATA frame a period at 128 frames/s. The frames,
the opcodes and the node contract are the station's (`../core/PROTOCOL.md`); what is Quake's is
what the 32 B payload means on each of its two boards, what rides the report frame, and how many
bits an axis gets.

## The frames

```
DATA     unix.0 · frame · TYPE|NUM · slot · kind · status · payload 32 B · CRC-16      = 40 B
CONTROL  unix.0 · frame · TYPE|NUM · SUB · op · arg0 · arg1 · arg2 · rsvd · rsvd · CRC-16 = 12 B
```

- The address byte is `TYPE«4 | NUMBER`: 0x5N, the NUMBER the sweep assigns in `ASSIGN_ADDR`.
  The TYPE says what the 32 B mean; the length says which frame it is. No magic byte, no length
  field.
- `unix.0` is the second mod 256, `frame` the sample within it, 0..127; the absolute second is
  prepended by the card on the way up.
- `SUB` is 0 — a Quake is a spur unit.
- Both frames close with CRC-16-CCITT, one configuration of the H523's CRC unit for both.
- The payload is raw: no compression and no encryption on the node. The one transform on it is
  the levelling matrix (`FIRMWARE.md` §7).

## The DATA payload

The first 23 bytes are the same on both boards; the last nine are the strip's magnetometer or the
plate's geophones.

| bytes | field | form | a step | its end |
|---|---|---|---|---|
| 0–5 | ADXL355 X/Y/Z, the precise accelerometer | 3 × int16 | 62.5 µg | ±2 g; ±4 and ±8 g by `CFG` 0, the step 2 and 4 times larger |
| 6–11 | SCH16T accelerometer X/Y/Z, the clip-free one | 3 × int16 | 2.5 mm/s² | ±81.9 m/s², 8.4 g |
| 12–17 | SCH16T gyroscope X/Y/Z | 3 × int16 | 0.625 mdps | ±20.5 °/s |
| 18–19 | the still zero: how far the X axis has leaned since the calibration, its end up positive | int16 | 0.0005° | ±16°; 0x8000 none yet |
| 20–21 | the same of the Y axis | int16 | 0.0005° | ±16°; 0x8000 none yet |
| 22 | how far the two accelerometers have drifted apart | uint8 | 0.125 mg | 254 for 31.75 mg and more; 0xFF none yet |
| **the strip** 23–28 | RM3100 X/Y/Z, the magnetic field | 3 × int16 | 13 nT, one count | ±430 µT |
| 29–31 | reserve | 0 | | |
| **the plate** 23–31 | the geophones X/Y/Z | 3 × int24 | 24.9 ng | ±0.2 g, sooner under 5 Hz (`HARDWARE.md`, *The front*) |

- **Every motion axis and the field are levelled** (`FIRMWARE.md` §7), little-endian.
- **Every field of a frame describes one instant**, the start of the frame four before it
  (`FIRMWARE.md` §5). The still zero is the last quiet 64 s and changes once a window; the field
  is polled at 32 Hz and interpolated onto that instant; a geophone's coil adds its own response,
  which the server takes out (`HARDWARE.md`, *The geophones*).
- **An absent sensor's bytes are zeros.** The present-mask (`SENSORS`, `FIRMWARE.md` §8) tells the
  head what is fitted, and with it whose the last nine bytes are: bit 2, the geophones' converter,
  is the plate's. In the archive the strip's map is `LAYOUT` revision 1, the plate's revision 2
  (`../core/archive/MLF.md`).
- **Nothing is chosen on the node.** Geophones, ADXL355 and SCH16T go up side by side in every
  frame, and the server takes the finest one that is still inside its range; a sample is never lost
  to a switch.

**No housekeeping rides the payload.** The trigger is the header's ALARM flag, the supply the SUPPLY
flag, an axis at its range `status` 6, the QC verdict `status` 2 and the `FAULT` flag
(`../core/PROTOCOL.md` §1).

## How many bits an axis

**The step has to stay buried in the sensor's own noise**, which is the dither: an average then
lands between steps and recovers resolution below one LSB.

**The ADXL355 reads 20 bits and drops four for the wire.** The levelling runs at full width; the
packing divides off the low four bits toward zero and saturates to ±32767, so a railed axis clips
and never wraps. **The constant is some two LSB of surviving noise, not four bits**:

| bits dropped | LSB at ±2 g | noise in LSB | |
|---|---|---|---|
| 0 | 3.9 µg | 33 | |
| **4** | **62.5 µg** | **2.0** | **the setting** |
| 5 | 125 µg | 1.0 | marginal |
| 6 | 250 µg | 0.5 | the dither gone |

The sensor's noise is 22.5 µg/√Hz × √32 Hz ≈ 127 µg RMS behind its ~32 Hz filter; the cut adds
`LSB/√12` = 18 µg in quadrature, **1 % more noise**. A part ten times quieter would sit at 0.2 LSB
of 62.5 µg, and the row is re-derived with any change of accelerometer.

**The other two by the same rule**, behind the node's filter, whose noise band is 57 Hz:

| | noise | a step | noise in LSB |
|---|---|---|---|
| SCH16T accelerometer, 20 bits less three | 6.0 mm/s² RMS | 2.5 mm/s² | 2.4 |
| SCH16T gyroscope, the low 16 of its 20 bits | 3.0 mdps RMS, Z 4.5 | 0.625 mdps | 4.8, Z 7.2 |
| the geophones, all 24 bits of the converter | 0.45 µV RMS | 0.298 µV | 1.5 |

**The geophones need the third byte**: their channel spans 0.2 g down to 25 ng, and in two bytes a
step would be 6.4 µg — hundreds of times their noise, with nothing to average on.

**The band carried is wider than the signal's, and it stays so.** 32 Hz carried for content below 20
Hz is √(32/20) = 1.3× the necessary noise, 0.34 bit — over twenty times what the four dropped bits
add. It is filtered downstream and never on the node, because 20–32 Hz holds the sharp part of an
onset.

## The report frame and `HEALTH`

**`REPORT`, `kind` 6**, once a `REPORT_INTERVAL` (60 s), unasked, in the fourth frame-time of the
node's own block, four int16 words: `VBUS` · `CURRENT` raw off the plate's `INA237`, 0 on the strip,
which has no meter · the TMP117 in 0.01 °C · the strip's coil NTC in 0.01 °C, 0 on the plate.
Positions 1–3 are zeros. On the plate, leaving `VIN_WINDOW` raises the SUPPLY flag in the header,
and the head logs the edge (`../core/PROTOCOL.md` §5); on the strip the source end of the run
watches it.

**`HEALTH`, `kind` 8**, on `GET HEALTH` only:

| bytes | |
|---|---|
| 0–5 | the ADXL355, SCH16T and MCU die temperatures, int16 in 0.01 °C |
| 6 | the present-mask, as `SENSORS` |
| 7 | the board: bit 0 the 3.3 V out of its window · 1 the plate's 5.4 V · 2 `ALERT` · 3 an unknown Galvani board · 4 the `INA237` silent |
| 8–9 | the six sensors' verdicts, two bits each in the mask's order: 0 OK · 1 SELFTEST_FAIL · 2 NO_RESPONSE · 3 DEGRADED |
| 10–15 | the counters, a byte each, held at 255: echo/CRC misses · resends served · clock losses · IWDG resets · I²C recoveries · the converter's slots out of order |

The sensors compensate their own dies, so the temperatures are a technician's covariate and not a
channel; the node corrects nothing for temperature.

**The supply is measured at the input only** — no per-rail monitoring. What hangs is the MCU, and
the IWDG and the source end's `ENABLE` are what clear it.

## Sizes

| frame | size | rate | load |
|---|--:|---|--:|
| DATA | 40 B | 128 frames/s | 41 kb/s |
| CONTROL | 12 B | on demand | negligible |

A Quake is alone on its spur and runs the lone-unit rung, 2²⁰, which `BUSCFG` hands down at
enrollment (`../core/blocks/nodbus.md`). The payload length is a TDMA invariant: a variable
length would cost the fixed slot schedule and buy nothing on a wire this empty.

## At storage

**The archive codes this payload in Steim's shape.** NRC turns a segment's rows — up to 8 s of 128 a
second — into one series per field — each axis down its own column — and codes each against its last
value or the line through the last two, with a Rice parameter chosen per 32 samples, so an event
costs bits where it happens (`../core/archive/NRC.md`). **The slow channels need no decimation
before the write**: the still zero repeats for a whole window, and a repeated value is a zero
residual of one bit a frame. The miniSEED export takes the axes' series as they are.
