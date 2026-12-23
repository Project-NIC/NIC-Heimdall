<div align="center">

# Pascal: why not

**The graveyard: what was weighed and set aside, and why.**

↑ [Pascal](README.md) · [NIC-Heimdall](../README.md)

</div>

---

Rejected alternatives and superseded states, with the reason. Nothing returns from here and
nothing is deleted from it.

## `LINE_EN` on PE3 — superseded

A GPIO pulled to run, kept for the bench. **At a unit end nothing switches the Galvani boards**:
`LINE_EN` is 10 kΩ to 3.3 V in the socket and PE3 is free.

## A magnetometer riding along — not fitted

Mechanically free — same board, same oil — but **at 200 m near an island it is not a tsunami
sensor**: a wave's magnetic signal scales with the whole water column and wants the slope toe,
kilometres down. The magnetometer is Gauss.

## The gauge in the oil, reading the water through the wall — superseded

The fill expands with temperature more than the wall: **a pressure change in the hours band the
gauge cannot tell from the water**. A threaded sensor body through the tube now puts the gauge in
the water; the fill only protects the electronics.

## One to eight gauges, a fan on the source sector — superseded

The count ran 1 (detection) · 2 · 3 (bearing) · 4–5 (the fan on the source-facing sector) · 8
(the ring, for two arcs). Now a ring of 4, 8 or 12 round the island, Gauss's rule too; **twelve is
the ceiling because every sonde is a laid cable**.

## `0x0013 MUX` — gone

Selected which supply byte streamed; it went with the streamed byte (`../core/WHY.md`), and
`0x0013` is free.

## The PLL reference — 16, 4 and 2 MHz refused; `HSITRIM` set once — superseded

Gauss's loop and history: the refused references with their pull ranges, and the trim that now
steps whenever `FRACN` nears its window's edge, are in `../gauss/WHY.md`.

## The pressure arithmetic on a crystal's lid — out

"~2 GPa at 30 bar" for a 0.1 mm lid over a 2.5 mm span **did not scale with the pressure**; the
rule stands without it — a crystal is a gas cavity and this body has no gas.

## A stainless body built around the `MS5837` — superseded

A stainless-membrane depth sensor in a stainless threaded body around an `MS5837-30BA`-class gauge,
"sourced by the builder". **The `MS5837` has a gel face and no such body exists around it.** What
the catalogues have is Keller's 4LD transmitter in a threaded housing, another chip with another
protocol, and that is the gauge (`HARDWARE.md`, *The gauge*).

## The `MS5837-30BA` in a `Bar30` housing — out

The gel dissolves under water. Its maker wants it dry for two hours a day and says a long stay under
water may damage it (the `Bar30`'s product page); a user's had water inside and was dead after a
week, and the maker's people named the gel as the cause (its forum, threads 20255 and 21312). It is
cheaper, and a pod is lifted by a boat.

## The alarm against the last hour's mean — superseded

The mean lags the tide by half an hour: a twelve-hour tide of 1 m either side stands up to 25 mbar
from it, over the 10 mbar threshold, on every rise and fall. The line through two half-hours follows
it (`FIRMWARE.md` §5).

## The `Bar100XT` for more depth — no use

The same part for 100 bar has a step three times as coarse, and the cable, not the gauge, ends the
sonde's depth.
