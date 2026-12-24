"""Does the nose turn faster when the whale swims faster, as it must when it looks at one thing beside its path? See plan.md.

Usage: python3 -I score.py clall_dominica.txt S06_DIR S06_NEW_DIR --count | --planted | --real      (NumPy, pandas, SciPy)
clall_dominica.txt is clall.txt with the clicks of sw16_134ad under the name sw16_134a, see experiments/scan-step/README.md
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).parents[1] / "scan-step" / "score.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(1)
STEEP = np.sin(np.radians(20))


def table(path, t):
    """rows (dive, depth, place, log gap, log turning sideways, mean sine of the tilt, log speed, the same in the two halves)"""
    p, f = s.nose(path)
    f = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
    w = s.windows(p, f, t)
    if len(w) < 20:
        return None
    side = np.degrees(np.abs(np.angle(np.exp(1j * np.diff(np.arctan2(f[:, 1], f[:, 0])))))) * np.sqrt(1 - np.clip((f[1:, 2] + f[:-1, 2]) / 2, -1, 1) ** 2)
    d = np.diff(np.r_[0, (p > 200).astype(int), 0])
    out = []
    for n, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        for q in w[w[:, 0] == n]:
            b = int(round(q[1] * (deep[-1] - deep[0]) + deep[0]))
            v = []
            for i, j in ((b, b + 20), (b, b + 10), (b + 10, b + 20)):
                up = f[i:j + 1, 2].mean()  # sine of the tilt, plus is nose up
                v.append((p[i] - p[j]) / (j - i) / up if abs(up) > STEEP else np.nan)
            if np.isfinite(v).all() and min(v) > .3 and max(v) < 5:  # also leaves out moments in which the whale moves against its nose
                out.append((n, q[2], q[1], q[3], np.log(side[b:b + 20].mean()), f[b:b + 20, 2].mean(), *np.log(v)))
    return np.array(out)


def clean(w, y):
    """what is left of y within dives, with depth, place in the dive and tilt (signed, size, square) taken out"""
    c = lambda v: v - np.array([v[w[:, 0] == d].mean() for d in w[:, 0]])
    e = w[:, 5]
    X = np.column_stack([c(k) for k in (w[:, 1], w[:, 2], w[:, 2] ** 2, e, np.abs(e), e ** 2)])
    return c(y) - X @ np.linalg.lstsq(X, c(y), rcond=None)[0]


def fit(w, y=None):
    """slopes of the turning on the gap and on the speed, both in one fit"""
    X = np.column_stack([clean(w, w[:, 3]), clean(w, w[:, 6])])
    return np.linalg.lstsq(X, clean(w, w[:, 4] if y is None else y), rcond=None)[0]


def trust(D):
    """share of the scatter of the speed within dives that is no error: from the two halves of each window, stepped up to the whole"""
    a, b = (np.concatenate([clean(w, w[:, k]) for w in D.values()]) for k in (7, 8))
    r = np.corrcoef(a, b)[0, 1]
    return 2 * r / (1 + r)


def pool(B, w):
    return (B * w[:, None]).sum(0) / w.sum()


def test(D, y=None, n=4000):
    B = np.array([fit(w, None if y is None else y[t]) for t, w in D.items()])
    w = np.sqrt([len(v) for v in D.values()])
    day = {}
    for i, t in enumerate(D):
        day.setdefault(t[:-1], []).append(i)
    k = list(day.values())
    b = np.array([pool(B[i], w[i]) for i in (np.concatenate([k[j] for j in rng.integers(len(k), size=len(k))]) for _ in range(n))])
    return pool(B, w), np.quantile(b, [.025, .975], 0), B


def verdict(lo, hi):
    return "not the speed: no gaze, no curved path" if lo < 0 and hi < 1 else "the speed: gaze or curved path" if 0 < lo and lo < 1 < hi else "between" if 0 < lo and hi < 1 else "undecided"


if __name__ == "__main__":
    clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
    D = {}
    for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
        t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
        if t in clicks and t not in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
            w = table(f, clicks[t])
            if w is not None and len(w):
                k = [d for d in np.unique(w[:, 0]) if (w[:, 0] == d).sum() >= 4]
                w = w[np.isin(w[:, 0], k)]
                if len(w) >= 25:
                    D[t] = w
    r = trust(D)
    a = np.concatenate([w[:, 6] for w in D.values()])
    e = np.concatenate([clean(w, w[:, 6]) for w in D.values()])
    print(f"{len(D)} tags on {len({t[:-1] for t in D})} dates, {len(a)} windows; speed {np.exp(np.median(a)):.2f} m/s, scatter within dives {100 * e.std():.0f}%, trust of the speed {r:.2f}")
    if "--planted" in sys.argv:
        for true in (0, .5, 1):
            v = []
            for _ in range(200):
                y = {}
                for t, w in D.items():
                    x = w.copy()
                    x[:, 4] = clean(w, w[:, 4])
                    z = np.empty(len(w))
                    for d in np.unique(w[:, 0]):
                        i = np.flatnonzero(w[:, 0] == d)
                        z[i] = np.roll(x[i, 4], rng.integers(len(i)))
                    # the true speed is known only in part: what is seen is the truth plus error
                    seen = clean(w, w[:, 6])
                    real = r * seen + rng.normal(size=len(w)) * seen.std() * np.sqrt(r * (1 - r))
                    y[t] = z - clean(w, w[:, 3]) + true * real
                m, q, _ = test(D, y, 300)
                v.append((m[1] / r, verdict(q[0, 1] / r, q[1, 1] / r)))
            w = [x for _, x in v]
            print(f"true slope on the speed {true}: found {np.mean([x for x, _ in v]):+.2f}; " + ", ".join(f"{k} {100 * w.count(k) / len(w):.0f}%" for k in sorted(set(w))), flush=True)
    if "--real" in sys.argv:
        m, q, B = test(D)
        print(f"turning sideways on the gap {m[0]:+.2f} ({q[0, 0]:+.2f} to {q[1, 0]:+.2f}); on the speed as measured {m[1]:+.2f} ({q[0, 1]:+.2f} to {q[1, 1]:+.2f})")
        print(f"THE VOTE, error of the speed allowed for: {m[1] / r:+.2f} (95% over dates {q[0, 1] / r:+.2f} to {q[1, 1] / r:+.2f}) -> {verdict(q[0, 1] / r, q[1, 1] / r)}; above zero on {(B[:, 1] > 0).sum()} of {len(B)} tags")
        print("   " + ", ".join(f"{t[2:]} {b / r:+.2f} ({len(D[t])})" for t, b in zip(D, B[:, 1])))
