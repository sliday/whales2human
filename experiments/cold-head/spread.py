"""After the scores: how much does the pulse interval of one whale move, and between what?

Usage: python3 -I experiments/cold-head/spread.py S19A.csv S06_DIR
Exchanges are split at silences of the wearer over 60 s. Given twice: with the cut of the plan (values
within 5% of the tag's median) and without it. Codas credited to two wearers are left out everywhere.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
d = pd.read_csv(sys.argv[1])
d = d[(d.Focal == 1) & (d.Tag != "sw133b")]
d = d.drop(index=s.disputed(d))
v = d[[f"IPI{k}" for k in range(1, 41)]].apply(pd.to_numeric, errors="coerce")
d["ipi"] = v.where(v > 0).median(axis=1)
d["y"] = np.log(d.ipi / d.groupby("Tag").ipi.transform("median"))
d["kept"] = d.y.abs() < np.log(1.05)
print(f"codas {len(d)}, more than 5% from the median of the tag {int((~d.kept).sum())}: " + ", ".join(f"{t} {n}" for t, n in d[~d.kept].Tag.value_counts().items()))
for label, q in (("within 5% of the median", d[d.kept]), ("all values", d)):
    rows = []
    for tag, g in q.sort_values("TsTo").groupby("Tag"):
        e = g.groupby((g.TsTo.diff() > 60).cumsum()).y.agg(["size", "median", "std"])
        e = e[e["size"] >= 5]
        if len(e) >= 2:
            rows.append((tag, len(e), 100 * e["std"].median(), 100 * e["median"].std(), 100 * (e["median"].max() - e["median"].min())))
    t = pd.DataFrame(rows, columns=["tag", "exchanges", "inside", "between", "range"])
    print(label)
    print(t.round(2).to_string(index=False))
    print(f"  median over {len(t)} tags: inside an exchange {t.inside.median():.2f}%, between exchanges {t.between.median():.2f}%, largest shift {t['range'].max():.1f}%, above 2.5% on {int((t['range'] > 2.5).sum())} tags")
who = d[d.Name != "UNID"].groupby("Name").ipi.median().sort_values()
gap = 100 * np.diff(np.log(who.values))
print(f"{len(who)} named wearers: " + ", ".join(f"{n} {x:.2f}" for n, x in who.items()))
print(f"  neighbors in this list differ by {np.median(gap):.1f}% in the median, {np.sum(gap < 2)} of {len(gap)} by less than 2%")
g = d[(d.Tag == "sw106a") & (d.TsTo > 30000)]
print("sw106a after 30,000 s, median and range of the IPI by type:", ", ".join(f"{k} {x.ipi.median():.2f} ({x.ipi.min():.2f} to {x.ipi.max():.2f}, n {len(x)})" for k, x in g.groupby("guy_coda_type")))
