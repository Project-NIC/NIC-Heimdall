#!/usr/bin/env python3
"""
NIC-Tesla — one channel's chain, end to end: the clip field and the noise floor from the parts.

HARDWARE.md §0.2 gives the parts and §0.4 / §5 the two numbers they make: the field that clips the
converter and the field-referred noise floor. This computes both from the parts, frequency by
frequency, the way the document reasons about them:

  rod      EMF = jω · (N·A·µ_eff) · B, the loop closed by S1's virtual short through R_w + 2·Rs1
  S1       differential transimpedance Z_f1 = Rf1 ∥ Cf1; noise e_n × (1 + Z_f1/Z_src) with Z_src the
           coil ∥ its 126 pF, √(4kT·Rf1), i_n·Rf1, and the loop resistance's √(4kT·R)
  between  Cin in series with the 990 Ω per leg, the two-section ladder (R1·C1, R2·C2, C across the
           pair), Rg into S2's summing node — solved as the circuit, not as poles
  S2       ×Rf2 ∥ Cf2 on that current, and its own 17 nV/√Hz at the output
  relay    closed, a second leg across each Rf1 and Cf1, 242 Ω and 560 pF (HARDWARE.md §2)
  ADC      two terms, fitted to SBASAM0B Table 6-2, max speed, OSR 12 to 256 within 3 %: 21.9
           nV/√Hz, flat, and the modulator's shaped noise, a third-order rise that the decimation leaves as
           sin⁶(π·f/f_DATA), scaled so that the two make the sheet's 65.1 µV at OSR 12. The sinc4
           attenuates the signal towards the band top and the node's FIR lifts it back, this noise
           with it, so the floor is taken after that flattening. An ADS127L18 averages two channels
           a rod (SBASAM0B §7.4.8), 3 dB off both terms

Every figure is differential, as the document writes them. µ_eff and L come from rod_calc.py, so
the floor and the clip follow the rod actually built.

Needs nothing but Python. Run:  python3 chain.py
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rod_calc

KB, T = 1.380649e-23, 300.0

PARTS = dict(               # HARDWARE.md §0.2, differential where the document says so
    Rf1=4420.0, Cf1=31e-12,                    # S1, differential
    Rs1=15.0,                                  # per leg, in series with the coil
    C_in=126.2e-12,                            # the winding's 125 pF and S1's 1.2 pF
    e_n=3.3e-9, i_n=0.5e-12,                   # THS4551
    Cin=33e-9, R1=270.0, C1=330e-12, R2=390.0, C2=330e-12, Rg=330.0,   # per leg; C1, C2 across the pair
    Rf2=2000.0, Cf2=68e-12,                    # S2, per leg
    e_s2=17e-9,                                # S2's own noise at its output
    e_adc=21.9e-9, n_adc=65.1e-6,              # the converter: its flat density, its whole noise
    f_data=2.0 ** 25 / 24, osr=12,             # the sinc4
    V_fs=4.096,                                # ±4.096 V differential
    f_lo=5e3, f_hi=512e3,
)

# the range relay closed: per leg 2.21 kΩ ∥ (22 + 220) Ω and 62 + 560 pF, written differential
CLOSED = dict(PARTS, Rf1=2 * 2210.0 * 242.0 / (2210.0 + 242.0), Cf1=(62e-12 + 560e-12) / 2)
# the ADS127L18, two channels averaged for each rod
PAIRS = dict(PARTS, e_adc=PARTS['e_adc'] / math.sqrt(2), n_adc=PARTS['n_adc'] / math.sqrt(2))

STRIPS = ('low', 8e3, 24e3), ('middle', 248e3, 264e3), ('high', 496e3, 512e3)


def par(a, b):
    return a * b / (a + b)


def stages(f, L, R_loop, p=PARTS):
    """(S1 transimpedance V/A, the S1 output → converter voltage gain, Z_f1, Z_src) at f."""
    w = 2 * math.pi * f
    jw = 1j * w
    Zf1 = par(p['Rf1'], 1 / (jw * p['Cf1']))
    Zcoil = R_loop + jw * L
    Zsrc = par(Zcoil, 1 / (jw * p['C_in']))
    # half-circuit of the differential network between S1 and S2: per leg Cin, R1, then C1 across the
    # pair (2·C1 to the midpoint), R2, 2·C2, Rg into the virtual ground; S2's per-leg Rf2 ∥ Cf2.
    # Solve from the summing node backwards for the input impedance and the current split.
    zc = lambda c: 1 / (jw * c)
    Zg = p['Rg']                                   # into the virtual ground
    Z = p['R2'] + par(zc(2 * p['C2']), Zg)         # seen after C1's node
    Zin = zc(p['Cin']) + p['R1'] + par(zc(2 * p['C1']), Z)
    # current through the chain for 1 V per leg at its input, then down to Rg
    i0 = 1 / Zin
    v1 = 1 - i0 * (zc(p['Cin']) + p['R1'])          # at C1's node
    i2 = v1 / Z
    v2 = v1 - i2 * p['R2']                          # at C2's node
    ig = v2 / Zg
    Zf2 = par(p['Rf2'], zc(p['Cf2']))
    A2 = ig * Zf2                                   # per-leg voltage gain; the pair keeps it
    return Zf1, A2, Zf1, Zsrc


def sinc4(f, p=PARTS):
    """|H|² of the sinc4 at f."""
    x = math.pi * f / (p['f_data'] * p['osr'])
    s = math.sin(x)
    return 1.0 if abs(s) < 1e-12 else (math.sin(p['osr'] * x) / (p['osr'] * s)) ** 8


def adc(p=PARTS):
    """The converter's noise density at its input, V²/Hz at f, after the FIR has flattened the sinc4."""
    fd = p['f_data']
    flat = lambda f: p['e_adc'] ** 2 * sum(sinc4(f + k * fd, p) for k in range(p['osr']))
    n = 2000
    white = sum(flat((i + 0.5) * fd / 2 / n) for i in range(n)) * fd / 2 / n
    top = (p['n_adc'] ** 2 - white) / (fd / 2 * 5 / 16)       # ∫ sin⁶ over half the rate is 5/16 of it
    return lambda f: (flat(f) + top * math.sin(math.pi * f / fd) ** 6) / sinc4(f, p)


def analyse(nAmu, L, R_loop, p=PARTS, points=4000):
    """The chain for an antenna of N·A·µ_eff (m²), inductance L and loop resistance R_loop."""
    f_lo, f_hi = p['f_lo'], p['f_hi']
    fs = [f_lo * (f_hi / f_lo) ** (i / (points - 1)) for i in range(points)]
    rows, noise = [], adc(p)
    for f in fs:
        w = 2 * math.pi * f
        Zf1, A2, _, Zsrc = stages(f, L, R_loop, p)
        Zcoil = R_loop + 1j * w * L
        T = abs(1j * w * nAmu / Zcoil * Zf1 * A2)            # V at the converter per T of field
        ng = abs(1 + Zf1 / Zsrc)
        s1 = (p['e_n'] * ng) ** 2 + 4 * KB * T_K(p) * p['Rf1'] * abs(Zf1 / p['Rf1']) ** 2 \
            + (p['i_n'] * abs(Zf1)) ** 2 + 4 * KB * T_K(p) * R_loop * abs(Zf1 / Zcoil) ** 2
        chain = s1 * abs(A2) ** 2 + p['e_s2'] ** 2          # V²/Hz at the converter's input
        rows.append((f, T, chain, noise(f)))
    # the flat transfer the FIR restores everything to, and the one the clip is read at: mid-band,
    # where the corners are far on either side (30 kHz, rod_calc.py's reference)
    T0 = min(rows, key=lambda r: abs(r[0] - 30e3))[1]

    def integ(lo, hi, which, volts=False):
        acc, prev = 0.0, None
        for f, Tf, ch, ad in rows:
            if f < lo or f > hi:
                continue
            v = {'chain': ch, 'adc': ad}[which] / (1 if volts else Tf ** 2)     # V²/Hz, or T²/Hz of field
            if prev:
                acc += 0.5 * (v + prev[1]) * (f - prev[0])
            prev = (f, v)
        return math.sqrt(acc)

    # the clip as §0.4 states it: the full scale back through S2's flat ×Rf2/(R1+R2+Rg) and Rf1·N·A·µ/L
    gain2 = p['Rf2'] / (p['R1'] + p['R2'] + p['Rg'])
    out = {'T0': T0, 'clip': p['V_fs'] * L / (gain2 * p['Rf1'] * nAmu)}
    for name, lo, hi in (('band', f_lo, f_hi), *STRIPS):
        c, a = integ(lo, hi, 'chain'), integ(lo, hi, 'adc')
        out[name] = dict(chain=c, adc=a, total=math.hypot(c, a))
    out['between'] = lambda lo, hi: dict(
        T=math.hypot(integ(lo, hi, 'chain'), integ(lo, hi, 'adc')),
        chain=integ(lo, hi, 'chain', True), adc=integ(lo, hi, 'adc', True))
    return out


def T_K(p):
    return T


def antenna(length_mm, dia_mm, mu_i, L_mH=None):
    """N·A·µ_eff, L and the loop resistance of a rod as rod_calc.py winds it."""
    turns = rod_calc.TURNS
    mu = rod_calc.mu_rod(mu_i, length_mm / 1000, dia_mm / 1000)[0]
    A = rod_calc.core_area(dia_mm / 1000)
    L = L_mH * 1e-3 if L_mH else rod_calc.inductance(mu, turns, A, length_mm / 1000 * rod_calc.DESIGN['winding'],
                                                     rod_calc.DESIGN['k'])
    return turns * A * mu, L, 2 * PARTS['Rs1'] + rod_calc.rw_for(turns, dia_mm), mu


def report(name, length_mm, dia_mm, mu_i, L_mH=None, p=PARTS):
    nAmu, L, R, mu = antenna(length_mm, dia_mm, mu_i, L_mH)
    r = analyse(nAmu, L, R, p)
    b = r['band']
    print(f"── {name}: µ_eff {mu:.0f}, N·A·µ {nAmu:.3f} m², L {L * 1e3:.2f} mH ──")
    print(f"   transfer {r['T0'] / 1e6:.2f} V/µT at 30 kHz   clip {r['clip'] * 1e9:.0f} nT")
    print(f"   floor 5–512 kHz {b['total'] * 1e12:.2f} pT  (chain {b['chain'] * 1e12:.2f} ⊕ converter {b['adc'] * 1e12:.2f})"
          f"  = {b['chain'] * r['T0'] * 1e6:.1f} / {b['adc'] * r['T0'] * 1e6:.1f} / {b['total'] * r['T0'] * 1e6:.1f} µV")
    print("   strips  low {low:.2f} · middle {middle:.2f} · high {high:.2f} pT".format(
        **{k: r[k]['total'] * 1e12 for k in ('low', 'middle', 'high')}))
    print()
    return r


def response(f, L, R, p=PARTS):
    """The analogue chain's field response at f, in no unit: only its ratios are used."""
    Zf1, A2, _, _ = stages(f, L, R, p)
    return abs(1j * f / (R + 2j * math.pi * f * L) * Zf1 * A2)


def dB(x):
    return 20 * math.log10(x)


def tables(r, pair):
    """HARDWARE.md §5's products, and §2's cost of a strip's height."""
    print("   product          chain   converter   total µV    field pT   with an ADS127L14")
    for lo, hi in ((5, 512), (5, 50), (10, 50), (5, 350), (19, 24)):
        x, y = (q['between'](lo * 1e3, hi * 1e3) for q in (pair, r))
        print(f"   {lo:>3}–{hi:<3} kHz     {x['chain'] * 1e6:6.1f} {x['adc'] * 1e6:9.1f} "
              f"{math.hypot(x['chain'], x['adc']) * 1e6:11.1f} {x['T'] * 1e12:11.2f} {y['T'] * 1e12:14.2f}")
    _, L, R, _ = antenna(200, 10, 800, 2.5)
    fd = PARTS['f_data']
    print("   upper edge  folds from    sinc4   analog  the lift   total    a 16 kHz strip, ADS127L14, L18"
          "   5 kHz up to it")
    for hi in (24, 64, 128, 192, 264, 320, 384, 448, 512):
        f = hi * 1e3
        i = fd - f
        cut = 10 * math.log10(sinc4(i)), dB(response(i, L, R) / response(30e3, L, R))
        lift = 10 * math.log10(sinc4(f)) + dB(response(f, L, R) / response(30e3, L, R))
        strip = [q['between'](f - 16e3, f)['T'] * 1e12 for q in (r, pair)]
        whole = [q['between'](5e3, f)['T'] * 1e12 for q in (r, pair)]
        print(f"   {hi:>6} kHz {i / 1e3:9.1f} {cut[0]:9.1f} {cut[1]:7.1f} {-lift:8.1f} {sum(cut) - lift:8.1f} dB "
              f"{strip[0]:9.2f} {strip[1]:6.2f} pT {whole[0]:14.2f} {whole[1]:6.2f} pT")
    print("   the analogue chain alone, against 30 kHz: " + " · ".join(
        f"{f:g} kHz {dB(response(f * 1e3, L, R) / response(30e3, L, R)):.1f}"
        for f in (5, 16, 256, 504, 512, round(fd / 1e3 - 512, 1), 1000)))
    print("   the sinc4 alone: " + " · ".join(
        f"{f:g} kHz {10 * math.log10(sinc4(f * 1e3)):.1f}" for f in (50, 100, 238, 317.6, 512)))
    print()


def droop():
    """HARDWARE.md §2's trade: the four corners lowered together by one factor."""
    nAmu, L, R, _ = antenna(200, 10, 800, 2.5)
    fold = PARTS['f_data'] - 512e3
    print(f"   droop at 512 kHz   Cf1 corner   {fold / 1e3:5.1f} kHz    1 MHz     low  middle    high    5–512 kHz")
    for k in (1.0, 1.457, 2.035):
        p = dict(PARTS, **{c: PARTS[c] * k for c in ('Cf1', 'C1', 'C2', 'Cf2')})
        r = analyse(nAmu, L, R, p)
        loss = [dB(response(f, L, R, p) / response(30e3, L, R, p)) for f in (512e3, fold, 1e6)]
        print(f"   {-loss[0]:13.1f} dB {1e-3 / (2 * math.pi * p['Rf1'] * p['Cf1']):8.0f} kHz {loss[1]:8.1f} dB"
              f" {loss[2]:6.1f} dB" + "".join(f" {r[s]['total'] * 1e12:7.1f}" for s in ('low', 'middle', 'high'))
              + f" {r['band']['total'] * 1e12:9.1f} pT")
    print()


def jitter(r):
    """HARDWARE.md §5's clock jitter, against the whole band's noise at the converter."""
    x = r['between'](5e3, 512e3)
    total, full = math.hypot(x['chain'], x['adc']), PARTS['V_fs'] / math.sqrt(2)
    print("   jitter that costs the band, at 512 kHz: a full-scale sine, a carrier 40 dB under it")
    for loss in (3.01, 0.5, 0.1):
        t = total * math.sqrt(10 ** (loss / 10) - 1) / (full * 2 * math.pi * 512e3)
        print(f"   {loss:5.1f} dB {t * 1e12:8.2f} ps {t * 1e14:8.0f} ps")
    for f in (512e3, 77.5e3):
        for t in (0.5e-9, 1e-9):
            n = full / 100 * 2 * math.pi * f * t
            print(f"   {t * 1e9:.1f} ns on a carrier 40 dB under the clip at {f / 1e3:5.1f} kHz: {n * 1e6:5.1f} µV, "
                  f"the band {20 * math.log10(math.hypot(total, n) / total):.1f} dB up")
    print()


def switching(r):
    """HARDWARE.md §6's bench criterion: what a converter's line at S1's output leaves in the band."""
    _, L, R, _ = antenna(200, 10, 800, 2.5)
    fd = PARTS['f_data']
    s2 = lambda f: abs(stages(f, L, R)[1])
    for f in (1e6, 2.5e6):
        at = abs(f - round(f / fd) * fd)
        down = dB(s2(f)) + 10 * math.log10(sinc4(f) / sinc4(at)) + dB(s2(30e3) / s2(at))
        x = r['between'](at - 8e3, at + 8e3)
        noise = math.hypot(x['chain'], x['adc'])
        print(f"   a converter's line at {f / 1e6:g} MHz lands at {at / 1e3:.0f} kHz, {-down:.0f} dB down: under a 16 kHz "
              f"strip's {noise * 1e6:.1f} µV with {noise / 10 ** (down / 20) * 1e3:.1f} mV at S1's output")
    print()


if __name__ == "__main__":
    print("NIC-Tesla — the chain from the parts of HARDWARE.md §0.2\n")
    built = report("prototype 200 × 10 mm, L the design value (2.5 mH) — HARDWARE.md §0.4", 200, 10, 800, 2.5)
    pairs = report("the same with an ADS127L18, two channels a rod", 200, 10, 800, 2.5, PAIRS)
    tables(built, pairs)
    droop()
    jitter(pairs)
    switching(pairs)
    report("the ADS127L14, the range relay closed — HARDWARE.md §2", 200, 10, 800, 2.5, CLOSED)
    report("prototype 200 × 10 mm, L from rod_calc.py", 200, 10, 800)
    report("Amidon R33 190 × 12.7 mm, L from rod_calc.py", 190, 12.7, 800)
    report("H7 pair 328 × 10 mm, L from rod_calc.py", 328, 10, 700)
