"""The planned numbers again from the published tables, without crowd.py or pace.py: plain loops and least squares. python3 recount.py"""
import csv
import gzip
import math
import random
import statistics as st
from collections import defaultdict
from datetime import datetime, timezone


def fit(rows, reps, width):
    """rows: recorder, day, log interval, others. Slope per doubling with a mean for each recorder"""
    by = defaultdict(list)
    for u, d, y, n in rows:
        by[u].append((d, math.log2(1 + n), y))
    days = defaultdict(lambda: [0.0, 0.0])
    for u, v in by.items():
        mx, my = st.fmean(x for _, x, _ in v), st.fmean(y for _, _, y in v)
        for d, x, y in v:
            days[d][0] += (x - mx) * (y - my)
            days[d][1] += (x - mx) ** 2
    q = list(days.values())
    s = lambda z: 100 * (math.exp(sum(a for a, _ in z) / sum(b for _, b in z)) - 1)
    random.seed(1)
    b = sorted(s(random.choices(q, k=len(q))) for _ in range(reps))
    e = (100 - width) / 200
    return f"{s(q):+.1f}% ({b[int(e * reps)]:+.1f} to {b[int((1 - e) * reps) - 1]:+.1f}), {len(rows)} whales, {len(q)} days"


W = []
for site in ("rest2018", "canyon2019", "slope2019"):
    p = defaultdict(list)
    for r in csv.DictReader(gzip.open(f"../gulf-pace/minutes-{site}.csv.gz", "rt")):
        if float(r["interval"]) > 0.2:
            p[r["whale"]].append(math.log(float(r["interval"])))
    S = [(float(r["first"]), float(r["last"]), st.median(p[r["whale"]])) for r in csv.DictReader(open(f"../gulf-pace/whales-{site}.csv")) if len(p[r["whale"]]) >= 8]
    for i, (a, b, y) in enumerate(S):
        n = sum(1 for j, (c, d, _) in enumerate(S) if j != i and c < b + 1800 and d > a - 1800)
        now = sum(1 for j, (c, d, _) in enumerate(S) if j != i and c < b and d > a)
        W.append((site, datetime.fromtimestamp(a, timezone.utc).strftime("%Y%m%d"), y, n, now))
print("Gulf of Mexico, new hours    ", fit([w[:4] for w in W], 4000, 95))
print("nobody else at the same time ", fit([w[:4] for w in W if not w[4]], 4000, 95))
R = list(csv.DictReader(gzip.open("atlantic.csv.gz", "rt")))
c = defaultdict(int)
for r in R:
    c[r["recorder"], r["recording"]] += 1
for g in dict.fromkeys(r["region"] for r in R):
    print(f"{g:29s}", fit([(r["recorder"], r["recorder"] + r["day"], math.log(float(r["interval"])), c[r["recorder"], r["recording"]] - 1) for r in R if r["region"] == g], 4000, 98.33))
