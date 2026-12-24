"""instability.py (T-73). Moment: "At role 2's (A's) third arrival" (opening-instability.md:25)."""
import importlib.util, sys
from collections import Counter
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("ins", f"{repo}/experiments/instability.py")
    m = importlib.util.module_from_spec(s); sys.modules["ins"] = m; s.loader.exec_module(m)
    recs = dict(m.recordings(Path(data, "S01/sperm-whale-dialogues.csv")))
    rows = [f for r, c in recs.items() for f in m.opportunities(r, c, Counter())]
    return dict(m=m, recs=recs, rows=rows)


def forecasts(T):
    out = []
    for f in T["rows"]:
        a = next(c for c in T["recs"][f.rec] if c.line == f.lines[3])
        out.append(dict(id=f"{f.rec}:{a.line}", t=a.start+a.span, rec=f.rec, a=a.line, target=f.lines[4], day=f.day))
    return out


def inputs(T, f):
    m = T["m"]
    for g in m.opportunities(f["rec"], T["recs"][f["rec"]], Counter()):
        if g.lines[3] == f["a"]:
            p, rate = m.rates([r for r in T["rows"] if r.day != f["day"]], g.context)   # other dates only
            return dict(prior=float(g.context[0]), recent=float(g.context[1]), dense=float(g.context[2]), cue=float(g.cue),
                        baseline=float(p), updated=float(m.update(p, g.cue, rate)))
    return None


def shorten(c, t):
    at, n = c.start, 0
    for g in c.gaps:
        at += g
        if at > t: break
        n += 1
    return replace(c, gaps=c.gaps[:n])


def cut(T, f):
    calls = [shorten(c, f["t"]) for c in T["recs"][f["rec"]] if c.start <= f["t"]]
    return dict(T, recs={**T["recs"], f["rec"]: calls})


def with_next(T, f, full):   # the next role 1 call elsewhere in the allowed window, with another span
    c = next(c for c in full if c.line == f["target"]); lead = c.start-f["t"]
    new = replace(c, start=f["t"]+(lead+D(10))/2, gaps=tuple(g*3 for g in c.gaps))
    return dict(T, recs={**T["recs"], f["rec"]: T["recs"][f["rec"]]+[new]})


def jolt(T, f): return with_next(cut(T, f), f, T["recs"][f["rec"]])


def back(T, f):   # A's opening, the last thing known, replaced: without its third click no forecast is due
    U = cut(T, f)
    calls = [replace(c, gaps=c.gaps[:1]) if c.line == f["a"] else c for c in U["recs"][f["rec"]]]
    return with_next(dict(T, recs={**T["recs"], f["rec"]: calls}), f, T["recs"][f["rec"]])


def plant(T, f):     # A's opening measured to its fourth click instead of its third
    a = next(c for c in T["recs"][f["rec"]] if c.line == f["a"])
    return float(sum(a.gaps[:3]))
