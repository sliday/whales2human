"""python3 after.py development.csv test.csv     looks after the score, none of them planned"""
import csv
import sys
import tempfile

import numpy as np

import newcomer as C


def line(name, N):
    s = N.slope()
    print(f"  {name:44s} slope {s[0]:+.2f} ({s[1]:+.2f} to {s[2]:+.2f}), {N.with_h.sum()} newcomers with hunters, stop seen for {(N.with_h & N.seen).sum()}, {len(set(N.day[N.with_h]))} days")


def some(paths, keep=lambda r: True):
    rows = [r for p in paths for r in csv.DictReader(open(p)) if keep(r)]
    with tempfile.NamedTemporaryFile("w", suffix=".csv", newline="") as f:
        o = csv.DictWriter(f, C.HEAD)
        o.writeheader(), o.writerows(rows), f.flush()
        return C.Newcomers(f.name)


dev, test = sys.argv[1:]
line("development", some([dev]))
line("test", some([test]))
line("all seasons together", some([dev, test]))
for d in ("ble384", "ble705", "ble508"):
    line(d, some([dev, test], lambda r: r["deployment"] == d))
line("test without ble508", some([test], lambda r: r["deployment"] != "ble508"))
near = lambda r: not r["hunters_range"] or max(float(r["hunters_range"]), float(r["range"])) < 3000
line("newcomer and hunters within 3 km, all", some([dev, test], near))
N = some([test], lambda r: r["deployment"] == "ble508")
m = N.with_h
for d in dict.fromkeys(N.day[m]):
    q = m & (N.day == d)
    print(f"  {d}: {q.sum()} newcomers, hunters at {100 * np.median(N.h[q]):.0f} m, stop seen for {(q & N.seen).sum()}" + (f" at {100 * np.median(N.y[q & N.seen]):.0f} m" if (q & N.seen).any() else "") + f", the others followed to {100 * np.median(N.y[q & ~N.seen]) if (q & ~N.seen).any() else np.nan:.0f} m")
