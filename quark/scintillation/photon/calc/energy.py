"""How finely Photon's two sensors read an energy, how long the pulses are, and what the cold does to the
crystal's light. Run as it stands (numpy).

An energy is the area of the 128 samples after the crossing, less the channel's baseline. The PIN's noise is
carried through its own chain into that area: 10 pF || 4.7 Mohm on each segment, the CR with its pole-zero at
1.5 us, the second stage's 0.65 MHz.

Sources: LTC6268 (Analog Devices): 4.3 nV/rtHz, 0.45 pF; the quadrant's 42 pF a segment at 25 V, 25 pF at
70 V, and its leakage, SCINTILLATION.md; the SiPM's cells and its range, charge_stage.py. The crystal's light
and its two decays by temperature: J. D. Valentine, thesis, University of Michigan, 1993, DOE/OR/00033-T542,
tables 4.3 and 5.2; everywhere else its light is one decay of 1 us, the makers' figure.
GUESS: the light each sensor collects, 947 cells and 8 600 electrons at 662 keV."""
import math
import numpy as np
from charge_stage import CELL, LSB, RECHARGE, STAGES, full_scale

FS, Q, K = 21 * 2 ** 21, 1.602e-19, 1.38e-23
CELLS, PAIRS, ALL_CELLS = 947 / 662, 8600 / 662, 18980               # a keV: cells fired, electrons in the PIN
LIGHT, TAIL, POLE, WINDOW = 1e-6, 1.5e-6, 0.65e6, 128 / FS
CF, RF = 10e-12, 4.7e6
T, LONG = np.arange(0, WINDOW, 1e-9), np.arange(0, 40e-6, 2e-9)
# deg C: all the light, 1 at 20; the rise, the fast and the slow part, each its share and its time in us
CRYSTAL = {-40: (1.055, (-0.112, 0.278), (0.641, 1.31), (0.467, 11.3)),
           -20: (1.051, (-0.034, 0.061), (0.599, 0.989), (0.432, 7.77)),
           0: (1.028, (-0.026, 0.037), (0.610, 0.784), (0.413, 4.31)),
           20: (1.0, (-0.020, 0.025), (0.616, 0.710), (0.402, 3.26)),
           40: (0.965, (-0.014, 0.014), (0.650, 0.644), (0.362, 2.96)),
           50: (0.942, (-0.012, 0.013), (0.717, 0.628), (0.293, 2.63))}

def pulse(t, light, tail):
    """The light's decay on the stage's tail; 1 is the step a flash of the same charge would make."""
    return np.where(t < 0, 0, (np.exp(-t / tail) - np.exp(-t / light)) * tail / (tail - light))

def crystal(t, celsius):
    total, *parts = CRYSTAL[celsius]
    return total * sum(a * pulse(t, us * 1e-6, TAIL) for a, us in parts) / sum(a for a, _ in parts)

def width(t, y):
    above = np.nonzero(y >= y.max() / 2)[0]
    return t[above[-1]] - t[above[0]]

def scatter():
    """Of an area, against the bare count of its photons: a late one leaves less of itself in the window."""
    share, when = 1 - np.exp(-(WINDOW - T) / TAIL), np.exp(-T / LIGHT) * 1e-9 / LIGHT
    return math.sqrt((when * share ** 2).sum()) / (when * share).sum()

def pin_noise(segments, picofarads, leakage, celsius):
    """keV in one energy: the amplifiers' voltage, their resistors, the diode's leakage, all together."""
    df = 10.0
    f = np.arange(df, 12e6, df)
    s = 2j * math.pi * f
    step = np.abs(TAIL / (1 + s * TAIL) / (1 + s / (2 * math.pi * POLE)))            # a charge through the chain
    area = np.abs(np.sinc(f * WINDOW)) * WINDOW
    signal = pulse(T, LIGHT, TAIL).sum() * 1e-9 * Q * PAIRS
    def rms(density):
        return math.sqrt(((density * step * area) ** 2).sum() * df) / signal
    volts = rms(4.3e-9 * math.sqrt(segments) * (picofarads * 1e-12 + CF + 0.45e-12) * np.abs(s))
    ohms = rms(math.sqrt(segments * 4 * K * (273 + celsius) / RF))
    amps = rms(math.sqrt(2 * Q * leakage))
    return volts, ohms, amps, math.sqrt(volts ** 2 + ohms ** 2 + amps ** 2)

if __name__ == "__main__":
    for name, light, tail in (("the crystal", LIGHT, TAIL), ("the block", 285e-9, 600e-9)):
        own, apart = width(LONG, pulse(LONG, light, tail)), 0.0
        while width(LONG, pulse(LONG, light, tail) + pulse(LONG - apart, light, tail)) < 1.5 * own:
            apart += 2e-8
        print(f"{name}: {own * 1e6:.1f} us wide at half height, {own * FS:.0f} samples; "
              f"two of a height show as two from {apart * 1e6:.1f} us on")
    cf, rf, rs, _, light, cells = STAGES["the crystal's SiPM"]
    end = full_scale(2 * CELL / cf / LSB, rf * cf, light, cells)
    print("the crystal against 20 C: its light in the area, the pulse's width, the SiPM channel's end")
    at20, late = crystal(LONG, 20), np.searchsorted(LONG, WINDOW)
    for celsius in CRYSTAL:
        y = crystal(LONG, celsius)
        print(f"    {celsius:4d} C   {y[:late].sum() / at20[:late].sum():4.2f}   "
              f"{width(LONG, y) / width(LONG, at20):4.2f}   {end * at20.max() / y.max():.1f} MeV")
    print(f"the areas' ratio, SiPM to PIN: {CELLS * CELL / (PAIRS * Q) * (2 / cf) / (49.9 / CF):.0f}")
    print("the PIN's noise in an energy, keV rms: voltage, resistors, leakage, all")
    for name, *case in (("the quadrant at 25 V, 25 C", 4, 42, 1.2e-9, 25), ("  +60 C", 4, 42, 24e-9, 60),
                        ("  +85 C", 4, 42, 220e-9, 85), ("  at 70 V, 25 C", 4, 25, 1.7e-9, 25),
                        ("one diode of the same area", 1, 168, 1.2e-9, 25)):
        print(f"    {name:28s}" + "  ".join(f"{p:4.0f}" for p in pin_noise(*case)))
    noise = pin_noise(4, 42, 1.2e-9, 25)[3]
    print("what each sensor adds to a line's width at half height; how low the SiPM's cells read")
    for kev in (662, 1461, 2615, 2900, 14000):
        low = kev * CELLS / ALL_CELLS * RECHARGE / 2 / (LIGHT + RECHARGE)
        print(f"    {kev:5d} keV   SiPM {235.5 * scatter() / math.sqrt(kev * CELLS):4.1f} %"
              f"   PIN {235.5 * noise / kev:4.1f} %   {100 * low:.1f} %")
