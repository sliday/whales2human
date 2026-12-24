"""The three numbers of pace.py from the tables, by a program that shares no code with it.    python3 recount.py DATA SITE [SITE ...]"""
import csv
import gzip
import math
import statistics as st
import sys
import time

data, sites = sys.argv[1], sys.argv[2:]
whales, series, pairs = {}, {}, []
for s in sites:
    for q in csv.DictReader(gzip.open(f"{data}/minutes-{s}.csv.gz", "rt")):
        if float(q["interval"]) > 0.2:
            series.setdefault((s, q["whale"]), []).append((float(q["time"]), math.log(float(q["interval"]))))
    for q in csv.DictReader(open(f"{data}/whales-{s}.csv")):
        if len(series.get((s, q["whale"]), [])) >= 8:
            whales[s, q["whale"]] = float(q["first"]), float(q["last"]), time.strftime("%Y%m%d", time.gmtime(float(q["first"])))
    for q in csv.DictReader(open(f"{data}/pairs-{s}.csv")):
        a, b = (s, q["whale"]), (s, q["other"])
        if float(q["seconds"]) >= 300 and float(q["apart"]) >= 0.04 and float(q["repeats"]) <= 0.2 and (q["twin"] == "nan" or float(q["twin"]) <= 0.25) and a in whales and b in whales:
            pairs.append((a, b))
middle = {w: st.median(v for _, v in series[w]) for w in whales}
usual = {s: st.mean(m for w, m in middle.items() if w[0] == s) for s in sites if any(w[0] == s for w in whales)}
dev = {w: m - usual[w[0]] for w, m in middle.items()}
sd = st.pstdev(dev.values())
mean = lambda w, a, b, n: (lambda v: st.mean(v) if len(v) >= n else None)([x for t, x in series[w] if a <= t < b])


def alike(L):
    n = {}
    for a, b, *_ in L:
        n[a], n[b] = n.get(a, 0) + 1, n.get(b, 0) + 1
    w = [1 / math.sqrt(n[a] * n[b]) for a, b, *_ in L]
    return sum(k * x * y for k, (_, _, x, y) in zip(w, L)) / sum(k * (x * x + y * y) / 2 for k, (_, _, x, y) in zip(w, L)), len(L)


print("A  %+.3f, %d pairs" % alike([(a, b, dev[a], dev[b]) for a, b in pairs]))
L = []
for a, b in pairs:
    T = max(whales[a][0], whales[b][0]) + 300
    while T <= min(whales[a][1], whales[b][1]) - 300:
        v = [mean(w, T + o, T + o + 300, 5) for w in (a, b) for o in (0, -300)]
        if None not in v:
            L.append((a, b, v[0] - v[1], v[2] - v[3]))
        T += 300
print("B  %+.3f, %d steps" % alike(L))
rows, mates = [], {}
for a, b in pairs:
    mates.setdefault(a, []).append(b), mates.setdefault(b, []).append(a)
for a in mates:
    T = whales[a][0] + 240
    while T <= whales[a][1] - 900:
        o = [v for v in (mean(b, T - 240, T, 5) for b in mates[a]) if v is not None]
        v = mean(a, T - 240, T, 5), mean(a, -1, T, 5), mean(a, T + 780, T + 1020, 4)
        if o and None not in v:
            z = [(x - usual[a[0]]) / sd for x in (*v, st.mean(o))]
            rows.append((a, [1, z[0], z[1], (T - whales[a][0]) / 1800, z[3]], z[2]))
        T += 120
c = {}
for a, *_ in rows:
    c[a] = c.get(a, 0) + 1
M = [[sum(x[i] * x[j] / c[a] for a, x, _ in rows) for j in range(5)] + [sum(x[i] * y / c[a] for a, x, y in rows)] for i in range(5)]
for i in range(5):                                        # Gauss
    k = max(range(i, 5), key=lambda r: abs(M[r][i]))
    M[i], M[k] = M[k], M[i]
    M[i] = [v / M[i][i] for v in M[i]]
    for r in range(5):
        if r != i:
            M[r] = [u - M[r][i] * v for u, v in zip(M[r], M[i])]
print("C  %+.3f, %d moments" % (M[4][5], len(rows)))
