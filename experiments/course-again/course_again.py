"""Do companions change course together within ten minutes, on three dates that did not suggest it?

course_again.py S06 --old    six old pairs with whole compasses, to show that this program gives the old number again; prints the weights
course_again.py S06 --plan   the new dates: moments, false alarms and power, with whales of different dates side by side
course_again.py S06          the score

heading_turn.py is that of T-1931 (experiments/course-minutes), unchanged. New here: the dates, the end of wear, the repaired compasses
and frozen weights. Rules: plan.md"""
import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import loadmat

import heading_turn as h

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "silence-course"))
import silence_course as sc  # noqa: E402

WEIGHTS, WINDOW, LIMIT = (.48, .32), 600, .05                         # from the six old pairs, records cut
TEN = {"sw14_106a": 0, "sw14_106b": 12898, "sw14_114a": 0, "sw14_114b": 4286, "sw15_100a": 0, "sw15_100b": 2751}


def load(folder, add, blame="acc"):
    """tag -> (first second on the clock of the date, running sum of the horizontal direction, depth), as heading_turn.load gives it"""
    out = {}
    for tag, start in add.items():
        m = loadmat(os.path.join(folder, tag + "prh10.mat"), variable_names=["p", "fs", "pitch", "head"] + (["A", "M", "Aw", "Mw"] if tag in sc.MIRROR else []))
        fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
        c, a = sc.heading(m, blame) if tag in sc.MIRROR else (np.ravel(m["pitch"]).astype(float), np.ravel(m["head"]).astype(float))
        n = int((min(sc.END.get(tag, np.inf) * fs, len(p)) - 1) / fs)
        i, (at, gap) = np.round(np.arange(n) * fs).astype(int), sc.SKIP.get(tag, (np.inf, 0))
        t = np.round(np.arange(n) + np.where(np.arange(n) > at, gap, 0) + start).astype(int)
        full = np.arange(t[0], t[-1] + 1)
        j = i[np.clip(np.searchsorted(t, full, "right") - 1, 0, n - 1)]
        v = np.cos(c[j])[:, None] * np.c_[np.cos(a[j]), np.sin(a[j])]
        bad = ~np.isfinite(v).all(1)
        k = np.maximum.accumulate(np.where(bad, 0, np.arange(len(v))))
        out[tag] = (t[0], np.r_[[[0, 0]], np.cumsum(np.where(np.isfinite(v[k]), v[k], 0), 0)], p[j])
    return out


def news(R, w, weights=WEIGHTS):
    """as heading_turn.news, with the weights of the old dates"""
    N = {k: {} for k in R}
    for k, (t0, C, _) in R.items():
        for t in range(int(np.ceil((t0 + 3 * w) / h.STEP)) * h.STEP, t0 + len(C) - 1 - w, h.STEP):
            i = t - t0
            N[k][t] = h.unit(C[i + w] - C[i]) - weights[0] * h.unit(C[i] - C[i - w]) - weights[1] * h.unit(C[i] - C[i - 3 * w])
    return N


def show(N, w, rng, label, pairs=None, n=9999):
    T = h.tables(N, pairs or h.mates(N), w)
    r, p, mean, hi = h.test(T, rng, n)
    print(f"{label}: agreement {r:+.3f}, by chance {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {sum(x[4] for x in T)} moments " + str({x[0][5:]: x[4] for x in T}))
    return p


if __name__ == "__main__":
    folder, rng = sys.argv[1], np.random.default_rng(20261224)
    if "--old" in sys.argv:
        R = load(folder, sc.OLD)
        N, b = h.news(R, WINDOW)
        print("weights on the old pairs", b.round(3))
        show(N, WINDOW, rng, "old pairs, own weights")
        show(news(R, WINDOW), WINDOW, rng, "old pairs, frozen weights")
    elif "--plan" in sys.argv:
        N = news(load(folder, TEN), WINDOW)
        T = h.tables(N, h.mates(N), WINDOW)
        print(f"{sum(x[4] for x in T)} moments every five minutes", {x[0][5:]: x[4] for x in T})
        shares = (0, .1, .2, .3, .4)
        with ProcessPoolExecutor(4) as ex:
            r = list(ex.map(h.trial, [(N, WINDOW, s, 100 * i + j) for i, s in enumerate(shares) for j in range(12)]))
        print("whales of different dates, 480 made-up seas each: " + ", ".join(f"shared {s:.0%} found in {np.mean([q for _, y, q in r if y == s]):.0%}" for s in shares))
    else:
        R = load(folder, TEN)
        N = news(R, WINDOW)
        print("-> " + ("repeated" if show(N, WINDOW, rng, "three new pairs, 10 min") <= LIMIT else "not repeated"))
        for a, b, s in h.mates(N):
            show(N, WINDOW, rng, f"  {a[2:]} and {b[-1]}", [(a, b, s)], 1999)
        for w in (300, 1200, 1800):
            show(news(R, w), w, rng, f"  {w // 60} min", n=1999)
        show(h.news(R, WINDOW)[0], WINDOW, rng, "  own weights", n=1999)
        show(news(load(folder, TEN, "mag"), WINDOW), WINDOW, rng, "  the magnetometer blamed for 106b and 114b", n=1999)
