"""Design calculation 1 for experiments/w02-steward/plan.md (exact, trips independent).

    python3 -I experiments/w02-steward/power.py

Chance of each verdict of the frozen W02 rule
(w02-later-plan.md lines 33-39: HELD = diff>=0.50 & acc>=0.80 & one-sided Fisher p<=0.05; FAILED = diff<0.25 or p>0.20;
INSUFFICIENT = <10 trips or <3 fast or <3 slower; dates assumed >= 3) at N fresh trips.
Exact: sums over nf ~ Bin(N, pf), xa ~ Bin(nf, af), ya ~ Bin(N-nf, as). No simulation."""
from functools import lru_cache
from scipy.stats import binom, fisher_exact

SCEN = {
    "dev 7 dates (19/20 vs 2/25; fast 20/45)": (20/45, 19/20, 2/25),
    "pooled 63 (28/29 vs 6/34; fast 29/63)": (29/63, 28/29, 6/34),
    "later 18 (9/9 vs 4/9; fast 9/18; fast-away shrunk to 0.95)": (9/18, 0.95, 4/9),
    "later 18, fast-away 9/9 taken literally (1.0)": (9/18, 1.0, 4/9),
    "null: away 34/63 regardless of tempo, fast 29/63": (29/63, 34/63, 34/63),
}

@lru_cache(maxsize=None)
def fisher(a, b, c, d):
    return fisher_exact([[a, b], [c, d]], alternative="greater")[1]

def verdict(N, nf, xa, ya):
    ns = N - nf
    if N < 10 or nf < 3 or ns < 3:
        return "INSUFFICIENT"
    diff = xa / nf - ya / ns
    acc = (xa + ns - ya) / N
    p = fisher(xa, nf - xa, ya, ns - ya)
    if diff >= 0.5 and acc >= 0.8 and p <= 0.05:
        return "HELD"
    if diff < 0.25 or p > 0.20:
        return "FAILED"
    return "WEAKENED"

def dist(N, pf, af, aS):
    out = {"HELD": 0.0, "WEAKENED": 0.0, "FAILED": 0.0, "INSUFFICIENT": 0.0}
    for nf in range(N + 1):
        w = binom.pmf(nf, N, pf)
        if w < 1e-12:
            continue
        ns = N - nf
        for xa in range(nf + 1):
            wx = binom.pmf(xa, nf, af) if 0 < af < 1 else float(xa == round(af * nf))
            if wx < 1e-12:
                continue
            for ya in range(ns + 1):
                wy = binom.pmf(ya, ns, aS)
                if wy < 1e-12:
                    continue
                out[verdict(N, nf, xa, ya)] += w * wx * wy
    return out

print(__doc__)
for name, (pf, af, aS) in SCEN.items():
    print(f"\n{name}")
    print("   N   held  weakened  failed  insufficient")
    for N in (10, 12, 15, 18, 20, 25, 30, 40):
        d = dist(N, pf, af, aS)
        print(f"  {N:2d}  {d['HELD']:.3f}  {d['WEAKENED']:.3f}     {d['FAILED']:.3f}   {d['INSUFFICIENT']:.3f}")
