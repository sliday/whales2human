"""Second count, standard library only, shares no code with day_talk.py. recount.py CODAS.csv STATES.csv"""
import csv
import hashlib
import math
import random
import statistics as st
import sys

GROUPS = {"0215": 1, "0216": 1, "0217": 2, "0220": 2, "0221": 2, "0222": 2, "0223": 2, "0322": 3, "0323": 3, "0324": 3, "0408": 4, "0409": 4,
          "0410": 4, "0411": 4, "0412": 4, "0429": 5, "0430": 5, "0501": 5, "0502": 5, "0503": 5, "0504": 5}
FOLLOW = {"0217": "0218", "0220": "0221", "0221": "0222", "0222": "0223", "0322": "0323", "0323": "0324", "0408": "0409", "0409": "0410",
          "0410": "0411", "0411": "0412", "0429": "0430", "0430": "0501", "0501": "0502", "0502": "0503", "0503": "0504"}

PINNED = ("7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
          "1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18")
for path, want in zip(sys.argv[1:3], PINNED):
    have = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if have != want:
        sys.exit(f"another version of {path}: {have}")
    print("input checked", have)

codas, seen = {}, {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    g = [float(v) for k, v in r.items() if k.startswith("ICI") and v]
    codas.setdefault(r["date"][4:], []).append((math.log(len(g) + 1), st.pstdev(g) / st.fmean(g) if len(g) > 1 else None,
                                                None if r["autovbycoda"] == "?" else int(r["autovbycoda"] == "i")))
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    if r["Behaviour.state"] != "NA":
        seen.setdefault(r["Date"][5:].replace("-", ""), []).append("Soc" in r["Behaviour.state"])
form = {d: [st.fmean(x[k] for x in v if x[k] is not None) for k in range(3)] for d, v in codas.items()}
share = {d: st.fmean(v) for d, v in seen.items()}


def inside(days, value):
    m = {g: st.fmean(value(d) for d in days if GROUPS[d] == g) for g in {GROUPS[d] for d in days}}
    return [value(d) - m[GROUPS[d]] for d in days]


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def score(days, X, y, n=9999):
    cor = lambda x, v: dot(x, v) / math.sqrt(dot(x, x) * dot(v, v))
    real = [cor(x, y) for x in X]
    top, more, rng = max(map(abs, real)), 0, random.Random(7)
    places = [[i for i, d in enumerate(days) if GROUPS[d] == g] for g in {GROUPS[d] for d in days}]
    for _ in range(n):
        v = y[:]
        for p in places:
            q = p[:]
            rng.shuffle(q)
            for i, j in zip(p, q):
                v[i] = y[j]
        more += max(abs(cor(x, v)) for x in X) >= top - 1e-12
    print(len(days), "days, r", " ".join(f"{r:+.2f}" for r in real), f"p {(1 + more) / (n + 1):.3f}")


days = sorted(GROUPS)
score(days, [inside(days, lambda d: form[d][k]) for k in range(3)], inside(days, share.get))
days = sorted(FOLLOW)
now, then = inside(days, share.get), inside(days, lambda d: share[FOLLOW[d]])
clear = lambda x: [a - dot(x, now) / dot(now, now) * b for a, b in zip(x, now)]
score(days, [clear(inside(days, lambda d: form[d][k])) for k in range(3)], clear(then))
