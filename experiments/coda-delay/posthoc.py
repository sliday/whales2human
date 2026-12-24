"""Checks added after the score was read. python -I experiments/coda-delay/posthoc.py TABLE.csv"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import importlib.util
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


def last_two(t):
    """For each row i with a partner in row i + 1: B's last own onset before i + 1 and the interval before it."""
    caller = t["tag"] * 100000 + t["cls"] * 1000 + t["who"]
    n = len(caller)
    last, beat, seen = np.full(n, np.nan), np.full(n, np.nan), {}
    for j in range(n):
        own = seen.setdefault(caller[j], [])
        if j and t["tag"][j] == t["tag"][j - 1] and own:
            last[j - 1] = own[-1]
            if len(own) > 1 and own[-1] - own[-2] <= sc.LIMIT:
                beat[j - 1] = own[-1] - own[-2]
        own.append(t["on"][j])
    return last, beat


def split(t, together):
    """S3 rows where B's previous coda did or did not start within 1 s of A's current one."""
    last, _ = last_two(t)
    near = np.abs(t["on"] - last) <= 1.0
    recent = t["on"] - last <= sc.LIMIT
    return recent & (near if together else ~near)


def apart(t, lo, hi):
    last, _ = last_two(t)
    return (t["on"] - last > lo) & (t["on"] - last <= hi)


def beat_known(t):
    last, beat = last_two(t)
    return (t["on"] + t["dur"] - last <= sc.LIMIT) & ~np.isnan(beat)


def main():
    path = sys.argv[1]
    d, t, names, dates, of_tag = sc.load(path)
    d["_raw"] = sc.raw_index(path)
    nd, big = len(dates), dates.index(sc.BIG)

    print("1. S3 by the round before: had B's previous coda started within 1 s of A's current one?")
    for word, flag in (("yes", True), ("no", False)):
        s2, s3, _, _ = sc.run(t, of_tag, nd, big, keep=lambda x, f=flag: split(x, f))
        sc.line(f"   {word}: S2", s2)
        sc.line(f"   {word}: S3", s3)

    print("\n1b. B's previous start before A's current one, asked for by the reviewer")
    for lo, hi in ((1, 2), (2, 3), (3, 7)):
        s2, _, _, _ = sc.run(t, of_tag, nd, big, keep=lambda x, a=lo, b=hi: apart(x, a, b))
        sc.line(f"   {lo} to {hi} s: S2", s2)
    print("\n1c. S3 where B's own beat is known, and where it is not")
    for word, flag in (("known", True), ("not known", False)):
        _, s3, _, _ = sc.run(t, of_tag, nd, big, keep=lambda x, f=flag: beat_known(x) == f)
        sc.line(f"   {word}: S3", s3)

    ci, cb, a1, _ = sc.gaps(t)
    last, beat = last_two(t)
    end = t["on"] + t["dur"]
    u = end - last
    m = ~np.isnan(a1) & (cb > 0) & (u <= sc.LIMIT) & ~np.isnan(beat)
    y, day = cb[m], of_tag[t["tag"][m]]
    own, other = np.c_[u, beat][m], a1[m][:, None]
    print(f"\n2. Does A's previous gap help once B's own beat is known? {m.sum()} rows, each date predicted from the others")

    def held_out(X):
        e = np.full(len(y), np.nan)
        for k in np.unique(day):
            a, b = day != k, day == k
            w = np.linalg.lstsq(np.c_[np.ones(a.sum()), X[a]], y[a], rcond=None)[0]
            e[b] = np.abs(y[b] - np.c_[np.ones(b.sum()), X[b]] @ w)
        return e
    e = {"constant": held_out(np.empty((len(y), 0))), "A's gap": held_out(other), "B's own": held_out(own),
         "B's own + A's gap": held_out(np.c_[own, other])}
    for k, v in e.items():
        print(f"   {k:20s} error {v.mean():.3f} s, dates equal {np.mean([v[day == q].mean() for q in np.unique(day)]):.3f}")
    gain = np.array([(e["B's own"] - e["B's own + A's gap"])[day == q].mean() for q in np.unique(day) if (day == q).sum() >= 10])
    rng = np.random.default_rng(2)
    b = gain[rng.integers(0, len(gain), (10000, len(gain)))].mean(1)
    print(f"   gain from A's gap {gain.mean():+.3f} s [{np.quantile(b, .025):+.3f}, {np.quantile(b, .975):+.3f}],"
          f" better on {(gain > 0).sum()} of {len(gain)} dates")

    print("\n3. How much does a small test set move the error of 'CB = CI minus a constant' in cluster 1?")
    s = ~np.isnan(ci) & (cb > 0)
    lab = sc.mixture(ci[s], cb[s])
    lab = lab if (lab == 1).sum() > (lab == 0).sum() else 1 - lab
    vec = sc.vectors(d, ci, cb, np.flatnonzero(s)[lab == 1])
    for k, size, shown in ((2, 58, .128), (3, 43, .115), (4, 34, .067), (5, 26, .058), (6, 20, .145)):
        v = np.array([x[-2:] for x in vec if len(x) >= k])
        g = v[:, 0] - v[:, 1]
        sq = (g - g.mean()) ** 2
        r = np.array([sq[rng.permutation(len(sq))[:size]].mean() for _ in range(5000)])
        print(f"   length {k}: rows {len(v)}, test about {size}, error {sq.mean():.3f}, range over random test sets"
              f" [{np.quantile(r, .025):.3f}, {np.quantile(r, .975):.3f}], printed {shown}, at or below it {(r <= shown).mean():.2f}")


if __name__ == "__main__":
    main()
