<div align="center">

# Njord: the link

**The one link every Njord unit speaks: the air, the cadence, the packets and the keys.**

↑ [Njord](README.md) · [NIC-Heimdall](../README.md)

</div>

---

**Every Njord unit speaks one link: LoRa on an SX1262 at 868 MHz, our own packet on raw LoRa.** The
receiver is Iris at a station or Huginn at a window; every unit runs on a LoRaWAN network as well,
public or a site's own, its packet the payload (§7).

## 1 The air

| | channel A — far, small data | channel B — near, large data |
|---|---|---|
| band (ERC 70-03) | **h1.7**, 869.40–869.65 MHz | **h1.8**, 869.7–870 MHz |
| power | 500 mW e.r.p.; the module gives 22 dBm into its antenna, Ratatoskr's 2.4 V rail ~19 dBm | 5 mW e.r.p. |
| time on air | 10 % | no limit |
| spreading, bandwidth | SF7 to SF12, 125 kHz | SF7, 250 kHz — 10.9 kb/s |
| a packet | at most 51 B | at most 255 B, the radio's own limit |
| coding | CR 4/5, preamble 8, CRC on | the same |

**The channel, the spreading factor and the power are a unit's settings**, not its board: one module
and one antenna serve both. **The receiver, Iris or Huginn, has two radios, A and B, and listens on
both at once:** on A the far units in their slots (§5), at the one spreading factor that slot asks
for; on B, all the time, the near ones, which need no slot there and may send whenever they have
data.

**Every sender listens before it sends**, by the SX1262's channel activity detection (its datasheet,
6.1.5), and waits a random moment when the channel is taken. **In h1.7 it keeps its own account of
the air**: what it sent in the last hour, a sliding one, stays under 360 s, the band's 10 %.

**The reach** (`calc/link.py`: the SX1262's sensitivity, −124 dBm at SF7 and −137 at SF12 in its
sheet's table 3-8; the two-ray ground model a unit a metre over the grass sees; 10 dB of margin; the
trees bracketed), the receiver's antenna at the mast top, 3 m:

| | open ground | 15 dB of trees | 30 dB |
|---|---|---|---|
| B, 5 mW, SF7 at 250 kHz | 1.8 km | 0.7 km | 0.3 km |
| A, 22 dBm, SF7 | 5.0 km | 2.1 km | 0.9 km |
| A, 22 dBm, SF10 | 7.6 km | 3.2 km | 1.4 km |

The receiver's antenna height is worth most: on a builder's own pole at 8 m the reach is ~1.6
times these, 2.9 / 8.1 / 12.5 km in the open, and the pole is the site's tallest object.

## 2 The cadence

**A unit measures and sends every ten minutes; each packet is acknowledged.** No acknowledgement:
one retry after a random few seconds, then the packet is kept in a ring and sent again **five
minutes after the next one**, one from the ring every ten minutes until it is empty: a receiver
holds a unit's latest packet only, and Palatine reads it every five minutes, so each is read before
the next covers it. A ten-minute value is a sample, not a mean, but for the wind on Arke, which is
averaged between the wakes, and for Imber's tips, which are counted.

## 3 The packets

**Every value is a house-map register** (`../core/blocks/modbus.md`): sixteen bits at the type's
scale — 0.1 °C, 0.1 %, 0.1 hPa — `0x8000` for absent, **big-endian**, so the receiver serves on
ModBus the very bytes that flew. Raw LoRa has no address: **the first byte is the unit's number**,
1–255 under its receiver.

**Ratatoskr → receiver, 27 B**

| byte | field | size | |
|---|---|---|---|
| 0 | the unit's number | 1 | 1–255 |
| 1 | kind and flags | 1 | data or a resend from the ring; a setting applied; a weak cell; a start since the last acknowledged packet |
| 2–3 | counter | 2 | the low half of the unit's 32-bit sequence: a replay refused, a resend and a duplicate known |
| 4–5 | age | 2 | how long before this packet the unit measured, in the steps below |
| 6–7 | T at 2 m | 2 | 0.1 °C |
| 8–9 | RH at 2 m | 2 | 0.1 % |
| 10–11 | T at 5 cm | 2 | 0.1 °C |
| 12–13 | RH at 5 cm | 2 | 0.1 % |
| 14–15 | pressure | 2 | 0.1 hPa |
| 16–17 | the cell | 2 | mV |
| 18 | the cell's temperature | 1 | °C, signed |
| 19–26 | tag | 8 | §4 |

**The age's steps**, one form wherever an age stands, on the air and in Iris's window: bit 15 clear,
the low 15 bits in 20 ms, to 655 s — a packet sent in its slot; bit 15 set, in 4 s, to 36 h — one
from the ring, or a sample inside an hourly packet.

Imber, where fitted, adds its tip count as one more register, 29 B.

**Arke → receiver, at most 51 B a packet on channel A** — EU 868's ceiling at SF10–12, kept at every
SF so one table serves — **and 255 B on channel B**; a wake with more sends several:

| byte | field | size | |
|---|---|---|---|
| 0 | the unit's number | 1 | |
| 1 | kind and flags | 1 | |
| 2–3 | counter | 2 | one for all the wake's packets, at most seven |
| 4–5 | age | 2 | the same steps |
| 6 | part | 1 | high nibble this packet's index, low nibble how many, 1–7: the acknowledgement has seven bits for them |
| 7 … | blocks | ≤ 36, on B ≤ 240 | Palatine's shape (`../core/PROTOCOL.md` §5): address · length · registers, ≤ 12 registers a block |
| last 8 | tag | 8 | |

Arke's sensors keep their own ModBus addresses, unique on that Arke; the receiver names each by
Arke's number and the address. Its BMS and MPPT ride as their blocks. **The block with address 0 is
Arke itself**, first in the wake's first packet: five registers — the UTC second of the measurement,
high half first, 0 while the GNSS has given none since the start · the box's T · its RH · the
pressure. No slave has address 0, the bus's broadcast.

**The acknowledgement, receiver → unit, 14 B, 17 B with a setting**

| byte | field | size | |
|---|---|---|---|
| 0 | the unit's number | 1 | |
| 1–2 | counter | 2 | the packet acknowledged |
| 3 | flags and parts | 1 | bit 7: a setting follows; Arke: a bit a part received |
| 4–5 | the next wake | 2 | to the unit's next measurement, in 10 ms, on the receiver's crystal (§5) |
| (6) | the setting's id | 1 | when bit 7 |
| (7–8) | its value | 2 | when bit 7 |
| 6–13 / 9–16 | tag | 8 | |

**A boot record, unit → receiver, two packets of 47 B** — NIC-SDK's record of 64 B, one start of the
unit (`BOOTLOG.md` there), sent when the receiver asks (§6):

| byte | field | size | |
|---|---|---|---|
| 0 | the unit's number | 1 | |
| 1 | kind and flags | 1 | a boot record |
| 2–3 | counter | 2 | one for both packets |
| 4–5 | age | 2 | 0 |
| 6 | part | 1 | as Arke's: this packet's index, of two |
| 7–38 | half the record | 32 | its bytes 0–31, then 32–63, as they lie |
| 39–46 | tag | 8 | |

92 ms a packet at SF7, 575 ms at SF10, 2.3 s at SF12 (`calc/power.py`). The receiver puts the two
together and takes the record by its own CRC-32.

## 4 The tag and the keys

**The tag is the station's own:** HMAC-SHA-256 under the unit's key, truncated to its first 8 B,
closing every packet and every acknowledgement over every byte before it (`../core/PROTOCOL.md` §6)
**and over the counter's high half**, which does not fly: both ends keep the 32-bit count, the
receiver taking the high half from the last packet it accepted, so the 16 bits on the air never wrap
into a replay (LoRaWAN's frame counter is kept so). A field unit's packet is written into the
station's archive, and the archive admits no stranger's writing. Nothing is encrypted. **The key**,
16 B as the station's own pair, is written into the unit at the bench, and into its receiver from
the handset at the station, wrapped under the station's K0 (`../core/PROTOCOL.md` §6)
— Iris — or on its own set-up page — Huginn; never in clear on any air.

## 5 The slots and the time

**The receiver keeps the beat.** Each acknowledgement gives the time to the unit's next wake in
steps of 10 ms, counted on the receiver's 32.768 kHz crystal, so every unit measures at the same
instant — an orchard's temperatures taken together — and sends in a slot of its own by its number,
the first five minutes divided among the units and the second five left to the packets from the
rings in the same order, so packets do not meet. Thirty-two units take ~0.3 % of the air at SF7 each
way.

**The time of a value is stamped where it arrives.** Iris has no clock of the station — a ModBus arm
carries none — so its window gives the record's age when Palatine reads it, and Palatine's frame
gives the second. Huginn stamps the arrival from NTP. Either way the time measured is the stamp less
the ages: tens of milliseconds, enough for slow quantities. Arke carries a GNSS and its own block
gives the second it measured (§3); where that is not 0 the archive's reader takes it before the age.

## 6 Back to the unit

**A value or two may be set from afar**, in the acknowledgement, signed: the head's command through
the tunnel it already has (`../core/proto/nic_tunnel.c`) into the unit's window at Iris, sent with
the next acknowledgement, the unit's next packet saying it applied it. A value that touches the link
— the band, the power, the cadence — is tried and falls back if the acknowledgements stop for a few
cadences, as `APPLY`'s trial boot does. **Never the register set, never the firmware** over a public
band.

**A unit's boot log is asked for the same way:** setting id 255, its value the record wanted, 0 the
newest to 63; the settings take their ids from 1. At its next wake the unit sends that record after
its own packet, in its slot, the two packets acknowledged per part as Arke's. **A unit that has
started since its last acknowledged packet says so in its flags** (§3), so the head asks for the
newest record without being told to.

## 7 On LoRaWAN

**Every unit also runs on a LoRaWAN network** — a public one (The Things Network and its like) or a
site's own gateway and network server — its link chosen at the bench: Njord's own to Iris or Huginn,
or LoRaWAN. **The packet is the same one**, the payload on port 1, decoded on the server by the
unit's profile; the station's tag stays inside it, so a record that reaches the archive this way is
signed by the unit as one through Iris is. **The stack** is Semtech's LoRaMac-node (Revised BSD) on
the same SX1262: EU868, class A, joined over the air (OTAA) with its DevEUI, JoinEUI and AppKey
written at the bench beside the unit's key; the network's own encryption and MIC under its session
keys come on top.

**The air is the network's**: its three default channels, 868.1–868.5 MHz in ERC 70-03's h1.4, at 25
mW e.r.p. and 1 % time on air. **A public network's fair use** allows some 30 s of uplink a day and
some ten downlinks, so there a unit **measures every ten minutes and sends hourly, unacknowledged**:

| byte | field | size |
|---|---|---|
| 0–5 | the unit's number · kind and flags · counter · the age of the first sample | 6 |
| 6–65 | six sets of the five values, ten minutes apart | 60 |
| 66–68 | the cell, mV · its temperature, °C | 3 |
| 69–76 | tag | 8 |

**77 B, with LoRaWAN's 13 B 90 B on the air: 159 ms at SF7, 3.8 s a day; 513 ms at SF9, 12.3 s a
day** (`calc/power.py`). Above SF9 the network's ceiling is 51 B — two packets of three samples, 47
B each, half-hourly — and SF10 already spends 33 s a day: **a unit that needs SF10 or slower belongs
on Iris, on Huginn or on a site's own network**, where only the band's 1 % binds. With Imber fitted
each set is six values, 89 B. **An Arke** sends hourly, each sensor's latest reading in its blocks,
51 B a packet, 118 ms at SF7 — some ten packets an hour within fair use; more sensors than that is
Iris's or Huginn's work.

**The gaps:** a downlink every few hours carries the last counter the server holds and a bitmap of
the hours missing; the unit resends them from its ring. **The time:** the unit keeps its ten-minute
marks on its own crystal, set once a day by LoRaWAN's `DeviceTimeReq` (1.0.3) — the network's GPS
time, to within a tenth of a second — and the server stamps nothing but the arrival; the age gives
the time measured, as at Iris. **Settings from afar** ride a downlink the same way, signed under the
unit's key as an acknowledgement's setting is, one at a time and a link setting on trial (§6); the
firmware and the register set never. **The boot log** is asked by the same downlink and comes up as
its two packets of 47 B, inside the network's 51 B at any spreading factor.

## 8 Capacity

The acknowledgements are the receiver's air: 14 B is 46 ms at SF7, so h1.7's 10 % holds ~7 800 an
hour — ~1 300 units at six an hour, ~7 800 at one; ~360 and ~2 200 at SF9. **Carrying data onward
over LoRa is not done**: the radio is the last hop, the way on is the internet or the station.
