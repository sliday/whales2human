"""T-31 recipient roll (experiments/roll.py), primary panel: 337 windows on one tag per date.
Moment: the fifth arrival on the recipient tag (roll-plan.md:12, recipient-roll.md:11), last 10 Hz sample at or before it."""
import contextlib, importlib.util, io, sys
from pathlib import Path
import numpy as np

NAMES = "depth pitch sin_roll cos_roll d_depth d_pitch roll5 roll5_before roll_since_first wearer_starts other_starts".split()


def load(repo, data):
    s = importlib.util.spec_from_file_location("ro", Path(repo, "experiments/roll.py"))
    m = importlib.util.module_from_spec(s); sys.modules["ro"] = m; s.loader.exec_module(m)
    calls, sensors = m.inputs(Path(data))
    return dict(m=m, calls=calls, sensors=sensors, tags=dict(m.TAGS))


def windows(T, dates):
    m = T["m"]; m.TAGS = {d: T["tags"][d] for d in dates}                       # only the dates asked for
    with contextlib.redirect_stdout(io.StringIO()): w, _ = m.select(T["calls"], T["sensors"])
    m.TAGS = T["tags"]
    return w


def forecasts(T):
    return [dict(id=w.row, t=w.time, date=w.date, tag=w.tag) for w in windows(T, T["tags"])]


def inputs(T, f):
    w = next((w for w in windows(T, [f["date"]]) if w.row == f["id"]), None)
    return None if w is None else dict(zip(NAMES, map(float, w.history)), slow=int(w.slow))


def clicks(T, f, keep):
    rows = [(r, role, [t for t in ts if keep(t, r)]) for r, role, ts in T["calls"][f["tag"]]]
    return {**T["calls"], f["tag"]: [x for x in rows if x[2]]}


def samples(T, f, fn, extra=0):
    i = int(f["t"] * 10) + 1 - extra                                            # first sample after the moment
    return {**T["sensors"], f["tag"]: fn(T["sensors"][f["tag"]], i)}


def on(t, r, f): return t < f["t"] or (t == f["t"] and r == f["id"])


def cut(T, f):       # later clicks and later samples go
    return dict(T, calls=clicks(T, f, lambda t, r: on(t, r, f)), sensors=samples(T, f, lambda x, i: x[:i]))


def other(x, i):     # later samples stay but are others: 30 m deeper, pitch 0.1, roll half a turn away
    y = x.astype(float).copy(); y[i:] = [y[i-1, 0] + 30, .1, y[i-1, 2] + np.pi]; return y


def jolt(T, f):
    return dict(cut(T, f), sensors=samples(T, f, other))


def back(T, f):      # the last known sample is changed as well (the fifth click itself is what opens the row)
    return dict(cut(T, f), sensors=samples(T, f, other, 1))


def plant(T, f):     # the roll change of the next five seconds, by the program's measure()
    ts = next(ts for r, _, ts in T["calls"][f["tag"]] if r == f["id"])
    x = T["m"].measure(T["sensors"][f["tag"]], int(ts[0] * 10), int(f["t"] * 10))
    return float("nan") if isinstance(x, str) else float(x[1])
