"""173 complementary/run.py, prediction 3 on S01 (the primary panel). Row: a series of A; moment: its third click.
xlrd is replaced by an empty module: it is only used for the May sheets, which are another panel."""
import contextlib, importlib.util, io, math, sys, types
from pathlib import Path


def load(repo, data):
    sys.modules.setdefault("xlrd", types.ModuleType("xlrd"))
    s = importlib.util.spec_from_file_location("cr", f"{repo}/experiments/complementary/run.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    with contextlib.redirect_stdout(io.StringIO()): d = m.read(Path(data, "dialogues.csv"), m.DEV)
    return dict(m=m, data=dict(d))


def quiet(T, recs):
    with contextlib.redirect_stdout(io.StringIO()): return T["m"].forecasts({r: T["data"][r] for r in recs})


def forecasts(T):
    return [dict(id=f"{r[0][0]}#{r[0][6]}", rec=r[0][0], i=r[0][6], t=T["data"][r[0][0]][r[0][6]][1][2]) for r in quiet(T, T["data"])]


NAMES = "gap1 gap2 own_period prev_count prev_span own_starts other_starts b_age".split()


def inputs(T, f):   # base and period are what design() of the program turns into its columns
    got = [r for r in quiet(T, [f["rec"]]) if r[0][6] == f["i"]]
    if not got: return None
    x = T["m"].design(got)[1][0]
    return dict(zip(NAMES + ["b_period", "sin", "cos"], map(float, x)))


def cut(T, f):      # every mark after the third click is gone, a series that has not started by then too
    rows = {i: (a, tuple(x for x in xs if x <= f["t"])) for i, (a, xs) in T["data"][f["rec"]].items() if xs[0] <= f["t"]}
    return dict(T, data=dict(T["data"], **{f["rec"]: rows}))


def jolt(T, f):     # another future: this series goes on for 3 s, every other voice starts 0.1 s after t, A returns after 6 s
    c = cut(T, f); rows = c["data"][f["rec"]]; S = T["m"].SEC; t = f["t"]; a, xs = rows[f["i"]]
    rows[f["i"]] = a, xs + (t + 2 * S, t + 3 * S)
    for k, b in enumerate(sorted({b for b, _ in rows.values()} - {a})): rows[10**6 + k] = b, tuple(t + S // 10 + k + j * S // 5 for j in range(4))
    rows[10**7] = a, (t + 6 * S, t + 6 * S + S // 5, t + 7 * S)
    return c


def back(T, f):     # also without the latest series of another voice that had started
    c = jolt(T, f); rows = c["data"][f["rec"]]; a = rows[f["i"]][0]
    last = max((xs[0], i) for i, (b, xs) in rows.items() if b != a and xs[0] <= f["t"])[1]; del rows[last]
    return c


def plant(T, f):    # looks ahead on purpose: seconds to A's next start after the third click, as the program reads its outcome (line 172)
    rows = T["data"][f["rec"]]; a = rows[f["i"]][0]
    return min(((xs[0] - f["t"]) / T["m"].SEC for b, xs in rows.values() if b == a and xs[0] > f["t"]), default=math.inf)
