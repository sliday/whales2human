"""15 thirdvoice.py (T-51): next start C outside the pair A, B? Moment: B + 1 s (thirdvoice-plan.md)."""
import importlib.util, sys
from collections import Counter
from itertools import accumulate
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("thirdvoice", f"{repo}/experiments/thirdvoice.py")
    m = importlib.util.module_from_spec(s); sys.modules["thirdvoice"] = m; s.loader.exec_module(m)
    seg = {k: v for k, v in m.load(Path(data, "S01/sperm-whale-dialogues.csv")).items() if k[:6] in m.DATES}
    return dict(m=m, seg=seg)


def forecasts(T):
    m, out = T["m"], []
    for rec, calls in T["seg"].items():
        by = {x.row: x for x in calls}
        for c in m.scan(rec, calls, Counter(), False):
            out.append(dict(id=f"{rec}:{c.rows[0]}-{c.rows[1]}", t=by[c.rows[1]].start + m.S, rec=rec, a=c.rows[0], b=c.rows[1], c=c.rows[2]))
    return out


NAMES = ("nA", "nB", "nOut", "kOut", "ageA", "ageB", "ageOut", "outReturn", "prevOut", "clicksA", "clicksB", "lag", "close")


def inputs(T, f):
    for c in T["m"].scan(f["rec"], T["seg"][f["rec"]], Counter(), False):
        if c.rows[:2] == (f["a"], f["b"]):
            return dict(zip(NAMES, c.features + (c.close,)))
    return None


def trunc(m, x, t):          # a coda still going on keeps only the clicks marked by t
    k = sum(u <= t for u in x.clicks)
    return x if k == len(x.clicks) else m.Call(x.row, x.role, x.start, x.gaps[:k - 1], x.clicks[:k])


def cut(T, f):
    m = T["m"]
    calls = [trunc(m, x, f["t"]) for x in T["seg"][f["rec"]] if x.start <= f["t"]]
    return dict(T, seg={**T["seg"], f["rec"]: calls})


def jolt(T, f):              # the next start is still there, but elsewhere in the window, by another role and with other gaps
    m = T["m"]; U = cut(T, f); old = next(x for x in T["seg"][f["rec"]] if x.row == f["c"])
    b = next(x for x in T["seg"][f["rec"]] if x.row == f["b"])
    t = b.start + (2 * m.S if old.start > b.start + 3 * m.S else 4 * m.S) + 12345678
    gaps = (77 * m.MS,) * 7
    new = m.Call(f["c"], b.role if old.role != b.role else 99, t, gaps, tuple(accumulate(gaps, initial=t)))
    return dict(U, seg={**U["seg"], f["rec"]: U["seg"][f["rec"]] + [new]})


def back(T, f):              # one click less: the last click marked by the moment
    m = T["m"]; U = jolt(T, f); calls = U["seg"][f["rec"]]
    x = max((x for x in calls if x.start <= f["t"]), key=lambda x: x.clicks[-1])
    y = [trunc(m, x, x.clicks[-1] - 1)] if len(x.clicks) > 1 else []
    return dict(U, seg={**U["seg"], f["rec"]: [z for q in calls for z in ([q] if q is not x else y)]})


def plant(T, f):             # looks ahead: the next start after the moment, over the sorted starts scan() walks
    return min((x.start - f["t"] for x in T["seg"][f["rec"]] if x.start > f["t"]), default=-1)
