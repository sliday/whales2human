"""T-228, experiments/stroke_dip.py. Moment: the minute boundary t = start of B's minute i.
Known at t: all complete minutes of B, B's depth at t (depth_first of minute i), and A's minutes that ended by t."""
import contextlib, importlib.util, io, warnings
from pathlib import Path
import numpy as np
np.seterr(invalid="ignore")   # R missing values

OWN = ["depth", "d1", "d3", "absd1", "stroke1", "stroke2", "stroke_mean", "stroke_sd", "buzz1", "buzz_mean", "DW", "UPAS", "TS"]
NAMES = ["B_" + k for k in OWN] + ["A_" + k for k in OWN] + ["A_cue_strokes", "abs_depth_diff", "age"]


def load(repo, data):
    s = importlib.util.spec_from_file_location("sd", f"{repo}/experiments/stroke_dip.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); tags = m.read(Path(data, "Supplementary_data.Rdata"), True)
    return dict(m=m, tags=tags)


def table(T, exp):
    with contextlib.redirect_stdout(io.StringIO()):
        return T["m"].cases(T["tags"], {exp: T["m"].PAIRS[exp]})


def forecasts(T):
    out = []
    for exp, names in T["m"].PAIRS.items():
        for r in table(T, exp).itertuples():
            other = next(k for k in names if k != r.tag)
            out.append(dict(id=f"{r.tag}-{r.B}", t=int(T["tags"][r.tag][0][r.i]), exp=exp, tag=r.tag, other=other, i=int(r.i)))
    return out


def inputs(T, f):
    d = table(T, f["exp"])
    if not len(d): return None
    d = d[(d.tag == f["tag"]) & (d.i == f["i"])]
    if not len(d): return None
    r = d.iloc[0]
    assert [float(v) for v in r.H] == [float(v) for v in r.C[:13]]
    return dict(zip(NAMES, map(float, r.C)), flag=float(r.flag))


def valid(x, ok): return ok & np.isfinite(x).all(axis=1) & np.isin(x[:, 2], [0, 1])   # stroke_dip.py:41


def change(T, f, b=None, a=None):
    tags = dict(T["tags"])
    if b: tags[f["tag"]] = b(*tags[f["tag"]])
    if a: tags[f["other"]] = a(*tags[f["other"]])
    return dict(T, tags=tags)


def past_a(f):     # A: only minutes that are over at t (deciseconds)
    def g(time, x, ok, v, row):
        k = time + 600 <= f["t"]
        return time[k], x[k], ok[k], v[k], row[k]
    return g


def cut(T, f):
    def b(time, x, ok, v, row):
        n = f["i"] + 1; x = x[:n].copy(); x[-1, 1:] = np.nan      # of minute i only the depth at t is known
        return time[:n], x, ok[:n], valid(x, ok[:n]), row[:n]
    return change(T, f, b, past_a(f))


def jolt(T, f):    # the follow-up minutes stay readable, but strokes, buzzes, exposures and later depths are different
    def b(time, x, ok, v, row):
        i = f["i"]; x = x.copy()
        x[i:, 1] = x[i:, 1] + 7; x[i:, 2] = 1 - x[i:, 2]; x[i:, 3:] = 1 - x[i:, 3:]; x[i + 1:, 0] += 321
        return time, x, ok, valid(x, ok), row
    def a(time, x, ok, v, row):
        k = time + 600 > f["t"]; x = x.copy()
        x[k, 1] += 7; x[k, 2] = 1 - x[k, 2]; x[k, 3:] = 1 - x[k, 3:]; x[k, 0] += 321
        return time, x, ok, valid(x, ok), row
    return change(T, f, b, a)


def back(T, f):    # B's last complete minute is not known: it repeats the one before
    def b(time, x, ok, v, row):
        x = x.copy(); x[f["i"] - 1] = x[f["i"] - 2]
        return time, x, ok, valid(x, ok), row
    return change(T, f, b)


def plant(T, f):   # B's mean strokes by the program's own history(), one minute too late: the coming minute i is in the mean
    return float(T["m"].history(T["tags"][f["tag"]][1], f["i"] + 1)[6])
