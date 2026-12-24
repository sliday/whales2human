"""49 next_role_score.py, selection in next_role.py (T02): is the next start the wearer's? Moment: A5 (next-role-plan.md:60)."""
import importlib.util, sys
from dataclasses import replace
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("next_role", f"{repo}/experiments/next_role.py")
    m = importlib.util.module_from_spec(s); sys.modules["next_role"] = m; s.loader.exec_module(m)
    rows, malformed, digest, total = m.read_rows(Path(data, "S01/sperm-whale-dialogues.csv"))
    fixed = m.cross_tag_conflicts(rows)       # the plan's fixed retrospective quality screen (lines 44-48), no input
    m.cross_tag_conflicts = lambda _: fixed
    recs = {}
    for r in rows: recs.setdefault(r.rec, []).append(r)
    return dict(m=m, recs=recs, bad=malformed, meta=(digest, total))


def select(T, recs):                          # the program's own select_detail on the given rows
    m = T["m"]; rows = sorted((r for g in recs for r in T["recs"][g]), key=lambda r: r.num)
    m.read_rows = lambda _: (rows, T["bad"], *T["meta"])
    return m.select_detail(None)[0]


def forecasts(T):
    a5 = {r.num: r.clicks[4] for g in T["recs"].values() for r in g if r.n >= 5}
    return [dict(id=i["cue"], t=a5[i["cue"]], rec=i["rec"], cue=i["cue"]) for i in select(T, T["recs"]) if i["reason"] == "scored"]


NAMES = ("wearer recency", "wearer prior gap", "wearer starts 30s", "nonwearer starts 30s", "cue duration", "g1", "split")


def inputs(T, f):
    for i in select(T, [f["rec"]]):
        if i["cue"] == f["cue"]: return dict(zip(NAMES, i["x"]))
    return None


def trunc(r, t):
    k = sum(u <= t for u in r.clicks)
    return r if k == r.n else replace(r, n=k, gaps=r.gaps[:k - 1], clicks=r.clicks[:k])


def cut(T, f):
    return dict(T, recs={**T["recs"], f["rec"]: [trunc(r, f["t"]) for r in T["recs"][f["rec"]] if r.start <= f["t"]]})


def back(T, f):                               # the last start of another call before the cue
    U = cut(T, f); g = U["recs"][f["rec"]]; cue = next(r for r in g if r.num == f["cue"])
    last = max((r for r in g if r.start < cue.start), key=lambda r: (r.start, r.num))
    return dict(U, recs={**U["recs"], f["rec"]: [r for r in g if r is not last]})


def plant(T, f):                              # looks ahead: the target row the program's own measure_outcome finds after A5
    m = T["m"]; g = T["recs"][f["rec"]]; times = sorted((u, r.num) for r in g for u in r.clicks)
    return m.measure_outcome(f["t"], g, times, m.cross_tag_conflicts(None)[0])[0] or -1
