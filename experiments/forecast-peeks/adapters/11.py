"""delayed_buzz.py (T-95). Moment: B's minute at its first depth (plan: "Start in B's current
eligible minute at its first depth"). A is known up to its last complete minute at that instant."""
import contextlib, importlib.util, io, sys
from dataclasses import replace
from pathlib import Path
import numpy as np

COLS = ["BUZZ_pres", "fluken", "DW_2h", "UPAS_2h", "TS"]   # of B's own minute: known only at its end


def load(repo, data):
    s = importlib.util.spec_from_file_location("db", f"{repo}/experiments/delayed_buzz.py")
    m = importlib.util.module_from_spec(s); sys.modules["db"] = m; s.loader.exec_module(m)
    frames = {}
    old = m.extract
    def keep(key, frame):
        frames[key] = frame.reset_index(drop=True)
        return old(key, frame)
    m.extract = keep
    with contextlib.redirect_stdout(io.StringIO()):
        series = m.read(Path(data, "Supplementary_data.Rdata"), True)
    m.extract = old
    return dict(m=m, frames=frames, train={k: series[k] for k in m.TRAIN}, series=series)


def rows(T, a, b, only=None):
    m = T["m"]
    with contextlib.redirect_stdout(io.StringIO()):
        A, B = (m.extract(k, T["frames"][k]) for k in (a, b))
        logits, mean = m.fit({**T["train"], a: A, b: B})
        if only is not None:
            ok = np.zeros(len(B.ok), bool); ok[only] = B.ok[only]; B = replace(B, ok=ok)
        return m.issue(A, B, logits, mean, False), A, B


def forecasts(T):
    out = []
    for x, y in T["m"].PAIRS:
        for a, b in ((y, x), (x, y)):
            g, A, B = rows(T, a, b)
            out += [dict(id=f"{b}:{int(r[0])}", t=int(B.time[int(r[0])]), a=a, b=b, i=int(r[0])) for r in g]
    return out


def inputs(T, f):
    if len(T["frames"][f["b"]]) <= f["i"]: return None
    g, A, B = rows(T, f["a"], f["b"], f["i"])
    if not len(g): return None
    r = g[0]
    d = dict(zip(("cue", "lead", "base", "change", "history", "C", "F"), map(float, (r[2], r[5], r[6], r[7], r[8], r[9], r[10]))))
    d.update({f"x{k}": float(v) for k, v in enumerate(B.x[f["i"]])})
    return d


def split(T, f):
    fr = {k: v.copy() for k, v in T["frames"].items() if k in (f["a"], f["b"])}
    ms = {k: np.rint(v.datetime.to_numpy()*1000) for k, v in fr.items()}
    return fr, ms[f["a"]]+60000 <= f["t"], ms[f["b"]] <= f["t"]


def cut(T, f):
    fr, ka, kb = split(T, f)
    a, b = fr[f["a"]][ka], fr[f["b"]][kb].copy()
    b[COLS] = b[COLS].astype(float); b.loc[f["i"], COLS] = np.nan
    return dict(T, frames={f["a"]: a, f["b"]: b})


def scramble(v, late, depth):
    v = v.copy()
    for c in COLS: v[c] = v[c].astype(float)
    v.loc[late, "BUZZ_pres"] = 1-v.loc[late, "BUZZ_pres"]
    v.loc[late, "fluken"] += 7
    for c in ("DW_2h", "UPAS_2h", "TS"): v.loc[late, c] = 1-v.loc[late, c]
    v.loc[depth, "depth_first"] = v.loc[depth, "depth_first"].astype(float)+333
    return v


def jolt(T, f):
    fr, ka, kb = split(T, f)
    n = np.arange(len(kb))
    return dict(T, frames={f["a"]: scramble(fr[f["a"]], ~ka, ~ka), f["b"]: scramble(fr[f["b"]], n >= f["i"], n > f["i"])})


def back(T, f):   # the first depth of this minute was the last thing known
    fr, ka, kb = split(T, f)
    b = fr[f["b"]]; b["depth_first"] = b["depth_first"].astype(float); b.loc[f["i"], "depth_first"] += 20
    return dict(T, frames={f["a"]: fr[f["a"]], f["b"]: b})


def plant(T, f):     # the update taken from A's minute that is still running at the moment
    m = T["m"]; real = m.donors
    def running(a, t, lag):
        j = int(np.searchsorted(a.time, t, side="right"))-1
        return j if 0 < j and a.ok[j-1] and a.ok[j] else None
    m.donors = running
    try: d = inputs(T, f)
    finally: m.donors = real
    return float("nan") if d is None else d["change"]
