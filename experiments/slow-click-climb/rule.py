"""A slow click on the way up: which moments qualify, what they are compared with and the score."""
from collections import namedtuple

import numpy as np

SURFACE, LONG, DEEP, GAP = 10, 60, 100, 60   # m, s, m, s
SPEED, BACK = .3, 20                         # m/s upward over the last 20 s
NEAR, ALIKE = .2, .4                         # depth within 20%, climb speed within 0.4 m/s
OUTCOMES = "mean climb from there to 10 m, m/s", "never more than 5 m deeper again", "no regular clicking after 30 s"
Case = namedtuple("Case", "whale time seen here others")


def seconds(page):
    """Every whole second of the drawn curve: depth, regular clicking, and gaps of over a minute in the curve."""
    x = np.concatenate(page["trace"])
    x = x[np.argsort(x[:, 0], kind="stable")]
    t = np.arange(np.ceil(x[0, 0]), np.floor(x[-1, 0]))
    between = lambda pairs: np.any([(t >= a) & (t <= b) for a, b in pairs] or [np.zeros(len(t), bool)], 0)
    wide = np.flatnonzero(np.diff(x[:, 0]) > GAP)
    return (t, np.interp(t, x[:, 0], x[:, 1]), between([(q[:, 0].min(), q[:, 0].max()) for q in page["clicking"]]),
            between(list(zip(x[wide, 0], x[wide + 1, 0]))))


def dives(z):
    """First second below 10 m to the first one back, for dives of over a minute with both ends on record."""
    edge = np.diff(np.r_[1, z > SURFACE, 1].astype(int))
    down, up = np.flatnonzero(edge[:-1] == 1), np.flatnonzero(edge[:-1] == -1)
    return [(a, up[up > a][0]) for a in down if a < up.max(initial=0) and up[up > a][0] - a > LONG]


def hunts(page, drop=()):
    """Dives to 100 m with regular clicking and an unbroken curve: start, end, first clicking, slow clicks."""
    t, z, k, hole = seconds(page)
    s = np.unique(np.round(page["marks"]["slow"][:, 0] - t[0]).astype(int))
    return [(a, b, a + np.flatnonzero(k[a:b])[0], s[(s >= a) & (s < b)]) for a, b in dives(z)
            if z[a:b].max() >= DEEP and k[a:b].any() and not hole[a:b].any() and not any(t[a] <= y and t[b] >= x for x, y in drop)]


def state(page):
    """Climb speed over the last 20 s, and minutes since regular clicking and since a buzz (an hour at most)."""
    t, z, k, hole = seconds(page)
    buzz = np.isin(np.arange(len(t)), np.round(page["marks"]["buzz"][:, 0] - t[0]).astype(int))
    ago = lambda on: np.minimum(np.arange(len(t)) - np.maximum.accumulate(np.where(on, np.arange(len(t)), -3600)), 3600) / 60
    return np.r_[np.zeros(BACK), (z[:-BACK] - z[BACK:]) / BACK], ago(k), ago(buzz)


def cases(whale, page, near=NEAR, alike=ALIKE, more=False, clicking=False, drop=(), skip=()):
    """The first slow click of each climb, and in every other dive of the whale the one second most like it."""
    (t, z, k, hole), (rise, quiet, buzz) = seconds(page), state(page)
    H, out = hunts(page, drop), []
    seen = lambda i, b: ((z[i] - SURFACE) / (b - i), z[i:b].max() <= z[i] + 5, not k[i + 30:b].any())
    here = lambda i, a: (z[i], rise[i], (i - a) / 60, buzz[i])
    for a, b, c, own in H:
        i = next((i for i in own if i > c and z[i] >= DEEP and rise[i] >= SPEED), None)
        if i is None or any(abs((t[i] - x + 43200) % 86400 - 43200) <= 10 for x in skip):
            continue
        others = []
        for a2, b2, c2, own2 in H:
            m = np.arange(c2 + 1, own2[0] if len(own2) else b2)
            m = m[(abs(z[m] - z[i]) <= near * z[i]) & (abs(rise[m] - rise[i]) <= alike)]
            if clicking:
                m = m[(quiet[m] > .5) == (quiet[i] > .5)]
            if a2 == a or not len(m):
                continue
            far = abs(z[m] - z[i]) / (NEAR * z[i]) + abs(rise[m] - rise[i]) / ALIKE
            if more:
                far = far + abs(m - a2 - i + a) / 600 + abs(np.log1p(buzz[m]) - np.log1p(buzz[i]))
            m = m[far.argmin()]
            others.append(np.r_[seen(m, b2), here(m, a2)])
        out.append(Case(whale, t[i], np.array(seen(i, b), float), np.array(here(i, a)), np.array(others)))
    return out


def score(C, j=0, least=2, draws=200000, seed=1):
    """Case minus the mean of its other dives, averaged. Chance puts the slow click in any dive of the set alike."""
    C, rng = [c for c in C if len(c.others) >= least], np.random.default_rng(seed)
    if not C:
        return None
    gap = np.array([c.seen[j] - c.others[:, j].mean() for c in C])
    total = np.zeros(draws)
    for c in C:
        v = np.r_[c.seen[j], c.others[:, j]]
        total += (v - (v.sum() - v) / (len(v) - 1))[rng.integers(0, len(v), draws)]
    w = np.array([c.whale for c in C])
    return dict(cases=len(C), whales=len(set(w)), seen=np.mean([c.seen[j] for c in C]), others=np.mean([c.others[:, j].mean() for c in C]),
                p=(1 + (total >= gap.sum() - 1e-9).sum()) / (draws + 1), each={x: (int((w == x).sum()), gap[w == x].mean()) for x in sorted(set(w))},
                without=min((gap[w != x].mean() for x in set(w)), default=np.nan) if len(set(w)) > 1 else np.nan)


def report(pages, draws=200000):
    """The rule, then the checks that do not decide."""
    runs = {"THE RULE": {}, "also as long into the dive and after a buzz": dict(more=True), "also clicking or not in the last 30 s": dict(clicking=True),
            "depth within 10%, speed within 0.2 m/s": dict(near=.1, alike=.2), "dives outside sound sessions": "drop", "no slow click on another tag within 10 s": "skip"}
    print(f"{'':<48}{'dives':>6}{'whales':>7}{'seen':>7}{'others':>8}{'chance':>9}")
    first = None
    for name, how in runs.items():
        C = []
        for w, p in pages.items():
            kw = how
            if how == "drop":
                kw = dict(drop=list(zip(p["sonar"][::2], p["sonar"][1::2])))
            if how == "skip":
                kw = dict(skip=[x for v, q in pages.items() if v != w and v[:4] == w[:4] and abs(int(v[5:8]) - int(w[5:8])) < 3 for x in q["marks"]["slow"][:, 0]])
            C += cases(w, p, **kw)
        for j, what in enumerate(OUTCOMES):
            s = score(C, j, draws=draws)
            if s:
                print(f"{name if not j else '   ' + what:<48}{s['cases']:>6}{s['whales']:>7}{s['seen']:>7.2f}{s['others']:>8.2f}{s['p']:>9.5f}")
            if s and name == "THE RULE" and not j:
                first = C, s
    if first is None:
        return [], None
    C, s = first
    U = [c for c in C if len(c.others) >= 2]
    print(f"\n{len(C)} climbs with a slow click, {len(U)} with two other dives to compare")
    for k, what in enumerate(("depth, m", "climb speed, m/s", "minutes into the dive", "minutes since a buzz")):
        print(f"  {what:<24}{np.mean([c.here[k] for c in U]):>7.2f} others {np.mean([c.others[:, 3 + k].mean() for c in U]):>7.2f}")
    print("whale, dives, seen minus others: " + ", ".join(f"{w} {n} {g:+.2f}" for w, (n, g) in s["each"].items()))
    print(f"smallest difference without one whale {s['without']:+.2f}")
    return C, s
