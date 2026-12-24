"""After the score of far.py: both planned conditions for each of the six wrong verticals. The plan asked for them as a check, far.py printed only the score.

    python3 far_tilts.py far-test.csv.gz --spent far-spent.csv --until hat=20191019 chb=20191031 jax=20200112"""
import argparse
import csv

import numpy as np

import far

p = argparse.ArgumentParser()
p.add_argument("table")
p.add_argument("--spent")
p.add_argument("--until", nargs="*", default=[])
a = p.parse_args()
last = dict(x.split("=") for x in a.until)
spent = {r["station_day"] for r in csv.DictReader(open(a.spent))} if a.spent else set()
print("vertical        score  95% interval        pairs, days   strangers: mean, 95% below      p   both planned conditions")
for k, files in enumerate(far.read(a.table)):
    files = {n: w for n, w in files.items() if n[1] not in spent and n[1][3:] < last.get(n[1][:3], "9")}
    day, x = far.pairs(files)
    s, q, N, _ = far.agree(day, *x[:, :3].T)
    v = far.strangers(files)
    top = np.percentile(v, 95)
    name = f"wrong, tilt {k}" if k else "as fitted"
    print(f"{name:14s} {s:+.3f}  {q[0]:+.3f} to {q[1]:+.3f}   {len(day):3d}, {len(N):2d}       {v.mean():+.3f}, {top:+.3f}   {(1 + (v >= s).sum()) / (len(v) + 1):.4f}   {'met' if q[0] > 0 and s > top else 'missed'}", flush=True)
