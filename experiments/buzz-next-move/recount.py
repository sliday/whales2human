"""Second count in plain loops, sharing no code with next_move.py. Full logistic fits instead of one step.
python -I recount.py Supplementary_data.Rdata"""
import hashlib
import math
import random
import sys
import warnings

import rdata

warnings.filterwarnings("ignore")
have = hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest()
if have != "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8":
    sys.exit(f"another version of {sys.argv[1]}: {have}")
print("input checked", have)
d = rdata.read_rda(sys.argv[1])
m = d["mtab"]
rec = {}
for t, w, s, b, ok in zip(m["datetime"], m["ind"], m["state"], m["BUZZ_pres"], d["fitBool_baseline"]):
    rec.setdefault(str(w)[5:], {}).setdefault(int(t // 60), (str(s), float(b), bool(ok)))
PAIRS = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("255b", "255d"), ("255c", "255d"), ("259a", "259b")]
NAMES = ["Surface", "Descent", "LRS", "Ascent"]


def count(w, t):
    v = [rec[w].get(t - i) for i in range(5)]
    return None if None in v or any(x[1] != x[1] for x in v) else sum(x[1] for x in v)


def spent(w, t):
    k = 0
    while t - k - 1 in rec[w] and rec[w][t - k - 1][0] == rec[w][t][0]:
        k += 1
    return k


listener, sender = {s: [] for s in NAMES}, {}
for q, (a, b) in enumerate(PAIRS):
    lo, hi = max(min(rec[a]), min(rec[b])), min(max(rec[a]), max(rec[b]))
    for w, o in ((a, b), (b, a)):
        sender[q, o] = [(count(o, t), o in rec and t in rec[o] and rec[o][t][0] == "LRS",
                         t in rec[o] and rec[o][t][2]) for t in range(lo, hi + 1)]
        for t in range(lo, hi):
            now, nxt = rec[w].get(t), rec[w].get(t + 1)
            if now and nxt and now[2] and nxt[2] and now[0] in NAMES and count(w, t) is not None:
                listener[now[0]].append((q, o, t - lo, [1.0, math.log1p(spent(w, t)), count(w, t)], nxt[0] != now[0]))


def solve(A, b):
    n = len(b)
    A = [r[:] + [v] for r, v in zip(A, b)]
    for i in range(n):
        j = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[j] = A[j], A[i]
        for r in range(n):
            if r != i:
                f = A[r][i] / A[i][i]
                A[r] = [x - f * y for x, y in zip(A[r], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


def slope(rows):
    n = len(rows[0][0])
    w = [0.0] * n
    for _ in range(12):
        G, H = [-.01 * v for v in w], [[.01 * (i == j) for j in range(n)] for i in range(n)]  # a hair of ridge
        for x, y in rows:
            p = 1 / (1 + math.exp(-max(-30, min(30, sum(a * b for a, b in zip(w, x))))))
            for i in range(n):
                G[i] += x[i] * (y - p)
                for j in range(n):
                    H[i][j] += p * (1 - p) * x[i] * x[j]
        w = [a + b for a, b in zip(w, solve(H, G))]
    var = solve(H, [0.0] * (n - 1) + [1.0])[-1]
    return w[-1], w[-1] / math.sqrt(var)


def score(shift):
    out = []
    for s in NAMES:
        rows = []
        for q, o, i, own, y in listener[s]:
            S = sender[q, o]
            c, deep, ok = S[(i + shift[q]) % len(S)]
            if ok and c is not None:
                rows.append((own + [float(deep), c], y))
        out.append(slope(rows))
    return out


size = [len(sender[q, p[0]]) for q, p in enumerate(PAIRS)]
seen = score([0] * 6)
random.seed(3)
tot = sum(z * z for _, z in seen)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 199
hit = sum(sum(z * z for _, z in score([random.randrange(20, n - 20) for n in size])) >= tot for _ in range(N))
print("minutes", [len(listener[s]) for s in NAMES], "moves", [sum(r[4] for r in listener[s]) for s in NAMES])
print("odds, chance not taken out:", " ".join(f"{math.exp(b):.2f}" for b, _ in seen), f"  statistic {tot:.2f}, p {(1 + hit) / (N + 1):.3f} from {N} slides")
