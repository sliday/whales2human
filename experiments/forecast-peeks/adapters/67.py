"""T-341 paired turn (experiments/paired-turn-cue/turn.py), primary panel: 7 strict openings (MODE=broad|all: the wider ones).
Moment: click three on B's tag (plan.md:19; page line 5). Links between the tags are kept as given: the page
says their calibration is retrospective. Cut are the 10 Hz samples of both tags after click three on the own clock."""
import contextlib, importlib.util, io, os, sys
from math import floor
from pathlib import Path
import numpy as np

MODE = os.environ.get("MODE", "strict")


def load(repo, data):
    s = importlib.util.spec_from_file_location("pt", Path(repo, "experiments/paired-turn-cue/turn.py"))
    m = importlib.util.module_from_spec(s); sys.modules["pt"] = m; s.loader.exec_module(m)
    d = Path(data); quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet):
        pairs = m.links(d / "S01/sperm-whale-dialogues.csv", d / "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    raw = {}
    for tag in {c.tag for a, b, _ in pairs for c in (a, b)}:
        name = "sw" + ("14" if tag[0] == "1" else "15") + "_" + tag + "prh10.mat"
        x = m.loadmat(m.checked(d / "S06" / name, m.HASH["S06/" + name]), squeeze_me=True,
                      variable_names=["head", "pitch", "p", "fs"])
        raw[name] = {k: x[k] for k in ("head", "pitch", "p", "fs")}
    m.checked = lambda path, expected: path                      # digests were checked just above
    return dict(m=m, pairs=pairs, raw=raw, root=d / "S06")


def select(T, pairs):
    m = T["m"]; m.loadmat = lambda path, **k: T["raw"][path.name]
    with contextlib.redirect_stdout(io.StringIO()):
        return m.select(pairs, m.traces(T["root"], pairs), MODE)


def forecasts(T):
    by = {(a.row, b.row): (a, b, g) for a, b, g in T["pairs"]}
    return [dict(id=f"{r[1]}-{r[2]}", t=by[r[1], r[2]][1].time[2], pair=by[r[1], r[2]]) for r in select(T, T["pairs"])]


def inputs(T, f):
    r = select(T, [f["pair"]])
    if not r: return None
    _, _, _, fast, side, _, x = r[0]                             # r[0][5] is the outcome
    return dict(accelerated=int(fast), direction=side, **{f"x{k}": float(v) for k, v in enumerate(x)})


def change(T, f, fn, extra=0):
    raw = dict(T["raw"])
    for c in f["pair"][:2]:
        name = next(n for n in raw if c.tag in n); i = floor(10 * c.time[2]) + 1 - extra     # first sample after click 3
        raw[name] = dict(raw[name], **{k: fn(k, raw[name][k], i) for k in ("head", "pitch", "p")})
    return dict(T, raw=raw)


def gone(k, x, i):        # later samples become missing (the program slices by a fixed recording limit, so the length stays)
    y = np.array(x, float); y[i:] = np.nan
    return y


def cut(T, f):
    return change(T, f, gone)


def other(k, x, i):       # later samples stay, but heading runs on at 0.03 rad a sample, level body, 7 m deeper
    y = np.array(x, float); n = len(y) - i
    y[i:] = {"head": lambda: y[i-1] + .03 * np.arange(1, n+1), "pitch": lambda: np.full(n, .05), "p": lambda: y[i-1] + np.full(n, 7.)}[k]()
    return y


def jolt(T, f):
    return change(T, f, other)


def back(T, f):           # the last known sample is changed too
    return change(T, f, other, 1)


def plant(T, f):          # B's heading half a second after click three, by the program's own smoothed trace
    m = T["m"]; m.loadmat = lambda path, **k: T["raw"][path.name]; b = f["pair"][1]
    t = floor(10 * b.time[2]); h = m.traces(T["root"], [f["pair"]])[b.tag][0]
    return float(h[t+5] - h[t])
