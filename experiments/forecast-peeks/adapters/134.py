"""#1224, experiments/onset-order/phrase.py, primary report on S01. Moment: A5 (Case.issue), the fifth click of series A.
Known at A5: every marked click up to and with A5, and the rows and roles of the annotators (the page forecasts annotations)."""
import contextlib, importlib.util, io, sys
from pathlib import Path


def load(repo, data):
    p = f"{repo}/experiments/onset-order"
    s = importlib.util.spec_from_file_location("ph", f"{p}/phrase.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    with contextlib.redirect_stdout(io.StringIO()):
        d = m.read(Path(data, "S01", "sperm-whale-dialogues.csv"), m.DEV)
    return dict(m=m, data=d)


def forecasts(T):
    with contextlib.redirect_stdout(io.StringIO()): x = T["m"].collect(T["data"])
    return [dict(id=f"{z.c.rec}-{z.c.a}", t=z.c.issue, rec=z.c.rec, a=z.c.a, targets=z.c.targets) for z in x]


def inputs(T, f):   # collect() drops a decision without readable returns, so go through its two parts: sample, count_rounds
    m, rows = T["m"], T["data"][f["rec"]]
    with contextlib.redirect_stdout(io.StringIO()):
        c = [c for c in m.sample({f["rec"]: rows}) if c.a == f["a"]]
    if not c: return None
    n, boundary = m.count_rounds(rows, c[0])          # phrase.py:70-72 with shift 0
    return dict(forms=c[0].forms, close=c[0].close, length=n, boundary=boundary, flag=n >= 2)


def put(T, f, rows): return dict(T, data=dict(T["data"], **{f["rec"]: rows}))


def cut(T, f):      # later rows go, and the later clicks of rows still going on
    return put(T, f, {i: (r, tuple(t for t in u if t <= f["t"])) for i, (r, u) in T["data"][f["rec"]].items() if u[0] <= f["t"]})


def back(T, f):     # the last series that began before A (that is B) is taken away
    rows = T["data"][f["rec"]]; start = rows[f["a"]][1][0]
    last = max((u[0], i) for i, (r, u) in rows.items() if u[0] < start)[1]
    return put(T, f, {i: v for i, v in rows.items() if i != last})


def plant(T, f):   # ticks from A5 to the first of the two returns, as sample() finds them; none left: infinite
    rows = T["data"][f["rec"]]
    with contextlib.redirect_stdout(io.StringIO()):
        c = [c for c in T["m"].sample({f["rec"]: rows}) if c.a == f["a"]]
    return min((rows[i][1][0] - f["t"] for x in c for i in x.targets if i), default=float("inf"))
