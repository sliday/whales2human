"""171 buzz_locality.py (T-273), the 2019 transfer: does B start a buzz in the minute from t? Moment: B's minute boundary t (buzz-locality-plan.md:11).

Known at t by the page: B's depth at t (first sample of the minute), B's and A's ended minutes. BACK=A alters A's last
minute of the window instead of B's depth at t."""
import contextlib, importlib.util, io, os, sys
from pathlib import Path
import numpy as np

OWN = ("depth", "depth2", "v1", "|v1|", "v3", "|v3|", "v10", "stroke1", "stroke5", "buzz5", "buzz6-10")
CTX = ("A depth", "A mean depth", "A v", "A |v|", "A stroke1", "A stroke20", "A buzz1", *(f"A buzz block{i}" for i in range(4)), *(f"proximity block{i}" for i in range(4)))


def load(repo, data):
    s = importlib.util.spec_from_file_location("bl", f"{repo}/experiments/buzz_locality.py")
    m = importlib.util.module_from_spec(s); sys.modules["bl"] = m; s.loader.exec_module(m)
    return dict(m=m, tags=m.tracks(Path(data), m.TEST))


def group(m, b): return next(g for g in m.TEST[2] if b in g.split())


def cases(T, groups):
    with contextlib.redirect_stdout(io.StringIO()): return T["m"].select(T["tags"], groups)


def forecasts(T):
    out = []
    for c in cases(T, T["m"].TEST[2]):
        k = int(np.flatnonzero(T["tags"][c.b].row == c.row)[0])
        out.append(dict(id=f"{c.b}:{c.row}", t=T["tags"][c.b].time[k], b=c.b, a=c.a, row=c.row, k=k))
    return out


def inputs(T, f):
    for c in cases(T, [group(T["m"], f["b"])]):
        if c.b == f["b"] and c.row == f["row"]:
            return {k: float(v) for k, v in zip(OWN + CTX + ("C",), list(c.both) + [c.c[0]])}
    return None


def change(T, f, lost):
    m, tags = T["m"], dict(T["tags"])
    for name in (f["a"], f["b"]):
        x = tags[name]; begun = x.time <= f["t"]; over = x.time + 60 <= f["t"]
        if lost:                                   # minutes not begun are gone, the running minute has only its first depth
            n = int(begun.sum())
            nan = lambda v: np.where(over, v, np.nan)[:n]
            tags[name] = m.Track(x.row[:n], x.time[:n], x.baseline[:n], x.depth[:n], nan(x.stroke), nan(x.buzz))
        else:                                      # they stay, with other depths, strokes and buzzes
            tags[name] = m.Track(x.row, x.time, x.baseline, np.where(begun, x.depth, 900 - .7 * x.depth),
                                 np.where(over, x.stroke, 3 * x.stroke + 7), np.where(over, x.buzz, 1 - x.buzz))
    return dict(T, tags=tags)


def cut(T, f): return change(T, f, True)


def jolt(T, f): return change(T, f, False)


def back(T, f):
    U = jolt(T, f); x = U["tags"][f["b"]]
    if os.environ.get("BACK") == "A":
        a = U["tags"][f["a"]]; j = int(np.searchsorted(a.time, f["t"] - 120, side="right")) - 1
        d = a.depth.copy(); d[j] += 5; U["tags"][f["a"]] = T["m"].Track(a.row, a.time, a.baseline, d, a.stroke, a.buzz)
    else:
        d = x.depth.copy(); d[f["k"]] = d[f["k"] - 1] if d[f["k"] - 1] >= 100 else d[f["k"]] + 5
        U["tags"][f["b"]] = T["m"].Track(x.row, x.time, x.baseline, d, x.stroke, x.buzz)
    return U


def plant(T, f):                                   # looks ahead: B's depth one minute after t; PLANT=A: A's first depth after t
    x = T["tags"][f["a" if os.environ.get("PLANT") == "A" else "b"]]; k = int(np.searchsorted(x.time, f["t"], side="right"))
    return float(x.depth[k]) if k < len(x.depth) else -1.
