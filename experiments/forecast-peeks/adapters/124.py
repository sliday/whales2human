"""124 social_brake_lc02.py, panel "primary" (n=10, lag=3), eight groups, 255,554 rows (B's click x partner A).
Moment = B's current click; A is known only through 3 s before it. BACK=A takes A's last click instead of B's.
CLOCK=revised: after 6,432.4 s the click file's depths on sw15_091a are those of 11.23 s later
(theories/failed/next-click.md:63, "The depths listed in the click file are read 11 s late as well"), so the depth
of a click counts as known only 11.23 s after it. ONLY=091a tests just the rows with B = sw15_091a."""
import importlib.util, math, os
import numpy as np

COL = ("one run run2 depth depth2 log_med log_spread b_late f f2 g g2 a_late_old a_late_now").split()


def load(repo, data):
    s = importlib.util.spec_from_file_location("lc", f"{repo}/experiments/social_brake_lc02.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return dict(m=m, tags=m.read(f"{data}/clall.txt"))


def rows(T, gi, a, b):
    """assemble() for one group and one ordered pair"""
    m = T["m"]; d, g = m.NEAR[gi]
    A, B = m.Stream(T["tags"], d, g, a), m.Stream(T["tags"], d, g, b)
    if not len(A.t) or not len(B.t): return None
    j, out = m.pair(A, B, 10, 3)
    return B, j, out


def forecasts(T):
    out = []
    for gi, (d, g) in enumerate(T["m"].NEAR):
        for b in g:
            for a in g:
                if a != b:
                    B, j, r = rows(T, gi, a, b)
                    if os.environ.get("ONLY") and d + b != "sw15_" + os.environ["ONLY"]: continue
                    out += [dict(id=f"{gi}|{d}|{a}>{b}|{x:.6f}", gi=gi, a=a, b=b, t=float(x), clock=float(c)) for x, c in zip(B.t[j], B.clock[j])]
    return out


def inputs(T, f):
    r = rows(T, f["gi"], f["a"], f["b"])
    if r is None: return None
    B, j, out = r
    k = np.flatnonzero(B.t[j] == f["t"])
    return dict(zip(COL, map(float, out[k[0], :14]))) if len(k) else None


def part(T, f, fill, drop=None):
    d, g = T["m"].NEAR[f["gi"]]; r = np.random.default_rng(int(f["t"] * 1000) % 2**32)
    ta, tb = d + f["a"], d + f["b"]; tags = dict(T["tags"])
    for tag, lim in ((tb, f["t"]), (ta, f["clock"] - 3 - g[f["a"]])):
        old = T["tags"][tag]
        new = {t: z for t, z in old.items() if t <= lim}
        if os.environ.get("CLOCK") == "revised" and tag == "sw15_091a":   # depths not yet reached at the limit
            new = {t: (z + 5 + 5 * r.random() if fill else math.nan) if t >= 6432.4 and t + 11.23 > lim else z for t, z in new.items()}
        if drop == tag: del new[max(t for t in new if t < lim)]
        if fill:   # as many later clicks as before, at other times and depths, to the same end or beyond
            n = len(old) - len(new); x = lim + np.cumsum(r.choice([.3, .5, .9, 1.4, 4., 9.], n) + r.random(n) / 10)
            new.update(zip(x.tolist(), (1200 * r.random(n)).tolist())); new[max(old) + 5000.] = 50.
        tags[tag] = new
    return dict(T, tags=tags)


def cut(T, f): return part(T, f, False)
def jolt(T, f): return part(T, f, True)


def back(T, f):
    d = T["m"].NEAR[f["gi"]][0]
    return part(T, f, True, d + (f["a"] if os.environ.get("BACK") == "A" else f["b"]))


def plant(T, f):   # looks ahead: B's next gap (the outcome before its 3 s threshold), from the program's Stream
    d, g = T["m"].NEAR[f["gi"]]; B = T["m"].Stream(T["tags"], d, g, f["b"]); k = int(B.t.searchsorted(f["t"])) + 1
    return float(B.h[k]) if k < len(B.h) else -1.0
