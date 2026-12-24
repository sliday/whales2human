"""103 size_reply.py, development rows with a known outcome. Moment t0: the last click of the cue coda.
MODE=page (default): a coda with clicks on both sides of t0 keeps its known clicks and only one later
click, moved: the plan decides by "codas that had finished by t0", so that it is still running is granted.
MODE=strict: such a coda simply stops at its last click before t0."""
import copy, importlib.util, os, statistics
from collections import defaultdict

STRICT = os.environ.get("MODE", "page") == "strict"


def load(repo, data):
    s = importlib.util.spec_from_file_location("sr", f"{repo}/experiments/size_reply.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    codas, tagdate = m.load(data); m.flag_duplicates(codas, tagdate)
    st = defaultdict(list)
    for c in codas: st[c.tag, c.rec].append(c)
    return dict(m=m, codas=codas, tagdate=tagdate, streams=dict(st))


def forecasts(T):
    m = T["m"]
    return [dict(id=f"{k[0]}:{e['c'].row}", t=e["t0"], k=k, row=e["c"].row) for k in sorted(T["streams"])
            if T["tagdate"][k[0]] in m.DEV for e in m.build(T["streams"][k]) if not e["reason"] and e["y"] is not None]


def inputs(T, f):
    e = [e for e in T["m"].build(T["streams"][f["k"]]) if e["c"].row == f["row"]]
    if not e or e[0]["reason"]: return None
    e = e[0]
    return dict(zip("since delay nwear nother nclick wipi".split(), map(float, e["x"])), larger=float(e["big"]))


def edit(T, f, later):
    m, t0, out = T["m"], f["t"], []
    for c in T["streams"][f["k"]]:
        if c.start > t0: out += later(c); continue
        if c.end <= t0 or not c.complete: out.append(c); continue
        t, gaps = c.start, []                             # running at t0: keep the clicks up to t0
        for g in c.gaps:
            if t + g > t0: break
            t += g; gaps.append(g)
        if not STRICT: gaps.append(t0 - t + .321)         # one later click somewhere
        d = m.Coda(c.row, c.tag, c.rec, c.focal, c.start, gaps, None); d.flag = c.flag
        out.append(d)
    return dict(T, streams={**T["streams"], f["k"]: out})


def cut(T, f): return edit(T, f, lambda c: [])


def jolt(T, f):     # only used if the row vanishes: later codas start 1.21 times later with one click more
    def later(c):
        d = copy.copy(c); s = f["t"] + 1.21 * (c.start - f["t"]); d.start = s; d.gaps = [*c.gaps, .3]
        d.end = s + sum(d.gaps); d.n = len(d.gaps) + 1; d.ipi = None; return [d]
    return edit(T, f, later)


def back(T, f):     # the last wearer coda finished before the cue's end goes (last known besides the cue)
    C = cut(T, f); s = C["streams"][f["k"]]
    last = max((c for c in s if c.end <= f["t"] and c.row != f["row"]), key=lambda c: (c.end, c.row))
    return dict(C, streams={**C["streams"], f["k"]: [c for c in s if c is not last]})


def plant(T, f):
    """Time to the next annotated coda after the moment (`later` of case())."""
    return min((c.start - f["t"] for c in T["streams"][f["k"]] if c.start > f["t"]), default=float("nan"))
