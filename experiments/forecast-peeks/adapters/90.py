"""90 dominica_order_gap.py. Moment: B4, the fourth marked click of B. Predicted: does the row reach seven.
The program's get() is called on one date with the recorder choice held fixed (the page calls that choice retrospective)."""
import csv, importlib.util, sys
from collections import Counter
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("dog", f"{repo}/experiments/dominica_order_gap.py"); m = importlib.util.module_from_spec(s); sys.modules["dog"] = m; s.loader.exec_module(m)
    p = Path(data) / "S01/sperm-whale-dialogues.csv"
    assert m.hashlib.sha256(p.read_bytes()).hexdigest() == m.SHA
    with p.open(newline="") as f: r = csv.reader(f); next(r); raw = dict(enumerate(r, 2))
    views = {}
    for day in set(m.calendar.values()):   # lines 155-159
        freq = Counter(x[0][:6] for x in raw.values() if m.calendar[x[0][2:5]] == day)
        views[day] = min(freq, key=lambda v: (-freq[v], v))
    return dict(m=m, raw=raw, views=views)


def windows(T, day):
    m = T["m"]; marks = []
    for n, row in T["raw"].items():
        if m.calendar[row[0][2:5]] != day: continue
        gaps = tuple(m.tick(v) for v in row[3:3 + min(3, int(row[1]) - 1)])       # line 153
        marks.append(m.Mark(n, row[0], int(row[-2]), m.tick(row[-1]), gaps))       # line 154
    return m.get(day, marks, T["views"][day], {})


def forecasts(T):
    m = T["m"]; out = []
    for day in sorted(T["views"]):
        for r in windows(T, day):
            b = T["raw"][r["target"]]
            out.append(dict(id=r["target"], day=day, tag=b[0][:6], a=r["src"], t=m.tick(b[-1]) + sum(m.tick(v) for v in b[3:6])))
    return out


def inputs(T, f):
    hit = [r for r in windows(T, f["day"]) if r["target"] == f["id"]]
    if not hit: return None
    r = hit[0]; names = ["b1", "b2", "b3", "lag", "has_prior", "prior_age", "p1", "p2", "p3"]
    out = dict(zip(names, r["base"])); out.update(zip(("a1", "a2", "a3"), r["ga"])); out.update(zip(("s1", "s2", "s3"), sorted(r["ga"])))
    out.update(donor=r["donor"], roles=f"{r['role_a']},{r['role_b']}", src=r["src"], prior=r["history"]); return out


def cut(T, f):   # on the forecast's own tag every mark after B4 goes, also inside a coda that is still going on
    m = T["m"]; raw = {}
    for n, row in T["raw"].items():
        if row[0][:6] != f["tag"]: raw[n] = row; continue
        t = m.tick(row[-1])
        if t > f["t"]: continue
        k = 1
        for v in row[3:2 + int(row[1])]:
            t += m.tick(v)
            if t > f["t"]: break
            k += 1
        raw[n] = [row[0], str(k), "", *row[3:2 + k], *["0"] * (28 - (k - 1)), *row[-2:]]
    return dict(T, raw=raw)


def back(T, f):   # the preceding coda A as well
    U = cut(T, f); U["raw"] = {n: r for n, r in U["raw"].items() if n != f["a"]}; return U


def plant(T, f):   # seconds from B4 to the next mark on the tag, among the first four marks of each row as the program reads them
    m = T["m"]; after = []
    for n, row in T["raw"].items():
        if row[0][:6] != f["tag"]: continue
        k = m.Mark(n, row[0], int(row[-2]), m.tick(row[-1]), tuple(m.tick(v) for v in row[3:3 + min(3, int(row[1]) - 1)]))
        after += [t for t in m.accumulate(k.gaps, initial=k.t) if t > f["t"]]
    return (min(after) - f["t"]) / m.U if after else float("nan")
