<div align="center">

# Huginn

**Njord's gateway to the internet.**

↑ [Njord](../README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**Huginn receives Njord's units where no station stands and sends their data on over the internet.**
It is **Iris's board** ([`../iris/HARDWARE.md`](../iris/HARDWARE.md)), fitted the same, in
a plain box for a room or a cabinet. To the units it is the same receiver: it acknowledges, keeps
the beat of their slots, carries a setting back. To the internet it is a client that posts each
unit's record in the field unit's format to the server it is set to.

**Nobody tells it which one it is.** Where a ModBus master speaks to it on its 485 pair it is Iris;
with nothing there for 30 s it is Huginn and turns to Ethernet, or to Wi-Fi with no cable in
(`../iris/FIRMWARE.md` §1). So one box joins a field to Heimdall, or to whatever its owner runs: a
server, a control system on 485, a computer on USB.

| | |
|---|---|
| board | Iris's, with Fanstel's `WM02C20C` module: the `nRF54LM20A` and Wi-Fi at 2.4 and 5 GHz, and Ethernet |
| radio | **two Wio-SX1262, one a channel** ([`../LINK.md`](../LINK.md) §1): A for small data from far, B for large data from near by, both heard at once |
| uplink | Ethernet or Wi-Fi; the record posted to the server set on its page |
| time | NTP — milliseconds to tens — stamping each packet's arrival; the unit's age gives the time measured |
| set up | its own web page on its own WPA2 access point, open only for setting up: the network, the server, the units' keys and their slots |
| feed | 5 V, 0.5 A from USB-C, or 12 V |
| link | [`../LINK.md`](../LINK.md) |

**One Huginn holds many units:** the acknowledgements are its air, ~7 800 an hour at SF7 within
channel A's 10 %. Reach sets the count, not the air: a unit a metre over the grass reaches a Huginn
at a window some kilometres in the open, less through trees and walls (`LINK.md` §1).

**Its firmware is Iris's**, the start, the boot log and the update with it
([`../iris/FIRMWARE.md`](../iris/FIRMWARE.md) §5–§7). **A field unit's boot record** is asked from
the page — setting 255 in that unit's acknowledgement ([`../LINK.md`](../LINK.md) §6) — and posted
like its data, the two packets as they flew.
