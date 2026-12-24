"""Usage: python3 -I experiments/gulf_codas.py [--minutes DIR OUT | --hours CSV | --table DIR OUT | --plant DIR DIR_7_JULY | --power | --test]

Codas from one bottom microphone in the Gulf, May to September 2018, and what other callers do around them. The program of
gulf-codas-plan.md. DIR holds hourly FLAC files of S06_RH401 (gulf-codas-sources.csv).

--minutes counts codas in the first 50 s of every file in DIR, --hours picks the hours to read whole, --table writes every call
of the files in DIR, --plant hides known codas in the files of DIR and counts how many come back, --power moves calls to show
what the tests can see, --test runs the self-tests, and no flag scores gulf-codas.csv.
Needs numpy. The options that read sound also need scipy and the `flac` program.
"""

import argparse
import csv
import math
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CALLS = HERE / "gulf-codas.csv"
RATE = 197368  # samples per second of the recorder
Q = RATE / 2  # clicks are studied at half of it

# The detector, fixed on 7 July 2018
LOUD, FLOOR = 11.0, 0.65  # dB over the median of the minute; least likeness of a click to its call
SLACK, SPREAD = 0.2, 9.0  # how much less alike than the best candidate; dB from the call's median level
NEAR, FAR_GAP, QUIET = 0.036, 0.45, 0.6  # s: shortest and longest gap in a call, quiet around it
MOST = 40  # clicks in a call
PRE, LEN = int(0.001 * Q), int(0.012 * Q)  # samples kept before a click's peak, and in all
N, SHIFT = 4096, int(0.0008 * Q)  # length of a spectrum; largest shift when two clicks are laid on each other

# The tests
APART, LEAD = 0.2, 2.0  # ms of pulse spacing between two callers; lead of the best spacing over the next
JOIN, WAIT, LATER = (0.15, 1.0), (1.0, 3.0), (3.0, 10.0)  # s from one start to the next
AROUND, ASIDE = (0.15, 10.0), (10.0, 60.0)  # s between a run and a coda in question 2, and in its control
REACH, BLOCK = 60.0, 300.0  # s: longest lag, and time left out at once
Z = 2.2414  # two questions, 97.5% each
TAGS = (3.58, 1.88, 6.83)  # join over wait on the tags of S19A, with its 95% interval
OUT = "2018-07-07"  # the detector was made on this day, so it is not scored


# ---------------------------------------------------------------- sound


def read(path, a, b):
    """Seconds a to b of a 24-bit FLAC file. A file that was cut short gives what it holds."""
    cmd = ["flac", "-d", "-c", "-s", "-F", "--force-raw-format", "--endian=little", "--sign=signed"]
    raw = subprocess.run([*cmd, f"--skip={int(a * RATE)}", f"--until={int(b * RATE)}", str(path)], capture_output=True).stdout
    u = np.frombuffer(raw[: len(raw) // 3 * 3], np.uint8).reshape(-1, 3).astype(np.int32)
    return ((u[:, 0] << 8 | u[:, 1] << 16 | u[:, 2] << 24) >> 8).astype(float)


def band(x, lo, hi):
    from scipy.signal import butter, sosfiltfilt

    return sosfiltfilt(butter(4, (lo, hi), "bandpass", fs=Q, output="sos"), x)


def power(x):
    k = np.hanning(199)
    return np.convolve(band(x, 3000, 15000) ** 2, k / k.sum(), "same")


def clicks(sound, a, b):
    """Time, level in dB and waveform of unit energy for every click between a and b. sound(a, b) gives samples."""
    from scipy.signal import find_peaks, resample_poly

    T, L, W = [], [], []
    for s in np.arange(a, b, 60.0):
        zero = max(s - 1, 0)
        x = resample_poly(sound(zero, min(s + 60, b) + 1), 1, 2)
        if len(x) < Q:
            break
        y, e = band(x, 2500, 16000), power(x)
        db = 10 * np.log10(e / np.median(e) + 1e-9)
        i, _ = find_peaks(db, height=LOUD, distance=int(0.012 * Q))
        t = zero + i / Q
        edge = int(0.003 * Q)
        keep = (t >= s) & (t < min(s + 60, b)) & (i > PRE + edge) & (i < len(x) - LEN - edge)
        for j in i[keep]:
            w = int(0.0025 * Q)
            p = j - w + np.argmax(np.abs(y[j - w : j + w]))
            u = y[p - PRE : p - PRE + LEN]
            if len(u) == LEN:
                T.append(zero + p / Q)
                L.append(db[j])
                W.append(u / np.sqrt((u**2).sum()))
    if not T:
        return np.zeros(0), np.zeros(0), np.zeros((0, LEN))
    o = np.argsort(np.array(T), kind="stable")
    return np.array(T)[o], np.array(L)[o], np.array(W)[o]


# ---------------------------------------------------------------- calls


def alike(a, B):
    """Largest correlation within SHIFT of spectrum a with each of B, its lag and its sign."""
    r = np.fft.irfft(np.conj(a) * B, 2 * N, axis=-1) * 2
    m = 2 * SHIFT
    r = np.concatenate([r[..., -m:], r[..., : m + 1]], -1)
    k = np.abs(r).argmax(-1)
    v = np.take_along_axis(r, k[..., None], -1)[..., 0]
    return np.abs(v), (k - m) / 2, np.sign(v)


def unit(f):
    return f / np.sqrt((np.abs(f) ** 2).sum() * 2 / N)


def moved(f, lag, sign):
    return sign * f * np.exp(2j * np.pi * np.fft.rfftfreq(N) * lag)


def without_echo(t, tol=0.0015):
    """Drop echoes: a delay under 80 ms at which half of the clicks left have a follower that has none itself."""
    g = np.diff(t)
    for d in np.unique(g[g < 0.08]):
        led = np.array([(np.abs(t - x - d) <= tol).any() for x in t])
        follows = np.array([(np.abs(x - d - t) <= tol).any() for x in t])
        echo = follows & ~led
        if echo.sum() >= 2 and echo.sum() >= 0.5 * (~echo).sum():
            return ~echo
    return np.ones(len(t), bool)


def laid(F, run):
    """The spectra of a call's clicks, each shifted onto the sum of those before it."""
    A = [F[run[0]]]
    total = A[0].copy()
    for j in run[1:]:
        _, lag, sign = alike(unit(total), F[j])
        A.append(moved(F[j], lag, sign))
        total = total + A[-1]
    return np.array(A)


def calls(t, level, W):
    """Calls as (indices of clicks, median likeness, least likeness, summed spectrum).

    A call grows by the next click that is a copy of it. Members that fit the rest badly are dropped. Then no further
    copy may lie within QUIET of it."""
    F, used, out = np.fft.rfft(W, N, axis=1), np.zeros(len(t), bool), []
    for i in range(len(t)):
        if used[i]:
            continue
        run, total = [i], F[i].copy()
        while len(run) <= MOST:
            z = run[-1]
            k = np.arange(z + 1, np.searchsorted(t, t[z] + FAR_GAP))
            k = k[(t[k] - t[z] >= NEAR) & ~used[k] & (np.abs(level[k] - np.median(level[run])) <= SPREAD)]
            if not len(k):
                break
            r, lag, sign = alike(unit(total), F[k])
            h = np.flatnonzero(r >= max(FLOOR, r.max() - SLACK))
            if not len(h):
                break
            first = h[t[k[h]] - t[k[h[0]]] < NEAR]
            q = first[np.argmax(r[first] + 0.02 * (level[k[first]] - level[k[h[0]]]))]
            total = total + moved(F[k[q]], lag[q], sign[q])
            run.append(k[q])
        if len(run) > MOST:
            used[run] = True
            continue
        for _ in range(3):
            if len(run) < 3:
                break
            A = laid(F, run)
            rest = A.sum(0) - A
            r = alike(rest / np.sqrt((np.abs(rest) ** 2).sum(1) * 2 / N)[:, None], A)[0]
            keep = r >= max(FLOOR, np.median(r) - SLACK)
            if keep.all():
                break
            run = [c for c, y in zip(run, keep) if y]
        if len(run) < 3:
            continue
        full, run = run, [c for c, y in zip(run, without_echo(t[run])) if y]
        g = np.diff(t[run])
        if len(run) < 3 or g.max() > FAR_GAP or np.median(g) > 0.33 or (len(g) >= 4 and (g > 0.33).sum() >= 3):
            continue
        total, a, b = laid(F, run).sum(0), t[run[0]], t[run[-1]]
        k = np.arange(np.searchsorted(t, a - QUIET), np.searchsorted(t, b + QUIET))
        k = k[((a - t[k] >= NEAR) | (t[k] - b >= NEAR)) & (np.abs(level[k] - np.median(level[run])) <= SPREAD) & ~used[k]]
        if len(k) and (alike(unit(total), F[k])[0] >= max(FLOOR, np.median(r) - SLACK)).any():
            continue
        used[full] = True
        out.append((np.array(run), float(np.median(r)), float(min(r)), total))
    return out


GRID = np.arange(2.4, 8.0, 0.01)


def spacing(total):
    """Pulse spacing of the averaged click in ms, and its lead over any other spacing.

    Three views: ripple of the spectrum at 2.5-16 and at 3-9 kHz, and the echo in the envelope. Each is smoothed, scaled by its
    spread and summed."""
    n = 1 << 15
    f = np.fft.rfftfreq(n, 1 / Q)
    tau = np.fft.rfftfreq(1 << 14, f[1]) * 1e3
    w = np.fft.irfft(total, N)[: LEN + SHIFT]
    w = w * np.r_[np.ones(len(w) - 200), np.hanning(400)[200:]]
    X, views = np.abs(np.fft.rfft(w, n)) ** 2, []
    for lo, hi in ((2500, 16000), (3000, 9000)):
        b, m = (f > lo) & (f < hi), int(800 / f[1])
        ripple = np.log(X[b] / X[b].sum() + 1e-9)
        ripple = ripple - np.convolve(ripple, np.ones(m) / m, "same")
        ripple = np.clip(ripple, -3 * ripple.std(), 3 * ripple.std())
        views.append(np.interp(GRID, tau, np.abs(np.fft.rfft(ripple * np.hanning(len(ripple)), 1 << 14))))
    e = np.abs(np.fft.ifft(np.fft.fft(w, 8192) * (np.fft.fftfreq(8192) > 0) * 2))[: len(w)]
    e = e - e.mean()
    a = np.correlate(e, e, "full")[len(e) - 1 :]
    views.append(np.interp(GRID, np.arange(len(a)) / Q * 1e3, a))
    k = np.exp(-0.5 * (np.arange(-15, 16) * 0.01 / 0.05) ** 2)
    views = [np.convolve(v, k / k.sum(), "same") for v in views]
    s, g = sum((v - v.mean()) / v.std() for v in views)[8:-8], GRID[8:-8]
    i = np.argmax(s)
    return float(g[i]), float(s[i] - s[np.abs(g - g[i]) >= 0.15].max())


def kind(gaps):
    """Name a call by its gaps in seconds."""
    g = 1000 * np.asarray(gaps, float)
    m = np.median(g)
    if len(g) >= 5 and np.median(g[:6]) <= 75:
        return "run"
    if (np.std(g) / np.mean(g) < 0.1 and m > 180) or m > 330:
        return "train"
    return "coda" if len(g) <= 9 else "long"


def same(a, b):
    """Is one call an echo of the other: most clicks of the shorter one, three at least, at one constant offset?"""
    d = np.subtract.outer(b, a)
    return max((np.abs(d - o).min(1) <= 0.0015).sum() for o in d.ravel()) >= max(3, math.ceil(0.75 * min(d.shape)))


# ---------------------------------------------------------------- jobs


def hour_of(path):
    """20180707_105402Z -> 2018-07-07T10:54:02"""
    s = Path(path).stem[-16:]
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}"


def minute(path):
    t, level, W = clicks(lambda a, b: read(path, a, b), 0, 50.0)
    n = dict.fromkeys(("coda", "run", "three", "train", "long"), 0)
    levels, clear = [], 0
    for run, _, _, total in calls(t, level, W) if len(t) > 3 else []:
        what = kind(np.diff(t[run]))
        n["three" if what in ("coda", "run") and len(run) < 4 else what] += 1
        if what in ("coda", "run"):
            levels.append(np.median(level[run]))
            clear += spacing(total)[1] >= LEAD
    return [hour_of(path), len(t), *n.values(), clear, f"{np.median(levels):.1f}" if levels else ""]


def stretch(job):
    path, a = job
    t, level, W = clicks(lambda a, b: read(path, a, b), a, a + 120)
    rows = []
    for run, mid, low, total in calls(t, level, W) if len(t) > 3 else []:
        u, what = t[run], kind(np.diff(t[run]))
        if what != "train":
            ms, lead = spacing(total)
            gaps = " ".join(f"{1000 * g:.1f}" for g in np.diff(u))
            rows.append([hour_of(path), f"{u[0]:.4f}", len(run), what, f"{np.median(level[run]):.1f}", f"{mid:.2f}", f"{low:.2f}", f"{ms:.2f}", f"{lead:.1f}", gaps])
    return rows


def write(out, head, rows):
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head.split())
        w.writerows(rows)


def files(folder):
    return sorted(Path(folder).expanduser().glob("*S06_RH401_*Z.flac"))


# ---------------------------------------------------------------- hours


def pick(path, least=3, clear=2, cap=40):
    """Hours whose first 50 s hold at least three codas or runs of four or more clicks, and two calls with a clear spacing.

    Hits less than 12 h apart are one encounter. The fullest hour of each encounter comes first, then the second of each."""
    from datetime import datetime

    rows = [r for r in csv.DictReader(open(path)) if int(r["coda"]) + int(r["run"]) >= least and int(r["clear"]) >= clear]
    met, last = [], None
    for r in sorted(rows, key=lambda r: r["hour"]):
        now = datetime.fromisoformat(r["hour"])
        if last is None or (now - last).total_seconds() >= 12 * 3600:
            met.append([])
        met[-1].append((-int(r["coda"]) - int(r["run"]), r["hour"]))
        last = now
    met = [sorted(m) for m in met if not any(h.startswith(OUT) for _, h in m)]
    order = [(place, m[place], k + 1) for k, m in enumerate(met) for place in range(len(m))]
    return [(hour, k, -n) for place, (n, hour), k in sorted(order)][:cap], len(rows)


# ---------------------------------------------------------------- scoring


def load(path=CALLS, least=3, lead=LEAD):
    """{hour: calls as (start, end, spacing, click times, kind)} with a clear spacing, without the later copy of an echoed call."""
    out = {}
    for r in csv.DictReader(open(path, newline="")):
        if r["kind"] in ("coda", "run") and int(r["clicks"]) >= least and not r["hour"].startswith(OUT):
            t = float(r["start"]) + np.concatenate([[0], np.cumsum([float(g) / 1000 for g in r["gaps_ms"].split()])])
            out.setdefault(r["hour"], []).append((t[0], t[-1], float(r["spacing_ms"]), t, r["kind"], float(r["lead"])))
    for h, v in out.items():
        v.sort(key=lambda q: q[:3])
        first = [b for j, b in enumerate(v) if not any(b[0] - a[0] <= 8 and same(a[3], b[3]) for a in v[max(0, j - 40) : j])]
        out[h] = [q for q in first if q[5] >= lead]
    return out


def lags(v, lo=APART, hi=np.inf):
    """Lag, block and both indices for every two calls less than REACH apart whose spacings differ by lo to hi."""
    s, d = np.array([q[0] for q in v]), np.array([q[2] for q in v])
    i, j = np.triu_indices(len(s), 1)
    apart = np.abs(d[j] - d[i]) + 1e-9
    keep = (s[j] - s[i] < REACH) & (apart >= lo) & (apart < hi)
    i, j = i[keep], j[keep]
    return s[j] - s[i], (s[i] // BLOCK).astype(int), i, j


def pool(some, lo=APART, hi=np.inf):
    found = [lags(v, lo, hi)[:2] for v in some.values()]
    return np.concatenate([a for a, _ in found]), np.concatenate([b + 1000 * k for k, (_, b) in enumerate(found)])


def count(x, window):
    return int(((x >= window[0]) & (x < window[1])).sum())


def rate(x, over, under):
    return (count(x, over) + 0.5) / (count(x, under) + 0.5) * (under[1] - under[0]) / (over[1] - over[0])


def spread(values):
    values = np.array(values)
    return math.sqrt((len(values) - 1) / len(values) * ((values - values.mean()) ** 2).sum())


def ratio(x, block, over=JOIN, under=WAIT):
    """Pairs per second of lag in one window over another, and the standard error of its log, leaving out blocks."""
    return rate(x, over, under), spread([math.log(rate(x[block != k], over, under)) for k in np.unique(block)])


def span(r, z=Z):
    return r[0] * math.exp(-z * r[1]), r[0] * math.exp(z * r[1])


def shown(r):
    return "{:.2f} ({:.2f} to {:.2f})".format(r[0], *span(r))


def chance(some, rng, runs=1000):
    """Join over wait when all calls of one spacing are moved together by 10 to 30 s. Keeps each caller's own rhythm."""
    out = []
    for _ in range(runs):
        now = {}
        for h, v in some.items():
            far = rng.uniform(10, 30, 100) * rng.choice([-1, 1], 100)
            bin_ = np.floor((np.array([q[2] for q in v]) + rng.uniform(0, APART)) / APART).astype(int)
            now[h] = [(q[0] + far[b], *q[1:3]) for q, b in zip(v, bin_)]
            now[h].sort()
        out.append(rate(pool(now)[0], JOIN, WAIT))
    return np.array(out)


def order(some, lo=APART, hi=np.inf, window=AROUND, apart=False):
    """For every run and coda of two callers whose starts lie in the window: did the run come first? With blocks."""
    first, block = [], []
    for k, v in enumerate(some.values()):
        lag, b, i, j = lags(v, lo, hi)
        run = np.array([q[4] == "run" for q in v])
        ends = np.array([q[1] for q in v])
        starts = np.array([q[0] for q in v])
        keep = (lag >= window[0]) & (lag < window[1]) & (run[i] != run[j])
        if apart:
            keep &= starts[j] > ends[i]
        first += list(run[i][keep])
        block += list(b[keep] + 1000 * k)
    return np.array(first, float), np.array(block)


def share(first, block):
    """Share of pairs in which the run came first, shrunk by half a pair each way, and its standard error over blocks."""
    p = lambda x: (x.sum() + 0.5) / (len(x) + 1)
    return p(first), spread([p(first[block != k]) for k in np.unique(block)])


def encounters(some):
    """{encounter: its hours}, from gulf-codas-hours.csv"""
    out = {}
    for r in csv.DictReader(open(HERE / "gulf-codas-hours.csv")):
        if r["hour"] in some:
            out.setdefault(r["encounter"], []).append(r["hour"])
    return out


def without(some, hours):
    return {h: v for h, v in some.items() if h not in hours}


def read_join(some, met, null):
    c = ratio(*pool(some))
    left = [rate(pool(without(some, hours))[0], JOIN, WAIT) for hours in met.values()]
    if span(c)[0] > 1 and c[0] > null and min(left) > 1:
        return "transfers", c, left
    return "does not transfer" if span(c)[1] < TAGS[1] else "undetermined", c, left


def read_order(some, met):
    p, se = share(*order(some))
    far = share(*order(some, window=ASIDE))[0]
    left = [share(*order(without(some, hours)))[0] for hours in met.values()]
    lo, hi = p - Z * se, p + Z * se
    if (lo > max(0.5, far) and min(left) > 0.5) or (hi < min(0.5, far) and max(left) < 0.5):
        return "the run comes first" if p > 0.5 else "the coda comes first", (p, lo, hi), far, left
    return "no order" if lo > 0.4 and hi < 0.6 else "undetermined", (p, lo, hi), far, left


def score():
    some = load()
    met = encounters(some)
    print(len(met), "encounters,", len(some), "hours,", sum(map(len, some.values())), "calls,", sum(q[4] == "run" for v in some.values() for q in v), "of them runs")
    null = chance(some, np.random.default_rng(1))
    word, c, left = read_join(some, met, np.quantile(null, 0.9875))
    lag, _ = pool(some)
    print(f"QUESTION 1, join over wait: {shown(c)}, pairs {count(lag, JOIN)} and {count(lag, WAIT)}")
    print(f"  callers moved apart: median {np.median(null):.2f}, 98.75% at {np.quantile(null, 0.9875):.2f}; without one encounter {min(left):.2f} to {max(left):.2f} -> {word.upper()}")
    word, p, far, left = read_order(some, met)
    first, _ = order(some)
    print("QUESTION 2, the run first: {:.3f} ({:.3f} to {:.3f})".format(*p), f"of {len(first)} pairs, 10 to 60 s apart {far:.3f}; without one encounter {min(left):.3f} to {max(left):.3f} -> {word.upper()}")
    print("REPORTED")
    windows = ((0, 0.05), (0.05, 0.15), JOIN, WAIT, LATER, (10, 20), (20, 60))
    parts = [("two callers", some, APART, np.inf), ("0.3 ms or more", some, 0.3, np.inf), ("one caller, under 0.1 ms", some, 0, 0.1)]
    parts += [("four clicks or more", load(least=4), APART, np.inf), ("lead of 3", load(lead=3), APART, np.inf)]
    parts += [("after the first 50 s", {h: [q for q in v if q[0] >= 50] for h, v in some.items()}, APART, np.inf)]
    parts += [(f"encounter {e}", {h: some[h] for h in hours}, APART, np.inf) for e, hours in met.items()]
    print("  pairs per second of lag at", *(f"{a:g}-{b:g}" for a, b in windows), "s")
    for name, now, lo, hi in parts:
        lag, b = pool(now, lo, hi)
        if count(lag, (0, 3)):
            per = " ".join(f"{count(lag, w) / (w[1] - w[0]):.1f}" for w in windows)
            print(f"  {name}: {per}; join/wait {count(lag, JOIN)}/{count(lag, WAIT)} {shown(ratio(lag, b))}, join/later {rate(lag, JOIN, LATER):.2f}")
    for name, args in (("one caller, under 0.1 ms", dict(lo=0, hi=0.1)), ("calls that do not overlap", dict(apart=True)), ("0.3 ms or more", dict(lo=0.3))):
        first, b = order(some, **args)
        p, se = share(first, b)
        print(f"  run first, {name}: {p:.3f} ± {Z * se:.3f} of {len(first)}")


# ---------------------------------------------------------------- power


def loosen(v, rng, joiners=0.0, after=0.5):
    """Move every call by 10 to 30 s either way. Then let some start 0.15 to 1 s after another caller, and put
    the run first in a share `after` of the pairs it forms with codas."""
    s = np.array([q[0] for q in v]) + rng.uniform(10, 30, len(v)) * rng.choice([-1, 1], len(v))
    d, run = np.array([q[2] for q in v]), np.array([q[4] == "run" for q in v])
    for i in np.flatnonzero(rng.random(len(v)) < joiners):
        some = np.flatnonzero((np.abs(d - d[i]) >= APART) & (np.abs(s - s[i]) < 30))
        if len(some):
            s[i] = s[rng.choice(some)] + rng.uniform(*JOIN)
    for i in np.flatnonzero(run) if after != 0.5 else []:
        for j in np.flatnonzero(~run & (np.abs(d - d[i]) >= APART) & (np.abs(s - s[i]) < AROUND[1])):
            s[j] = s[i] + abs(s[j] - s[i]) * (1 if rng.random() < after else -1)
    return sorted([(a, a + q[1] - q[0], q[2], q[3] - q[0] + a, q[4], q[5]) for a, q in zip(s, v)], key=lambda q: q[:3])


def draw(size, rng):
    """`size` hours, one per encounter, each a copy of one of the two hours of 7 July thinned to 30-100% of its calls."""
    base = [v for v in load(HERE / "gulf-codas-7july.csv").values()]
    return {str(k): [q for q in base[rng.integers(len(base))] if rng.random() < keep] for k, keep in enumerate(rng.uniform(0.3, 1, size))}


def one_power(job):
    size, joiners, after, seed = job
    global OUT
    OUT = "none"
    rng = np.random.default_rng(seed)
    some = {k: loosen(v, rng, joiners, after) for k, v in draw(size, rng).items()}
    met = {k: [k] for k in some}
    a, c, _ = read_join(some, met, 1.0)
    b, p, _, _ = read_order(some, met)
    return a, c[0], b, p[0]


def show_power(runs=200):
    with Pool() as pool_:
        for size in (15, 25, 40):
            for joiners, after in ((0, 0.5), (0.03, 0.5), (0.05, 0.5), (0.1, 0.5), (0, 0.4), (0, 0.35)):
                got = pool_.map(one_power, [(size, joiners, after, k) for k in range(runs)])
                words = lambda k: ", ".join(f"{w} {np.mean([g[k] == w for g in got]):.0%}" for w in sorted({g[k] for g in got}))
                print(f"{size} hours, joiners {joiners:.0%}, run first {after:.0%}: ratio {np.median([g[1] for g in got]):.2f} [{words(0)}] | share {np.median([g[3] for g in got]):.3f} [{words(2)}]", flush=True)


# ---------------------------------------------------------------- planted codas


def donors(path, table, most=40):
    """Loud clean codas of 7 July, each click cut out by itself."""
    rows = [r for r in csv.DictReader(open(table)) if r["kind"] in ("coda", "run") and 4 <= int(r["clicks"]) <= 12]
    rows = [r for r in rows if float(r["level_db"]) >= 26 and float(r["likeness"]) >= 0.8 and float(r["lead"]) >= LEAD]
    out, w = [], np.hanning(2 * int(0.001 * RATE))
    names = {hour_of(p): p for p in files(path)}
    for r in rows[:most]:
        if r["hour"] in names:
            u = np.concatenate([[0], np.cumsum([float(g) / 1000 for g in r["gaps_ms"].split()])])
            x, clip = read(names[r["hour"]], float(r["start"]) - 0.05, float(r["start"]) + u[-1] + 0.1), []
            for t in u:
                i, half = int((t + 0.05) * RATE) - int(0.003 * RATE), len(w) // 2
                c = x[i : i + int(0.034 * RATE)].copy()
                c[:half] *= w[:half]
                c[-half:] *= w[half:]
                clip.append(c)
            out.append((float(r["spacing_ms"]), u, clip))
    return out


def peak(x):
    from scipy.signal import resample_poly

    return power(resample_poly(x, 1, 2))


def planted(job):
    """Nine codas in one minute, at 16, 20 and 24 dB: how much of each came back, and its spacing."""
    path, a, D, seed = job
    rng, x, truth = np.random.default_rng(seed), read(path, a, a + 62), []
    if len(x) < 61 * RATE:
        return []
    floor = np.median(peak(x))
    for k in range(9):
        ms, u, clip = D[rng.integers(len(D))]
        t, level = 3 + 6 * k + rng.uniform(0, 1.5), (16, 20, 24)[k % 3]
        gain = np.sqrt(floor * 10 ** (level / 10) / np.median([peak(np.pad(c, 2000)).max() for c in clip]))
        for v, c in zip(u, clip):
            i = int((t + v) * RATE)
            x[i : i + len(c)] += gain * c
        truth.append((t + 0.003 + u, level, ms))
    t, lev, W = clicks(lambda a, b: x[int(a * RATE) : int(b * RATE)], 0, 60)
    found, out = calls(t, lev, W), []
    for u, level, ms in truth:
        best = max(((sum(np.abs(u - v).min() < 0.004 for v in t[q[0]]) / max(len(u), len(q[0])), k) for k, q in enumerate(found)), default=(0, -1))
        out.append((level, best[0], *(spacing(found[best[1]][3]) if best[0] >= 0.7 else (np.nan, 0)), ms))
    return out


# ---------------------------------------------------------------- self-tests


def self_test():
    rng = np.random.default_rng(3)
    t = np.array([0, 0.2, 0.4, 0.7])
    assert same(t, t + 2.1) and not same(t, 2.1 + np.array([0, 0.21, 0.44, 0.67]))
    assert [kind(g) for g in ([0.05] * 9, [0.2, 0.2, 0.3], [0.5] * 6, [0.1] * 12)] == ["run", "coda", "train", "long"]
    assert list(without_echo(np.array([0, 0.05, 0.2, 0.25, 0.4, 0.45]))) == [True, False] * 3
    call = lambda a, d, what="coda": (a, a + 0.7, d, a + t, what, 9.0)
    v = [call(0, 3.0), call(0.5, 3.1), call(0.9, 3.5), call(2.4, 4.5, "run"), call(400, 3.0), call(401.5, 3.2)]
    lag, block, _, _ = lags(v)
    assert sorted(lag.round(2)) == [0.4, 0.9, 1.5, 1.5, 1.9, 2.4] and set(block) == {0, 1}
    assert math.isclose(rate(lag, JOIN, WAIT), 2.5 / 4.5 * 2 / 0.85)
    assert list(order({"a": v})[0]) == [0, 0, 0]
    # two callers with a pulse spacing of 3.0 and 3.6 ms, 0.4 s apart, in noise
    x, n = rng.normal(0, 1, int(12 * RATE)), int(0.0015 * RATE)
    for start, ms, gaps in ((3.0, 3.0, [0, 0.21, 0.42, 0.75]), (3.4, 3.6, [0, 0.15, 0.31, 0.47, 0.62]), (8.0, 3.0, 0.05 * np.arange(9))):
        shape = rng.normal(0, 1, n) * np.hanning(n)
        for g in gaps:
            for p, a in enumerate((60, 40, 25)):
                i = int((start + g + p * ms / 1000) * RATE)
                x[i : i + n] += a * shape
    u, level, W = clicks(lambda a, b: x[int(a * RATE) : int(b * RATE)], 0, 11)
    found = sorted((u[q[0]][0], len(q[0]), kind(np.diff(u[q[0]])), spacing(q[3])[0]) for q in calls(u, level, W))
    assert [f[1:3] for f in found] == [(4, "coda"), (5, "coda"), (9, "run")], found
    assert np.allclose([f[3] for f in found], [3.0, 3.6, 3.0], atol=0.1), found
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--minutes", nargs=2, metavar=("DIR", "OUT"))
    mode.add_argument("--hours", metavar="CSV")
    mode.add_argument("--table", nargs=2, metavar=("DIR", "OUT"))
    mode.add_argument("--plant", nargs=2, metavar=("DIR", "DIR_7_JULY"))
    for name in ("--power", "--test"):
        mode.add_argument(name, action="store_true")
    args = ap.parse_args()
    if args.minutes:
        with Pool() as p:
            write(args.minutes[1], "hour clicks coda run three train long clear level_db", p.map(minute, files(args.minutes[0]), chunksize=4))
    elif args.hours:
        hours, hits = pick(args.hours)
        print(hits, "hits;", len({k for _, k, _ in hours}), "encounters besides", OUT, file=sys.stderr)
        print("hour,encounter,codas_and_runs", *(f"{h},{k},{n}" for h, k, n in hours), sep="\n")
    elif args.table:
        with Pool() as p:
            rows = p.map(stretch, [(f, a) for f in files(args.table[0]) for a in np.arange(0, 3600, 120.0)], chunksize=1)
        write(args.table[1], "hour start clicks kind level_db likeness least_likeness spacing_ms lead gaps_ms", [r for some in rows for r in some])
    elif args.plant:
        D, rng = donors(args.plant[1], HERE / "gulf-codas-7july.csv"), np.random.default_rng(1)
        with Pool() as p:
            got = p.map(planted, [(f, a, D, k) for k, (f, a) in enumerate((f, a) for f in files(args.plant[0]) for a in rng.uniform(0, 3530, 2))])
        got = np.array([g for some in got for g in some])
        for level in (16, 20, 24):
            g = got[got[:, 0] == level]
            ok = g[(g[:, 1] >= 0.7) & (g[:, 3] >= LEAD)]
            print(f"{level} dB: {len(g)} planted, whole {np.mean(g[:, 1] == 1):.2f}, 70% of clicks {np.mean(g[:, 1] >= 0.7):.2f}, with a clear spacing {len(ok) / len(g):.2f}, which is within 0.1 ms in {np.mean(np.abs(ok[:, 2] - ok[:, 4]) <= 0.1):.2f}")
    elif args.power:
        show_power()
    elif args.test:
        self_test()
    else:
        score()


if __name__ == "__main__":
    main()
