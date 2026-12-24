"""The dynamic program against two other ways of counting. usage: controls_prove.py OUTPUT_FOLDER"""
import os, sys, json, math, itertools, time
from fractions import Fraction as F
HERE = os.path.join(sys.argv[1], "controls")
os.makedirs(HERE, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import controls_core as c
from controls_brute import Lister
from controls_worlds import W
t0 = time.time(); g = np.random.default_rng(1)
out = {}
# --- small designs, third way: pure Python fractions
bad = 0
for _ in range(200):
    C = int(g.integers(4, 10)); m = int(g.integers(1, C)); n = g.choice([1, 2, 3, 6, 7, 14], C); k = g.integers(0, n + 1)
    s = [F(int(a), int(b)) for a, b in zip(k, n)]
    d = lambda I: sum(s[i] for i in I) / m - sum(s[i] for i in range(C) if i not in I) / (C - m)
    D = d(range(m)); cnt = sum(abs(d(I)) >= abs(D) for I in itertools.combinations(range(C), m))
    r = c.exact_test(["E"] * m + ["W"] * (C - m), n, k)
    bad += (cnt != r["count"]) or abs(float(D) - r["D"]) > 1e-12
out["small_designs"] = dict(n=200, mismatches=bad)
# --- full design
L = Lister(); assert len(L.idx) == c.TOTAL == 4457400
assert len(np.unique((1 << L.idx.astype(np.int64)).sum(1))) == c.TOTAL
N = c.N; z = np.zeros(25, int)
def only(*ix):
    k = z.copy()
    for i in ix: k[i] = N[i]
    return k
sets = {"all zero": z, "all one": N.copy(), "only east 14 =1": only(0), "only one west =1": only(11),
        "only a 1-of-14": np.r_[1, z[1:]], "east all 1, west 0": only(*range(11)), "west all 1, east 0": only(*range(11, 25)),
        "east 14 + east 2": only(0, 6), "tie-rich: 5 e + 5 w at 1": only(0, 1, 2, 3, 4, 11, 12, 13, 14, 15),
        "tie-rich: 3 e + 8 w at 1": only(8, 9, 10, *range(11, 19)),
        "D near 0": only(0, 1, 2, 3, 11, 12, 13, 14, 15)}
i = 0
for w, a in W.items():
    if w[0] in "AB":
        for K in c.beta_presence(g, a["me"], a["mw"], a["re"], a["rw"], 1): sets[f"random like {w}"] = K
for j in range(8): sets[f"random uniform {j}"] = g.integers(0, N + 1)
rows = []
for name, k in sets.items():
    r = c.exact_test(["E"] * 11 + ["W"] * 14, N, k)
    b, D = L.count(k / N, range(11))
    v = c.units(N, k); ties = int(c.subset_sum_counts(v, 11)[sum(v[:11])])
    rows.append(dict(name=name, k=[int(x) for x in k], D=r["D"], dp=r["count"], listing=b, ties_same_sum=ties,
                     p=r["p"], label=r["label"], agree=b == r["count"] and abs(D - r["D"]) < 1e-12))
out["full_design"] = rows; out["full_agree"] = sum(r["agree"] for r in rows); out["full_n"] = len(rows)
# --- reachability (illustrations)
E = c.EAST; reach = {}
def put(n, v): 
    r = c.exact_test_units(v, E); b, _ = L.count(np.array(v) / 42, range(11)); assert b == r["count"]; reach[n] = r
put("east 1, west 0", [42] * 11 + [0] * 14)
put("east 14 and one east 2 at 1", c.units(N, only(0, 6)))
west = [14, 14] + [0] * 12
put("literal: 8 east at .5", [21] * 8 + [0] * 3 + west)
put("attainable: east size-3 at 1/3", [21] * 3 + [14] * 3 + [21] * 2 + [0] * 3 + west)
put("attainable: east size-3 at 2/3", [21] * 3 + [28] * 3 + [21] * 2 + [0] * 3 + west)
out["reach"] = reach
# --- generator check: mean, and correlation of two repertoires in one cluster (n=2 clusters)
chk = []
for m, r in ((.10, .05), (.25, .30), (.40, .60), (.077, .30)):
    k = c.beta_presence(g, m, m, r, r, 200000)[:, 6:8].ravel()
    mm = k.mean() / 2; chk.append(dict(m=m, rho=r, got_m=mm, got_rho=((k == 2).mean() - mm**2) / (mm * (1 - mm))))
out["generator"] = chk
json.dump(out, open(HERE + "/proof.json", "w"), indent=1, default=lambda o: o.item())
print(out["small_designs"], out["full_agree"], "of", out["full_n"])
for r in rows: print(f'{r["name"]:28s} D={r["D"]:+.4f} dp={r["dp"]} list={r["listing"]} ties={r["ties_same_sum"]} {r["agree"]}')
for k, r in reach.items(): print(k, r)
for x in chk: print(x)
print(round(time.time() - t0), "s")
