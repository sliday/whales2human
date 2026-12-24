"""116 w02-before-crossing/score.py. Moment: the fifth click of the wearer's coda. Predicted: a crossing of 10 m within 60 s.
Pressure and pitch are changed at the raw samples, before the program's own filter; the program's select() builds the row."""
import csv, importlib.util
from pathlib import Path
import numpy as np


def load(repo, data):
    s = importlib.util.spec_from_file_location("wbc", f"{repo}/experiments/w02-before-crossing/score.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    p = Path(data) / "retag.csv"; assert m.hashlib.sha256(p.read_bytes()).hexdigest() == m.SHA
    with p.open(encoding="utf-8-sig", newline="") as f: rows = list(enumerate(csv.DictReader(f), 2))
    verify = m.run_path(f"{repo}/experiments/check_inputs.py")["verify"]; raw = {}; real = m.loadmat
    for tag, (_, name, _) in m.TAGS.items():
        verify("S06/" + name, Path(data) / name)
        d = real(Path(data) / name, squeeze_me=True, variable_names=["p", "pitch", "fs"]); raw[tag] = {k: d[k] for k in ("p", "pitch", "fs")}
    return dict(m=m, rows=rows, raw=raw)


def build(T, tags):
    m = T["m"]; sensors = {}
    for tag in tags:
        m.loadmat = lambda *a, **k: T["raw"][tag]
        sensors[tag] = m.sensor(Path("."), lambda *a: None, tag)
    return [r for r in m.select([x for x in T["rows"] if x[1]["Tag"] in tags], sensors, set())]


def forecasts(T):
    clock = {n: T["m"].clock(r) for n, r in T["rows"]}
    return [dict(id=r["row"], tag=r["tag"], i=r["i"], t=float(clock[r["row"]][1])) for r in build(T, list(T["raw"])) if r["status"] == "scored"]


def inputs(T, f):
    for r in build(T, [f["tag"]]):
        if r["row"] == f["id"]: return {k: float(r[k]) for k in T["m"].FEATURES} if r["status"] == "scored" else None
    return None


def codas(T, f):   # later codas of the tag go, the row itself keeps five clicks
    out = []
    for n, r in T["rows"]:
        if r["Tag"] == f["tag"] and float(r["TsTo"]) > f["t"]: continue
        if n == f["id"]:
            r = dict(r, nClicks="5", Duration=""); r.update({f"ICI{k}": "0" for k in range(5, 41)})
        out.append((n, r))
    return out


def sensors(T, f, keep, tail):
    d = T["raw"][f["tag"]]; p, q = d["p"].copy(), d["pitch"].copy()
    if tail: p[keep:], q[keep:] = 37.0, 1.1     # another future of the same length
    else: p, q = p[:keep], q[:keep]
    return dict(T["raw"], **{f["tag"]: dict(p=p, pitch=q, fs=d["fs"])})


def cut(T, f): return dict(T, rows=codas(T, f), raw=sensors(T, f, f["i"] + 1, False))


def jolt(T, f): return dict(T, rows=codas(T, f), raw=sensors(T, f, f["i"] + 1, True))


def back(T, f):   # the last second of known pressure and pitch is replaced by the reading before it
    U = jolt(T, f); d = U["raw"][f["tag"]]; i = f["i"]
    for k in ("p", "pitch"): d[k][i - 9:i + 1] = d[k][i - 10]
    return U


def plant(T, f):   # the program's filtered depth half a second later: the median of the five samples after the moment
    m = T["m"]; m.loadmat = lambda *a, **k: T["raw"][f["tag"]]
    depth, _ = m.sensor(Path("."), lambda *a: None, f["tag"])
    return float(depth[f["i"] + 5]) if f["i"] + 5 < len(depth) else float("nan")
