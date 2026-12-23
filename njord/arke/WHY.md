<div align="center">

# Arke: why

**The graveyard: what was tried, rejected or superseded, and why.**

↑ [Arke](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

## Galvani's boards for the switching

Arke's sensors' feed switched by `G-12-S` and their line by `G-I-M-005` was proposed first. Galvani
is built for the station's feeds: isolated converters and `INA237`s that draw, converters sized for
watts, connectors that would make a small unit large. Left for one small board with the MOD's front
twice and an eFuse.

## Five terminals

12 V, 0 V, A, B and a switched 12 V on one board's edge: superseded by a male input and a female
output, the genders keying the cables.

## One board with Iris

One board with two roles, the role found from the output's current: superseded by a board each
(`../iris/WHY.md`, *One board with Arke*).

## One arm for all the sensors

One pair and one switch: the wind, which must stay fed for its mean and its gusts, kept every other
sensor fed with it. A second arm costs a transceiver, an eFuse and a connector. **Two switches on
one pair** would do with less, but a sensor without its supply may load the line through its
transceiver. **A third arm** would be for the snow radar alone, and arm B holds it.

## One cell and a boost to 12 V

One cell on the nPM1300, as Ratatoskr's, with a boost to 12 V for the reads, would save the bought
BMS and MPPT and their draw. A wind sensor of 0.3–1.2 W, always fed, empties such a cell in a day or
two. The bought sensors take the 12 V pack as it is.

## LTO 6S

Lithium titanate 6S, 10.8–16.8 V, charging deep in frost: no 6S LTO BMS with a stated standby was
found, and a smart one's draw could be the whole budget. Left for sodium-ion 4S charged as LiFePO4,
whose BMS and MPPT are the common LiFePO4 ones.

## A fifth sodium cell

5S to use more of the cell: to 3.8 V a cell it is 19 V, over the `TPS629206`'s 18 V absolute maximum
on the station's 12 V node, and held to 17 V it gains less than 4S's wider window.
