★ N.I.C. ★

# Huginn — Njord's gateway to the internet

**English** · [Čeština](README.cs.md) · [Русский](README.ru.md)

> **Design-stage concept — nothing built.** The figures are verified against the parts' sheets and
> the parts before a board is made.

**Huginn receives Njord's units where no station stands and sends their data on over the internet** —
a small unit with LoRa and Wi-Fi at a window or on a balcony, on a USB supply. To the units it is a
receiver like Iris: it acknowledges, keeps the beat of their slots, carries a setting back; to the
internet it is a client that posts each unit's record in the field unit's format to the server it is
set to. A LoRaWAN gateway does the same with a network server behind it; Huginn needs none.

| | |
|---|---|
| board | an ESP32-S3 with a Wio-SX1262 (Seeed's XIAO ESP32-S3 & Wio-SX1262 kit, bought) |
| radio | one channel and one spreading factor at a time, retuned in each unit's slot — Njord's own packet needs no eight-channel LoRaWAN concentrator |
| uplink | Wi-Fi; the record posted to the server set on its page |
| time | NTP over its Wi-Fi — milliseconds to tens — stamping each packet's arrival; the unit's age gives the time measured |
| set up | its own web page on its own WPA2 access point, open only for setting up: the network, the server, the units' keys and their slots |
| feed | 5 V USB |
| link | [`../LINK.md`](../LINK.md) |

**One Huginn holds many units:** the acknowledgements are its air, ~7 800 an hour at SF7 within
h1.7's 10 %. Reach sets the count, not the air: a unit a metre over the grass reaches a Huginn at a
window some kilometres in the open, less through trees and walls (`LINK.md` §1).

**The boot log is NIC-SDK's** (`BOOTLOG.md` there): a record of 64 B a start, the last 64 kept in
the ESP32-S3's NVS, a blob a record at its number modulo 64, written as the start goes and closed by
the next start. **The reset's cause** is ESP-IDF's `esp_reset_reason()`, a bit a reason in the
enumeration's order (`esp_system.h`, v5.4.1): `unknown`, `poweron`, `ext`, `sw`, `panic`, `int_wdt`,
`task_wdt`, `wdt`, `deepsleep`, `brownout`, `sdio`, `usb`, `jtag`, `efuse`, `pwr_glitch`,
`cpu_lockup`. **Its steps:** `nvs`, its settings read; `radio`, the SX1262 answers; `wifi`, the set
network joined, or its own access point up where none is set; `ntp`, the time taken and written into
the record; `server`, the first post answered. **The run's end** is read from the next start's cause
— `panic` a fault, a watchdog's the watchdog, `sw` a restart, else not known — and the run's length
waits in RTC memory a reset leaves (`RTC_NOINIT_ATTR`). Not filled: the cell, there being none, the
fault's address, the commit, the temperature. **Its page shows the log as text,** a start a line.
**A field unit's boot record** is asked from the page — setting 255 in that unit's acknowledgement
([`../LINK.md`](../LINK.md) §6) — and posted like its data, the two packets as they flew.
