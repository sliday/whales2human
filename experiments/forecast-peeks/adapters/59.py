"""59 heard_coda_surfacing.py. Row: a 5 s grid point t inside a coda bout. The program's own load_prh and build_points
run on in-memory tables (scipy's loadmat is pointed at T; the sha line reads empty stand-in files of the same names)."""
import importlib.util, math, os, tempfile
from pathlib import Path
import numpy as np
import scipy.io

REAL = scipy.io.loadmat; KEEP = tempfile.TemporaryDirectory()


def load(repo, data):
    s = importlib.util.spec_from_file_location("hcs", f"{repo}/experiments/heard_coda_surfacing.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    codas = m.load_retag(f"{data}/S19A/dswp-2014-2016-retagged-maor-2025.csv")
    names = Path(KEEP.name)
    raw, file = {}, {}
    for tag in sorted(m.DATE):
        c = codas.get(tag, [])
        if not any(x[1] == 0 for x in c) or not any(x[1] == 1 for x in c): continue   # lines 330-333 of main()
        p = [q for q in Path(data, "S06").glob(f"sw*_{tag[2:]}prh*.mat")][0]
        d = REAL(p, squeeze_me=True, variable_names=["p", "pitch", "fs"]); (names / p.name).touch(); file[tag] = p.name
        raw[p.name] = dict(p=np.asarray(d["p"], float).copy(), pitch=np.asarray(d["pitch"], float).copy(), fs=float(d["fs"]))
    return dict(m=m, codas=codas, raw=raw, file=file, names=str(names))


def points(T, tag):
    m = T["m"]; scipy.io.loadmat = lambda path, **k: {a: (b.copy() if hasattr(b, "copy") else b) for a, b in T["raw"][Path(path).name].items()}
    try: rec = m.load_prh(T["names"], tag)
    finally: scipy.io.loadmat = REAL
    return m.build_points(tag, T["codas"][tag], rec)[0]


def forecasts(T):
    return [dict(id=f"{p['tag']}@{p['t']}", t=p["t"], tag=p["tag"]) for tag in T["file"] for p in points(T, tag)]


def inputs(T, f):
    got = [p for p in points(T, f["tag"]) if p["t"] == f["t"]]
    return {k: got[0][k] for k in T["m"].FEATS + ["H"]} if got else None


def _raw(T, f, tail):
    n = T["file"][f["tag"]]; r = T["raw"][n]; k = math.floor(r["fs"] * f["t"]); z = np.zeros(int(tail * r["fs"]))
    return dict(T["raw"], **{n: dict(p=np.concatenate([r["p"][: k + 1], z]), pitch=np.concatenate([r["pitch"][: k + 1], z]), fs=r["fs"])})


def cut(T, f):      # coda starts after t and depth and pitch samples after t are gone (a start at t is allowed: "(t-10 s, t]")
    return dict(T, codas=dict(T["codas"], **{f["tag"]: [c for c in T["codas"][f["tag"]] if c[0] <= f["t"]]}), raw=_raw(T, f, 0))


def jolt(T, f):     # another future: the whale is at the surface for 100 s, and one unlabelled coda starts at t + 1 s
    c = cut(T, f); c["raw"] = _raw(T, f, 100); c["codas"][f["tag"]] = c["codas"][f["tag"]] + [(f["t"] + 1.0, -1, 0)]
    return c


def back(T, f):     # also without the last coda
    c = jolt(T, f); v = c["codas"][f["tag"]]; c["codas"][f["tag"]] = v[:-2] + v[-1:]
    return c


def plant(T, f):    # looks ahead on purpose: seconds to the next depth sample at the surface after t, from the program's load_prh
    m = T["m"]; scipy.io.loadmat = lambda path, **k: {a: (b.copy() if hasattr(b, "copy") else b) for a, b in T["raw"][Path(path).name].items()}
    try: rec = m.load_prh(T["names"], f["tag"])
    finally: scipy.io.loadmat = REAL
    i = math.floor(rec["fs"] * f["t"]); hit = np.flatnonzero(rec["depth"][i + 1:] <= m.SURF)
    return float((hit[0] + 1) / rec["fs"]) if len(hit) else math.inf
