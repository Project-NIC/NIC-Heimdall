#!/usr/bin/env python3
"""
NIC-Tesla — the filters of the module's program, designed and checked.

DETECTION.md names the lengths and what they do; this designs each at that length and says what it
keeps and what it lets fold. The converter gives 2^25/24 samples a second. Two half-bands and a step
of four samples to three bring them to 2^18 with the band whole to 110 kHz, where eLoran ends;
half-bands take them down from there; a strip goes the same way with shorter filters; and round
every event one long step of four to three makes 2^20 of the whole band, lifts the droop of the
converter's sinc4 and of the analogue chain (chain.py) and ends the band at 512 kHz.

A step of four to three is one filter at three times the incoming rate, of which every output uses
every third tap, so its length is given in taps an output.

Needs numpy. Run:  python3 filters.py
"""
import math

import numpy as np

import chain

FS = 2 ** 25 / 24


def design(taps, rate, top, stop, want=lambda f: 1.0, weight=1.0, half=False):
    """A symmetric filter, the largest error made as small as it goes; its ripple and what is left."""
    passed, cut = np.linspace(0, top, 600), np.linspace(stop, rate / 2, 1400)
    grid = np.concatenate([passed, cut])
    droop = np.array([1 / want(max(f, 1.0)) for f in passed])
    goal = np.concatenate([1 / droop, np.zeros(len(cut))])
    scale = np.concatenate([droop, np.full(len(cut), weight)])
    middle = (taps - 1) / 2
    place = middle - np.arange(taps // 2)                        # the distance of each pair of taps
    shape = 2 * np.cos(2 * np.pi * np.outer(grid / rate, place))
    if taps % 2:
        shape = np.column_stack([shape, np.ones(len(grid))])
    fixed = np.zeros(len(grid))
    if half:                                                     # the middle tap 1/2, every other 0
        fixed += .5
        shape = shape[:, [i for i, p in enumerate(place) if p % 2 == 1]]
    w = scale.copy()
    for _ in range(60):
        h = np.linalg.lstsq(shape * w[:, None], (goal - fixed) * w, rcond=None)[0]
        error = abs(shape @ h + fixed - goal) * scale
        w *= (.2 + error / error.max()) ** .6
        w /= w.mean()
    out = shape @ h + fixed
    level = out[:len(passed)] * droop
    return (20 * math.log10(level.max() / level.min()),
            20 * math.log10(abs(out[len(passed):]).max()), shape.shape[1])


def main():
    print("the ladder, per rod")
    for name, rate, taps, top in (("÷2 from 2^25/24", FS, 23, 110e3),
                                  ("÷2 from 699 kSPS", FS / 2, 63, 110e3),
                                  ("÷2 from 2^18", 2 ** 18, 63, 52e3)):
        ripple, left, n = design(taps, rate, top, rate / 2 - top, half=True)
        print(f"  {name:18s} {n:3d} different taps: {top / 1e3:.0f} kHz kept within "
              f"{ripple:.4f} dB, what folds onto it {left:.0f} dB")
    top = 110e3
    ripple, left, _ = design(3 * 44, 3 * FS / 4, top, 2 ** 18 - top)
    print(f"  {'4:3 to 2^18':18s}  44 taps an output: {top / 1e3:.0f} kHz kept within "
          f"{ripple:.4f} dB, from {(2 ** 18 - top) / 1e3:.0f} kHz {left:.0f} dB")
    print("a strip of 16 kHz, once it is mixed to zero")
    for rate, taps in ((FS, 7), (FS / 2, 7), (FS / 4, 11), (2 ** 17, 19), (2 ** 16, 55)):
        ripple, left, n = design(taps, rate, 8192, rate / 2 - 8192, half=True)
        print(f"  ÷2 from {rate / 1e3:7.1f} kSPS {n:3d} different taps: {left:.0f} dB")
    ripple, left, _ = design(3 * 12, 3 * FS / 8, 8192, 2 ** 17 - 8192)
    print(f"  4:3 to 2^17        12 taps an output: {left:.0f} dB")

    n, length, loss, _ = chain.antenna(200, 10, 800, 2.5)
    parts = dict(chain.PARTS)

    def droop(f):
        def whole(x):
            zf1, a2, _, _ = chain.stages(x, length, loss)
            return abs(1j * x / (loss + 2j * math.pi * x * length) * zf1 * a2)
        return (whole(f) / whole(60e3) if f > 60e3 else 1) * math.sqrt(chain.sinc4(f, parts))

    ripple, left, _ = design(3 * 180, 3 * FS, 512e3, 2 ** 20 - 512e3, droop, 20.0)
    print("the whole band round an event, 4:3 to 2^20")
    print(f"  180 taps an output: the droop of {-20 * math.log10(droop(512e3)):.1f} dB lifted, flat "
          f"within {ripple:.2f} dB to 512 kHz, from {(2 ** 20 - 512e3) / 1e3:.1f} kHz {left:.0f} dB")
    print(f"  64 samples of three rods, 1024 events a second: "
          f"{1024 * 64 * 180 * 3 / 1e6:.0f} million multiplications a second")


if __name__ == "__main__":
    main()
