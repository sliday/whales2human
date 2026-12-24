"""111 shallow-search/score.py: 68 development decisions; moment = whole minute `sec` on B's record;
A (the clicking whale) is known only through the cutoff five seconds earlier.
CLOCK=revised: A is known through the issue itself, on the clock with the 11.23 s skip on 078c that
theories/current/pace-before-tilt.md (T-1798) puts on this forecast."""
import contextlib, importlib.util, io, os, sys
from pathlib import Path
import numpy as np

REV = os.environ.get("CLOCK") == "revised"
SKIP = (16345.6, 11.23)   # experiments/pace-before-tilt/plan.md, 078c pressure and clicks


def load(repo, data):
    s = importlib.util.spec_from_file_location("ss", f"{repo}/experiments/shallow-search/score.py")
    m = importlib.util.module_from_spec(s); sys.modules["ss"] = m; s.loader.exec_module(m)
    with contextlib.redirect_stdout(io.StringIO()): tags = m.inputs(Path(data), m.DEV)
    return dict(m=m, tags=tags)


def build(T, pair):
    with contextlib.redirect_stdout(io.StringIO()): return T["m"].opportunities(T["tags"], pair)


def forecasts(T):
    out = []
    for pair in T["m"].DEV:
        for c in build(T, pair):
            lag = pair[2] if c.a == pair[0] else -pair[2]
            out.append(dict(id=f"{c.a}>{c.b}@{c.sec}", a=c.a, b=c.b, t=c.sec, now=c.sec * 100 + lag, pair=pair))
    return out


NAMES = "db vb pb shallow nB da va pa nA oldgap hasold".split()


def inputs(T, f):
    for c in build(T, f["pair"]):
        if (c.a, c.b, c.sec) == (f["a"], f["b"], f["t"]):
            return dict(zip(NAMES, map(float, c.features)), median=float(c.median), gaps=c.gaps, prior=float(c.prior))
    return None


def limits(T, f):
    """last allowed pressure sample and click time (ns) on A and on B, native file clocks"""
    j = 10 * f["t"]; nowA = f["now"] / 100
    if REV:
        a = nowA - SKIP[1] if f["a"] == "078c" and nowA - SKIP[1] >= SKIP[0] else nowA
        return int(np.floor(a * 10 + 1e-6)), round(a * 1e9), j, f["t"] * 10**9
    return (f["now"] - 500) // 10, (f["now"] - 500) * 10**7, j, f["t"] * 10**9


def part(m, tag, k, ns, fill=None, rng=None):
    """tag known through sample k and time ns; fill: how the later depth, pitch and clicks are replaced"""
    n = int(np.searchsorted(tag.t, ns, side="right"))
    if fill is None:
        return m.Tag(tag.p[:k + 1], tag.pitch[:k + 1], tag.t[:n], tag.lines[:n], tag.z[:n])
    p, q, t = tag.p.copy(), tag.pitch.copy(), tag.t.copy(); r = len(p) - k - 1
    if fill == "wild": p[k + 1:], q[k + 1:] = 100 * rng.random(r), 60 * rng.random(r) - 30
    else: p[k + 1:] += .4 * rng.random(r); q[k + 1:] += rng.random(r)
    # later clicks stay later but each lands elsewhere (100-900 ms gaps)
    t[n:] = ns + np.cumsum(rng.integers(100, 900, len(t) - n)) * 10**6 + 1
    return m.Tag(p, q, t, tag.lines, tag.z)


def cut(T, f, fill=None, early=0):
    ka, na, kb, nb = limits(T, f); r = np.random.default_rng(f["t"]); m = T["m"]
    ka, kb, na, nb = ka - 10 * early, kb - 10 * early, na - early * 10**9, nb - early * 10**9
    A, B = T["tags"][f["a"]], T["tags"][f["b"]]
    return dict(T, tags={f["a"]: part(m, A, ka, na, fill, r), f["b"]: part(m, B, kb, nb, fill, r)})


def jolt(T, f): return cut(T, f, "wild")
def back(T, f): return cut(T, f, "mild", 1)


def plant(T, f):   # looks ahead: B's depth by the program's own motion(), one second after issue
    return float(T["tags"][f["b"]].motion(10 * f["t"] + 10)[0])
