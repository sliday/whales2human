"""Checks asked for in review of tempo-news, all chosen after the score. None has a vote. Needs NumPy.

python3 -I experiments/tempo-news/review.py S19A.csv
"""
import csv, importlib.util, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
path = sys.argv[1]
_, rows, _ = s.load(path)
ps, _ = s.pairs(rows)
label = {i: r["guy_coda_type"] for i, r in enumerate(csv.DictReader(open(path, newline="", encoding="utf-8-sig")), 2)}
deaf = [p for p in ps if p["arm"] == "deaf"]
rest = [p for p in ps if p["arm"] != "deaf"]


def line(name, q, **k):
    r = s.score(q, **k)
    n = [sum(p["arm"] == a for p in q) for a in ("heard", "deaf")]
    f = lambda c: f"[{c[0]:+.3f}, {c[1]:+.3f}]"
    print(f"   {name:46s} n {n[0]}/{n[1]}  heard {r['kh']:+.3f} {f(r['ch'])}  deaf {r['kd']:+.3f} {f(r['cd'])}  D {r['D']:+.3f} {f(r['cD'])}  {s.verdict(r)}")


print("1. What each whale could still hear in the deaf pairs")
ends = lambda c: [c["t"] + v for v in np.cumsum(c["g"])]
second = lambda c: c["t"] + c["g"][0]
margin = np.array([second(p["b"]) - second(p["a"]) for p in deaf])
after = np.array([p["b"]["end"] - second(p["a"]) for p in deaf])
gaps = [e > second(p["a"]) for p in deaf for e in ends(p["b"])]
starts = [c > second(p["a"]) for p in deaf for c in [p["b"]["t"]] + ends(p["b"])[:-1]]
print(f"   B calls on after A's second click in {sum(after > 0)} of {len(deaf)}, median {np.median(after):.2f} s")
print(f"   gaps of B that end after it {sum(gaps)}, that begin after it {sum(starts)}, of {len(gaps)}")
print(f"   B's second click before A's last {sum(second(p['b']) < p['a']['end'] for p in deaf)}, after A's second {sum(margin > 0)}, median margin {np.median(margin):.2f} s")

print("2. Tempo of the first gap in the deaf pairs")
apart = np.array([p["b"]["t"] - p["a"]["t"] for p in deaf])
for name, use in (("all", apart >= 0), ("margin under 0.1 s", margin < .1), ("0 < margin < 0.1 s", (margin > 0) & (margin < .1)),
                  ("starts under 0.1 s apart", apart < .1), ("starts 0.02 to 0.1 s apart", (apart >= .02) & (apart < .1)),
                  ("starts 0.1 s or more apart", apart >= .1)):
    q = [p for p, u in zip(deaf, use) if u]
    r = s.score(rest + q, z="z1")
    print(f"   {name:28s} {len(q):3d}  share {r['kd']:+.3f} [{r['cd'][0]:+.3f}, {r['cd'][1]:+.3f}]  median margin {np.median(margin[use]):.2f} s")
near = (apart < .1).astype(float)
H = np.array([[1, p["b"]["prev"]["z1"], p["a"]["prev"]["z1"]] for p in deaf])
X = np.column_stack([H, H * near[:, None], [p["a"]["z1"] for p in deaf]])
print(f"   one share, own level and history for each delay group {np.linalg.lstsq(X, np.array([p['b']['z1'] for p in deaf]), rcond=None)[0][-1]:+.3f}")

print("3. How a kind is drawn")
five = (5, (False,) * 4)
q = [r for r in rows if r["kind"] == five]
for name, test in (("1+1+3", lambda v: v == "1+1+3"), ("5R", lambda v: v.startswith("5R"))):
    g = [r["x"] for r in q if test(label[r["line"]])]
    print(f"   5 clicks, no long gap, labelled {name}: {len(g)}, mean ln gap {np.mean(g):.2f}")


def redraw(key, least=1):
    _, new, _ = s.load(path)
    groups = defaultdict(list)
    for r in new:
        groups[key(r)].append(r)
    keep = []
    for v in groups.values():
        if len(v) >= least:
            m = sum(r["x"] for r in v) / len(v)
            for r in v:
                r["z"] = r["x"] - m
            keep += v
    return s.pairs(sorted(keep, key=lambda r: (r["tag"], r["rec"], r["t"], r["line"])))[0]


name5 = lambda r: label[r["line"]] if label[r["line"]] == "1+1+3" else "5R" if label[r["line"]].startswith("5R") else "other"
shape = lambda r: (r["g"][0] + r["g"][1]) / (r["g"][2] + r["g"][3])
line("as planned", ps)
for cut in (1.1, 1.3, 1.5):
    line(f"by shape: first two gaps over {cut} x last two", redraw(lambda r: (r["kind"], r["kind"] == five and shape(r) > cut)))
line("by label: 1+1+3, 5R, other", redraw(lambda r: (r["kind"], name5(r) if r["kind"] == five else "")))
line("by label: 1+1+3, 5R1, 5R2, 5R3, other", redraw(lambda r: (r["kind"], label[r["line"]] if r["kind"] == five else "")))
line("no kinds, each label its own centre", redraw(lambda r: label[r["line"]]))

print("4. Near copies in the deaf arm")
near = lambda p, tol: s.close(p["a"]["g"], p["b"]["g"], tol)
for tol in (.010, .015, .020):
    line(f"without gaps all within {1000 * tol:.0f} ms ({sum(near(p, tol) for p in deaf)} pairs)", [p for p in ps if p["arm"] != "deaf" or not near(p, tol)])
line("copy rule at 15 ms in every arm", s.pairs(rows, .015)[0])
zero = [p for p in deaf if p["b"]["t"] == p["a"]["t"]]
print(f"   start at the same time under two labels {len(zero)}, {len({frozenset((p['a']['line'], p['b']['line'])) for p in zero})} couples of codas, each counted in both directions: rows",
      [(p["a"]["line"], p["b"]["line"]) for p in zero], "largest gap difference, ms", [round(1000 * max(abs(x - y) for x, y in zip(p["a"]["g"], p["b"]["g"]))) if len(p["a"]["g"]) == len(p["b"]["g"]) else "counts differ" for p in zero])
line("without them", [p for p in ps if p not in zero])

print("5. Weight of the dates in the deaf arm")
count = defaultdict(int)
for p in deaf:
    count[p["date"]] += 1
big = {d for d, n in count.items() if n >= 5}
q = [p for p in ps if p["date"] in big]
line(f"equal weight, {len(big)} dates with 5 or more", q, equal=True)
line("the same dates, pairs weighted equally", q)
dates = sorted(count)
X = np.array([[p["a"]["z"], p["b"]["prev"]["z"], p["a"]["prev"]["z"]] + [p["date"] == d for d in dates] for p in deaf], float)
print(f"   own level for each date: deaf {np.linalg.lstsq(X, np.array([p['b']['z'] for p in deaf]), rcond=None)[0][0]:+.3f}")
for d in sorted(big):
    print(f"   {d} alone: deaf {s.slope(s.moments([p for p in deaf if p['date'] == d]), [d]):+.2f} on {count[d]}")

print("6. When two cues start together, take the earlier row instead of the later")
src = Path(__file__).with_name("score.py").read_text()
old = 'key=lambda q: (q["t"], q["line"]))\n            if b["t"]'
assert src.count(old) == 1
alt = {"__name__": "alt"}
exec(compile(src.replace(old, 'key=lambda q: (q["t"], -q["line"]))\n            if b["t"]'), "alt", "exec"), alt)
other = alt["pairs"](s.load(path)[1])[0]
print("   pairs", {a: sum(p["arm"] == a for p in other) for a in ("heard", "partly", "deaf")})
line("other cue", other)
line("other cue, heard within 2 s", [p for p in other if p["arm"] != "heard" or p["b"]["t"] <= p["a"]["end"] + 2])
