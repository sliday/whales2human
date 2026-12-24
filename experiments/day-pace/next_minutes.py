"""After a comment by @abarsegov on #2003, not planned: next_minutes.py CLALL TAGS

1. The start times of 2010 are printed to the minute. What if each is off by up to a minute?
2. Does the pace of the other whale help to forecast a whale's next five minutes, days left out one at a time?
"""
import importlib.util, sys
from itertools import product
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("confirm", Path(__file__).with_name("confirm.py")); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)


def cases(M, groups):
    """Every five minutes: day, B's mean pace in the next five, in the last ten, over all before, B's depth, A's pace against its own usual one and A's depth, both from the ten minutes that ended a minute ago."""
    out = []
    for g in groups:
        for a, b in product(g, g):
            if a == b or a not in M or b not in M:
                continue
            A, B = M[a] + [g[a], 0, 0], M[b] + [g[b], 0, 0]
            for t in np.arange(max(A[0, 0], B[0, 0]) + 600, min(A[-1, 0], B[-1, 0]), 300.):
                pa, pb, nx = A[(A[:, 0] >= t - 660) & (A[:, 0] < t - 60)], B[(B[:, 0] >= t - 600) & (B[:, 0] < t)], B[(B[:, 0] >= t) & (B[:, 0] < t + 300)]; ea, eb = A[A[:, 0] < t - 60], B[B[:, 0] < t]
                if min(len(pa), len(pb), len(nx)) >= 3 and min(len(ea), len(eb)) >= 10:
                    out.append((a[:-1], nx[:, 1].mean(), pb[:, 1].mean(), eb[:, 1].mean(), pb[:, 2].mean(), pa[:, 1].mean() - ea[:, 1].mean(), pa[:, 2].mean()))
    return out


def error(C, cols, pen=1.0):
    """Squared error by day of the forecast change from the last ten minutes. Ridge, every day the same weight."""
    d = np.array([x[0] for x in C]); y, last = (np.array([x[i] for x in C]) for i in (1, 2)); X = np.array([[x[i] for i in cols] for x in C]); out = {}
    for q in np.unique(d):
        t = d != q; w = 1 / np.array([np.sum(d == v) for v in d[t]]); mu = np.average(X[t], 0, w); s = np.sqrt(np.average((X[t] - mu) ** 2, 0, w)) + 1e-9; Z = (X - mu) / s; m = np.average((y - last)[t], weights=w)
        b = np.linalg.solve((Z[t] * w[:, None]).T @ Z[t] + .05 * pen * w.sum() * np.eye(len(cols)), (Z[t] * w[:, None]).T @ ((y - last)[t] - m)); out[q] = np.mean(((y - last)[~t] - m - Z[~t] @ b) ** 2)
    return out


if __name__ == "__main__":
    rows = c.d.minutes(*sys.argv[1:3])[0]; H = c.hunts(rows); seen = {}
    for x, y in product(range(-60, 61, 5), repeat=2):
        P = c.overlaps(H, [{k: v + {"pm10_222b": x, "pm10_228b": y}.get(k, 0) for k, v in g.items()} for g in c.NEW]); k = f"{sum(len(v) for *_, v in P)} hunts, r {c.together(P):+.4f}"; seen[k] = seen.get(k, 0) + 1
    print("start times of 2010 moved by up to a minute, 625 ways:", seen)
    M = {}
    for r in rows:
        M.setdefault(r[0], []).append((r[4], r[2], r[3]))
    M = {k: np.array(sorted(v)) for k, v in M.items()}; four = [g for g in c.NEW if not any(k.startswith(("sw14_106", "sw15_100")) for k in g)]
    for name, groups in (("the four days of the vote", four), ("first set", c.h.CLOCK), ("both", c.NEW + c.h.CLOCK)):
        C = cases(M, groups); own, pace, depth, full = (error(C, k) for k in ((2, 3, 4), (2, 3, 4, 5), (2, 3, 4, 6), (2, 3, 4, 6, 5)))
        for text, u, v in (("own history", own, pace), ("own history and the other's depth", depth, full)):
            z = np.array([u[q] - v[q] for q in u]); S = np.array(list(product((-1, 1), repeat=len(z)))); print(f"{name}, {len(C)} cases on {len(z)} days: the other's pace changes the error of {text} by {sum(v.values()) / sum(u.values()) - 1:+.1%}, better on {int((z > 0).sum())} days, one-sided p {np.mean((S @ z) >= z.sum() - 1e-15):.3f}")
