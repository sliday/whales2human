"""77 bout_opening_repeat.py (T02): is the next start the wearer's? Moment: third click of A + 100 ms (bout-opening-repeat-plan.md:25)."""
import importlib.util, sys
from dataclasses import replace


def load(repo, data):
    s = importlib.util.spec_from_file_location("bor", f"{repo}/experiments/bout_opening_repeat.py")
    m = importlib.util.module_from_spec(s); sys.modules["bor"] = m; s.loader.exec_module(m)
    rows, dates = m.calls((f"{data}/S19A/retag.csv", f"{data}/S01/DominicaCodas.csv", f"{data}/S01/sperm-whale-dialogues.csv"))
    recs, idn = {}, {}
    for c in rows:
        recs.setdefault((c.tag, c.rec), []).append(c)
        if c.wearer and c.idn: idn.setdefault(c.tag, {}).setdefault(c.idn, c)   # the tag's wearer, deployment metadata
    return dict(m=m, rows=rows, dates=dates, recs=recs, idn=idn)


def extract(T, rows):
    m = T["m"]; m.calls = lambda _: (rows, T["dates"])
    return m.extract(None)[0]


def forecasts(T):
    return [dict(id=r["cue"], t=r["at"], rec=r["key"][:2], cue=r["cue"]) for r in extract(T, T["rows"]) if r["target"] is not None]


def inputs(T, f):
    tag, rec = f["rec"]
    meta = [replace(c, rec="wearer") for c in T["idn"][tag].values()]
    for r in extract(T, T["recs"][tag, rec] + meta):
        if r["cue"] == f["cue"]: return {**{f"x{i}": float(v) for i, v in enumerate(r["x"])}, "repeat": r["repeat"]}
    return None


def trunc(T, c, t):
    k = sum(p <= t + T["m"].EPS for p in c.clicks)
    return c if k == len(c.clicks) else replace(c, n=k, gaps=c.gaps[:k - 1] + (0.,) * (41 - k), ipis=c.ipis[:k])


def cut(T, f):
    g = [trunc(T, c, f["t"]) for c in T["recs"][f["rec"]] if c.start <= f["t"] + T["m"].EPS]
    return dict(T, recs={**T["recs"], f["rec"]: g})


def back(T, f):                               # the last start before the cue
    U = cut(T, f); g = U["recs"][f["rec"]]; a = next(c for c in g if c.row == f["cue"])
    last = max((c for c in g if c.start < a.start), key=lambda c: (c.start, c.row))
    return dict(U, recs={**U["recs"], f["rec"]: [c for c in g if c is not last]})


def plant(T, f):                              # looks ahead: the next marked start, as in extract() lines 187 and 196
    return min((c.start - f["t"] for c in T["recs"][f["rec"]] if c.start > f["t"] + T["m"].EPS), default=-1.)
