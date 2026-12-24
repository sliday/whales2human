"""Does a hunting whale keep the beat through a silence? See plan.md.

Usage: python3 -I experiments/silent-beat/score.py clall.txt SW17_DIR --planted | --real      (NumPy, pandas, SciPy)
"""
import sys

import numpy as np
import pandas as pd
import scipy.io

LO, HI, LATE = 3.5, 10.5, 1.05
rng = np.random.default_rng(1)


def pauses(t):
    """Length of each pause in usual gaps, lateness of the click before it, and phases of unbroken clicking"""
    t = np.sort(t)
    g = np.diff(t)
    roll = lambda k, s: pd.Series(g).rolling(k).median().shift(s).values
    u = roll(6, 1)  # the six gaps before the pause
    r = g / u
    even = np.abs(np.log(r)) < .5
    before = pd.Series(even.astype(float)).rolling(8).sum().shift(1).values == 8
    ok = (g >= .2) & (g <= 2.5)
    after = pd.Series(ok[::-1].astype(float)).rolling(5).sum().shift(1).values[::-1] == 5
    i = np.flatnonzero(before & after & (r > 2.5) & (r < 12.5) & (u > .2) & (u < 2.5))
    late = g[i - 1] / roll(6, 2)[i]
    # what a kept beat looks like n steps on, from clicking without a pause
    run = np.flatnonzero(np.convolve(even.astype(float), np.ones(12), "valid") == 12)[::5]
    kept = {}
    for n in range(3, 11):
        j = run[(run + n < len(t)) & np.isfinite(u[run])]
        kept[n] = (t[j + n] - t[j]) / u[j]
    return r[i], late, kept


def groups(path, nose):
    if nose:
        w = scipy.io.loadmat(path + "/sw17_196a_data.mat", squeeze_me=True)["whale"]
        sets = [(k, np.atleast_1d(a["CLclean"]).astype(float)) for k, a in enumerate(w)]
    else:
        sets = [(k, q.sss.values) for k, q in pd.read_csv(path, sep=" ").groupby("tag")]
    return [(k, *pauses(t)) for k, t in sets if len(t) >= 60]


def smooth(r, lo, hi):
    """Mean cosine of the phase that the smooth fall of the lengths gives by itself (ln density a polynomial of degree 4)"""
    edge = np.linspace(lo, hi, 141)
    mid, n = (edge[1:] + edge[:-1]) / 2, np.histogram(r, edge)[0].astype(float)
    x = np.vander((mid - (lo + hi) / 2) / (hi - lo) * 2, 5)
    b = np.linalg.lstsq(x, np.log(n + .5), rcond=None)[0]
    for _ in range(30):
        m = np.exp(np.clip(x @ b, -20, 20))
        b = b + np.linalg.lstsq(x.T @ (m[:, None] * x) + 1e-6 * np.eye(5), x.T @ (n - m), rcond=None)[0]
    m = np.exp(x @ b)
    return (m * np.cos(2 * np.pi * mid)).sum() / m.sum()


def test(r, who, lo, hi, k=20000):
    """Mean cosine above the smooth fall; sign flips over whales (sums of each whale)"""
    c = np.cos(2 * np.pi * r) - smooth(r, lo, hi)
    s = pd.Series(c).groupby(who).sum().values
    z = rng.choice([-1, 1], (k, len(s))) @ s
    return c.mean(), (1 + (z >= s.sum()).sum()) / (1 + k), np.sqrt((s ** 2).sum()) / len(c)


def gather(data, late, lo, hi):
    r, who = [], []
    for k, a, b, _ in data:
        m = (a >= lo) & (a < hi) & (late(b))
        r.append(a[m]), who.append(np.full(m.sum(), str(k)))
    return np.concatenate(r), np.concatenate(who)


if __name__ == "__main__":
    many, nose = groups(sys.argv[1], False), groups(sys.argv[2], True)
    told, any_ = (lambda b: b > LATE), (lambda b: b > 0)
    A, B = gather(many, told, LO, HI), gather(nose, any_, 2.5, HI)
    print(f"A. pauses after a late click {len(A[0])} of {len(set(A[1]))} tags; B. tag on the nose {len(B[0])} pauses in {len(set(B[1]))} dives")
    if "--planted" in sys.argv:
        kept = {n: np.concatenate([q[3][n] for q in many]) for n in range(3, 11)}
        for share in (0, .05, .1, .2, .5):
            out = []
            for (r, who), lo in ((A, LO), (B, 2.5)):
                hit = 0
                for _ in range(100):
                    q = r * np.exp(rng.uniform(-.2, .2, len(r)))  # the real lengths blurred by up to a fifth
                    m = rng.random(len(q)) < share
                    n = np.clip(np.round(q), 3, 10).astype(int)
                    q[m] = [rng.choice(kept[j]) for j in n[m]]
                    ok = (q >= lo) & (q < HI)
                    hit += test(q[ok], who[ok], lo, HI, 400)[1] < .025
                out.append(hit / 100)
            print(f"beat kept in {100 * share:.0f}% of pauses: found A {out[0]:.2f}, B {out[1]:.2f}", flush=True)
    if "--real" in sys.argv:
        top = np.mean([np.cos(2 * np.pi * np.concatenate([q[3][n] for q in many])).mean() for n in range(4, 11)])
        for word, (r, who), lo in (("A. after a late click", A, LO), ("B. tag on the nose", B, 2.5), ("other pauses of A, no late click", gather(many, lambda b: b <= LATE, LO, HI), LO), ("all pauses of 2.5 to 3.5 gaps", gather(many, any_, 2.5, 3.5), 2.5)):
            hi = 3.5 if "3.5 gaps" in word else HI
            m, p, se = test(r, who, lo, hi) if hi == HI else (np.cos(2 * np.pi * r).mean(), np.nan, .7 / np.sqrt(len(r)))
            print(f"{word}: {len(r)} pauses, {len(set(who))} groups, mean cosine above the smooth fall {m:+.3f} (error {se:.3f}), one-sided p {p:.4f}")
        print(f"a beat kept in every pause of 4 to 10 gaps would give about {top:+.2f}")
