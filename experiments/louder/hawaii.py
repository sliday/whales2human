"""Do whales off Hawaii call louder just after another whale? See plan-3.md.

Usage: python3 -I experiments/louder/hawaii.py experiments/hawaii-codas.csv --planted | --real [--loose]
Needs NumPy and pandas. --loose takes rows with `likely` of 0.3 or more.
"""
import sys

import numpy as np
import pandas as pd


def read(path, least):
    """Tracks as (encounter, start times, levels, classes): 1 just after another, 2 just before one, 0 alone, -1 overlap."""
    d = pd.read_csv(path)
    d = d[(d["likely"] >= least) & ~d["flags"].fillna("").str.contains("endfire|double")]
    out = []
    for name, g in d.sort_values("start").groupby("encounter"):
        s, e, w, y = (g[k].values for k in ("start", "end", "delay_ms", "level_db"))
        y = y + g["noise_db"].values
        track, last = np.zeros(len(g), int), []
        kind = np.zeros(len(g), int)
        for i in range(len(g)):
            fit = [(abs(w[j] - w[i]), k) for k, j in enumerate(last) if s[i] - e[j] < 60 and abs(w[j] - w[i]) < .5]
            if fit:
                track[i] = min(fit)[1]
                last[track[i]] = i
            else:
                track[i] = len(last)
                last.append(i)
            o = np.abs(w - w[i]) > 1
            if np.any(o & (s < e[i]) & (e > s[i])):
                kind[i] = -1
            elif np.any(o & (e <= s[i]) & (s[i] - e < 5)):
                kind[i] = 1
            elif np.any(o & (s >= e[i]) & (s - e[i] < 5)):
                kind[i] = 2
        for t in range(len(last)):
            m = track == t
            if m.sum() >= 3 and np.any(kind[m] == 0):
                out.append((name, s[m], y[m], kind[m]))
    return out


class Score:
    """Mean of level minus the mean of the codas alone within 60 s, for one class, as weights on the levels."""

    def __init__(self, tracks, which):
        self.w, self.n = [], 0
        for _, s, _, kind in tracks:
            near = (np.abs(s[:, None] - s) < 60) & (kind == 0)
            np.fill_diagonal(near, False)
            use = (kind == which) & near.any(1)
            w = use.astype(float) - (near[use] / near[use].sum(1, keepdims=True)).sum(0)
            self.w.append(w)
            self.n += use.sum()

    def __call__(self, levels):
        return sum(w @ y for w, y in zip(self.w, levels)) / max(self.n, 1)


def turned(tracks, levels, rng):
    return [np.roll(y, rng.integers(len(y))) for y in levels]


def main():
    rng = np.random.default_rng(1)
    tracks = read(sys.argv[1], .3 if "--loose" in sys.argv else .5)
    levels = [y for _, _, y, _ in tracks]
    after, before = Score(tracks, 1), Score(tracks, 2)
    print(f"tracks {len(tracks)}, codas {sum(map(len, levels))}, scored just after another {after.n}, just before another {before.n}")
    if "--planted" in sys.argv:
        for size in (0, 1, 2, 3):
            hits = np.zeros(2)
            for _ in range(200):
                base = [y + size * (k == 1) for y, (_, _, _, k) in zip(turned(tracks, levels, rng), tracks)]
                null = [turned(tracks, base, rng) for _ in range(300)]
                a, b = np.array([after(q) for q in null]), np.array([after(q) - before(q) for q in null])
                one, two = np.mean(a >= after(base)) < .05, np.mean(b >= after(base) - before(base)) < .05
                hits += one, one and two
            print(f"  louder by {size} dB: above zero found {hits[0] / 200:.2f}, held by both rules {hits[1] / 200:.2f}", flush=True)
        return
    null = [turned(tracks, levels, rng) for _ in range(10000)]
    for name, f in (("just after another", after), ("just before another", before), ("after minus before", lambda q: after(q) - before(q))):
        real, fake = f(levels), np.array([f(q) for q in null])
        half = np.quantile(np.abs(fake - fake.mean()), .95)
        d = real - fake.mean()
        print(f"{name:20} {d:+.2f} dB ({d - half:+.2f} to {d + half:+.2f})  one-sided p {(1 + np.sum(fake >= real)) / 10001:.4f}")
    for name in sorted({n for n, *_ in tracks}):
        part = [q for q in tracks if q[0] == name]
        f = Score(part, 1)
        if f.n:
            print(f"    {name}: just after another {f([q[2] for q in part]):+.1f} dB, codas {f.n}")


if __name__ == "__main__":
    main()
