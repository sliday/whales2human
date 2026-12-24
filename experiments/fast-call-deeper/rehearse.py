"""rehearse.py S19A.csv sw15_061bprh10.mat S07_DIR: the reading against the tag's own pressure, 2 March 2015."""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import soundfile as sf
from scipy.io import loadmat
from echo_depth import AHEAD, NEXT, RATE, TOP, read, rows

table = list(csv.DictReader(open(sys.argv[1])))[:218]
m = loadmat(sys.argv[2])
p, hz = m["p"].ravel(), float(m["fs"].ravel()[0])
first = list(dict.fromkeys(q["REC"] for q in table))
order = sorted(range(218), key=lambda i: (first.index(table[i]["REC"]), float(table[i]["Whale"]), i))
clip = dict(zip(order, [k for k in range(1204, 1423) if k != 1390]))
got = []
for i, q in enumerate(table):
    if q["Focal"] != "1.0" or int(q["nClicks"]) < 3:
        continue
    x, fs = sf.read(f"{sys.argv[3]}/{clip[i]}.wav", always_2d=True)
    c = .5 + np.r_[0, np.cumsum([float(q[f"ICI{j}"]) for j in range(1, int(q["nClicks"]))])]
    got.append((float(q["TsTo"]), rows(x.mean(1), fs, [c], c)[0], c[4] - c[0] if len(c) > 4 else None))
got.sort(key=lambda g: g[0])
t, e = np.array([g[0] for g in got]), np.array([g[1] for g in got])
d = np.array([p[int(s * hz)] for s in t])
count, off = Counter(), []
for i, g in enumerate(got):
    if g[2] is None:
        continue
    f = np.flatnonzero((t >= t[i] + NEXT) & (t <= t[i] + AHEAD))
    true = "no later coda" if not len(f) else "above 15 m" if d[i] < TOP else "deeper" if (d[f[-1]] - d[i]) / (t[f[-1]] - t[i]) >= RATE else "not deeper"
    r = read(t, e, i)
    count["fast" if g[2] < .5 else "slower", true, r[0]] += 1
    if r[1]:
        off.append(r[1] - d[i])
print("start | by pressure | by echo | codas")
for k, v in sorted(count.items()):
    print(*k, v, sep=" | ")
print(f"echo depth minus pressure depth: median {np.median(off):.1f} m, range {min(off):.1f} to {max(off):.1f} m, {len(off)} codas")
