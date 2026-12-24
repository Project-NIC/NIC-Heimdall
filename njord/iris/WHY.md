<div align="center">

# Iris and Arke: why not

**The graveyard: what was weighed and set aside, and why.**

↑ [Iris](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

The graveyard of the board and of Njord's link: what was weighed and left, and why.

## A NOD for Iris

Iris as a NodBus unit would carry a fleet's zeros on every frame. Left for one ModBus slave.

## Each field sensor as its own slave

Iris answering for every field sensor at its own ModBus address, invisible to the station: a ModBus
type has four NUMBERs, so four units of one kind fill it. Left for one slave carrying multi-sensor
blocks keyed by the unit's number.

## A queue that Palatine empties

A queue read with removal loses its record when a read is lost on the bus. Left for a window a unit
holding its latest record.

## A gateway of its own, bought — superseded by the one board

Huginn was a bought ESP32-S3 kit with an SX1262: a third processor, a third firmware and a board
that could not sit on the arm. One board serves both.

## One board with Arke — superseded by two

Iris and Arke were one board with two roles, found at the first start from the output's current.
The receiver wants a second radio, Wi-Fi and Ethernet; Arke wants a second 485 pair, a switched feed
and a GNSS, and none of the other's. Each board now has one list of parts and no variants.

## Fitting less where less is used

Iris with one radio and no Ethernet, Huginn with two: a list of parts for each combination, for a
few cheap chips saved. The sealed connectors cost more than the parts. One board, always whole.

## A sealed Ethernet socket

A screwed RJ45 with its cap costs many times the chip behind it. An ordinary jack inside and the
cable through a gland do the same.

## Power over Ethernet

It would want an isolated converter from 48 V on a board that 5 V or 12 V feeds.

## Three processors — superseded by one

Iris and Arke stood on the STM32H523, Ratatoskr on the STM32U535 and Huginn on an ESP32-S3: three
toolchains and three ports of one link. The `nRF54LM20A` sleeps with all its RAM at 4.3 µA, takes
its firmware over USB and comes in one module with Wi-Fi beside it.

## A buck-boost at the board's input

Its inputs are 5 V and 12 V, both over 3.3 V, so a buck alone serves, and TI's `TPS63900` and
`TPS63020` end at 5.5 V in. The house buck takes 36 V.

## Giving the bus up after 30 seconds

A receiver that hears nothing on its 485 pair for 30 s starts its Wi-Fi, but goes on listening on
the pair: after a power cut Palatine may take longer to speak, and a receiver that had stopped
listening would be lost to the station. The receiver costs a milliampere.

## LoRaWAN's 4 B MIC

The professionals' AES-CMAC MIC of 4 B was proposed; the station's own 8 B HMAC-SHA-256 tag was kept
— one construction and one library with the station, 4 B more on the air.

## The downlink refused whole

The head's modem stays out-only (`../../core/WHY.md`); Njord's acknowledgement may carry a value or
two, signed, and nothing more — never the registers, never the firmware over a public band.

## Slowing the packets by polling through the air

Palatine polling each field sensor through the radio: ten sensors every minute at SF9 would pass the
1 %; packed and pushed, the same in ~48 B is 0.5 %.

## Links without LoRa

Meteor-burst (as the US snow network SNOTEL reported its mountain stations on ~40–50 MHz) and HF
data modems carry a few dozen bytes an hour over hundreds of km without a satellite — on licensed
frequencies with a master station's antennas; the licence-free bands near give ~10 mW. Islands keep
the Mayak's satellite IoT (`LR1121`, Kinéis).

## One address space for the station's arms and the field's

Every sensor on every Arke at an address no other sensor of the station has. A house type has four
numbers, so an Arke's Ceres would take them from the station's own, and bought sensors would need a
common plan. Left for addresses that are each Arke's own and a table at Iris that names a sensor by
Arke's number and its address.
