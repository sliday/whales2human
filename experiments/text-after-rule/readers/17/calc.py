"""T02 motion before a call and a complete second annotation. Usage: python calc.py DATA_FOLDER"""
import csv, sys, os, math, json
from collections import defaultdict, Counter
from itertools import combinations
import numpy as np, scipy.io as sio

DATA = sys.argv[1]; EPS = 1e-9
PAIRS = {"2014-04-29": ("sw119a", "sw119b"), "2015-03-19": ("sw078b", "sw078c"), "2015-03-31": ("sw090a", "sw090b"), "2015-04-01": ("sw091a", "sw091b")}
SKIPS = {"sw091a": [6432.3], "sw078c": [16346.3]}
TAGS = [t for p in PAIRS.values() for t in p]

# ---------- annotations
rows = defaultdict(list)
for i, r in enumerate(csv.DictReader(open(os.path.join(DATA, "S19A", "retag.csv"), encoding="utf-8-sig"))):
    if r["Tag"] not in TAGS: continue
    n = int(float(r["nClicks"])); g = np.array([float(r[f"ICI{j}"] or 0) for j in range(1, 41)])[:n - 1]
    rows[r["Tag"]].append(dict(line=i + 2, t=float(r["TsTo"]), n=n, g=g, rec=r["REC"], wearer=r["Focal"].startswith("1"),
                               full=5 <= n <= 40 and len(g) == n - 1 and bool((g > 0).all())))
for t in rows: rows[t].sort(key=lambda r: (r["t"], r["line"]))
def same(a, b): return b["full"] and a["n"] == b["n"] and bool((np.abs(a["g"] - b["g"]) <= .002 + EPS).all())

# ---------- motion
motion = {}
for t in TAGS:
    m = sio.loadmat(os.path.join(DATA, "S06", f"sw{'14' if t.startswith('sw119') else '15'}_{t[2:]}prh10.mat"))
    assert float(m["fs"].squeeze()) == 10
    A = np.asarray(m["A"], float); p = np.asarray(m["p"], float).squeeze()
    bad = ~(np.isfinite(A).all(1) & np.isfinite(p))
    for s in SKIPS.get(t, []): bad[int(round(s * 10))] = True
    motion[t] = (A, np.r_[0, np.cumsum(bad)], int(np.where(p > 5)[0][-1]))
def first(t): return math.ceil(round(10 * t, 6))
def motion_ok(tag, t):
    A, cb, stop = motion[tag]; lo, hi = first(t) - 73 - 300, first(t) - 2 + 300
    return lo >= 0 and hi <= min(stop, len(A) - 1) and cb[hi + 1] - cb[lo] == 0
def activity(tag, t, start=-22):
    d = np.diff(motion[tag][0][first(t) + start: first(t) + start + 20], axis=0)
    return float(np.sqrt((d ** 2).sum(1).mean()))

# ---------- queries for one direction
def queries(date, a, b, flow):
    out, B = [], [r for r in rows[b] if r["full"]]; F = [r for r in rows[a] if r["full"]]
    partner = {r["line"]: [q for q in B if same(r, q)] for r in F}
    for x in F:
        role = "wearer" if x["wearer"] else "external"; step = lambda s: flow.update([(role, s)])
        step("0 complete 5-40 clicks")
        prev = [r for r in F if 1 - EPS <= x["t"] - r["t"] <= 60 + EPS]; nxt = [r for r in F if 1 - EPS <= r["t"] - x["t"] <= 60 + EPS]
        if not prev or not nxt: continue
        step("1 anchors on both sides")
        u = min(prev, key=lambda r: (x["t"] - r["t"], r["line"])); v = min(nxt, key=lambda r: (r["t"] - x["t"], r["line"]))
        if not u["rec"] == x["rec"] == v["rec"]: continue
        step("2 same REC on A")
        if len(partner[u["line"]]) != 1 or len(partner[v["line"]]) != 1: continue
        step("3 one partner per anchor")
        U, V = partner[u["line"]][0], partner[v["line"]][0]
        if U["rec"] != V["rec"] or not U["t"] < V["t"]: continue
        step("4 same REC and order on B")
        o1, o2 = U["t"] - u["t"], V["t"] - v["t"]
        if abs(o1 - o2) > .1 + EPS: continue
        step("5 offsets within 100 ms")
        tb = x["t"] + (o1 + o2) / 2
        if min(abs(U["t"] - tb), abs(V["t"] - tb)) <= .1 + EPS: continue
        step("6 anchors outside window")
        if not motion_ok(b, tb): continue
        step("7 motion on B")
        if not motion_ok(a, x["t"]): continue
        step("8 motion on A (query)")
        near = lambda c: [q for q in rows[b] if q["rec"] == U["rec"] and abs(q["t"] - c) <= .1 + EPS]
        full = [q for q in near(tb) if same(x, q)]
        out.append(dict(date=date, line=x["line"], role=role, stratum=(date, x["rec"], U["rec"], role, x["n"]), t=x["t"], tb=tb,
                        hit=bool(full), any=bool(near(tb)), ext=any(not q["wearer"] for q in full),
                        m5=any(same(x, q) for q in near(tb - 5)), p5=any(same(x, q) for q in near(tb + 5)),
                        mB=activity(b, tb), mA=activity(a, x["t"])))
    return out

def contrast(Q, metric="mB", end="hit"):
    st, pairs, used = defaultdict(list), Counter(), defaultdict(set); raw = Counter()
    groups = defaultdict(list)
    for q in Q: groups[q["stratum"]].append(q)
    for s, qs in groups.items():
        for x, y in combinations(qs, 2):
            if abs(x["t"] - y["t"]) < 2 - EPS or abs(x["tb"] - y["tb"]) < 2 - EPS: continue
            lo, hi = (x, y) if x[metric] < y[metric] else (y, x)
            if lo[metric] == hi[metric] or hi[metric] < 1.5 * lo[metric]: continue
            st[s].append(int(lo[end]) - int(hi[end])); pairs[s[0]] += 1; used[s[0]] |= {x["line"], y["line"]}
            raw[f"quiet {int(lo[end])} moving {int(hi[end])}"] += 1
    day = defaultdict(list)
    for s, v in st.items(): day[s[0]].append(float(np.mean(v)))
    D = {d: float(np.mean(v)) for d, v in sorted(day.items())}
    mean = float(np.mean(list(D.values()))) if D else None
    loo = {d: float(np.mean([v for e, v in D.items() if e != d])) for d in D} if len(D) > 1 else {}
    nq = {d: len(used[d]) for d in D}
    support = sum(v >= 5 for v in nq.values()) >= 3 and sum(nq.values()) >= 30
    ok = support and mean >= .10 and min(loo.values()) >= .10 and sum(v > 0 for v in D.values()) >= 3
    return dict(mean=mean, by_date=D, leave_one_out=loo, contributing_queries=nq, contributing_total=sum(nq.values()), pairs=dict(pairs),
                strata={d: len(v) for d, v in sorted(day.items())}, pair_outcomes=dict(raw), support=support,
                verdict="supported" if ok else "retired" if support else "insufficient support")

out = {}
for name, flip in (("forward", False), ("reverse", True)):
    flow, Q, perday = Counter(), [], {}
    for date, (a, b) in PAIRS.items():
        f = Counter(); Q += queries(date, *((b, a) if flip else (a, b)), f); flow.update(f)
        perday[date] = {s: k for (r, s), k in sorted(f.items()) if r == "external"}
    E = [q for q in Q if q["role"] == "external"]; W = [q for q in Q if q["role"] == "wearer"]
    tally = lambda S: {k: sum(q[k] for q in S) for k in ("hit", "any", "ext", "m5", "p5")} | {"queries": len(S)}
    out[name] = dict(flow={f"{r}: {s}": k for (r, s), k in sorted(flow.items())}, external_flow_by_date=perday,
                     queries_by_date=dict(Counter(q["date"] for q in E)), hits_by_date={d: sum(q["hit"] for q in E if q["date"] == d) for d in PAIRS},
                     external=tally(E), wearer=tally(W), primary=contrast(E),
                     by_A_motion=contrast(E, "mA"), any_start=contrast(E, end="any"), external_hit=contrast(E, end="ext"),
                     wearer_calls=contrast(W), all_roles=contrast(Q))
print(json.dumps(out, indent=1, default=float))
