#!/usr/bin/env python3
"""
Photon and Positron — the converter's words into the module: their time, and what fifteen lines that
turn at once do to the module's ground through two headers that have none among them (HARDWARE.md,
The converter's port). Each header pin is a straight wire with its own and mutual inductance, each
line a driver with its resistor into a pin's capacitance; the currents return by the ground pins
alone, or by the supplies' pins as well, which stand on capacitors at both ends.

Needs numpy. Run:  python3 port.py
"""
import numpy as np

F = 21 * 2 ** 22                          # words a second
T = 1e9 / F                               # ns
VIH, VIL = 2.0, 0.8                       # the module's inputs at 3.3 V (RK3506J datasheet Rev 1.1, Table 3-3)
GATE = 0.6, 1.6                           # SN74AUC2G34 at 1.8 V (SCES514B)
OUT = 3.1                                 # AD9251, the clock's edge to the data, typical (Rev. B, Table 4)
HEIGHT, RADIUS = 11.0, 0.36               # mm: a post and its socket, reckoned
DRIVER, PIN = 30.0, 12e-12                # ohm, farad: an output and a pad with its track, reckoned
EDGE = 1.5e-9                             # s: a driver's own edge, reckoned
CLK_R = 33.0


def pin(header, n):
    """Where pin n stands, mm: J8002 at one long edge of the module, J8001 at the other."""
    return (n - 1) // 2 * 2.54, (0 if header == 8002 else 35.0) + (0 if n % 2 else 2.54)


def inductance(p):
    d = np.hypot(*(np.subtract.outer(p[:, k], p[:, k]) for k in (0, 1)))
    np.fill_diagonal(d, 1.0)
    x = HEIGHT / d
    m = 0.2 * HEIGHT * (np.arcsinh(x) - np.hypot(1, 1 / x) + 1 / x)
    np.fill_diagonal(m, 0.2 * HEIGHT * (np.log(2 * HEIGHT / RADIUS) - 1))
    return m * 1e-9


LINES = [pin(8002, n) for n in range(1, 18)]                      # D0 to D15, the clock
GROUND = [pin(8002, n) for n in (30, 44)] + [pin(8001, n) for n in (1, 37, 39)]
SUPPLY = [pin(8001, n) for n in (2, 4, 34, 36, 38)]


def edge(turn, series, supplies):
    """turn: +1, -1 or 0 for each of the sixteen lines. Returns the module's ground, the clock while
    high and while low, the still lines' ends, and how long after the edge the last line is good."""
    p = np.array(LINES + GROUND + (SUPPLY if supplies else []))
    inv = np.linalg.inv(inductance(p))
    turn = np.array(turn, float)
    first = np.where(turn > 0, 0.0, 1.0)
    r = np.r_[np.full(16, DRIVER + series), DRIVER + CLK_R, np.full(len(p) - 17, 0.05)]
    i, v = np.zeros(len(p)), 3.3 * np.r_[first, 0.0]
    dt, period, start = 5e-12, T * 1e-9, (GATE[0] + OUT) * 1e-9
    t = np.arange(int(2 * period / dt)) * dt
    out = np.empty((len(t), 18))
    for k, now in enumerate(t):
        phase = now % period
        clock = np.clip(phase / EDGE, 0, 1) - np.clip((phase - period / 2) / EDGE, 0, 1)
        drive = 3.3 * np.r_[first + turn * np.clip((now - start) / EDGE, 0, 1), clock]
        e = np.r_[drive - v, np.zeros(len(p) - 17)] - r * i
        ground = (inv @ e).sum() / inv.sum()
        i = i + inv @ (e - ground) * dt
        v = v + i[:17] / PIN * dt
        out[k] = np.r_[ground, v]
    clk, late = out[:, 17], t > start
    good = 0.0
    for n in range(16):
        if turn[n]:
            y = out[:, 1 + n]
            bad = (y < VIH if turn[n] > 0 else y > VIL) & late & (t < start + period)
            good = max(good, (t[bad][-1] - start) * 1e9 if bad.any() else 0.0)
    still = out[:, 1:17][:, turn == 0]
    return (out[:, 0], clk[late & (t < period / 2)].min(),
            clk[(t > period / 2 + 2.2e-9) & (t < period)].max(), still, good)


if __name__ == '__main__':
    print(f'{F / 1e6:.6f} million words a second, {T:.2f} ns each')
    print(f'the module wants a high over {VIH} V and a low under {VIL} V\n')
    cases = (('fifteen up', [1] * 15 + [0]), ('fifteen down', [-1] * 15 + [0]),
             ('seven up, seven down', [1, -1] * 7 + [1, 0]))
    worst = {}
    for series in (33, 100, 150):
        for name, turn in cases:
            for supplies in (False, True):
                g, high, low, still, good = edge(turn, series, supplies)
                worst[series] = max(worst.get(series, 0), good)
                print(f'{series:4d} ohm  {name:21s} returns by {"ground and supplies" if supplies else "ground alone":20s}'
                      f'ground {g.min():5.2f} to {g.max():4.2f} V   clock high ≥ {high:4.2f}, low ≤ {low:4.2f}'
                      f'   good {good:4.2f} ns after the edge')
    print('\nthe clock reaches the module some 0.4 ns after its own edge at the H523')
    for series, good in worst.items():
        print(f'{series:4d} ohm: setup {T + 0.4 - GATE[1] - OUT - good:4.1f} ns, hold {GATE[0] + OUT - 0.4:4.1f} ns, '
              'the converter typical, its own delay at zero')
