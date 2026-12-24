"""After a slow click on the way up, does the whale hunt again in this dive? Minute tables, the rule and the score."""
from itertools import product

import numpy as np

SURFACE, DEEP, RISE, BACK = 10, 30, 18, 10      # m, m, m in the last minute, m
NEAR, FLOOR, ALIKE = .2, 10, 18                 # depth within 20% but at least 10 m, rise within 18 m
CASES, WHALES = 10, 5


def dives(t, z):
    """Runs of rows deeper than 10 m, one row a minute, with a row at 10 m or less right before and right after."""
    out, start = [], None
    for i in range(1, len(z)):
        if abs(t[i] - t[i - 1] - 60) >= 5 or np.isnan(z[i]):
            start = None
        elif z[i] > SURFACE:
            start = i if z[i - 1] <= SURFACE else start
        elif start is not None:
            out += [(start, i)] if i - start >= 2 else []
            start = None
    return out


def moments(T, what="again"):
    """Rows on the way up: dive, row, depth, rise in the last minute, and if the whale hunts again before the surface."""
    t, z, buzz = T["t"], T["z"], T["buzz"]
    rise, M = np.r_[0, z[:-1] - z[1:]], []
    for n, (a, b) in enumerate(dives(t, z)):
        for i in range(a + 1, b):
            if z[i] >= DEEP and rise[i] >= RISE and T["heard"][i:b].all():
                down, feed = z[i:b].max() > z[i] + BACK, (buzz[i + 1:b] > 0).any()
                M.append((n, i, z[i], rise[i], {"again": down or feed, "down": down, "buzz": feed}[what]))
    return np.array(M, float).reshape(-1, 5)


def expected(M, alike=lambda i, j: True):
    """For each row the mean outcome of the most similar row in each other dive of the whale."""
    out = np.full(len(M), np.nan)
    for k, (n, i, z, r, _) in enumerate(M):
        d, e = abs(M[:, 2] - z) / max(FLOOR, NEAR * z), abs(M[:, 3] - r) / ALIKE
        ok = (d <= 1) & (e <= 1) & (M[:, 0] != n) & np.array([alike(int(i), int(j)) for j in M[:, 1]], bool)
        far = np.where(ok, d + e, np.inf)
        best = [m[far[m].argmin()] for m in (np.flatnonzero((M[:, 0] == o) & ok) for o in np.unique(M[ok, 0]))]
        if best:
            out[k] = M[best, 4].mean()
    return out


def marked(T, M):
    """Rows whose minute holds a slow click of this tag."""
    i = np.searchsorted(T["t"], T["slow"], side="right") - 1
    return np.isin(M[:, 1], [k for k, s in zip(i, T["slow"]) if k >= 0 and s - T["t"][k] < 60])


def count(M, base, on):
    """Cases, how many hunt again, how many should. A case is the first marked row of a dive."""
    j = np.flatnonzero(on)
    j = j[np.unique(M[j, 0], return_index=True)[1]]
    j = j[~np.isnan(base[j])]
    return len(j), M[j, 4].sum(), base[j].sum()


def flips(g):
    """Chance of a sum this high if each whale's difference could as well have the other sign. Exact up to 16 whales."""
    g = g[abs(g) > 1e-9]
    s = np.array(list(product((-1, 1), repeat=len(g)))) if len(g) <= 16 else np.random.default_rng(1).choice([-1, 1], (200000, len(g)))
    return float(((s * g).sum(1) >= g.sum() - 1e-12).mean()) if len(g) else 1.


def score(S, draws=200000, seed=1):
    """S: whale -> moments, expected, marks. Chance rolls the marks along each whale's own list of moments."""
    rng, total, each = np.random.default_rng(seed), np.zeros(draws), {}
    for w, (M, base, on) in S.items():
        if on.any() and count(M, base, on)[0]:
            each[w] = count(M, base, on)
            less = np.array([(lambda c: c[2] - c[1])(count(M, base, np.roll(on, k))) for k in range(len(M))])
            total += less[rng.integers(0, len(M), draws)]
    n, seen, exp = np.sum(list(each.values()), 0) if each else (0, 0, 0)
    g = np.array([c[2] - c[1] for c in each.values()])
    return dict(cases=int(n), whales=len(each), seen=int(seen), expected=float(exp), p=float((1 + (total >= exp - seen - 1e-9).sum()) / (1 + draws)),
                each=each, better=int((g > 1e-9).sum()), worse=int((g < -1e-9).sum()), flips=flips(g / [c[0] for c in each.values()]) if each else 1.,
                without=float((g.sum() - g).min()) if len(g) > 1 else 0.)


def verdict(s, down):
    """s: the score. down: the same score for going down again alone, of which only the direction counts."""
    if s["cases"] < CASES or s["whales"] < WHALES:
        return "NO DECISION"
    return "HELD" if s["p"] < .05 and s["expected"] > s["seen"] and s["without"] > 0 and down["expected"] > down["seen"] else "NOT HELD"


def since(T):
    """Rows since the last one with a buzz, at most 60."""
    k = np.arange(len(T["t"]))
    return k - np.maximum.accumulate(np.where(T["buzz"] > 0, k, -60)).clip(k - 60)


def checks(T):
    """What a similar row must share besides depth and rise."""
    start, top = np.zeros(len(T["t"])), np.zeros(len(T["t"]))
    for a, b in dives(T["t"], T["z"]):
        start[a:b], top[a:b] = np.arange(b - a), np.maximum.accumulate(T["z"][a:b]) - T["z"][a:b]
    ago, pitch, on = np.log1p(since(T)), T["pitch"], T["clicking"] > 6      # seconds of 60
    near = lambda x, d, back=0: lambda i, j: not abs(x[i - back] - x[j - back]) > d       # a missing value is no obstacle
    return {"and clicking regularly or not in that minute": lambda i, j: on[i] == on[j], "and as long after the last buzz": near(ago, .7),
            "and as long into the dive, within 10 min": near(start, 10), "and climbed as far, within 100 m": near(top, 100),
            "and the same pitch the minute before, within 20 degrees": near(pitch, np.pi / 9, 1), "and the same pitch in that minute, within 20 degrees": near(pitch, np.pi / 9)}


def line(name, s):
    print(f"{name:<60}{s['cases']:>5}{s['whales']:>7}{s['seen']:>6}{s['expected']:>9.1f}{s['p']:>9.4f}{s['better']:>6} to {s['worse']}{s['flips']:>9.4f}")


def report(tables, groups={}, draws=200000):
    """The rule and the checks that do not decide."""
    print(f"{'':<60}{'cases':>5}{'whales':>7}{'seen':>6}{'expected':>9}{'chance':>9}{'whales':>10}{'signs':>9}")
    def run(what="again", alike=None, keep=None, drop=False):
        S = {}
        for w, T in tables.items():
            if keep and w not in keep:
                continue
            T = dict(T, heard=T["heard"] & ~T["session"]) if drop else T
            M = moments(T, what)
            S[w] = M, expected(M, checks(T)[alike]) if alike else expected(M), marked(T, M)
        return score(S, draws)
    main = run()
    line("THE RULE", main)
    for name, keep in groups.items():
        line(name, run(keep=keep))
    down = run("down")
    line("only going down again by more than 10 m", down)
    line("only a buzz", run("buzz"))
    for name in checks(next(iter(tables.values()))):
        line(name, run(alike=name))
    line("only climbs without a sound session", run(drop=True))
    print("\nwhale, cases, seen, expected: " + ", ".join(f"{w} {n} {s:.0f} {e:.1f}" for w, (n, s, e) in main["each"].items()))
    print(f"expected minus seen without any one whale: at least {main['without']:.1f}")
    return main, down
