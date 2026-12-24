"""How often do whales that never met pass a test for companions? python strangers.py clall.txt [--plan | 10 | 180 [seed]]
Pairs of tags of different dates are set beside each other. Every pass is a false alarm. Rules: plan.md"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

PAIRS, WORLDS, DRAWS, POOL = 14, 2000, 199, 1500           # pairs in one made-up study, studies, draws of chance, stranger pairs made
SHARED, LEAST = 180, 4                                      # minutes in common, hunts of each whale
NULLS = ("scatter", "shuffle", "slide", "short")
TESTS = ("same minutes", "start together", "stop after stop", "same depth", "nearer in one dive")


class Tag:
    """hunts in minutes from the first one: start, end, log depth; and the length of the record"""

    def __init__(self, t, z):
        w = cs.Whale(t, z)
        h = np.flatnonzero(w.hunt)
        a, b = np.searchsorted(t, w.start[h]), np.searchsorted(t, w.end[h])
        self.x = np.c_[w.start[h], w.end[h]] / 60
        self.d = np.log([np.nanmedian(z[i:j + 1]) for i, j in zip(a, b)]) if len(h) else np.array([])
        self.first, self.long = (self.x[0, 0], t[-1] / 60 - self.x[0, 0]) if len(h) else (0, 0)
        self.x = self.x - self.first


def altered(x, d, long, how, rng):
    """one draw of chance for the second whale"""
    n, k, size = len(x), np.arange(len(x)), x[:, 1] - x[:, 0]
    if how == "scatter":                                    # every hunt anywhere, hunts may overlap
        a = rng.uniform(0, np.maximum(long - size, 1))
        o = np.argsort(a)
        return np.c_[a, a + size][o], d[rng.permutation(n)]
    if how == "shuffle":                                    # hunts and the pauses between them, each in another order
        p, q = rng.permutation(n), rng.permutation(n - 1)
        gap = (x[1:, 0] - x[:-1, 1])[q]
        a = x[0, 0] + np.r_[0, np.cumsum(size[p][:-1] + gap)]
        return np.c_[a, a + size[p]], d[p]
    by = rng.uniform(20, long - 20) if how == "slide" else rng.choice([-1, 1]) * rng.uniform(20, 60)
    a = (x[:, 0] + by) % long                               # the whole record round its end, or by 20 to 60 minutes only
    o = np.argsort(a)
    return np.c_[a, a + size][o], np.roll(d, rng.integers(n)) if how == "slide" else d[o]


def scores(x, d, y, e, end, wrap=None):
    """five scores of a pair over the minutes 0 to `end` of the first whale's clock"""
    m = np.arange(0, end) + .5
    f = lambda v: (np.searchsorted(np.sort(v[:, 0]), m) - np.searchsorted(np.sort(v[:, 1]), m) > 0).astype(float)
    a, b = f(x), f(y if wrap is None else np.r_[y, wrap])       # a hunt slid over the end of the record goes on at its start
    same = np.corrcoef(a, b)[0, 1] if a.std() and b.std() else 0
    near = lambda p, q, lo, hi: np.mean([((p - s >= lo) & (p - s <= hi)).any() for s in q]) if len(p) and len(q) else np.nan
    start = near(x[:, 0], y[(y[:, 0] > 0) & (y[:, 0] < end), 0], -2, 2)
    stop = near(x[:, 1], y[(y[:, 1] > 0) & (y[:, 1] < end), 1], -5, 0)
    both = np.minimum(x[:, 1][:, None], y[:, 1]) - np.maximum(x[:, 0][:, None], y[:, 0])
    both = both / np.minimum((x[:, 1] - x[:, 0])[:, None], y[:, 1] - y[:, 0])
    c = [(i, both[i].argmax()) for i in range(len(x)) if both[i].max() >= .5]
    c = [(i, j) for i, j in c if both[:, j].argmax() == i]
    if len(c) < 2:
        return same, start, stop, np.nan, np.nan
    i, j = np.array(c).T
    prod = np.mean((d[i] - d.mean()) * (e[j] - e.mean())) / (d.std() * e.std() + 1e-9)
    far = [np.mean([abs(d[p + s] - e[q + r]) for s, r in ((0, -1), (0, 1), (-1, 0), (1, 0)) if 0 <= p + s < len(d) and 0 <= q + r < len(e)]) for p, q in c]
    return same, start, stop, prod, -np.mean(abs(d[i] - e[j]) - far)


def joined(A, B, o, share, rng):
    """a true link for the power: a share of B's later hunts moves to begin with A's nearest hunt, if that is within 30 min"""
    C = Tag.__new__(Tag)
    C.x, C.d, C.long = B.x.copy(), B.d, B.long
    for i in range(1, len(C.x)):
        j = abs(A.x[:, 0] - C.x[i, 0] - o).argmin()
        by = A.x[j, 0] - C.x[i, 0] - o
        if abs(by) <= 30 and rng.random() < share:
            C.x[i] += by
    C.x = C.x[np.argsort(C.x[:, 0])]
    return C


def make(tags, rng, n, apart, least=0, join=0):
    """`n` stranger pairs; the second whale's first hunt begins up to `apart` minutes before or after the first whale's.
    Returns the true scores and DRAWS scores of chance for every null."""
    names, real, null = sorted(tags), [], []                # least, join: only for checks.py
    while len(real) < n:
        a, b = rng.choice(names, 2, replace=False)
        A, B, o = tags[a], tags[b], rng.uniform(-apart, apart)
        if least:
            o = np.sign(o) * rng.uniform(least, apart)
        if join:
            B = joined(A, B, o, join, rng)
        end = min(A.long, B.long + o)
        if end < SHARED:
            continue
        real.append(scores(A.x, A.d, B.x + o, B.d, end))
        null.append([[scores(A.x, A.d, (v := altered(B.x, B.d, B.long, h, rng))[0] + o, v[1], end, np.maximum(v[0] - B.long, 0) + o) for _ in range(DRAWS)] for h in NULLS])
    return np.array(real), np.array(null)


def alarms(real, null, rng, pairs=PAIRS):
    """share of made-up studies that pass .05 and .01, for every null and test"""
    out = np.zeros((2, len(NULLS), len(TESTS)))
    for _ in range(WORLDS):
        k = rng.choice(len(real), pairs, replace=False)
        r, c = np.nanmean(real[k], 0), np.nanmean(null[k], 0)
        p = (1 + (c >= r[None, None] - 1e-12).sum(1)) / (DRAWS + 1)
        out += p[None] <= np.array([.05, .01])[:, None, None]
    return out / WORLDS


def singles(path):
    clicks = cs.read(path)
    n = Counter(t[:8] for t in clicks)
    tags = {k: Tag(*v) for k, v in clicks.items() if n[k[:8]] == 1 and len(v[0]) > 100}
    return {k: t for k, t in tags.items() if len(t.x) >= LEAST and t.long >= SHARED}


def memoryless(tags, rng):
    """made-up whales without memory or hours: hunts and pauses drawn afresh from one pool"""
    size = np.concatenate([t.x[:, 1] - t.x[:, 0] for t in tags.values()])
    gap = np.concatenate([t.x[1:, 0] - t.x[:-1, 1] for t in tags.values()])
    gap, deep = gap[gap < 60], np.concatenate([t.d for t in tags.values()])
    fake = {}
    for k, t in tags.items():
        n = len(t.x)
        s, q = rng.choice(size, n), np.r_[0, rng.choice(gap, n - 1)]
        a = np.cumsum(q) + np.r_[0, np.cumsum(s)[:-1]]
        u = Tag.__new__(Tag)
        u.x, u.d, u.long = np.c_[a, a + s], rng.choice(deep, n), a[-1] + s[-1]
        fake[k] = u
    return {k: t for k, t in fake.items() if t.long >= SHARED}


def show(a):
    print("   " + " " * 9 + "".join(f"{t:>20s}" for t in TESTS))
    for i, h in enumerate(NULLS):
        print(f"   {h:9s}" + "".join(f"{a[0, i, j]:13.1%} {a[1, i, j]:6.1%}" for j in range(len(TESTS))))


def main():
    tags = singles(sys.argv[1])
    print(f"{len(tags)} tags, each the only one of its date, {sum(len(t.x) for t in tags.values())} hunts, records of {np.median([t.long for t in tags.values()]) / 60:.1f} h (median)")
    if "--plan" in sys.argv:
        rng = np.random.default_rng(1)
        fake = memoryless(tags, rng)
        print("made-up whales without memory, first hunts up to 3 h apart: share of studies that pass .05 and .01")
        show(alarms(*make(fake, rng, 300, 180), rng))
        return
    for apart, name in ((10, "first hunts within 10 minutes of each other"), (180, "first hunts up to 3 hours apart")):
        if sys.argv[2:] and int(sys.argv[2]) != apart:       # one of the two parts alone, to run them side by side
            continue
        rng = np.random.default_rng(int(sys.argv[3]) if sys.argv[3:] else 20261223)
        print(f"strangers, {name}: share of {WORLDS} studies of {PAIRS} pairs that pass .05 and .01")
        show(alarms(*make(tags, rng, POOL, apart), rng))


if __name__ == "__main__":
    main()
