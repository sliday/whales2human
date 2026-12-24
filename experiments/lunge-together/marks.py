"""After the review: the marks of sound in the lunge files of the whales used here. Counted, not analysed.

Usage: python3 -I experiments/lunge-together/marks.py DIR      (NumPy, SciPy; DIR as for score.py, with the "1Hzprh.mat" files)
"""
import datetime
import sys

import numpy as np
import scipy.io

SETS = [("Bm190916-TDR14", "Bm190916-TDR15"), ("Bm160716-A20", "Bm160717-A21"), ("Bm200916-TDR15", "Bm200916-TDR18")]


def read(name, kind):
    return scipy.io.loadmat(f"{sys.argv[1]}/{name} {kind}.mat")


def day(x):
    return (datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=int((x - 719529) * 86400))).strftime("%Y-%m-%d %H:%M:%S")


for pair in SETS:
    for name in pair:
        m = read(name, "lunges")
        if "AuditType" not in m:
            print(f"{name}: the file has no field for marks of sound")
            continue
        kind = m["AuditType"].ravel()
        print(f"{name}: " + ", ".join(f"{np.sum(kind == k)} {w}" for k, w in ((2, "calls"), (3, "possible calls"), (1, "interesting"))) + f". The file says: {m['codes'].ravel()[0]}")

on = []
for name in SETS[0]:
    p = read(name, "1Hzprh")
    t, w = p["DN"].ravel(), p["tagon"].ravel().astype(bool)
    on.append((t[w][0], t[w][-1]))
lo, hi = max(a for a, _ in on), min(b for _, b in on)
m = read(SETS[0][0], "lunges")
call = np.sort(m["AuditDN"].ravel()[m["AuditType"].ravel() == 2])
both = call[(call >= lo) & (call <= hi)]
print(f"{SETS[0][0]}, both companions tagged from {day(lo)} to {day(hi)}, tag time: {len(both)} of {len(call)} calls, the first at {day(both[0])}, the last at {day(both[-1])}")
