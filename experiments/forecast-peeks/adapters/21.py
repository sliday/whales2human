"""21 caller_dive.py: held-out wearer codas; moment = fifth click. Program imported unchanged;
its loadmat and sha are pointed at tables already in memory so that p and pitch can be cut."""
import importlib.util, math
from collections import defaultdict
from pathlib import Path
import numpy as np


def load(repo, data):
    s = importlib.util.spec_from_file_location("cd", f"{repo}/experiments/caller_dive.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    known = m.known_hashes(f"{repo}/experiments/w02-later.sha256")
    rows, meta = m.load_rows(f"{data}/retag.csv")
    mats, real, sha = {}, m.loadmat, m.sha
    for tag in m.HELD_TAGS:
        f, = sorted(Path(data, "S06").glob(f"sw{m.YEAR.get(tag[2:5], 15)}_{tag[2:]}prh*.mat"))
        assert sha(f) == known[f.name]
        d = real(f, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        mats[tag] = dict(p=np.asarray(d["p"], float), pitch=np.asarray(d["pitch"], float), fs=float(d["fs"]))
    m.sha = lambda f: known[Path(f).name]
    return dict(m=m, rows=dict(rows), meta=meta, mats=mats, known=known, data=data)


def build(T, tag):
    """main() lines 311-320 for one tag"""
    m = T["m"]; m.loadmat = lambda f, **k: T["mats"][tag]
    rec = m.load_tag(Path(T["data"], "S06"), tag, T["known"])
    pair = [t for t in m.DEV_TAGS + m.HELD_TAGS if T["meta"][t][0] == T["meta"][tag][0]]
    ex = m.cross_duplicates(T["rows"], T["meta"], pair) | m.conflicts(T["rows"][tag])
    return m.events(tag, T["rows"][tag], rec, ex, defaultdict(int)), ex


def forecasts(T):
    out = []
    for tag in T["m"].HELD_TAGS:
        by = {c["line"]: c for c in T["rows"][tag]}
        for e in build(T, tag)[0]:
            c = by[e["line"]]
            out.append(dict(id=e["line"], tag=tag, start=c["t"], t=c["t"] + sum(c["ici"][:4])))
    return out


def inputs(T, f):
    for e in build(T, f["tag"])[0]:
        if e["line"] == f["id"]:
            return {k: float(e[k]) for k in T["m"].RIVAL + ["fast", "span"]}
    return None


def clock(T, a, b):
    """offset of tag b's clock minus tag a's, as in cross_duplicates"""
    return T["meta"][b][1] - T["meta"][a][1]


def codas_cut(T, f):
    """clicks after the moment go, in the own tag and in the same-date partner tag"""
    rows = dict(T["rows"])
    for tag in T["m"].DEV_TAGS + T["m"].HELD_TAGS:
        if T["meta"][tag][0] != T["meta"][f["tag"]][0]: continue
        lim = f["t"] - (clock(T, f["tag"], tag) if tag != f["tag"] else 0)
        keep = []
        for c in rows[tag]:
            k = int(np.sum(c["clicks"] <= lim + 1e-9))
            if k == 0: continue
            keep.append(c if k == len(c["clicks"]) else dict(c, n=k, ici=c["ici"][:k - 1], clicks=c["clicks"][:k]))
        rows[tag] = keep
    return rows


def cut(T, f):
    d = T["mats"][f["tag"]]; k = math.floor(f["t"] * d["fs"]) + 1
    return dict(T, rows=codas_cut(T, f), mats={f["tag"]: dict(d, p=d["p"][:k], pitch=d["pitch"][:k])})


def jolted(T, f, t):
    d = T["mats"][f["tag"]]; k = math.floor(t * d["fs"]) + 1
    p, q = d["p"].copy(), d["pitch"].copy(); r = np.random.default_rng(f["id"])
    p[k:] = 300 + 200 * r.random(len(p) - k); q[k:] = 3 * r.random(len(q) - k) - 1.5
    return dict(T, rows=codas_cut(T, f), mats={f["tag"]: dict(d, p=p, pitch=q)})


def jolt(T, f):
    return jolted(T, f, f["t"])


def back(T, f):   # the last second of depth before the first click is no longer the true one
    return jolted(T, f, f["start"] - 1)


def plant(T, f):   # looks ahead: the program's filtered depth one second after the fifth click
    m = T["m"]; m.loadmat = lambda p, **k: T["mats"][f["tag"]]
    rec = m.load_tag(Path(T["data"], "S06"), f["tag"], T["known"]); k = math.floor(f["t"] * rec["fs"]) + round(rec["fs"])
    return float(rec["depth"][k]) if k < len(rec["depth"]) else -1.0
