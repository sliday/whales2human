"""T-1351 against strangers whose first hunts lie exactly as far apart as those of the real whales. Made after the score of strangers.py.
Every whale of a date is replaced by one of another date, the same one in all its pairs. python replay_1351.py clall.txt"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hunt-together"))
import hunt_together as h  # noqa: E402

SEEN, N = .5, 3000


def first(clicks, tag):
    w = h.cs.Whale(*clicks[tag])
    return w.start[w.hunt][0]


def corr(x, y):
    k = np.isfinite(x) & np.isfinite(y)
    x, y = x[k], y[k]
    return np.corrcoef(x, y)[0, 1] if len(x) >= 60 and x.std() and y.std() else np.nan


def main():
    clicks = h.cs.read(Path(sys.argv[1]))
    n = {}
    for k in clicks:
        n[k[:8]] = n.get(k[:8], 0) + 1
    lone = {}
    for k in clicks:
        if n[k[:8]] == 1 and len(clicks[k][0]) > 100 and h.cs.Whale(*clicks[k]).hunt.sum() >= 4:
            at = first(clicks, k)
            t = np.unique(clicks[k][0]) - at + 36000                    # ten hours of room before the first hunt
            t = t[t >= 0]
            a = int(t[0] // 60)
            r = (np.bincount((t // 60).astype(int)) >= h.LEAST).astype(float)
            lone[k] = np.r_[np.full(a, np.nan), r[a:]]
    dates = {}
    print(f"{len(lone)} whales alone on their date. Minutes between the first hunts:")
    for d, groups in h.NEAR.items():
        for i, g in enumerate(groups):
            for a, b in combinations(g, 2):
                only = [{a: g[a], b: g[b]} if j == i else {} for j in range(len(groups))]
                for p in h.minutes(clicks, only, d):
                    dates.setdefault(d, []).append((a, b, (first(clicks, a) + g[a]) / 60, (first(clicks, b) + g[b]) / 60, p))
    for d, v in dates.items():
        print(f"  {d}:", ", ".join(f"{a[8:]}{b[8:]} {abs(f - e):.0f}" for a, b, e, f, _ in v))
    rng, names = np.random.default_rng(1), sorted(lone)
    look = lambda k, m: np.where((m >= 0) & (m < len(lone[k])), lone[k][np.clip(m, 0, len(lone[k]) - 1)], np.nan)
    real = [np.nanmean([np.nanmean([h.phi(p[4], strict=s) for p in v] + [np.nan]) for v in dates.values()]) for s in (False, True)]
    null = []
    for _ in range(N):
        rows = []
        for v in dates.values():
            tags = sorted({x for p in v for x in p[:2]})
            while True:
                who = dict(zip(tags, rng.choice(names, len(tags), replace=False)))
                got = []
                for a, b, e, f, p in v:
                    m = np.arange(p[1], p[2])
                    x, y = look(who[a], np.round(m - e).astype(int) + 600), look(who[b], np.round(m - f).astype(int) + 600)
                    got.append((np.isfinite(x) & np.isfinite(y)).mean())
                    got.append((corr(x, y), corr(np.where(p[3], x, np.nan), y)))
                if min(got[::2]) >= SEEN:
                    break
            q = np.array(got[1::2])
            rows.append([np.nanmean(c) if np.isfinite(c).any() else np.nan for c in q.T])
        null.append(np.nanmean(rows, 0))
    for name, r, o in zip(("all minutes", "away from shared clicks"), real, np.array(null).T):
        print(f"  {name}: real {r:+.3f}, strangers {o.mean():+.3f} (95% to {np.quantile(o, .95):+.3f}, largest {o.max():+.3f}), p {(1 + (o >= r).sum()) / (N + 1):.4f}")


if __name__ == "__main__":
    main()
