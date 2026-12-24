"""Second plan: do types absent on many days off Greece also stay away on many days off the Balearics?

Usage: python3 -I experiments/topic-words/mediterranean.py S782M.csv --count | --planted | --real
"""
import hashlib
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    sys.exit("unexpected version of S782M")
m = pd.read_csv(sys.argv[1], low_memory=False)
m = m[(m.codacontam == "clean") & m.codatype.notna()]
m = m[((m["loc"] == "HEL") & (m.dialectname == "fast")) | ((m["loc"] == "BAL") & (m.dialectname == "slow"))]
d = pd.DataFrame(dict(group=m["loc"], stratum=m.year.astype(str), day=m.date.astype(str), type=m.codatype.astype(str)))
d = d[d.groupby(["group", "stratum", "day"]).type.transform("size") >= 20]
d = d[d.groupby(["group", "stratum"]).day.transform("nunique") >= 3]
calls = d.groupby(["group", "type"]).size().unstack(0, fill_value=0)
both = calls[(calls >= 15).all(axis=1)].index
print("days", d.groupby("group").day.nunique().to_dict(), "types with 15 calls in a group", (calls >= 15).sum().to_dict(), "in both", len(both))
if "--count" in sys.argv:
    sys.exit()
rng, value = np.random.default_rng(1), {}
for g, q in d.groupby("group"):
    types = calls.index[calls[g] >= 15]
    lack = []
    for t in types:
        seen = want = 0
        for _, p in q.groupby("stratum"):
            n, k = p.groupby("day").size().values, (p.type == t).sum()
            i = np.arange(k)
            want += sum(1 - np.prod(np.clip((n.sum() - x - i) / (n.sum() - i), 0, 1)) for x in n)
            seen += p[p.type == t].day.nunique()
        lack.append((want - seen) / want)
    y, x = rankdata(lack) / len(types), np.log(calls.loc[types, g].values)
    value[g] = pd.Series(y - np.polyval(np.polyfit(x, y, 1), x), types)[both].values, pd.Series(lack, types)[both]
a, b = value["HEL"][0], value["BAL"][0]
r = lambda x, y: np.corrcoef(x, y)[0, 1]
if "--planted" in sys.argv:
    for part in (0, .25, .5, .75):
        hits = 0
        for _ in range(500):
            c = rng.normal(size=len(both))
            x, y = (np.sqrt(1 - part) * rng.permutation(v) / v.std() + np.sqrt(part) * c for v in (a, b))
            hits += np.mean([r(x, rng.permutation(y)) >= r(x, y) for _ in range(200)]) < .05
        print(f"shared part {100 * part:.0f}% found {hits / 500:.2f}")
    sys.exit()
null = np.array([r(a, rng.permutation(b)) for _ in range(10000)])
print(f"agreement r {r(a, b):+.2f}, one-sided p {(1 + np.sum(null >= r(a, b))) / 10001:.4f}")
print(pd.DataFrame(dict(Greece=value["HEL"][1], Balearics=value["BAL"][1])).round(2).T.to_string())
