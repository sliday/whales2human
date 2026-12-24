"""Separate recount for order_arrow.py. Shares no code with it, standard library only.

python3 -I experiments/order_arrow_check.py PACIFIC_CSV
"""
import csv
import hashlib
import io
import random
import sys
from collections import defaultdict

WANT = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
raw = open(sys.argv[1], "rb").read()
got = hashlib.sha256(raw).hexdigest()
if got != WANT:
    sys.exit(f"refused: input SHA-256 is {got}, expected {WANT}")
print("input SHA-256 verified:", got)

days = defaultdict(list)
for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
    s = r["coda_number"]
    tail = s[len(s.rstrip("0123456789")):]
    if tail and len(r["date"]) == 10:
        days[r["loc"], r["date"]].append((int(tail), int(r["nclicks"]), r["clan_name"], r["coda_type"]))
rng = random.Random(3)
falls = lambda v: sum(b < a for a, b in zip(v, v[1:]))
kept, left = {}, 0
for d, v in sorted(days.items()):
    if len(v) < 20:
        continue
    v.sort(key=lambda x: x[0])
    n = [x[1] for x in v]
    if falls(n) < .5 * sum(falls(rng.sample(n, len(n))) for _ in range(100)) / 100:
        left += 1
    else:
        kept[d] = v
print(len(kept), "days,", left, "left out as sorted")


def signed(step):
    """clan -> pair -> day -> [A then B, B then A] for codas `step` places apart with no gap in clan or type between."""
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: [0, 0])))
    for d, v in kept.items():
        for i in range(len(v) - step):
            w = v[i:i + step + 1]
            if len({x[2] for x in w}) == 1 and w[0][2] != "#N/A" and all(x[3] != "#N/A" for x in w) and w[0][3] != w[-1][3]:
                a, b = w[0][3], w[-1][3]
                out[w[0][2]][min(a, b), max(a, b)][d][a > b] += 1
    return out


def score(counts, turned=lambda c, d: False):
    net, size = defaultdict(float), defaultdict(float)
    for clan, pairs in counts.items():
        for by_day in pairs.values():
            if len(by_day) < 2:
                continue
            D = {d: (y - x if turned(clan, d) else x - y) for d, (x, y) in by_day.items()}
            M = {d: x + y for d, (x, y) in by_day.items()}
            sd, sm = sum(D.values()), sum(M.values())
            for d in D:
                lean = (sd - D[d]) / (sm - M[d] + 4)
                net[clan] += D[d] * lean
                size[clan] += M[d] * abs(lean)
    return net, size


share = lambda ns: 50 + 50 * sum(ns[0].values()) / sum(ns[1].values())
for step in (1, 2, 5):
    c = signed(step)
    real = score(c)
    null = []
    for _ in range(300):
        coin = defaultdict(lambda: rng.random() < .5)
        null.append(share(score(c, lambda clan, d: coin[clan, d])))
    n = sum(sum(x) for p in c.values() for b in p.values() if len(b) > 1 for x in b.values())
    p = (1 + sum(x >= share(real) for x in null)) / 301
    print(f"{step} apart: {n} pairs, {share(real):.1f}% right, coin 95% {sorted(null)[7]:.1f} to {sorted(null)[292]:.1f}, p {p:.3f};",
          ", ".join(f"{k} {50 + 50 * real[0][k] / real[1][k]:.0f}" for k in sorted(real[0])))
