"""Does the course of a companion now improve the forecast of a whale's own course over the next ten minutes?

forecast.py S06 --old    six old pairs: weights, and the gain on each date with weights from the other dates
forecast.py S06 --plan   the three new pairs: moments, false alarms and power. No forecast is compared with what the whales did
forecast.py S06          the score on the three new pairs, with the weights in weights.json

forecast.py S06 --all    each of the seven dates forecast with weights from the other six

Written after the score of course_again.py and not part of its plan. The weights were fixed on the old pairs before the new pairs were scored once."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "silence-course")]
import course_again as ca  # noqa: E402
import heading_turn as h  # noqa: E402
import silence_course as sc  # noqa: E402

STEP, NEXT, PAST, LIMIT = 300, 600, (600, 1800, 5400), .05
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def table(R, ahead=NEXT):
    """tag -> times, course of the next ten minutes, own courses over the last 10, 30 and 90 minutes (the last as far back as the record goes, 30 at least)"""
    out = {}
    for k, (t0, C, _) in R.items():
        t = np.arange(int(np.ceil((t0 + PAST[1]) / STEP)) * STEP, t0 + len(C) - 1 - ahead, STEP)
        i = t - t0
        X = np.stack([unit(C[i] - C[np.maximum(i - w, 0)]) for w in PAST], 1)
        out[k] = t, unit(C[i + ahead] - C[i]), X
    return out


def pairs(T):
    """both directions of every pair: name, time index, outcome, own past, the companion's whole table and where it stands now"""
    out = []
    for a, b, _ in h.mates(T):
        for x, y in ((a, b), (b, a)):
            (tx, Y, X), (ty, _, Z) = T[x], T[y]
            both = np.isin(tx, ty)
            out.append((f"{y[5:]} for {x[5:]}", x[2:8], Y[both], X[both], Z, np.searchsorted(ty, tx[both])))
    return out


def ridge(A, y, lam=1.):
    return np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ y)


def fit(P):
    """weights of the own past alone, and of the companion's courses for what that leaves over. Dates count alike. One weight for north and east"""
    n = {d: sum(len(p[2]) for p in P if p[1] == d) for d in {p[1] for p in P}}
    w = np.concatenate([np.full(2 * len(p[2]), n[p[1]] ** -.5) for p in P]) * np.mean(list(n.values())) ** .5
    flat = lambda X: X.transpose(0, 2, 1).reshape(-1, X.shape[1])
    y, own, comp = np.concatenate([p[2].ravel() for p in P]), np.concatenate([flat(p[3]) for p in P]), np.concatenate([flat(p[4][p[5]]) for p in P])
    a = ridge(own * w[:, None], y * w)
    both = ridge(np.c_[own, comp] * w[:, None], y * w)
    return a, both[:3], both[3:]


def errors(p, W):
    """squared error of each moment without and with the companion, the second for every turn of the companion's record by half an hour or more; first column: now"""
    _, _, Y, X, Z, at = p
    a, b, c = W
    n, far = len(Z), 1800 // STEP
    k = np.r_[0, np.arange(far, n - far + 1)]
    alone = ((Y - np.einsum("nwd,w->nd", X, a)) ** 2).sum(1)
    left, add = Y - np.einsum("nwd,w->nd", X, b), np.einsum("nwd,w->nd", Z, c)
    return alone, ((left[:, None] - add[(at[:, None] + k) % n]) ** 2).sum(2)


def score(P, W, rng, n=9999, planted=None):
    """share of the error the companion takes away, dates alike; the same with every date's records turned by a random time; p"""
    E = {}
    for p in P:
        E.setdefault(p[1], []).append(errors(p, W))
    real, null = [], []
    for d, es in E.items():
        base = sum(a.sum() for a, _ in es)
        real.append(1 - sum(e[:, 0].sum() for _, e in es) / base)
        null.append(1 - sum(e.sum(0)[rng.integers(1, e.shape[1], n)] for _, e in es) / base)
    real, null = np.array(real), np.array(null).mean(0)
    return real.mean(), (1 + (null >= real.mean()).sum()) / (n + 1), null.mean(), np.percentile(null, 95), dict(zip(E, real.round(3)))


def say(label, r, P):
    print(f"{label}: error less by {100 * r[0]:+.1f}%; with the companion's course of another time {100 * r[2]:+.1f}% (to {100 * r[3]:+.1f}%), p {r[1]:.4f}; "
          f"by date {({d: f'{100 * v:+.1f}%' for d, v in r[4].items()})}, {sum(len(p[2]) for p in P)} forecasts")


def planted(P, W, rng, size):
    """the companion of another date in place of the true one, and `size` times its frozen contribution added to what the whale did"""
    out = []
    for p in P:
        q = [x for x in P if x[1] != p[1]]
        q = q[rng.integers(len(q))]
        Z = q[4]
        at = (np.arange(len(p[2])) + rng.integers(len(Z))) % len(Z)
        out.append((p[0], p[1], p[2] + size * np.einsum("nwd,w->nd", Z[at], W[2]), p[3], Z, at))
    return out


def main():
    folder, rng = sys.argv[1], np.random.default_rng(20261224)
    if "--old" in sys.argv:
        P = pairs(table(ca.load(folder, sc.OLD)))
        W = fit(P)
        for name, w in zip(("own past alone", "own past", "companion"), W):
            print(f"{name}: last 10, 30, 90 min", w.round(3))
        (HERE / "weights.json").write_text(json.dumps([w.round(4).tolist() for w in W]) + "\n")
        r = [score([p for p in P if p[1] == d], fit([p for p in P if p[1] != d]), rng, 1999) for d in sorted({p[1] for p in P})]
        for d, x in zip(sorted({p[1] for p in P}), r):
            say(f"  {d}, weights from the other dates", x, [p for p in P if p[1] == d])
        print(f"  mean of the dates {100 * np.mean([x[0] for x in r]):+.1f}%")
        return
    if "--all" in sys.argv:
        P, gain = pairs(table({**ca.load(folder, sc.OLD), **ca.load(folder, ca.TEN)})), []
        for d in sorted({p[1] for p in P}):
            r = score([p for p in P if p[1] == d], fit([p for p in P if p[1] != d]), rng, 1999)
            gain.append(r[0])
            say("  " + d, r, [p for p in P if p[1] == d])
        half = 2.447 * np.std(gain, ddof=1) / len(gain) ** .5
        print(f"  mean of the seven dates {100 * np.mean(gain):+.1f}% ({100 * (np.mean(gain) - half):+.1f} to {100 * (np.mean(gain) + half):+.1f})")
        return
    W = [np.array(w) for w in json.loads((HERE / "weights.json").read_text())]
    P = pairs(table(ca.load(folder, ca.TEN, "mag" if "--mag" in sys.argv else "acc")))
    if "--plan" in sys.argv:
        print({p[0]: len(p[2]) for p in P})
        for size in (0, .5, 1, 1.5, 2):
            r = [score(planted(P, W, rng, size), W, rng, 399) for _ in range(400)]
            print(f"companions of other dates, {size} times the frozen weights planted: yes in {np.mean([x[1] <= LIMIT and x[0] > 0 for x in r]):.0%}, gain {100 * np.mean([x[0] for x in r]):+.1f}%")
        return
    r = score(P, W, rng)
    say("three new dates", r, P)
    print("-> " + ("it helps" if r[1] <= LIMIT and r[0] > 0 else "not shown to help"))
    for p in P:
        say("  " + p[0], score([p], W, rng, 1999), [p])


if __name__ == "__main__":
    main()
