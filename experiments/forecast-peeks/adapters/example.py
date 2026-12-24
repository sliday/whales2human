"""Known case: T-548, own-rate column (#1961). JOIN picks the program before or after the correction."""
import importlib.util, math, os, sys
from pathlib import Path


def load(repo, data):
    p = os.environ.get("JOIN") or f"{repo}/experiments/join_cycle.py"
    s = importlib.util.spec_from_file_location("jc", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    rows = m.load(Path(data), {k: h for k, h in m.manifest().items()}) if not os.environ.get("JOIN") else m.load(Path(data), hashes(repo))
    rows = rows[0] if isinstance(rows, tuple) else rows
    d = m.tag_dates(rows); fl = m.flag_duplicates(rows, d); fl = fl[0] if isinstance(fl, tuple) else fl
    return dict(m=m, rows=rows, d=d, fl=fl)


def hashes(repo):
    out = {}
    for line in Path(repo, "experiments/join-cycle.sha256").read_text().splitlines():
        if line.strip(): h, f = line.split(None, 1); out[f.strip(" *")] = h
    return out


def forecasts(T):
    ivs = T["m"].build(T["rows"], T["d"], T["fl"])[0]; T["ivs"] = {v["line"]: v for v in ivs}
    return [dict(id=v["line"], t=v["E"] + v["L"], tag=v["tag"], voice=v["voice"], target=v["target"]) for v in ivs if v["event"]]


def inputs(T, f):
    m = T["m"]; g = [r for r in T["rows"] if r["tag"] == f["tag"]]
    W, O = {f["tag"]: m.wearer_index(g, T["fl"])}, {f["tag"]: m.other_index(g, T["fl"])}
    iv = dict(tag=f["tag"], voice=f["voice"], date="", E=f["t"], L=0, event=True)
    _, _, ev = m.design([iv], [(0, [0], 0)], W, O, own=True)[0]
    return dict(zip(("z", "c", "w", "o", "q", "own"), ev))


def cut(T, f):   # a wearer start at t is an allowed cue, the other voices' starts at t are not
    keep = [r for r in T["rows"] if r["tag"] != f["tag"] or r["start"] < f["t"] or (r["start"] == f["t"] and r["focal"] == 1)]
    return dict(T, rows=keep)


def back(T, f):
    h = [r for r in T["rows"] if r["tag"] == f["tag"] and r["start"] < f["t"]]
    last = max(h, key=lambda r: r["start"])
    return dict(T, rows=[r for r in T["rows"] if r is not last])


def plant(T, f):   # seconds to the next start of any voice after the moment, 0 if none is left
    later = [r["start"] for r in T["rows"] if r["tag"] == f["tag"] and r["start"] > f["t"]]
    return float(min(later) - f["t"]) / T["m"].U if later else 0.0
