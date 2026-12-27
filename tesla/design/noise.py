#!/usr/bin/env python3
"""
NIC-Tesla — the evened noise, the edge, the direction and the count over the mains cycle, Jansky's
even row, Pip's gate and its keyed carriers, tried on recorded lightning.

DETECTION.md, WHY.md, Pip's pages and Jansky's quote what this prints. The recordings are others' own,
magnetic in two directions, in teslas and on GPS time, published under CC BY 4.0; the script is
given the folder they lie in:

  zenodo.org/records/3897944  Yongping Wang, "Dataset used in the paper 'Observation of an unusual
                              negative sprite with sprite current signature'" (2020): Duke Forest,
                              North Carolina, and FIT, Florida, a second of 15 August 2012
  zenodo.org/records/3600940  Huan Ren, "Comparison between high-speed video observation of sprites
                              and broadband sferic measurements" (2020): Duke Forest and OU,
                              Oklahoma, two seconds of 12 June 2013, and two more of Duke Forest
  zenodo.org/records/1436268  Gaopeng Lu and others, "On the causative strokes of halos observed by
                              ISUAL in the vicinity of North America" (2018): 15 records of Duke
                              Forest, a second each

All of them are nights. OU's receiver is not calibrated, so its teslas compare only with themselves.

  found   A record's strong strokes that stand alone are made weaker, turned to any direction and
          added where the record is quiet. Three ways look for them: the envelope of the 5–50 kHz
          product over its median, the same on the evened noise, and the energy inside six shapes
          that the other half of the strokes teaches. Each has the threshold that gives as many
          events a second as the first one has at 4, the second also its own 4
  read    the same strokes' time and direction, by the first peak over the threshold and one instant,
          and by the rule of DETECTION.md
  judged  what one station finds, held against the other: a stroke has the times and the directions
          of one place on the globe, to 0.25 ms and 40°. What agrees by chance is taken from the same
          with the clocks moved, and is off
  known   two strokes whose place and current the recordings give (NLDN), against reach.py
  trains  the detector's events of ten seconds counted over the mains cycle, in 36 parts: the trains
          locked to 60 Hz that Duke Forest's own records hold; how full a part gets by chance; and,
          with the noise of them all one behind another, how weak a train is found
  even    a source that repeats and is not the mains': eight events in a row of one direction and one
          height at even intervals, in the records as they are and with such a source added
  gate    Pip's: how much of the time the strokes mute, by the multiple of the background that arms it,
          and how far the noise falls that a carrier stands in, over what is let through
  keyed   four naval transmitters: the level by a block at the carrier and by the band, the phase by
          the two lines of the squared signal, and how a scan of the band sees them, by one spectrum
          and by the median of many

Needs numpy and scipy. Run:  python3 noise.py FOLDER [part …]        (~7 min, a part under two)
"""
import math
import pathlib
import sys
import time

import numpy as np
from scipy.io import loadmat

import reach
from reach import edge, half_way

FS, L, TAPS = 2 ** 17, 512, 513                              # the 2^17 stage; a stroke; the evening filter
FILES = {'FIT': '2012-08-15_04-37-38_FIT_LF_Box2.mat', 'Duke 2012': '2012-08-15_04-37-38_Duke_VLF.mat',
         'OU': '2013-06-12_07-42-59_OU_LF_Box9.mat', 'Duke 2013': '2013-06-12_07-42-59_Duke_VLF.mat',
         'Duke 2013, earlier': '2013-06-12_06-27-43.860_Duke_VLF.mat'}
RODS = np.radians([0, 60, 120])
rng = np.random.default_rng(1)


def analytic(x):
    n = x.shape[-1]
    a = np.fft.fft(x, axis=-1)
    a[..., 1:n // 2] *= 2
    a[..., n // 2 + 1:] = 0
    return np.fft.ifft(a, axis=-1)


def through(x, h):                                           # the whole convolution
    n = x.shape[-1] + len(h) - 1
    m = 2 ** math.ceil(math.log2(n))
    return np.fft.irfft(np.fft.rfft(x, m, axis=-1) * np.fft.rfft(h, m), m, axis=-1)[..., :n]


def rods(x):
    return np.cos(RODS)[:, None] * x[0] + np.sin(RODS)[:, None] * x[1]


def load(folder, name, top=48e3):
    """A record on the 2^17 stage: x its 5–50 kHz product in nT, e the same with the noise evened."""
    s = loadmat(folder / FILES.get(name, name))['s'][0, 0]
    fs, t = int(s['sampling_freq'].ravel()[0]), s['data_start_time'].ravel()
    x = np.vstack([s['sig_dn_BGN_cal'].ravel(), s['sig_dn_BGE_cal'].ravel()]).astype(float)
    secs = x.shape[1] // fs
    n = secs * FS
    X = np.fft.rfft(x[:, :secs * fs], axis=1)[:, :n // 2 + 1] * (FS / fs)
    Y = np.zeros((2, n // 2 + 1), complex)
    Y[:, :X.shape[1]] = X
    raw, f = np.fft.irfft(Y, n, axis=1), np.arange(n // 2 + 1) / secs

    def cut(f):
        a = np.clip((f - 4e3) / 3e3, 0, 1)
        return a ** 2 * (3 - 2 * a) * np.clip((top - f) / 3e3, 0, 1)

    # the evening filter: one over the root of the median spectrum, in bins of 32 Hz, cut to 513 taps
    w = np.hanning(4096)
    P = np.mean([np.median([np.abs(np.fft.rfft(c[i:i + 4096] * w)) ** 2 for i in range(0, n - 4096, 4096)],
                           axis=0) for c in raw], axis=0)
    h = np.fft.fftshift(np.fft.irfft(cut(np.arange(2049) * 32.) / np.sqrt(P), 4096))
    h = h[2048 - TAPS // 2:2049 + TAPS // 2] * np.hanning(TAPS + 2)[1:-1]
    r = dict(name=name, s=s, secs=secs, n=n, h=h, x=np.fft.irfft(Y * cut(f), n, axis=1),
             e=through(raw, h)[:, TAPS // 2:n + TAPS // 2], t0=t[-3] * 3600 + t[-2] * 60 + t[-1])
    r['mx'], r['me'] = (np.median(np.abs(analytic(rods(r[k]))), axis=1, keepdims=True) for k in 'xe')
    r['noise'] = r['mx'].mean() / 1.1774                     # effective, out of the envelope's median
    return r


def peaks(z, gap=131):                                       # none within 1 ms of a larger one
    m = len(z) // gap
    i = z[:m * gap].reshape(m, gap).argmax(axis=1) + np.arange(m) * gap
    v, ok, near = z[i], np.ones(m, bool), np.diff(i) < gap
    ok[1:] &= ~near
    ok[1:] |= near & (v[1:] >= v[:-1])
    ok[:-1] &= ~(near & (v[1:] >= v[:-1]))
    return i[ok], v[ok]


def strokes(r, least=12):
    """The strong strokes that stand alone, along their own direction, peak 1, the rise at sample 60."""
    e = np.convolve((r['e'] ** 2).sum(axis=0), np.ones(66), 'same')
    e /= np.median(e)
    env, out = np.sqrt((np.abs(analytic(r['e'])) ** 2).sum(axis=0)), []
    for k, q in zip(*peaks(e)):
        if q < least or not 1300 < k < r['n'] - 1800:
            continue
        if max(e[k - 300:k - 100].max(), e[k + 450:k + 800].max()) > .1 * q:
            continue
        j = p = k - 60 + env[k - 60:k + 60].argmax()
        while env[j] > .4 * env[p]:
            j -= 1
        w = r['x'][:, j - 60:j - 60 + L]
        y = np.linalg.eigh(w @ w.T)[1][:, 1] @ w
        y[:20] *= np.linspace(0, 1, 20)
        y[-60:] *= np.linspace(1, 0, 60)
        out.append(y / np.abs(analytic(np.pad(y, 200))).max())
    return np.array(out)


# ---- finding ----
def envelope(r, evened=True):                                # the largest of three rods, over its median
    x, m = (r['e'], r['me']) if evened else (r['x'], r['mx'])
    return (np.abs(analytic(rods(x))) / m).max(axis=0)


def shapes(r, teach, k=6):
    """What the k shapes the strokes share find in the evened noise: shape, direction, time by the rise."""
    E = through(teach, r['h'])
    E /= np.linalg.norm(E, axis=1)[:, None]
    turned = np.imag(analytic(np.pad(E, ((0, 0), (0, 512)))))[:, :E.shape[1]]
    V, X = np.linalg.svd(np.vstack([E, turned]), full_matrices=False)[2][:k], np.fft.rfft(r['e'], axis=1)
    c = np.array([np.fft.irfft(X * np.conj(np.fft.rfft(v, r['n'])), r['n'], axis=1) for v in V])
    return V, np.roll(c, 60 + TAPS // 2, axis=2)


def three_ways(r, teach):                                    # each one's level over its median
    V, c = shapes(r, teach)
    s = np.sqrt((c ** 2).sum(axis=(0, 1)))
    m = np.median(s)
    return {'plain': envelope(r, False), 'evened': envelope(r), 'shapes': s / m}, V, c, m


# ---- reading ----
def axis(a, k, half=16):                                     # the field's direction, over 0.25 ms round k
    c = a[:, k - half:k + half + 1]
    return np.linalg.eigh((c @ c.conj().T).real)[1][:, 1]


def read(X, E, r, lo, hi):
    """The rule: an event between lo and hi gives its time in samples, its direction and its peak."""
    aX, aE = analytic(X), analytic(E)
    k = lo + (np.abs(aE[:, lo:hi]) ** 2).sum(axis=0).argmax()
    u = axis(aE, k)
    v = np.abs(u @ aX)[k - 65:k + 131]
    return k - 65 + edge(v, 4 * r['mx'].mean()), u, v.max()


def first_over(X, r, lo, hi):                                # the plain way: the first peak, one instant
    a = analytic(X)
    v = np.abs(analytic(rods(X))) / r['mx']
    o = np.nonzero(v[:, lo:hi].max(axis=0) > 4)[0]
    if not len(o):
        return None
    j = lo + o[0]
    v = v[v[:, j].argmax()]
    while v[j + 1] > v[j]:
        j += 1
    return half_way(v, j), axis(a, lo + (np.abs(a[:, lo:hi]) ** 2).sum(axis=0).argmax(), 0)


def found(r, Y, secs):
    A, READ, n = np.geomspace(.5, 25, 24), (3, 5, 8, 15, 40), r['n']
    events = int((peaks(envelope(r, False))[1] > 4).sum())
    hit, tried = {k: np.zeros(len(A)) for k in ('plain', 'evened', 'shapes', 'evened, at 4')}, 0
    got = {(k, q): [] for q in READ for k in ('plain', 'rule')}
    calm = np.convolve((r['e'] ** 2).sum(axis=0), np.ones(262), 'same')
    limit, ax, ae = np.percentile(calm, 75) * 1.35, analytic(rods(r['x'])), analytic(rods(r['e']))
    for turn in (0, 1):                                      # one half of the strokes teaches
        z, V, c, med = three_ways(r, Y[turn::2])
        need = {k: np.sort(peaks(a)[1])[::-1][events] for k, a in z.items()}
        T = Y[1 - turn::2]
        E, end = through(T, r['h']), time.time() + secs / 2
        aT, aE = (analytic(np.pad(y, ((0, 0), (0, 512)))) for y in (T, E))
        fit = np.fft.rfft(E, 4096)[:, None] * np.conj(np.fft.rfft(V, 4096))[None]
        fit = np.roll(np.fft.irfft(fit, 4096), 160, axis=2)[..., :320]
        true = [edge(np.abs(analytic(np.pad(y, 200)))) - 200 for y in T]
        while time.time() < end:
            p, i, phi = int(rng.integers(1500, n - 3000)), rng.integers(len(T)), rng.uniform(0, math.pi)
            if calm[p - 260:p + 600].max() > limit:
                continue
            tried += 1
            a, d = A[:, None, None] * r['noise'], np.array([math.cos(phi), math.sin(phi)])
            on = np.cos(phi - RODS)[:, None]
            for k, w, u, j, m in (('plain', ax, aT[i], 60, 'mx'),
                                  ('evened', ae, aE[i], 60 + TAPS // 2, 'me')):
                g = np.abs(w[:, p - 20:p + 260] + a * on * u[j - 20:j + 260]) / r[m]
                hit[k] += g.max(axis=(1, 2)) > need[k]
                if k == 'evened':
                    hit['evened, at 4'] += g.max(axis=(1, 2)) > 4
            g = c[..., p - 160:p + 160] + a[..., None] * fit[i][:, None] * d[:, None]
            hit['shapes'] += np.sqrt((g ** 2).sum(axis=(1, 2))).max(axis=1) / med > need['shapes']
            for q in READ:
                X = r['x'][:, p - 300:p + 724] + q * r['noise'] * np.outer(d, np.pad(T[i], (240, 272)))
                Z = np.pad(E[i], (240, 272))[TAPS // 2:TAPS // 2 + 1024]
                Z = r['e'][:, p - 300:p + 724] + q * r['noise'] * np.outer(d, Z)
                for k, o in (('plain', first_over(X, r, 280, 560)), ('rule', read(X, Z, r, 270, 560))):
                    if o:
                        off = math.degrees(math.atan2(o[1][1], o[1][0]) - phi)
                        got[k, q].append(((o[0] - 240 - true[i]) / FS * 1e6, abs((off + 90) % 180 - 90)))
    print(f"{r['name']}: noise {r['noise'] * 1e3:.0f} pT, {len(Y)} strokes hidden {tried} times, "
          f"{events / r['secs']:.0f} events a second")
    least = {k: [np.interp(p, np.maximum.accumulate(v / tried), A) for p in (.5, .9)]
             for k, v in hit.items()}
    for k, q in least.items():
        print(f"   {k:12s} finds half of them at {q[0]:.1f}, nine in ten at {q[1]:.1f} times the noise: "
              f"{least['plain'][0] / q[0]:.1f} and {least['plain'][1] / q[1]:.1f} times weaker than plain")
    for (k, q), v in got.items():
        t, a = np.array(v).T
        t -= np.median(t)
        print(f"   {k:12s} at {q:2d} times the noise: {len(v) / tried:4.0%} read, the time to "
              f"{np.percentile(abs(t), 50):3.0f} us in half, {np.percentile(abs(t), 90):4.0f} in nine of ten, "
              f"the direction to {np.percentile(a, 68):4.1f} deg in two thirds")


# ---- two stations ----
KM, C = 6371., 299.792 * .995                                # the globe; km in a millisecond on the way


def place(r):                                                # the station, its east and its north
    a, o = (math.radians(float(r['s'][k].ravel()[0])) for k in ('station_lat', 'station_lon'))
    p = np.array([math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)])
    e = np.cross([0, 0, 1], p)
    e /= np.linalg.norm(e)
    return p, e, np.cross(p, e)


def sent(r, idx, lo, hi):                                    # what the unit would send: the time, the axis
    out = []
    for k in sorted(idx[(idx > 500) & (idx < r['n'] - 900)]):
        when, u, _ = read(r['x'][:, k - 400:k + 624], r['e'][:, k - 400:k + 624], r, 340, 480)
        t = (k - 400 + when) / FS + r['t0']
        if lo < t < hi:
            out.append((t, *u))
    return np.array(out).reshape(-1, 3)


def judged(A, B, Y):
    lo, hi = max(A['t0'], B['t0']) + .13, min(A['t0'] + A['secs'], B['t0'] + B['secs']) - .13
    i, v = peaks(envelope(B))
    judge, D = sent(B, i[v > 4], lo, hi), np.geomspace(400, 14000, 70)
    (pA, eA, nA), (p, e, n), W = place(A), place(B), []
    for _, x, y in judge:                                    # where each may lie, when and whence A hears it
        for sign in (1, -1):
            q = np.cos(D / KM)[:, None] * p + sign * np.sin(D / KM)[:, None] * (x * e - y * n)
            W.append(((D - np.arccos(np.clip(q @ pA, -1, 1)) * KM) / C,
                      np.degrees(np.arctan2(q @ eA, q @ nA))))

    def agree(G, shift):
        way, used = (np.degrees(np.arctan2(G[:, 2], G[:, 1])) + 90) % 180, np.zeros(len(G), bool)
        for i, t in enumerate(judge[:, 0]):
            dt = (t - G[:, 0]) * 1e3 - shift
            for j in np.nonzero(abs(dt) < 6)[0]:
                used[j] |= any(((abs(d - dt[j]) < .25) & (abs((a - way[j] + 90) % 180 - 90) < 40)).any()
                               for d, a in W[2 * i:2 * i + 2])
        return used.sum()

    def true(idx):                                           # events a second, how many of them the judge has
        G = sent(A, idx, lo, hi)
        chance = np.mean([agree(G, q) for q in (-115, -85, -55, -25, 25, 55, 85, 115)])
        return len(G) / (hi - lo), (agree(G, 0) - chance) / (1 - chance / len(G)) / (hi - lo)

    print(f"{A['name']} judged by {B['name']}, {math.acos(pA @ p) * KM:.0f} km away: {hi - lo:.2f} s, "
          f"the judge has {len(judge) / (hi - lo):.0f} events a second")
    want = (10, 20, 40, 80)
    for k, z in three_ways(A, Y)[0].items():
        i, v = peaks(z)
        i, got = i[np.argsort(-v)], []
        for m in (6, 10, 16, 24, 36, 52, 74, 104, 146, 200, 280, 380):
            n, t = true(i[:int(m * (hi - lo))])
            got.append((n - t, t))
        f, t = np.maximum.accumulate(np.array(got), axis=0).T
        line = " · ".join(f"{np.interp(w, f, t):.0f}" for w in want)
        print(f"   {k:7s} true ones a second at {' · '.join(map(str, want))} others: {line}" +
              ("; at 4 times the median {:.0f} events, {:.0f} true".format(*true(peaks(z)[0][peaks(z)[1] > 4]))
               if k != 'shapes' else ""))


def known(r):
    s, one = r['s'], lambda k: float(r['s'][k].ravel()[0])
    d, amps, (h, m, sec) = one('lightning_dist') * 1e3, one('nldnpeakcur'), s['event_time'].ravel()
    k = int((h * 3600 + m * 60 + sec + d / 2.998e8 - r['t0']) * FS)
    _, u, peak = read(r['x'][:, k - 400:k + 624], r['e'][:, k - 400:k + 624], r, 380, 560)
    loud, (top, ways) = reach.stroke() * reach.band(), reach.WAYS['night']
    model = [reach.field(d, loud, top, *w) * amps * 1e12 for w in ways]
    print(f"{r['name']}: {amps:.0f} kA at {d / 1e3:.0f} km: {peak:.2f} nT, by reach.py {model[0]:.1f} to "
          f"{model[2]:.1f}; it came from {(math.degrees(math.atan2(u[1], u[0])) + 90) % 180:.1f} deg, "
          f"the truth {one('lightning_azimuth') % 180:.1f}")


# ---- a train locked to the mains ----
CYCLE = 36                                                   # the parts of a cycle, 10 degrees each
FOLDS = {1: 8, 2: 8, 6: 8, 12: 12}                           # the cycle, its half, sixth and twelfth, and the
LAST = 10                                                    # roots a source stands over the rest; seconds


def spans(z, arm=4, close=1.5, longest=262):                 # the detector: each event from where to where
    on, out, i = np.flatnonzero(z > arm), [], 0
    while i < len(on):
        end = min(on[i] + longest, len(z))
        low = np.flatnonzero(z[on[i]:end] < close)
        out.append((on[i], on[i] + low[0] if len(low) else end))
        i = np.searchsorted(on, out[-1][1] + 1)
    return np.array(out).reshape(-1, 2)


def events(z):                                               # where each event begins
    return spans(z)[:, 0]


def count(at, hz, secs, span=.1, slope=.004):
    """How far the fullest stands over the rest, in roots of it, for each way the cycle is folded:
    two neighbouring parts over the middle two; of a sixth's six parts one over the middle one, of a
    twelfth's three one over the least. A burst counts once in a part."""
    t, best = at[at < secs * FS] / FS - secs / 2, np.zeros(len(FOLDS))
    bend, turn = 16 / (secs ** 2 * CYCLE), 1 / (secs * CYCLE)   # one step puts the ends off by a part
    k, n = math.ceil(slope / bend - .5), int(span / turn + .5)
    for r in np.arange(-k, k + 1) * bend:
        for d in np.arange(-n, n + 1) * turn:
            part = np.floor(((hz + d) * t + r * t * t / 2) * CYCLE).astype(int)
            c = np.bincount(part[np.diff(part, prepend=part[0] - 1) > 0] % CYCLE, minlength=CYCLE)
            for i, fold in enumerate(FOLDS):
                p = c.reshape(fold, -1).sum(0)
                p = p + np.roll(p, -1) if fold < 6 else p
                rest = max(np.median(p) if fold < 12 else p.min(), 1)
                best[i] = max(best[i], (p.max() - rest) / math.sqrt(rest))
    return best


def source(best):
    return (best > list(FOLDS.values())).any()


def pulse(R):                                                # one of a gap as each receiver would hear it, peak 1
    t, f = np.arange(400) / FS, np.fft.rfftfreq(1024, 1 / FS)
    X = np.fft.rfft(np.r_[np.zeros(100), np.exp(-t / 12e-6) * np.cos(2 * np.pi * 26e3 * t), np.zeros(524)])
    w = np.fft.irfft(X * np.clip((f - 4e3) / 3e3, 0, 1) * np.clip((28e3 - f) / 3e3, 0, 1), 1024)
    w /= np.abs(analytic(w)).max()
    return [through(w, r['h'])[TAPS // 2:TAPS // 2 + 1024] for r in R]


def laid(R, W, order, train, q):
    """The evened records, one behind another, with a train over them: each pulse its time in samples and
    its field, q times the noise; and where in each record they came to lie."""
    start = np.cumsum([0] + [R[i]['n'] for i in order])
    out, where = {i: R[i]['e'].copy() for i in order}, {i: [] for i in order}
    for p, u in train:
        k = min(np.searchsorted(start, max(p, 0), 'right') - 1, len(order) - 1)
        i, j = order[k], p - start[k]
        if 0 <= j < R[i]['n'] - 1024:
            out[i][:, j:j + 1024] += q * R[i]['noise'] * np.outer(u, W[i])
            where[i].append(j + 100)
    return out, where


def trains(folder, searches):
    names = sorted(p.name for p in folder.glob('*Duke_VLF.mat'))
    R = [load(folder, n, 28e3) for n in names]               # that receiver ends under 30 kHz
    E, held = [events(envelope(r)) for r in R], []
    others = 41.3, 47.3, 56.3, 57.3, 58.3, 61.7, 62.7, 63.7   # none a small ratio of 60
    for r, e in zip(R, E):
        held.append((count(e, 60, r['secs']), [count(e, h, r['secs']) for h in others]))
    print(f"{len(R)} records of Duke Forest, {sum(r['secs'] for r in R)} s: a source at 60 Hz in "
          f"{sum(source(a) for a, _ in held)} of them, up to {max(a.max() for a, _ in held):.0f} roots; "
          f"at eight other periods in {sum(source(b) for _, x in held for b in x)} of {8 * len(R)}")

    def joined(order, extra=None):                           # the records one behind another
        n, out = 0, []
        for i in order:
            out.append((E[i] if extra is None else extra[i]) + n)
            n += R[i]['n']
        return np.concatenate(out)

    top = []
    for _ in range(searches):
        h = 60 + rng.choice([-1, 1]) * rng.uniform(1.2, 3.8)
        top.append(count(joined(rng.permutation(len(R))), h, LAST))
    print(f"   by chance, over {LAST} s: the most of {len(top)} searches " + ', '.join(
        f"{v:.1f} of {k}" for v, k in zip(np.max(top, axis=0), FOLDS.values())) +
        " roots in the cycle, its half, its sixth, its twelfth")

    W, tries = pulse(R), np.random.default_rng(2)
    for pulses, wander, sizes in ((1, .05, (1, 1.4)), (2, .05, (.7, 1, 1.4, 2.8)), (2, .3, (1, 1.4)),
                                  (6, .05, (.7, 1)), (12, .05, (.7, 1))):
        for q in sizes:
            hit, alone = [], []
            for _ in range(20 if q == 1 else 10):
                order, hz = tries.permutation(len(R)), 50 + tries.uniform(-.05, .05)
                phase, phi = tries.uniform(0, 1), tries.uniform(0, math.pi)
                u = np.array([math.cos(phi), math.sin(phi)])
                E2, where = laid(R, W, order[:12], [      # of either sign in turn
                    (int(((phase + c / pulses) / hz + tries.normal(0, wander / 1e3)) * FS), (-1) ** c * u)
                    for c in range(int(10.75 * hz * pulses))], q)
                new = {}
                for i in order[:12]:
                    z = envelope({**R[i], 'e': E2[i]})
                    new[i] = events(z)
                    alone += [z[p - 40:p + 60].max() > 4 for p in where[i]]
                hit.append(source(count(joined(order[:12], new), 50, LAST)))
            print(f"   {pulses:2d} pulses a cycle, {q:3.1f} times the noise, wandering by {wander:4.2f} ms: "
                  f"{np.mean(alone):4.0%} of them over 4 times the background, the train found in "
                  f"{sum(hit)} of {len(hit)}", flush=True)


# ---- a source that repeats and is not the mains' ----
def seen(r, e):                                              # each event's time, direction and height
    z, out = envelope({**r, 'e': e}), []
    for a, b in spans(z):
        k = np.clip(a + (e[:, a:b + 1] ** 2).sum(axis=0).argmax(), 16, r['n'] - 17)
        u = axis(e, k)
        out.append((a, math.atan2(u[1], u[0]), 20 * math.log10(z[a:b + 1].max())))
    return np.array(out)


def row(E, need=8, turn=15, db=3, off=.1):
    """The periods, ms, of `need` events in a row of one direction and height at even intervals."""
    t, a, h, out = E[:, 0] / FS, E[:, 1], E[:, 2], []
    for i in range(need - 1, len(t)):
        q = np.arange(np.searchsorted(t, t[i] - LAST), i + 1)
        q = q[(np.abs((a[q] - a[i] + math.pi / 2) % math.pi - math.pi / 2) < math.radians(turn))
              & (np.abs(h[q] - h[i]) < db)]
        d = np.diff(t[q[-need:]])
        if len(d) == need - 1 and d.mean() > 2.5e-3 and np.abs(d - d.mean()).max() < off * d.mean():
            out.append(1e3 * d.mean())
    return out


def even(folder):
    R = [load(folder, p.name, 28e3) for p in sorted(folder.glob('*Duke_VLF.mat'))]
    own = [p for r in R for p in row(seen(r, r['e']))]
    print(f"{len(R)} records of Duke Forest, {sum(r['secs'] for r in R)} s: rows of eight at " +
          (', '.join(f"{p:.1f}" for p in own) or 'no') + " ms")
    W = pulse(R)
    for rate, q in ((100, 5), (37.3, 2.8), (13.7, 2.8), (13.7, 5), (6.1, 5), (3.1, 5)):
        hit = []
        for _ in range(10):
            order, phase, phi = rng.permutation(len(R))[:12], rng.uniform(0, 1), rng.uniform(0, math.pi)
            u = np.array([math.cos(phi), math.sin(phi)])
            E, _ = laid(R, W, order, [(int(((phase + c) / rate + rng.normal(0, 1e-4)) * FS), u)
                                      for c in range(int(10.75 * rate))], q)
            n, all_ = 0, []
            for i in order:
                all_.append(seen(R[i], E[i]) + [n, 0, 0])
                n += R[i]['n']
            hit.append(any(abs(p * rate / 1e3 - 1) < .03 for p in row(np.concatenate(all_))))
        print(f"   {rate} a second, {q} times the noise: found within {LAST} s in {sum(hit)} of {len(hit)}",
              flush=True)


# ---- Pip's gate ----
def gate(folder):
    names, out = sorted(p.name for p in folder.glob('*.mat')), {}
    for name in names:
        top = 28e3 if 'Duke' in name else 48e3
        r = load(folder, name, top)
        f, w = np.arange(r['n'] // 2 + 1) / r['secs'], np.hanning(r['n'])

        def noise(g):                                        # of a bin of the whole record, the middle one
            S = (np.abs(np.fft.rfft(r['x'] * g * w, axis=1)) ** 2).sum(axis=0)
            return 10 * math.log10(np.median(S[(f > 17e3) & (f < top - 3e3)]) / g.mean() ** 2)
        for which in (False, True):
            z = envelope(r, which)
            for arm in (4, 6, 10):
                g = np.ones(r['n'])
                for a, b in spans(z, arm):
                    g[max(a - 3, 0):b + 1] = 0
                out.setdefault((which, arm), []).append((1 - g.mean(), noise(g) - noise(np.ones(r['n']))))
    for (which, arm), v in out.items():
        v = np.array(v)
        print(f"{'the evened' if which else 'the plain'} envelope over {arm:2d} times its background, "
              f"{len(v)} records: {np.median(v[:, 0]):.1%} of the time muted in the middle one, "
              f"{v[:, 0].max():.1%} at the most; the noise {np.median(v[:, 1]):+.1f} dB in the middle one, "
              f"from {v[:, 1].max():+.1f} to {v[:, 1].min():+.1f}")


# ---- Pip's keyed carriers ----
def keyed(folder, name):
    s = loadmat(folder / FILES[name])['s'][0, 0]
    fs = int(s['sampling_freq'].ravel()[0])
    x = np.vstack([s['sig_dn_BGN_cal'].ravel(), s['sig_dn_BGE_cal'].ravel()])
    secs = x.shape[1] // fs
    N, X = 1000 * secs, np.fft.fft(x[:, :secs * fs], axis=1) / (secs * fs) * 2
    low, t, parts = np.exp(-(np.fft.fftfreq(N, 1e-3) / 130) ** 8), np.arange(N) / 1000, 4 * secs
    n = secs * 2 ** 18                                       # the scan: 4096 points on the 2^18 stage
    k = min(n // 2 + 1, secs * fs // 2)
    Y = np.fft.irfft(np.pad(X[:, :k], ((0, 0), (0, n // 2 + 1 - k))), n, axis=1).reshape(2, -1, 4096)
    S = (np.abs(np.fft.rfft(Y * np.hanning(4096), axis=2)) ** 2).sum(axis=0)

    def over(S, k):                                          # dB over the floor round it
        return 10 * np.log10(S[..., k - 1:k + 2].max(axis=-1) / np.median(
            S[..., np.r_[k - 28:k - 3, k + 4:k + 29]], axis=-1))
    for sign, fc in ('NPM', 21400), ('NAA', 24000), ('NLK', 24800), ('NML', 25200):
        k = fc * secs                                        # the band round it, 1000 samples a second
        z = np.fft.ifft(np.concatenate([X[:, k:k + N // 2], X[:, k - N // 2:k]], axis=1) * low) * N
        y = np.linalg.eigh((z @ z.conj().T).real)[1][:, 1] @ z
        y[abs(y) > 3 * np.median(abs(y))] = 0                # the strokes out
        level, block = math.sqrt(np.mean(abs(y) ** 2)), [abs(p.mean()) for p in np.split(y, parts)]
        Q, lines, stand = np.fft.fft(y ** 2), [], []
        for d in (-100, 100):                                # the squared signal's two lines
            lines.append([p.mean() for p in np.split(y ** 2 * np.exp(-2j * np.pi * d * t), parts)])
            beside = abs(Q[d * secs + np.r_[-60:-5, 6:61]])
            stand.append(abs(Q[d * secs]) / np.sqrt(np.mean(beside ** 2)))
        one, all_ = over(S, round(fc / 64)), over(np.median(S, axis=0), round(fc / 64))
        phase, i = np.unwrap(np.angle(np.prod(lines, axis=0))) / 4, np.arange(parts)
        rest = np.degrees((phase - np.polyval(np.polyfit(i, phase, 1), i)).std())
        print(f"{name}, {sign}: {level * 1e3:5.1f} pT over its band; a quarter second at the carrier says "
              f"{min(block) / level:.2f} to {max(block) / level:.2f} of it; the squared signal's two lines "
              f"stand {min(stand):.0f} times over the rest" +
              (f", the phase to {rest:.1f} deg by the quarter second" if min(stand) > 6 else "") +
              f"; 20 dB over the floor in {np.mean(one > 20):.0%} of {len(S)} spectra of 15.6 ms, "
              f"{all_:.0f} dB in their median")


if __name__ == '__main__':
    folder, parts = pathlib.Path(sys.argv[1]), sys.argv[2:] or [
        'found', 'judged', 'known', 'trains', 'even', 'gate', 'keyed']
    for part in parts:
        rng = np.random.default_rng(1)
        if part == 'found':
            for name in ('FIT', 'OU', 'Duke 2012', 'Duke 2013'):
                r = load(folder, name)                       # FIT's own strokes do not stand alone
                found(r, strokes(load(folder, 'Duke 2013') if name == 'FIT' else r), 30)
        elif part == 'judged':
            for a, b, teach in (('FIT', 'Duke 2012', 'Duke 2013'), ('OU', 'Duke 2013', 'Duke 2012')):
                judged(load(folder, a), load(folder, b), strokes(load(folder, teach)))
        elif part == 'known':
            for name in ('Duke 2013', 'Duke 2013, earlier'):
                known(load(folder, name))
        elif part == 'keyed':
            for name in ('Duke 2012', 'Duke 2013', 'OU', 'FIT'):
                keyed(folder, name)
        else:
            {'trains': lambda: trains(folder, 1400), 'even': lambda: even(folder), 'gate': lambda: gate(folder)}[part]()
