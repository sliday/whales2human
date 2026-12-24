"""T02 continuation time (experiments/continuation_time.py), primary view: 490 earlier + 110 later starts.
Moment: click two of B's new series or .6 s after its onset, whichever comes first (continuation-time-plan.md:16).
Inputs = everything the forecast is made of and every forecast vector, with the training library of the other dates fixed."""
import contextlib, importlib.util, io, os, sys
from pathlib import Path


VIEW = slice(2, 4) if os.environ.get("VIEW") == "alternate" else slice(0, 2)      # the plan also asks for the alternate tags


def load(repo, data):
    s = importlib.util.spec_from_file_location("ct", Path(repo, "experiments/continuation_time.py"))
    m = importlib.util.module_from_spec(s); sys.modules["ct"] = m; s.loader.exec_module(m)
    read, d = m.read, Path(data)                 # the program refuses links: give it the files behind them, same digests
    names = {"sperm-whale-dialogues.csv": d / "S01/sperm-whale-dialogues.csv", "retagged.csv": d / "S19A/retag.csv"}
    m.read = lambda p, digest: read(names[p.name].resolve(), digest)
    with contextlib.redirect_stdout(io.StringIO()): panels, groups, _ = m.build(d)
    series, _ = m.data(d)
    lib = {}
    for label, tags, train in panels[VIEW]:        # continuation_time.py:281-284
        for tag in tags:
            lib[tag] = m.Library([e for t in train if t[:3] != tag[:3] for e in groups[t]])
    return dict(m=m, panels=panels[VIEW], groups=groups, series=dict(series), lib=lib)


def forecasts(T):
    m = T["m"]
    return [dict(id=e.target.i, t=e.target.t + m.issue(e.target)[0], key=(tag, e.target.rec), g=m.issue(e.target)[0])
            for _, tags, _ in T["panels"] for tag in tags for e in T["groups"][tag]]


def inputs(T, f):
    m = T["m"]; past = []
    for u in sorted(T["series"][f["key"]], key=lambda v: (v.t, v.i)):            # continuation_time.py:135
        if u.i == f["id"]: break
        past.append(u)
    else: return None
    _, e = m.eligible(past, u)
    if e is None: return None
    p0, p, days, preds = T["lib"][f["key"][0]].forecast(e)
    out = dict(type=e.b.typ, a_type=e.a.typ, bucket=m.bucket(e), g_b1=m.issue(u)[0], timeout=int(m.issue(u)[1]), g_b0=m.issue(e.b)[0],
               g_a1=m.issue(e.a)[0], p0=p0, p=p, days=days, older=int(e.older is not None))
    for name, c in (("b0", e.b), ("a1", e.a), ("a0", e.older)):
        if c: out.update({f"{name}_{k}": float(v) for k, v in enumerate(m.waits(c)[0])})
    for k, v in preds.items():
        out.update({f"{k}_{i}": float(x) for i, x in enumerate(v.reshape(-1))})
    return out


def marks(c):         # marks by consecutive positive gaps, over all 40 slots
    t = [c.t]
    for g in c.gaps:
        if g <= 0: break
        t.append(t[-1] + g)
    return t


def cut(T, f):
    out = []
    for c in T["series"][f["key"]]:
        t = marks(c); k = sum(x <= f["t"] for x in t)
        if not k: continue                                                       # begins after the moment
        if c.i == f["id"] or k < len(t) or c.end > f["t"]:                       # still going on: no count, no type, no later gap
            c = c._replace(n=k, typ="", gaps=c.gaps[:k-1] + (0,) * (41 - k))
        out.append(c)
    return dict(T, series={**T["series"], f["key"]: out})


def back(T, f):       # click two goes as well (on a timeout, or without one, the last finished call)
    C = cut(T, f); L = C["series"][f["key"]]; u = next(c for c in L if c.i == f["id"])
    if u.gaps[0] > 0:
        L = [c._replace(n=1, gaps=(0,) * 40) if c is u else c for c in L]
    else:
        last = max((c for c in L if c is not u and c.typ), key=lambda c: (c.end, c.i)); L = [c for c in L if c is not last]
    return dict(C, series={**C["series"], f["key"]: L})


def plant(T, f):      # the wait to B's third click, by the program's waits()
    return float(T["m"].waits(next(c for c in T["series"][f["key"]] if c.i == f["id"]))[0][0])
