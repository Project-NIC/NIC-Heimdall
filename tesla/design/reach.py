#!/usr/bin/env python3
"""
NIC-Tesla — how far a stroke is heard: what is left of it in the detector's 5–50 kHz.

HARDWARE.md §0.4.2 holds the table this prints, DETECTION.md where the edge lies behind the wave's
front. The model, and what it stands on:

  the stroke  the transmission-line model of §0.4 at v = c/2.5 on a channel of 7 km, the current
              rising in 5 µs and falling in 70
  the way     one mode of the waveguide between the ground and the ionosphere, 74 km high by day and
              87 by night (ITU-R P.684-8, annex). It spreads in two dimensions and round the
              globe, loses 2–5 dB a thousand kilometres by day and 1–3 by night (arXiv 2209.00284),
              and every frequency travels at its own speed, so the pulse draws out and its peak
              falls with it. How strongly a stroke drives the mode is assumed, 0.5 to 1
  near        under a thousand kilometres the inverse distance, with no loss
  heard       the envelope's peak over the threshold, DET_MULT = 4 times the site's background

The check is a stroke recorded by day at four stations, field strengths and all: W. L. Taylor,
J. Res. NBS 64D, 349 (1960), Figure 1. Its current is not known: the model is right where all four
ask for the same one, and the middle loss it is. By night noise.py holds it against two more.

Needs numpy. Run:  python3 reach.py            (~1 s)
"""
import math

import numpy as np

import chain

C, MU0, EARTH = 2.998e8, 4e-7 * math.pi, 6371e3
FS, N = 2.0 ** 20, 2 ** 14
T = np.arange(N) / FS - 1e-3
F = np.fft.rfftfreq(N, 1 / FS)
WAYS = {'day': (74e3, ((5.0, 0.5), (3.5, 0.7), (2.0, 1.0))),       # height; dB/1000 km, excitation
        'night': (87e3, ((3.0, 0.5), (2.0, 0.7), (1.0, 1.0)))}
TAYLOR = ((1250e3, 1.57), (1350e3, 1.43), (1650e3, 0.90), (4480e3, 0.155))      # m, V/m


def stroke(v=C / 2.5, channel=7e3, rise=5e-6, fall=70e-6):
    """Spectrum of the radiation field over conducting ground times the distance, T·m an ampere."""
    t = np.arange(2 ** 16) / 2 ** 22 - 1e-3
    x = np.where(t > 0, t, 0) / rise
    i = x ** 2 / (1 + x ** 2) * np.exp(-x * rise / fall)
    i /= i.max()
    return np.fft.rfft(np.interp(T, t, MU0 * v / (2 * math.pi * C) * (i - np.interp(t - channel / v, t, i))))


def band(low=5e3, high=50e3):
    s = 1j * F / low
    return s / (1 + s) / np.sqrt(1 + (F / high) ** 16)


def envelope(spectrum):
    a = np.fft.fft(np.fft.irfft(spectrum, N))
    a[1:N // 2] *= 2
    a[N // 2 + 1:] = 0
    return np.abs(np.fft.ifft(a))


def peak(spectrum):
    return envelope(spectrum).max()


def half_way(v, o):
    """Where v passes a half of its peak at o on the way up, in samples."""
    j = o
    while j > 0 and v[j] > .5 * v[o]:
        j -= 1
    return j + (.5 * v[o] - v[j]) / (v[j + 1] - v[j])


def edge(v, floor=0.):
    """The node's time (DETECTION.md): by the first peak over a half of the largest and over the floor."""
    o = np.nonzero(v > max(.5 * v.max(), min(floor, .95 * v.max())))[0][0]
    while o + 1 < len(v) and v[o + 1] > v[o]:
        o += 1
    return half_way(v, o)


def field(d, spectrum, height, loss, excited):
    """T an ampere at d metres."""
    return peak(wave(d, spectrum, height, loss, excited))


def wave(d, spectrum, height, loss, excited):
    """The spectrum at d metres, its time counted from the front."""
    if d < 1e6:
        return spectrum / d
    cut = C / (2 * height)
    f = np.maximum(F, 1.05 * cut)
    spread = math.sqrt(d / EARTH / math.sin(d / EARTH)) * np.sqrt(d * C / f) / height
    late = np.exp(-2j * math.pi * d / C * (np.sqrt(f ** 2 - cut ** 2) - f))
    return spectrum / d * spread * excited * 10 ** (-loss * d / 2e7) * late * (F > 1.05 * cut)


if __name__ == '__main__':
    n, L, R, _ = chain.antenna(200, 10, 800, 2.5)
    own = 4 * chain.analyse(n, L, R)['between'](5e3, 50e3)['T']
    heard = stroke() * band()
    print(f"30 kA at 100 km: {np.fft.irfft(stroke(), N).max() * 30e3 / 1e5 * 1e9:.0f} nT, "
          f"in the band {peak(heard) * 30e3 / 1e5 * 1e9:.0f}")
    way = np.concatenate([np.geomspace(1e5, 1e6, 60)[:-1], np.geomspace(1e6, 19.5e6, 90)])
    curves = {k: [np.array([field(d, heard, h, *w) for d in way]) for w in ws] for k, (h, ws) in WAYS.items()}
    print("thousands of km, by the high, the middle and the low loss")
    for limit in (10e-9, 3e-9, 1e-9, 0.3e-9, 0.1e-9, own):
        line = f"{limit * 1e9:6.3f} nT"
        for amps in (30e3, 100e3):
            for name, cs in curves.items():
                r = [way[np.nonzero(c * amps >= limit)[0][-1]] / 1e6 for c in cs]
                line += f" | {amps / 1e3:.0f} kA {name:5s} {r[0]:4.1f} {r[1]:4.1f} {r[2]:4.1f}"
        print(line)
    whole = stroke() * band(1e3, 100e3)
    for w in WAYS['day'][1]:
        fit = [v / C / field(d, whole, WAYS['day'][0], *w) for d, v in TAYLOR]
        print(f"Taylor's stroke at {w[0]} dB: " + " · ".join(f"{x / 1e3:.0f} kA" for x in fit))
    print("the edge behind the wave's front, us, by the three losses; how far the wave turns at 10 kHz")
    for name, (h, ws) in WAYS.items():
        s = math.sqrt(1 - (C / (2 * h) / 1e4) ** 2)
        print(f"  {name:5s} " + " | ".join(f"{d / 1e3:.0f} km " + " ".join(
            f"{(edge(envelope(wave(d, heard, h, *w))) / FS - 1e-3) * 1e6:.0f}" for w in ws)
            for d in (1e6, 2e6, 4e6, 8e6)) + f" | {1e6 / C * 1e4 * (1 / s - s):.1f} turns in 1000 km")
