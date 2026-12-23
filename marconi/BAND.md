<div align="center">

# Marconi: the band and what is in it

**What is listened to between 0.5 and 30 MHz, how wide, how often and why.**

↑ [Marconi](README.md) · [NIC-Heimdall](../README.md)

</div>

---

## The band

**0.5 to 30 MHz, all of it at once.** The highest frequency the F layer sends straight back,
`foF2`, moves between some 3 and 13 MHz; on a slanting path a wave of several times that comes
back, to 30 MHz and over in years of a strong Sun.

| edge | why there |
|---|---|
| **0.5 MHz** | the medium waves open at night and close by day, and that daily change is itself the measurement. What is lower is [Jansky's](../jansky/README.md) |
| **30 MHz** | `WWV` on 20 and its trial on 25 MHz, the amateurs' beacons on 18, 21, 24.9 and 28.2, and the hours when the upper bands open at all |

**The top 3 MHz are the weakest:** the filter already takes 5 dB there and what lies above 37 MHz
folds back onto them ([`HARDWARE.md`](HARDWARE.md) §3).

## What is listened to

| what | where, kHz | what it gives |
|---|---|---|
| time stations: `WWV`, `WWVH`, `BPM` | 2500 · 5000 · 10 000 · 15 000, `WWV` also 20 000 and 25 000 | level, the layer's movement, the minute as text |
| `RWM` | 4996 · 9996 · 14 996 | the same |
| `CHU` | 3330 · 7850 · 14 670 | the same |
| the amateurs' beacons, five frequencies, eighteen stations in turn | 14 100 · 18 110 · 21 150 · 24 930 · 28 200 | the mark and four powers; the place is in the program, so the path is known |
| `WSPR` | near the lower edge of each amateur band | the mark, the place, the power |
| `NAVTEX` | 4209.5 | the warnings as text |
| the Russian channel markers, a pair by day and by night | 4625; 5448 and 3756; 5367 and 3363.5 | level; the ratio of two frequencies of one transmitter |
| broadcasts | their bands | level |
| sounders | the whole band, sweeping | the trace: the highest frequency and the height |

**Whatever is heard for long gets into the unit's table by itself**, up to 1024. Amateurs, ships and
aircraft are not listened to: of their bands there is the level.

**One transmitter on several frequencies is worth more than several transmitters.** Its power and
its path are the same for all, so the ratio of two levels is the ionosphere alone. With three, 5,
10 and 15 MHz, one has also how the loss changes with frequency.

## How wide

| the look | how wide | how often | for what |
|---|---|---|---|
| **the coarse one** | 65.5 kHz a channel, the whole band | without a pause | sounders, the levels, the spectrum; the narrow places are cut from it |
| **the fine one** | 8 Hz | an eighth of every second, the whole band | the level of each station, the 4096 parts of the spectrum |
| **the search** | 200 Hz | 1.5 MHz at a time for 15 s, the whole band in 5 minutes | new stations and what they are |
| **a narrow place** | as the station needs, 100 Hz to 6 kHz | without a pause | time codes, `NAVTEX`, beacons, the movement of the layer |

**65.5 kHz does not separate one transmission from another,** so nobody's traffic can be followed
from the coarse look. A narrow place is opened only on what the search has recognised as public.

## How often

| what changes | how fast | the unit |
|---|---|---|
| the level of a station by fading | 0.1 Hz of spread when quiet, 1 Hz when disturbed, in middle latitudes (ITU-R F.1487, Annex 3) | ten stations without a pause, one figure for a minute |
| a flare's onset | seconds to minutes | every station each second |
| the travelling waves of the layer | 10 to 60 minutes | the movement each second |
| a sounder's sweep | 100 kHz/s and the like | the coarse look, some 130 000 values a second in each channel |
| the noise of the site | hours | ten strips, each 5 minutes (after Report ITU-R SM.2155) |

## Strong and weak together

A strong broadcast and a distant time station stand 60 to 80 dB apart. **They do not disturb one
another as long as the sum fits the converter,** because a station is read in 8 Hz and the
converter's noise is spread over 33.5 MHz: 66 dB less of it falls into one step.

What is left are the products the board makes of strong stations: twice and three times a
frequency, and mixes of two. **Such a product looks like a station and always follows its
parents,** two or three decibels for each of theirs. The search knows the frequencies where they
fall and watches whether they follow; a real transmitter fades by itself. `WWV`'s 10 and 15 MHz lie
exactly on twice and three times its own 5, so the frequency alone must not decide.
