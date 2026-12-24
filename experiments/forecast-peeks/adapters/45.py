"""45 buzz_turnback.py. Moment: B's minute start t. Known: B's depths at minute starts <= t, B's buzz
flags of minutes that ended by t, and of A only what ended at or before t - 60 s (the page's safety gap)."""
import importlib.util, sys, warnings
from collections import Counter
from pathlib import Path
import numpy as np


def load(repo, data):
    warnings.filterwarnings("ignore")
    s = importlib.util.spec_from_file_location("bt", f"{repo}/experiments/buzz_turnback.py")
    m = importlib.util.module_from_spec(s); sys.modules["bt"] = m; s.loader.exec_module(m)
    return dict(m=m, tags=m.load(Path(data) / "Supplementary_data.Rdata"))


def forecasts(T):
    return [dict(id=f"{r.a}>{r.b}:{r.br}", t=int(r.t), a=r.a, b=r.b, br=int(r.br)) for r in T["m"].collect(T["tags"])[0]]


def inputs(T, f):
    m, old = T["m"], T["m"].PAIRS
    m.PAIRS = tuple(p for p in old if f["a"] in p)       # its own pair only, to save time
    try: rows = m.collect({k: v for k, v in T["tags"].items() if k in m.PAIRS[0]})[0]
    finally: m.PAIRS = old
    r = [r for r in rows if r.b == f["b"] and r.br == f["br"]]
    if not r: return None
    x = dict(zip("d L sep v1 v2 da bz az deeper".split(), map(float, r[0].x)))
    return dict(x, e=float(r[0].e))


def edit(T, f, depth, buzz):
    m, out = T["m"], dict(T["tags"])
    for name, last in ((f["b"], f["t"]), (f["a"], f["t"] - m.MIN)):
        g = out[name]; d, z = g.d.copy(), g.z.copy()
        late, open_ = g.t > last, g.t + m.MIN > last      # depth at the minute's start; flag at its end
        d[late], z[open_] = depth(d[late]), buzz(z[open_])
        out[name] = m.Tag(g.t, d, z, g.ok, g.row)
    return dict(T, tags=out)


def cut(T, f):
    return edit(T, f, lambda d: d * np.nan, lambda z: z * np.nan)


def jolt(T, f):
    return edit(T, f, lambda d: 1.3 * d + 40, lambda z: 1 - z)


def back(T, f):
    """B's depth at the moment itself (the last thing known) half a metre deeper."""
    J = jolt(T, f); g = J["tags"][f["b"]]; d = g.d.copy(); d[g.t == f["t"]] += .5
    return dict(J, tags=dict(J["tags"], **{f["b"]: T["m"].Tag(g.t, d, g.z, g.ok, g.row)}))


def plant(T, f):
    """B's depth two minutes after the moment, as the program reads it for the outcome."""
    r = [r for r in T["m"].collect(T["tags"])[0] if r.b == f["b"] and r.br == f["br"]]
    return float(r[0].after) if r else float("nan")
