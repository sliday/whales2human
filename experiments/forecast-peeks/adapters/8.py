"""T02 opening mismatch (experiments/mismatch-risk/score.py), primary panel: the seven S01 days at 100 ms.
Moment: the second click of B's return (plan.md:23, mismatch-risk.md:20). Marks are Decimal milliseconds."""
import importlib.util
from pathlib import Path


def load(repo, data):
    p = Path(repo, "experiments/mismatch-risk/score.py")
    s = importlib.util.spec_from_file_location("mr", p); m = importlib.util.module_from_spec(s)
    import sys; sys.modules["mr"] = m; s.loader.exec_module(m)
    return dict(m=m, recs=m.read(Path(data, "S01/sperm-whale-dialogues.csv"), m.DEV, "S01/sperm-whale-dialogues.csv"))


def forecasts(T):
    m = T["m"]; out = []
    for t in m.turns(T["recs"], 100, False):
        b = next(xs for i, _, xs in T["recs"][t.rec] if i == t.lines[-1])
        out.append(dict(id=f"{t.rec}:{t.lines[-1]}", t=b[1], rec=t.rec, line=t.lines[-1]))
    return out


def inputs(T, f):
    m = T["m"]
    rows = sorted(T["recs"][f["rec"]], key=lambda r: r[2][0])          # score.py:86
    j = next((j for j, r in enumerate(rows) if r[0] == f["line"]), None)
    d = None if j is None else m.decide(rows, j, 100)
    if d is None or isinstance(d, str): return None
    gap, cue, x = d
    return dict(gap=float(gap), cue=float(cue), flag=int(m.ratio(gap, cue, 5, 4)),
                **{f"x{k}": v for k, v in enumerate(x)})


def only(T, f, keep):
    rows = [(i, r, tuple(t for t in xs if keep(i, t))) for i, r, xs in T["recs"][f["rec"]]]
    return dict(T, recs={**T["recs"], f["rec"]: [r for r in rows if r[2]]})


def cut(T, f):    # every click of the excerpt after B's second click goes, also inside codas still going on
    return only(T, f, lambda i, t: t < f["t"] or (t == f["t"] and i == f["line"]))


def back(T, f):   # B's second click goes too
    return only(T, f, lambda i, t: t < f["t"])


def plant(T, f):  # B's next gap, the thing forecast, from the same marks (score.py:112)
    b = next(xs for i, _, xs in T["recs"][f["rec"]] if i == f["line"])
    return float(b[2] - b[1]) if len(b) > 2 else float("nan")
