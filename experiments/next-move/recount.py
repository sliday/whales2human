"""A second count of the coda result that shares no code with next_move.py: no model, only rests and codas.

recount.py S06 retag.csv
For every rest between two dives below 200 m with a tagged companion on record: how long before leaving was the last listed coda?
Chance: the rest's codas move round inside the rest.
"""
import csv, random, sys
from scipy.io import loadmat

T0 = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_090a": 0,
      "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}


def clock(tag, s):
    return s + T0[tag] + (11.23 if tag == "sw15_091a" and s > 6432 else 0)


rests, span = [], {}
for tag in T0:
    m = loadmat(f"{sys.argv[1]}/{tag}prh{13 if tag == 'sw16_133b' else 10}.mat", variable_names=["p", "fs"])
    fs, p = float(m["fs"].ravel()[0]), m["p"].ravel()
    n = int((len(p) - 1) / fs)
    if tag == "sw15_078c": n = min(n, 16346)
    z = [float(p[round(i * fs)]) for i in range(n)]
    span[tag] = clock(tag, 0), clock(tag, n)
    dives, a = [], None
    for i, d in enumerate(z):
        if d >= 10 and a is None: a = i
        if d < 10 and a is not None:
            if a > 60 and max(z[a:i]) >= 200: dives.append((a, i))
            a = None
    rests += [(tag, clock(tag, e), clock(tag, s)) for (_, e), (s, _) in zip(dives, dives[1:]) if s - e > 60]
coda = {}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    for tag in T0:
        if r["Tag"] == "sw" + tag[5:] and not (tag == "sw15_078c" and float(r["TsTo"]) >= 16346):
            coda.setdefault(tag[:8], []).append(clock(tag, float(r["TsTo"])))
R = [(a, b, [c for c in coda[t[:8]] if a <= c < b]) for t, a, b in rests if any(o != t and o[:8] == t[:8] and span[o][0] <= b - 60 and span[o][1] >= b for o in T0)]
print(f"{len(R)} rests, {sum(bool(c) for *_, c in R)} with a listed coda, {sum(len(c) for *_, c in R)} codas in them")
random.seed(3)
for w in (60, 120, 300):
    use = [(a, b, c) for a, b, c in R if c and b - a > w + 60]
    seen = sum(any(x >= b - w for x in c) for a, b, c in use)
    draws = []
    for _ in range(4999):
        k = 0
        for a, b, c in use:
            u = random.uniform(0, b - a)
            k += any((x - a + u) % (b - a) >= b - a - w for x in c)
        draws.append(k)
    print(f"a coda in the last {w} s before leaving: {seen} of {len(use)} rests with codas, by chance {sum(draws) / 4999:.1f}, p {(1 + sum(k <= seen for k in draws)) / 5000:.4f}")
