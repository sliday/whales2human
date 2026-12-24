"""Written AFTER the score: is one fifth of the pairs, taken in date order, easier?
usage: posthoc.py TABLE"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import numpy as np
from common import *

dates, rows = load(sys.argv[1])
block, trans = pairs(dates)
for label, kw in (("main", {}), ("UNK column only", dict(unk_only=True))):
    S = [states(r, **kw) for r in rows]
    for tag, use in (("block", block), ("all", trans)):
        n = len(use); w = n - round(.8 * n)
        print(f"\n{label} / {tag}: fifths in date order, {w} pairs in the last")
        for name, lo, hi in [(f"fifth {q+1}", round(q * n / 5), round((q + 1) * n / 5)) for q in range(4)] + [("last 20%", n - w, n)]:
            te, tr = use[lo:hi], use[:lo] + use[hi:]
            # tables from the other four fifths only, as an 80/20 split would give
            days = Counter(s for a, _ in tr for s in S[a])
            N1, n1 = Counter(), Counter()
            for a, b in tr:
                for s in STATES:
                    N1[s, s in S[a]] += 1; n1[s, s in S[a]] += s in S[b]
            c = Counter()
            for a, b in te:
                k, x = len(S[b]), S[a]
                c["LAST"] += S[b] == x; c["empty"] += k == 0; c["one"] += k == 1
                c["LAST_k"] += rank_top({s: s in x for s in STATES}, k, days) == S[b]
                c["MARKOV_k"] += rank_top({s: (n1[s, s in x] + 1) / (N1[s, s in x] + 2) for s in STATES}, k, days) == S[b]
            c["PAIR_k"] = sum(p == S[b] for p, (_, b) in zip(pair_k(S, tr, te, STATES, days), te))
            m = len(te)
            print(f"  {name:8s} {dates[te[0][0]]} to {dates[te[-1][1]]} n {m}: " + " ".join(f"{q} {c[q]} ({c[q]/m:.3f})" for q in ("empty", "one", "LAST", "LAST_k", "MARKOV_k", "PAIR_k")))
S = [states(r) for r in rows]
c = Counter((len(S[a]) > 0, len(S[b]) > 0, S[a] == S[b]) for a, b in block)
print("\nblock pairs by (today not empty, tomorrow not empty, same):", dict(c))
print("binomial chance of 49+ of 72 at .521:", round(binom_sf(72, .521, 49), 4), " at .553:", round(binom_sf(72, .553, 49), 4))
