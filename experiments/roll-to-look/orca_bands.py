"""After review: the split of bands.py for the killer whales of 2009 to 2014. Below 30 m, all moments. Usage: python3 -I orca_bands.py ORCA_DIR"""
import pathlib
import sys

import numpy as np

src = pathlib.Path(__file__).with_name("attack.py").read_text()
cut = src.index('    print(f"killer whales below')
sys.argv = ["attack.py", "", "", sys.argv[1]]
g = {"__name__": "attack", "__file__": str(pathlib.Path(__file__).with_name("attack.py"))}
exec(compile(src[:cut], "attack.py", "exec"), g)
D, s = g["D"], g["s"]
S = {}
for lo, hi in ((0, 30), (30, 60), (60, 120), (120, 150), (150, 181)):
    v = {}
    for t, w in D.items():
        k = w[(np.abs(w[:, 0]) >= lo) & (np.abs(w[:, 0]) < hi)]
        if len(k) >= 60:
            a, b = np.abs(k[:, 1:3]).mean(0)
            v[t] = a / (a + b)
    S[lo] = v
    x = np.array(list(v.values()))
    print(f"roll {lo:3} to {min(hi, 180):3}: {len(x)} tags, toward back or belly {100 * x.mean():.0f}%, above half on {(x > .5).sum()}")
both = [t for t in S[0] if t in S[60]]
print(f"on a side above upright on {sum(S[60][t] > S[0][t] for t in both)} of {len(both)} tags")
