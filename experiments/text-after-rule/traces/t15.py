"""Plan 15: compare the pulse intervals as exact decimals instead of rounded binary numbers. Usage: t15.py EXPERIMENTS_FOLDER S19A_CSV"""
import sys
import numpy as np
src = open(sys.argv[1] + "/two-animals-tempo/score.py").read()
RULES = {"difference of 0.3 ms counts when it is exactly 0.3": ("apart >= SIZE_MIN_MS", "np.round(apart, 6) >= SIZE_MIN_MS"),
         "range of 0.15 ms counts when it is exactly 0.15": ("max(ipi) - min(ipi) <= QUAL_MS", "round(max(ipi) - min(ipi), 6) <= QUAL_MS")}


def go(name, keys):
    s = src
    for k in keys:
        assert RULES[k][0] in s; s = s.replace(*RULES[k])
    g = {"__name__": "published", "__file__": sys.argv[1]}; exec(s, g)
    c = g["Corpus"](g["read"](sys.argv[2], "S19A")); a = c.arm("SIZE")
    r = g["test"](c, [a], c.z, np.random.default_rng(g["SEED"]), 1999)["SIZE"]
    print(f"{name:55s} codas {int(a.codas[a.counts].sum())} near pairs on all days {a.npairs} | step {a.value(c.z):+.6f} "
          f"({r['lo']:+.3f} to {r['hi']:+.3f}), p {r['p']:.4f}")


go("published program", [])
for k in RULES: go(k, [k])
go("both", list(RULES))
