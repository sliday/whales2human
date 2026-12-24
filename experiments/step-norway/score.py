"""Do male sperm whales off Norway turn more slowly when their clicks are further apart? See plan.md.

Usage: python3 -I score.py S299R_Supplement_data.csv --count | --planted | --real      (NumPy, pandas)
"""
import re
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def load():
    """tag: rows (dive, log time between, log gap of the clicks, log(turn + 3 degrees), depth, place, tilt, size of tilt, buzz next, buzz before)"""
    d = pd.read_csv(sys.argv[1], low_memory=False)
    out = {}
    for tag, q in d.groupby("ind"):
        q = q.sort_values("sfromtot").reset_index(drop=True)
        # on eight tags the heading stands still between fixes of the position: it is the course over ground and not the whale. Seen after the score
        if "--all" not in sys.argv and (np.abs(np.diff(q.heading_whale.dropna())) < .01).mean() > .5:
            continue
        t, h, p = q.sfromtot.values, np.radians(q.heading_whale.values), q.pitch_first.values
        dive = np.cumsum(np.r_[0, np.diff(t) - q.duration.values[:-1] > 300])
        rows = []
        for i in range(1, len(q) - 1):
            dt = t[i + 1] - t[i]
            ok = q.label[i] == "RC" and q.ClickN[i] >= 8 and .25 < q.ICI_med[i] < 3 and 15 <= dt <= 120 and q.ExposureType[i] == "BP" and q.ExposureType[i + 1] == "BP"
            ok = ok and dive[i] == dive[i + 1] and max(abs(p[i]), abs(p[i + 1])) < np.pi / 3 and np.isfinite([h[i], h[i + 1], p[i], p[i + 1], q.depth_first[i]]).all() and q.depth_first[i] > 50
            if ok:
                turn = np.degrees(abs(np.angle(np.exp(1j * (h[i + 1] - h[i]))))) * np.cos((p[i] + p[i + 1]) / 2)
                rows.append((dive[i], np.log(dt), np.log(q.ICI_med[i]), np.log(turn + 3), q.depth_first[i] / 1000, t[i] / 3600, p[i], abs(p[i]), q.label[i + 1] != "RC", dive[i - 1] == dive[i] and q.label[i - 1] != "RC"))
        r = np.array(rows, float).reshape(-1, 10)
        k = [x for x in np.unique(r[:, 0]) if (r[:, 0] == x).sum() >= 5]
        r = r[np.isin(r[:, 0], k)]
        if len(r) >= 40:
            out[tag] = r
    return out


def fit(r, buzz=True, y=None):
    """slope of the turning on the gap within dives: time between, depth, place, tilt and, if asked, buzzes next to the train taken out"""
    c = lambda v: v - np.array([v[r[:, 0] == k].mean() for k in np.unique(r[:, 0])])[np.searchsorted(np.unique(r[:, 0]), r[:, 0])]
    X = np.column_stack([c(r[:, k]) for k in (2, 1, 4, 5, 6, 7, *((8, 9) if buzz else ()))] + [c(r[:, 4] ** 2)])
    return np.linalg.lstsq(X, c(r[:, 3] if y is None else y), rcond=None)[0][0]


def moved(r):
    """the turns of each dive moved round against its clicks"""
    y = r[:, 3].copy()
    for k in np.unique(r[:, 0]):
        i = np.flatnonzero(r[:, 0] == k)
        y[i] = np.roll(y[i], rng.integers(1, len(i)))
    return y


def mean(D, b):
    w = np.sqrt([len(r) for r in D.values()])
    return (np.array(b) * w).sum() / w.sum()


def band(D, b, n=4000):
    w, b, day = np.sqrt([len(r) for r in D.values()]), np.array(b), {}
    for i, t in enumerate(D):
        day.setdefault(re.sub("[a-z]$", "", t), []).append(i)
    k = list(day.values())
    z = [(b[i] * w[i]).sum() / w[i].sum() for i in (np.concatenate([k[j] for j in rng.integers(len(k), size=len(k))]) for _ in range(n))]
    return np.quantile(z, [.025, .975])


if __name__ == "__main__":
    D = load()
    a = np.concatenate(list(D.values()))
    print(f"{len(D)} tags on {len({re.sub('[a-z]$', '', t) for t in D})} dates, {len(a)} trains; gap {np.exp(np.median(a[:, 2])):.2f} s, time between headings {np.exp(np.median(a[:, 1])):.0f} s, turn {np.exp(np.median(a[:, 3])) - 3:.0f} degrees; a buzz follows {100 * a[:, 8].mean():.0f}%")
    if "--planted" in sys.argv:
        lim = np.quantile([mean(D, [fit(r, y=moved(r)) for r in D.values()]) for _ in range(500)], .025)
        for e in (0, -.3, -.5, -.7, -1):
            v = np.array([mean(D, [fit(r, y=moved(r) + e * (r[:, 2] - r[:, 2].mean())) for r in D.values()]) for _ in range(300)])
            print(f"true slope {e}: found below the limit of {lim:+.2f} in {100 * np.mean(v < lim):.0f}%, spread {v.std():.2f}")
    if "--real" in sys.argv:
        for word, buzz in (("THE VOTE, buzzes next to the train taken out", True), ("beside it, buzzes left alone", False)):
            b = [fit(r, buzz) for r in D.values()]
            m = mean(D, b)
            z = np.array([mean(D, [fit(r, buzz, moved(r)) for r in D.values()]) for _ in range(2000)])
            lo, hi = band(D, b)
            print(f"{word}: slope of turning on the gap {m:+.2f} (95% over dates {lo:+.2f} to {hi:+.2f}), below zero on {sum(x < 0 for x in b)} of {len(b)}, turns moved round {z.mean():+.2f}, one-sided p {(1 + (z <= m).sum()) / 2001:.4f}")
            if buzz:
                print("   " + ", ".join(f"{t[2:]} {x:+.2f} ({len(r)})" for (t, r), x in zip(D.items(), b)))
