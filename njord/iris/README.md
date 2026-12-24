<div align="center">

# Iris

**Njord's receiver at the station.**

↑ [Njord](../README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**Iris brings the field into the station: a MOD on a Palatine arm, ModBus type 8, the radio
gateway.** It receives every Njord unit within reach, acknowledges each, keeps the beat of their
slots, and holds each unit's latest record in a window of registers that Palatine reads like any
sensor. **Each field unit is a multi-sensor behind Iris's address** — as Palatine already reads a
bought box of many values in one block (Chinook's gases): the block's first register names the unit
— its number, and for a sensor on an Arke that Arke's number with the sensor's address beside it
(`FIRMWARE.md` §3) — the rest its values, and the profile, keyed by Iris's address and that name,
says what each register is.

**One board, two boxes.** The same board, fitted the same, in a plain box indoors is
**[Huginn](../huginn/)**, the gateway where no station stands. It is Iris as soon as Palatine speaks
to it on its 485 pair.

| | |
|---|---|
| class | **MOD** — ModBus type **8**, the radio gateway; one slave on a Palatine arm, up to four Irises a station |
| feed | the arm's isolated 12 V on its male M12 input, with the arm's pair |
| radio | two Wio-SX1262 at 868 MHz, one a channel, both heard at once; their antennas ~3 dBi on the mast's insulating bracket, at the mast top, ~3 m up |
| MCU | Nordic `nRF54LM20A`, in Fanstel's `WM02C20C` module |
| link | [`../LINK.md`](../LINK.md) |

```
  Palatine arm ── M12 male: 12 V · 0 V · A · B ──▶ IRIS ── 2× N ── coax ── the antennas on the mast
                                                   (nRF54LM20A · 2× SX1262 · 485 · Ethernet)
```

| file | |
|---|---|
| [`HARDWARE.md`](HARDWARE.md) | the board of both — parts, pins, the two boxes |
| [`FIRMWARE.md`](FIRMWARE.md) | the firmware of both — the ways out, the receiver, the windows and the register map |
| [`WHY.md`](WHY.md) | what was weighed and left |
| [`../huginn/`](../huginn/) | the same board indoors, with no station |
