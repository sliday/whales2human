"""104 deep_rise.py (T-362): does a deep wearer rise 10 m in 60 s? Moment: grid time t0 (deep-rise-plan.md:19,39).

TAGSET=13 (default) is the frozen primary, TAGSET=19 the page's present headline set.
PARTIAL=1 keeps the clicks a coda still going on had made by t0; the plan calls such a coda invisible (line 39),
so the default removes it whole. BACK=coda removes only the last ended coda, the default also the last second of depth."""
import importlib.util, os, sys
from decimal import Decimal
from pathlib import Path
import numpy as np


def load(repo, data):
    s = importlib.util.spec_from_file_location("deep_rise", f"{repo}/experiments/deep_rise.py")
    m = importlib.util.module_from_spec(s); sys.modules["deep_rise"] = m; s.loader.exec_module(m)
    root = Path(data); dates = m.tag_dates(root); rows = m.dialogues(root)
    flagged = m.flag_duplicates(rows, dates)     # every flag of a kept row stays valid: its twin is on another tag
    tags = m.TAGS + (m.ADDED + m.ADDED2 if os.environ.get("TAGSET") == "19" else ())
    p = {t: np.asarray(m.loadmat(m.checked(root, f"S06/sw{dates[t].year % 100}_{t}prh10.mat"), squeeze_me=True, variable_names=["p"])["p"], float) for t in tags}
    own = {t: [r for r in rows if r["tag"] == t] for t in tags}
    return dict(m=m, p=p, own=own, flagged=flagged, tags=tags, memo={})


def grid(T, tag):                               # the lines of build() 350-362 for one tag, with the program's functions
    m = T["m"]; depth = m.trailing_depth(T["p"][tag]); end = m.coverage_end(depth, tag, m.MARGIN)
    recs = m.select(tag, depth, end, T["own"][tag], T["flagged"])
    ends = [r["end"] for r in T["own"][tag] if r["row"] not in T["flagged"] and r["role"] != 1]
    for r in recs:
        if r["reason"] is None: r["depth100"] = r["depth"] / 100; r["cue"] = m.cue_of(r["t0"], ends)
    return recs


def forecasts(T):
    return [dict(id=f"{t}@{r['t0']}", t=r["t0"], tag=t, i=r["i"]) for t in T["tags"] for r in grid(T, t) if r["reason"] is None]


def inputs(T, f):
    r = next(r for r in grid(T, f["tag"]) if r["t0"] == f["t"])
    return {c: float(r[c]) for c in T["m"].BASE + ("cue",)} if r["reason"] is None else None


def known(T, f):
    out = []
    for r in T["own"][f["tag"]]:
        if r["end"] <= f["t"]: out.append(r)
        elif r["start"] <= f["t"] and os.environ.get("PARTIAL"):
            k = sum(u <= f["t"] for u in r["times"])
            out.append(dict(r, n=k, gaps=r["gaps"][:k - 1], times=r["times"][:k], end=r["times"][k - 1]))
    return out


def cut(T, f):
    return dict(T, p={**T["p"], f["tag"]: T["p"][f["tag"]][:f["i"] + 1]}, own={**T["own"], f["tag"]: known(T, f)})


def jolt(T, f):                                 # the depth record goes on, but with another course
    p = T["p"][f["tag"]].copy(); n = len(p) - f["i"] - 1
    p[f["i"] + 1:] = 700 + 300 * np.sin(np.arange(n) / 91)
    return dict(T, p={**T["p"], f["tag"]: p}, own={**T["own"], f["tag"]: known(T, f)})


def back(T, f):
    U = jolt(T, f); g = U["own"][f["tag"]]; e = [r for r in g if r["row"] not in T["flagged"]]
    last = max(e, key=lambda r: r["end"]); U["own"] = {**U["own"], f["tag"]: [r for r in g if r is not last]}
    if os.environ.get("BACK") != "coda":
        p = U["p"][f["tag"]]; p[f["i"] - 9:f["i"] + 1] = p[f["i"] - 10]
    return U


def plant(T, f):                                # looks ahead: the program's depth one minute after t0, the far end of rise() line 222
    if os.environ.get("PLANT") == "coda":       # or the wait to the next coda end
        return min((float(r["end"] - f["t"]) for r in T["own"][f["tag"]] if r["end"] > f["t"]), default=-1.)
    d = T["m"].trailing_depth(T["p"][f["tag"]]); k = f["i"] + T["m"].AHEAD
    return float(d[k]) if k < len(d) else -1.   # the minimum of rise() itself will not do: in a fast descent it is the first
                                                # median after t0, which still consists of samples from before t0 (moved 13 of 384)
