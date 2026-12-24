"""23 chorus_dive.py. Row: one bout; moment: end of its last coda (te). The program's own load_depth/build run on
in-memory tables: its loadmat and sha are pointed at T, nothing else is touched."""
import functools, importlib.util, math
from pathlib import Path
import numpy as np


def load(repo, data):
    s = importlib.util.spec_from_file_location("cd", f"{repo}/experiments/chorus_dive.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    rows, dates = m.load_codas(f"{data}/S19A/dswp-2014-2016-retagged-maor-2025.csv")
    tags = m.pick_tags(rows, dates); m.sha = functools.lru_cache(None)(m.sha); real, raw, fs = m.loadmat, {}, {}
    for t in tags:
        for rate in ("10", "13"):
            p = Path(data, "S06", f"sw{dates[t][2:4]}_{t[2:]}prh{rate}.mat")
            if p.exists():
                d = real(p, squeeze_me=True, variable_names=["p", "fs"]); raw[p.name] = np.asarray(d["p"], float).copy(); fs[p.name] = float(d["fs"]); break
    name = {t: next(n for n in raw if t[2:] in n) for t in tags}
    return dict(m=m, rows=rows, dates=dates, tags=tags, raw=raw, fs=fs, name=name, root=f"{data}/S06")


def cases(T, tag):
    m = T["m"]
    m.loadmat = lambda path, **k: dict(p=T["raw"][Path(path).name].copy(), fs=T["fs"][Path(path).name])
    return m.build(T["rows"], T["dates"], [tag], T["root"]) if T["rows"][tag] else []


def forecasts(T):
    return [dict(id=f"{c['tag']}@{c['te']:.3f}", t=c["te"], tag=c["tag"]) for t in T["tags"] for c in cases(T, t)]


def inputs(T, f):   # the bout that is the latest one at the moment
    got = [c for c in cases(T, f["tag"]) if c["te"] <= f["t"] + 1e-9]
    if not got: return None
    c = max(got, key=lambda c: c["te"])
    if f.get("strict", True) and not T.get("loose") and abs(c["te"] - f["t"]) > 1e-9: return None
    return {k: c[k] for k in ("all113", "depth", "speed", "since", "n")}


def _codas(T, f, keep):
    return dict(T["rows"], **{f["tag"]: [r for r in T["rows"][f["tag"]] if keep(r)]})


def _depth(T, f, after, new):
    n = T["name"][f["tag"]]; p, fs = T["raw"][n], T["fs"][n]; k = math.floor(fs * after + 1e-9)
    return dict(T["raw"], **{n: np.concatenate([p[: k + 1], new(fs)])})


def cut(T, f):      # codas that end after te and depth samples after te are gone
    return dict(T, rows=_codas(T, f, lambda r: r[0] + r[1] <= f["t"] + 1e-9), raw=_depth(T, f, f["t"], lambda fs: np.zeros(0)))


def _other(fs):     # another future: 100 s at the surface, 300 s at 500 m, then the surface for an hour
    return np.concatenate([np.zeros(int(100 * fs)), np.full(int(300 * fs), 500.0), np.zeros(int(3600 * fs))])


def jolt(T, f):
    return dict(cut(T, f), raw=_depth(T, f, f["t"], _other))


def back(T, f):     # also without the last coda and the last 5 s of depth
    c = dict(jolt(T, f)); last = max(c["rows"][f["tag"]], key=lambda r: r[0] + r[1])
    c["rows"] = _codas(c, f, lambda r: r is not last); c["raw"] = _depth(T, f, f["t"] - 5, _other); c["loose"] = True
    return c


def plant(T, f):    # looks ahead on purpose: seconds to the next dive onset after te, from the program's load_depth and dive_onsets
    m, tag = T["m"], f["tag"]; m.loadmat = lambda path, **k: dict(p=T["raw"][Path(path).name].copy(), fs=T["fs"][Path(path).name])
    depth, fs = m.load_depth(T["root"], tag, T["dates"][tag], m.manifest(), [])
    return min((t - f["t"] for t, deep in m.dive_onsets(depth, fs, 300.0)[0] if deep and t > f["t"]), default=math.inf)
