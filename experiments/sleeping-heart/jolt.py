"""Does the beat quicken after a jolt? See plan-5.md.

Usage: python3 -I experiments/sleeping-heart/jolt.py S06_DIR --planted | --real
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
WEAK = ("sw15_090b", "sw15_100b")
rng = np.random.default_rng(1)


def rate(hp, fs, around, squeeze=1.):
    """Beats a minute in a piece, only within 35% of the usual rate."""
    if squeeze != 1:
        n = int(len(hp) / squeeze)
        hp = np.stack([np.interp(np.arange(n) * squeeze, np.arange(len(hp)), hp[:, k]) for k in range(3)], 1)
    e = s.envelope(hp, fs)
    c = s.auto(e, fs)
    k = np.arange(int(60 / around / 1.35 * fs), min(int(60 / around / .65 * fs) + 1, len(c) - 1))
    k = k[(c[k] >= c[k - 1]) & (c[k] >= c[k + 1])]
    if not len(k) or c[k].max() < .1:
        return np.nan
    i = k[np.argmax(c[k])]
    a, b, d = c[i - 1:i + 2]
    return 60 * fs / (i + .5 * (a - d) / (a - 2 * b + d))


def change(r, t, end=42, squeeze=1.):
    hp, fs, usual = r
    a = rate(hp[int((t - 42) * fs):int((t - 4) * fs)], fs, usual)
    b = rate(hp[int((t + 4) * fs):int((t + end) * fs)], fs, usual, squeeze)
    return np.log(b / a)


rests, jolts, calm = [], [], []
for tag, spans in {**s.SEEN, **s.HELD}.items():
    fs, A, _ = s.load(sys.argv[1], tag)
    for a, d in spans:
        hp = s.band(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs)
        push = np.linalg.norm(hp, axis=1)
        v = np.array([push[int(i * fs):int((i + 1) * fs)].max() for i in range(int(len(push) / fs))])
        hot = np.flatnonzero(v > 6 * np.median(v))
        first = [h for i, h in enumerate(hot) if i == 0 or h - hot[i - 1] > 10]
        alone = [h for h in first if 50 <= h < len(v) - 50 and not np.any((np.abs(hot - h) < 45) & (np.abs(hot - h) > 10))]
        rests.append((hp, fs, 60 / s.beat(s.envelope(hp, fs), fs)[1]))
        jolts += [(len(rests) - 1, h + .5, tag, a) for h in alone]
        calm.append([t for t in range(50, len(v) - 50) if not len(hot) or np.abs(hot - t).min() >= 45])
use = [j for j in jolts if j[2] not in WEAK and calm[j[0]]]
other = [j for j in jolts if j[2] in WEAK and calm[j[0]]]
print(f"jolts that stand alone: {len(use)} on accepted tags ({len({j[2] for j in use})}), {len(other)} on weak tags")


def test(js, end=42, k=5000):
    x = np.array([change(rests[j[0]], j[1], end) for j in js])
    good = np.isfinite(x)
    pool = {}
    for j in {j[0] for j in js}:
        y = np.array([change(rests[j], t, end) for t in rng.choice(calm[j], min(150, len(calm[j])), replace=False)])
        pool[j] = y[np.isfinite(y)]
    keep = [i for i in np.flatnonzero(good) if len(pool[js[i][0]]) >= 5]
    null = np.array([np.mean([rng.choice(pool[js[i][0]]) for i in keep]) for _ in range(k)])
    return x, keep, null


if "--planted" in sys.argv:
    for faster in (0, .05, .1, .2):
        hits = 0
        for _ in range(100):
            js = [(j[0], float(rng.choice(calm[j[0]])), j[2], j[3]) for j in use]
            x = np.array([change(rests[j[0]], j[1], squeeze=1 + faster) for j in js])
            y = [np.mean([v for v in (change(rests[j[0]], float(rng.choice(calm[j[0]]))) for j in use) if np.isfinite(v)]) for _ in range(20)]
            hits += np.nanmean(x) > np.mean(y) + 1.645 * np.std(y, ddof=1)
        print(f"beat {100 * faster:.0f}% faster after random moments: found {hits / 100:.2f}", flush=True)
    sys.exit()
for label, js, end in (("accepted tags, 4 to 42 s after, planned", use, 42), ("accepted tags, 4 to 24 s after", use, 24), ("weak tags, 4 to 42 s after", other, 42)):
    x, keep, null = test(js, end)
    d, half = x[keep].mean() - null.mean(), np.quantile(np.abs(null - null.mean()), .95)
    f = lambda v: 100 * (np.exp(v) - 1)
    print(f"{label}: jolts used {len(keep)} of {len(js)}, beat changes by {f(d):+.1f}% ({f(d - half):+.1f} to {f(d + half):+.1f}), one-sided p {(1 + np.sum(null >= x[keep].mean())) / (1 + len(null)):.4f}")
    if end == 42:
        print("   " + ", ".join(f"{js[i][2][5:]} {f(x[i]):+.0f}%" for i in keep))
