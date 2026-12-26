"""The scintillation boards' charge stages and the ruler read through them. Run as it stands (numpy).

One THS4551 a channel, one feedback path: the detector on IN-, Rf || (Cf + Rs) back to it from OUT+, IN+ and
VOCM on the converter's VCM. The two outputs move opposite ways, so a charge Q is a step of 2 Q / Cf between
them and the driven input stays where it is.

Sources: THS4551 (TI SBOS778D): 130 MHz of gain-bandwidth, 3.4 nV/rtHz, 15 nV/rtHz of output common-mode noise
(3 V table); 8 ohm of open-loop output, rising like 0.16 uH (Fig. 9-3). MICROFC-60035 (onsemi MICROC-SERIES/D
Rev. 10): 3400 pF, 95 ns of recharge, a cell 0.447 pC at 2.5 V. AD9251 (Rev. B): 74.3 dBFS.
GUESS: a second pole of the amplifier at 600 MHz; how the chip's 3.4 nF splits into cells and wiring; the
cells an MeV fires, from the light each head is taken to collect."""
import cmath, math
import numpy as np

LSB = 2.0 / 2 ** 14                                   # volts between the converter's pins
CONVERTER = 2 ** 13 / math.sqrt(2) / 10 ** (74.3 / 20)                                    # its own noise, LSB
CELL, RECHARGE = 0.447e-12, 95e-9

def par(*z):
    return 1 / sum(1 / x for x in z)

def loop(source, cf, rf, rs):
    """The least phase margin and the amplifier's noise at the converter's pins, LSB."""
    margin, last, noise, f = 180.0, 0.0, 0.0, 1e4
    while f < 5e8:
        s = 2j * math.pi * f
        gain = 2 * math.pi * 130e6 / s / (1 + s / (2 * math.pi * 600e6))
        zin, zf = par(source(s), 1 / (s * 1.2e-12)), par(rs + 1 / (s * cf), rf)
        load = 24.9 + 1 / (s * 300e-12)                                   # one arm of the network at the pins
        out = par(zf + zin, load)
        beta = out / (out + (8 + s * 0.16e-6) / 2) * zin / (zf + zin)
        t = gain * beta / 2
        if last >= 1 > abs(t):
            margin = min(margin, 180 + math.degrees(cmath.phase(t)))
        closed = abs(t / (1 + t) / (1 + s * 49.8 * 150e-12))
        own, common = 3.4e-9 * 2 * abs((zf + zin) / zin), 2 * 15e-9 / math.hypot(1, f / 40e6)
        noise += (own ** 2 + common ** 2) * closed ** 2 * f * 0.01
        last, f = abs(t), f * 1.01
    return margin, math.sqrt(noise) / LSB

def sipm(wiring, quench):
    """The chip, its cells behind their quench resistors, and the 4.7 ohm + 10 nF beside the amplifier."""
    return lambda s: par(1 / (s * wiring), quench + 1 / (s * 3.4e-9), 4.7 + 1 / (s * 10e-9))

def tube(node, anode):
    """The photomultiplier's anode behind its 1 kohm; 33 pF beside the amplifier."""
    return lambda s: par(1 / (s * (node + 33e-12)), 1000 + 1 / (s * anode))

CHIPS = [sipm(c, r) for c in (50e-12, 200e-12, 600e-12) for r in (15, 28)]
TUBES = [tube(c, a) for c in (5e-12, 12e-12) for a in (8e-12, 30e-12)]

def ruler(step, tau, noise, rate, seconds=24, seed=1):
    """N = 4/3 k4/k3 as the firmware takes it: every 16th sample, blocks of 256 us less their mean, a second."""
    rng, fs = np.random.default_rng(seed), 21 * 2 ** 21 / 16
    size, blocks = round(256e-6 * fs), int(fs / round(256e-6 * fs)) * seconds
    y, keep = np.full(blocks, rate * tau * step), np.empty((size, blocks), np.float32)
    for i in range(-int(8 * tau * fs) - 2, size):
        n, new = rng.poisson(rate / fs, blocks), np.zeros(blocks)
        for j in range(n.max()):
            hit = np.nonzero(n > j)[0]
            new[hit] += np.exp(-rng.random(hit.size) / (fs * tau))
        y = y * math.exp(-1 / (fs * tau)) + step * new
        if i >= 0:
            keep[i] = np.rint(y + rng.normal(0, noise, blocks))
    d = (keep - keep.mean(0)).astype(np.float64).reshape(size, seconds, -1)
    m2, m3, m4 = ((d ** p).mean((0, 2)) for p in (2, 3, 4))
    return (4 / 3 * (m4 - 3 * m2 ** 2) / m3).std() / step

def full_scale(step, tail, decay, cells):
    """MeV at which the pulse's peak reaches 2^13: the light's decay, the cell's recharge and the tail in a row."""
    k = (1 / decay, 1 / RECHARGE, 1 / tail)
    t = np.arange(0, 10 * max(tail, decay), 1e-9)
    pulse = sum(np.exp(-a * t) / math.prod(b - a for b in k if b != a) for a in k) / (decay * RECHARGE)
    return 2 ** 13 / (step * cells * pulse.max())

# name: Cf, Rf, Rs, what stands on the node, the light's decay, cells an MeV
STAGES = {"the crystal's SiPM": (2e-9, 750, 15, CHIPS, 1e-6, 947 / 0.662),
          "the block's SiPM": (3e-9, 200, 15, CHIPS, 285e-9, 962),
          "the photomultiplier": (20e-12, 4990, 0, TUBES, None, None)}

if __name__ == "__main__":
    print(f"the converter's own noise {CONVERTER:.2f} LSB")
    sipms = []
    for name, (cf, rf, rs, sources, decay, cells) in STAGES.items():
        runs = [loop(z, cf, rf, rs) for z in sources]
        margin, noise = min(r[0] for r in runs), max(r[1] for r in runs)
        floor, step = math.hypot(noise, CONVERTER), 2 * CELL / cf / LSB
        print(f"{name}: tail {rf * cf * 1e9:.0f} ns, node {2 / (2 * math.pi * 130e6 * cf):.1f} ohm, "
              f"phase margin {margin:.0f} deg, amplifier {noise:.2f} LSB, floor {floor:.2f} LSB")
        if cells:
            sipms.append((step, rf * cf, floor))
            print(f"    one cell {step:.2f} LSB, full scale {full_scale(step, rf * cf, decay, cells):.1f} MeV")
    print("the ruler, rms: one second / the firmware's mean, 64 s, 512 s in the cold")
    for rate in (2e4, 1e5, 3e5, 1e6, 3e6, 1e7, 3e7):
        many = math.sqrt(512 if rate < 1e5 else 64)
        row = [ruler(*stage, rate) for stage in sipms]
        print(f"  {rate:7.0e} cells/s   " + "   ".join(f"{100 * r:5.1f} % / {100 * r / many:4.1f} %" for r in row))
