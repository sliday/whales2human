"""Does the low-frequency sound of the hour, ships and air guns, set the pace that whales share? See plan-sound.md.

    python3 sound.py table NOISE SITE            NOISE: folder of noise.py. Writes sound-SITE.csv, one row for each whale
    python3 sound.py supply SITE [SITE ...]      how much sound of either kind there is, no pace
    python3 sound.py plant SITE [SITE ...]       would the test notice a pace set by the sound?
    python3 sound.py score SITE [SITE ...]"""
import csv
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from pace import Gulf

HERE = Path(__file__).resolve().parent
NAMES = "20-60 60-120 120-300 300-600 600-1000 1000-1800".split()
WIN, HOP, RIDGE = 300.0, 60.0, 30.0                       # s, s, strength that keeps the weights small
REGULAR = 0.3                                             # above it pulses can be seen by eye
FITTED = 0, 2, 3, 5, 6, 7                                 # four levels, regularity and height of the pulses


def readings(p, step):
    """every minute, over five minutes: middle, level of six bands (dB), how regularly pulses return after 6 to 30 s, how high they stand (dB)"""
    n, h, o = int(WIN / step), int(HOP / step), []
    for a in range(0, len(p) - n + 1, h):
        x = p[a:a + n].astype(float)
        if np.isnan(x).mean() > 0.2:
            o.append([a * step + WIN / 2] + [np.nan] * 8)
            continue
        y = x[:, 1:3].mean(1)                             # 60 to 300 Hz
        y = np.where(np.isnan(y), np.nanmedian(y), y)
        m, c, i = int(20 / step), np.r_[0, np.cumsum(y)], np.arange(0, n, 8)
        lo, hi = np.maximum(0, i - m // 2), np.minimum(n, i + m // 2)
        z = np.convolve(y - np.interp(np.arange(n), i, (c[hi] - c[lo]) / (hi - lo)), np.ones(4) / 4, "same")
        z = np.clip(z, -6, None)
        z -= z.mean()
        ac = np.fft.irfft(abs(np.fft.rfft(z, 2 * n)) ** 2)[:n]
        ac /= ac[0] + 1e-9
        q = int(6 / step) + ac[int(6 / step):int(30 / step)].argmax()
        o.append([a * step + WIN / 2, *np.nanmedian(x, 0), min(ac[q], 1.15 * ac[2 * q - 6:2 * q + 7].max()), np.percentile(z, 98) - np.median(z)])
    return np.array(o)


def table(noise, site):
    W, R = list(csv.DictReader(open(HERE / f"whales-{site}.csv"))), {}
    with open(HERE / f"sound-{site}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["whale", *NAMES, "regular", "height"])
        for q in W:
            name = q["file"]
            if name not in R:
                z = np.load(f"{noise}/{name}.npz")
                R = {name: readings(z["p"], float(z["step"]))}
                R[name][:, 0] += datetime.strptime(name, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()
            r = R[name]
            m = (r[:, 0] >= float(q["first"]) - 30) & (r[:, 0] <= float(q["last"]) + 30) & np.isfinite(r[:, 1])
            v = r[m, 1:].mean(0) if m.any() else [np.nan] * 8
            w.writerow([q["whale"], *(f"{x:.3f}" for x in v)])


def load(sites):
    X = [[float(v) for v in list(r.values())[1:]] for s in sites for r in csv.DictReader(open(HERE / f"sound-{s}.csv"))]
    return Gulf(HERE, sites), np.array(X)


def foretold(G, X, ok):
    """pace of every whale from the sound alone, weights from all other days"""
    Z = (X - X[ok].mean(0)) / X[ok].std(0)
    A, out = np.column_stack([np.ones(len(Z)), Z[:, FITTED]]), np.full(len(Z), np.nan)
    for u in np.unique(G.day[ok]):
        m, k = ok & (G.day != u), ok & (G.day == u)
        out[k] = A[k] @ np.linalg.solve(A[m].T @ A[m] + RIDGE * np.diag([0] + [1] * len(FITTED)), A[m].T @ G.z[m])
    return out


def likeness(G, z, i, j, D):
    """as Gulf.alike, with given draws of days"""
    c = np.bincount(np.r_[i, j], minlength=len(z))
    w, k, n = 1 / np.sqrt(c[i] * c[j]), G.day[i], len(G.names)
    a, b = np.bincount(k, w * z[i] * z[j], n), np.bincount(k, w * (z[i] ** 2 + z[j] ** 2) / 2, n)
    return np.r_[a.sum() / b.sum(), (D @ a) / (D @ b)]


def score(sites):
    G, X = load(sites)
    ok = G.good & np.isfinite(X).all(1)
    say = lambda n, v: print(f"{n}: {v[0]:+.2f} ({np.nanpercentile(v[1:], 2.5):+.2f} to {np.nanpercentile(v[1:], 97.5):+.2f})")
    f = foretold(G, X, ok)
    rest = G.z - f
    rest = (rest - rest[ok].mean()) / rest[ok].std()
    m = ok[G.I] & ok[G.J]
    i, j = G.I[m], G.J[m]
    D = G.draw(G.day[i], 4000)
    a, b = likeness(G, G.z, i, j, D), likeness(G, rest, i, j, D)
    print(f"{ok.sum()} whales on {len(set(G.day[ok]))} days, {len(i)} pairs on {len(set(G.day[i]))} days")
    say("pace of whales heard at once", a)
    say("the same with the sound taken out", b)
    say("TEST  how much goes", a - b)
    top = np.nanpercentile((a - b)[1:], 97.5)
    print("  ->", "NOT THE SOUND: less than half goes" if top < a[0] / 2 else "THE SOUND: at least half goes" if np.nanpercentile((a - b)[1:], 2.5) > a[0] / 2 else "not decided")
    print(f"squared error taken off by the sound, each day foretold without itself: {100 * (1 - ((G.z - f)[ok] ** 2).sum() / (G.z[ok] ** 2).sum()):.1f}%")
    pulses(G, X, ok)
    rank = lambda v: np.argsort(np.argsort(v)).astype(float)
    k, rng = np.flatnonzero(ok), np.random.default_rng(0)
    u, d = np.unique(G.day[k], return_inverse=True)
    own = [np.flatnonzero(d == q) for q in range(len(u))]
    draws = [np.concatenate([own[q] for q in rng.integers(len(u), size=len(u))]) for _ in range(1000)]
    for q, n in enumerate([*NAMES, "regular pulses", "height of pulses"]):
        c = lambda s: np.corrcoef(rank(X[k[s], q]), rank(G.z[k[s]]))[0, 1]
        say(f"  {n:16s} rank correlation with the interval", np.array([c(slice(None)), *(c(s) for s in draws)]))


def pulses(G, X, ok):
    """middle interval of whales heard with regular pulses against whales without, within 7.5 days at the same array, days drawn"""
    y, t, on = np.log(np.array([np.exp(np.median(p)) if len(p) else np.nan for p in G.p])), (G.first + G.last) / 2, X[:, 6] > REGULAR
    near = lambda k: ok & ~on & (G.site == G.site[k]) & (abs(t - t[k]) < 7.5 * 86400)
    k = [q for q in np.flatnonzero(ok & on) if near(q).sum() >= 5]
    v, d = np.array([y[q] - y[near(q)].mean() for q in k]), G.day[k]
    D = G.draw(d, 4000)
    a, n = np.bincount(d, v, len(G.names)), np.bincount(d, minlength=len(G.names))
    r = 100 * np.expm1(np.r_[v.mean(), (D @ a) / (D @ n)])
    print(f"interval between clicks with regular pulses against without: {r[0]:+.0f}% ({np.percentile(r[1:], 2.5):+.0f} to {np.percentile(r[1:], 97.5):+.0f}), {len(k)} whales on {len(set(d))} days")


def plant(sites, reps=100):
    """the pace of whole days given to other days, so that the sound tells nothing. Then a pace set by the sound is mixed in"""
    G, X = load(sites)
    ok, rng, true = G.good & np.isfinite(X).all(1), np.random.default_rng(1), G.z.copy()
    Z = ((X - X[ok].mean(0)) / X[ok].std(0))[:, FITTED]
    m = ok[G.I] & ok[G.J]
    i, j = G.I[m], G.J[m]
    order = np.argsort(G.first)
    order = order[ok[order]]
    for share in (0.0, 0.25, 0.5):
        out, at = [], []
        for _ in range(reps):
            z = np.full(len(true), np.nan)
            z[order] = np.roll(true[order], rng.integers(30, len(order) - 30))
            s = Z @ rng.normal(size=len(FITTED))
            G.z = np.sqrt(1 - share) * z + np.sqrt(share) * (s - s[ok].mean()) / s[ok].std()
            f = foretold(G, X, ok)
            r = G.z - f
            r = (r - r[ok].mean()) / r[ok].std()
            D = G.draw(G.day[i], 300, rng.integers(1 << 30))
            a, b = likeness(G, G.z, i, j, D), likeness(G, r, i, j, D)
            lo, hi = np.nanpercentile((a - b)[1:], [2.5, 97.5])
            out.append("not" if hi < a[0] / 2 else "sound" if lo > a[0] / 2 else "open"), at.append((a[0], (a - b)[0]))
        G.z = true
        print(f"{100 * share:.0f}% of the spread set by the sound: not the sound in {out.count('not')}%, the sound in {out.count('sound')}%, not decided in {out.count('open')}% of {reps} draws. Likeness {np.mean(at, 0)[0]:+.2f}, of which {np.mean(at, 0)[1]:+.2f} goes")


def supply(sites):
    G, X = load(sites)
    ok = G.good & np.isfinite(X).all(1)
    loud = ok & (X[:, 6] > REGULAR)
    days = np.unique(G.names[G.day[loud]])
    t = np.array([datetime.strptime(x, "%Y%m%d").toordinal() for x in days])
    print(f"{ok.sum()} whales on {len(set(G.day[ok]))} days. With regular pulses {loud.sum()} whales on {len(days)} days in {1 + (np.diff(t) > 7).sum() if len(t) else 0} spells a week or more apart: {' '.join(days)}")
    print("levels, 10th to 90th percentile (dB): " + ", ".join(f"{n} Hz {np.percentile(X[ok, q], 10):.0f} to {np.percentile(X[ok, q], 90):.0f}" for q, n in enumerate(NAMES)))


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    what, *rest = sys.argv[1:]
    table(*rest) if what == "table" else {"score": score, "supply": supply, "plant": plant}[what](rest)
