"""How often was the "before" window of T-286 quiet? Coda times only, no movement.

python3 -I experiments/nod-control/whale_gaps.py sperm-whale-dialogues.csv
The nine tags and the spacing of T-286. Its sensor and double-credit exclusions are not applied.
"""
import csv, hashlib, sys
from collections import defaultdict

TAGS = "sw106a sw106b sw119a sw119b sw078a sw078b sw078c sw090a sw090b".split()
if hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
    sys.exit("unexpected input")
by = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    if r["REC"][:6] in TAGS:
        s = float(r["TsTo"])
        by[r["REC"][:6]].append((s, s + sum(float(r[f"ICI{i}"]) for i in range(1, 29)), int(r["Whale"])))
n = other = anyone = 0
split = dict.fromkeys(("the same whale number", "a different non-wearer", "the wearer", "any coda, 2.1 to 0.1 s before", "a non-wearer, 2.1 to 0.1 s before"), 0)   # after the reviews of #2374
for t, c in by.items():
    c.sort()
    last = -1e9
    for s, e, w in c:
        if w >= 2 and s - 2.1 >= last + 2:
            last, n = e, n + 1
            before = [v for a, b, v in c if a < s and b > s - 4.1]
            other += any(v >= 2 for v in before)
            anyone += bool(before)
            near = [v for a, b, v in c if a < s - .1 and b > s - 2.1]
            for k, x in zip(split, (w in before, any(v >= 2 and v != w for v in before), any(v < 2 for v in before), bool(near), any(v >= 2 for v in near))):
                split[k] += x
print(f"{n} codas of other whales; in the 4 s before: another coda of theirs {other / n:.0%}, any coda {anyone / n:.0%}")
print("the same codas by who called before (one coda can have several): " + ", ".join(f"{k} {v} ({v / n:.1%})" for k, v in split.items()))
