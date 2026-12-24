"""Independent recount (separate code, standard library only) of hear-who matching,
R1 counts, the delta choice on 090a/b (grid and fallback), the R2 held-out score at
that delta, arrival order and the verdict.

Usage: python3 -I experiments/hear_who_check.py RETAG_CSV
"""
import csv, sys, statistics as st, math
from collections import defaultdict

HEB = {"מרץ": "03", "מאי": "05"}
HELD = {("sw119a", "sw119b"), ("sw091a", "sw091b"), ("sw078a", "sw078c"), ("sw078b", "sw078c")}
DEV = ("sw090a", "sw090b")
GRID = [0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.30]  # plan, "R2"


def fnum(x):
    try:
        return float(x)
    except ValueError:
        return float("nan")


rows = []
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for line, r in enumerate(csv.DictReader(f), start=2):
        d = r["Date"]
        for k, v in HEB.items():
            d = d.replace(k, v)
        n = int(float(r["nClicks"]))
        icis = [fnum(r[f"ICI{i}"]) for i in range(1, n)] if n <= 41 else []
        ipis = [fnum(r[f"IPI{i}"]) for i in range(1, min(n, 40) + 1)]
        ipis = [x for x in ipis if x == x and 0 < x < 60000]
        rows.append(dict(line=line, tag=r["Tag"], date=d, t=float(r["TsTo"]), n=n, ici=icis,
                         rec=r["REC"], foc=fnum(r["Focal"]),
                         ipi=st.median(ipis) if len(ipis) >= 3 else None))

bytag = defaultdict(list)
for r in rows:
    bytag[r["tag"]].append(r)


def match(ta, tb):
    A, B = bytag[ta], bytag[tb]
    cand = []
    for a in A:
        if a["n"] < 3:
            continue
        for b in B:
            if b["n"] == a["n"] and all(abs(x - y) <= 0.002 for x, y in zip(a["ici"], b["ici"])):
                cand.append((a, b, a["t"] - b["t"]))
    if not cand:
        return []
    counts = defaultdict(int)
    for _, _, o in cand:
        counts[round(o)] += 1
    mode = max(counts, key=counts.get)
    near = [c for c in cand if abs(c[2] - mode) <= 5]
    med = st.median([o for _, _, o in near])
    # mutual best by closeness to median
    ba, bb = {}, {}
    for a, b, o in near:
        if a["line"] not in ba or abs(o - med) < abs(ba[a["line"]][2] - med):
            ba[a["line"]] = (a, b, o)
    for a, b, o in ba.values():
        if b["line"] not in bb or abs(o - med) < abs(bb[b["line"]][2] - med):
            bb[b["line"]] = (a, b, o)
    return list(bb.values())


pairs = {}
tags = sorted(bytag)
for i, x in enumerate(tags):
    for y in tags[i + 1:]:
        if x[:5] == y[:5] and bytag[x][0]["date"] == bytag[y][0]["date"]:
            m = match(x, y)
            if m:
                pairs[(x, y)] = m
                print(x, y, "matches", len(m))
matched = {a["line"] for m in pairs.values() for a, _, _ in m} | {b["line"] for m in pairs.values() for _, b, _ in m}
sig = {}
for t, R in bytag.items():
    v = [r["ipi"] for r in R if r["foc"] == 1 and r["line"] not in matched and r["ipi"] is not None]
    if len(v) >= 10:
        sig[t] = st.median(v)


def r2(a, b, ta, tb, delta):
    sa, sb = sig.get(ta), sig.get(tb)
    if sa is None or sb is None:
        return "U"
    def name(ipi, own, oth, me, you):
        if ipi is None:
            return None
        do, dt = abs(ipi - own), abs(ipi - oth)
        if do <= delta and do < dt: return me
        if dt <= delta and dt < do: return you
        return None
    na = name(a["ipi"], sa, sb, "A", "B"); nb = name(b["ipi"], sb, sa, "B", "A")
    if na and nb and na != nb: return "X"
    return na or nb or "U"


def arrival(calls):
    c = d = 0
    by = defaultdict(list)
    for (a, b, o, call) in calls:
        by[(a["rec"], b["rec"])].append((a["t"], o, call))
    for v in by.values():
        for t1, o1, c1 in v:
            if c1 != "A": continue
            for t2, o2, c2 in v:
                if c2 == "B" and abs(t1 - t2) <= 30:
                    if o1 < o2 - 1e-4: c += 1
                    elif o1 > o2 + 1e-4: d += 1
    return c, d


# delta: largest grid value with development contradiction rate <= 5 %, else the smallest
rates = []
for d in GRID:
    c = [r2(a, b, *DEV, d) for a, b, _ in pairs.get(DEV, [])]
    n = sum(x != "U" for x in c)
    rates.append((d, c.count("X") / n if n else float("nan")))
ok = [d for d, r in rates if r == r and r <= 0.05]
DELTA = max(ok) if ok else min(GRID)
print("dev delta grid:", ", ".join(f"{d}: {r:.3f}" for d, r in rates), "| chosen delta", DELTA)

for label, keys in [("dev", {DEV}), ("held", HELD)]:
    r1 = defaultdict(int); r2c = defaultdict(int); calls = []; dates = set()
    for k in sorted(keys):
        for a, b, o in pairs.get(k, []):
            fa, fb = a["foc"] == 1, b["foc"] == 1
            r1["X" if fa and fb else "A" if fa else "B" if fb else "U"] += 1
            c = r2(a, b, *k, DELTA)
            r2c[c] += 1
            calls.append((a, b, o, c))
            if c != "U": dates.add(a["date"])
    n = r2c["A"] + r2c["B"] + r2c["X"]; k = r2c["X"]
    z = 1.96; p = k / n if n else float("nan")
    hi = ((p + z*z/(2*n)) + z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))) / (1 + z*z/n) if n else float("nan")
    cc, dd = arrival(calls)
    exc = len({(a["rec"], b["rec"]) for a, b, o, c in calls
               if c == "A" and any(c2 == "B" and a2["rec"] == a["rec"] and b2["rec"] == b["rec"] and abs(a2["t"]-a["t"]) <= 30
                                   for a2, b2, o2, c2 in calls)})
    print(f"{label}: R1 {dict(r1)} | R2 {dict(r2c)} decided {n} contra {k} wilson_hi {hi:.3f} dates {len(dates)} "
          f"arrival {cc}/{cc+dd} excerpts {exc}")
    if label == "held":
        conc = cc / (cc + dd) if cc + dd else float("nan")
        if n and (p > 0.10 or (cc + dd >= 10 and conc <= 0.60)): v = "FAIL"
        elif n >= 30 and len(dates) >= 2 and p <= 0.05 and hi <= 0.10 and cc + dd >= 10 and exc >= 2 and conc >= 0.90: v = "PASS"
        else: v = "INCONCLUSIVE"
        print("recount verdict:", v)
