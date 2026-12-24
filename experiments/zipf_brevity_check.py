"""Separate recount for zipf_brevity.py. Shares no code with it, standard library only.

python3 -I experiments/zipf_brevity_check.py PACIFIC_CSV
"""
import csv
import hashlib
import io
import random
import sys
from collections import defaultdict
from statistics import mean, median

WANT = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
raw = open(sys.argv[1], "rb").read()
got = hashlib.sha256(raw).hexdigest()
if got != WANT:
    sys.exit(f"refused: input SHA-256 is {got}, expected {WANT}")
print("input SHA-256 verified:", got)

rows = []
for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
    n = int(r["nclicks"])
    if n >= 3 and r["clan_name"] != "#N/A" and r["coda_type"] != "#N/A":
        rows.append((r["clan_name"], (r["loc"], r["date"]), (n, r["coda_type"]), sum(float(r["ICI%d" % j]) for j in range(1, n))))
length = defaultdict(list)
for _, _, k, s in rows:
    length[k].append(s)
length = {k: median(v) for k, v in length.items()}
clans = sorted({r[0] for r in rows})


def used(clan, codas=5, days=2, by_day=True):
    count, seen, size = defaultdict(lambda: defaultdict(int)), defaultdict(set), defaultdict(int)
    for c, d, k, _ in rows:
        if c == clan:
            count[k][d] += 1
            seen[k].add(d)
            size[d] += 1
    out = {}
    for k in count:
        if sum(count[k].values()) >= codas and len(seen[k]) >= days:
            out[k] = sum(count[k][d] / size[d] for d in count[k]) / len(size) if by_day else sum(count[k].values())
    return out


def tau(use, x, same):
    ks, plus, minus = list(use), 0, 0
    for i, a in enumerate(ks):
        for b in ks[:i]:
            if same and a[0] != b[0]:
                continue
            s = (use[a] - use[b]) * (x[a] - x[b])
            plus += s > 0
            minus += s < 0
    return (plus - minus) / max(plus + minus, 1)


def deal(x, keys, same, rng):
    groups = defaultdict(list)
    for k in sorted(keys):
        groups[k[0] if same else 0].append(k)
    out = {}
    for g in groups.values():
        v = [x[k] for k in g]
        rng.shuffle(v)
        out.update(zip(g, v))
    return out


rng = random.Random(5)
use = {c: used(c) for c in clans}
types = {k for u in use.values() for k in u}
print(len(rows), "codas,", len(types), "types")
for name, same in (("plain", False), ("same count", True)):
    real = [tau(use[c], length, same) for c in clans]
    null = []
    for _ in range(1000):
        x = deal(length, types, same, rng)
        null.append([tau(use[c], x, same) for c in clans])
    p = (1 + sum(abs(mean(v)) >= abs(mean(real)) for v in null)) / 1001
    own = [(1 + sum(abs(v[i]) >= abs(real[i]) for v in null)) / 1001 for i in range(len(clans))]
    print(f"{name}: tau {mean(real):+.3f}, p {p:.3f};", ", ".join(f"{c} {t:+.2f} (p {q:.3f})" for c, t, q in zip(clans, real, own)))
print("other definitions, tau plain / same count")
for label, args in (("10 codas on 3 days", dict(codas=10, days=3)), ("20 codas on 5 days", dict(codas=20, days=5)), ("codas pooled over days", dict(by_day=False))):
    u = [used(c, **args) for c in clans]
    print(f"  {label}: {mean(tau(v, length, False) for v in u):+.3f} / {mean(tau(v, length, True) for v in u):+.3f}")
clicks = {k: k[0] for k in types}
print(f"  clicks in place of duration, plain: {mean(tau(use[c], clicks, False) for c in clans):+.3f}")
