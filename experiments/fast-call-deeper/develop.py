"""develop.py S19A.csv PRESSURE_DIR: the rule on the 2014 to 2016 tags it was chosen on, with depth from the tag's pressure."""
import csv
import glob
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from scipy.io import loadmat
from echo_depth import AHEAD, BACK, LEAST, NEXT, RATE, TOP

LOOSE = 30625  # the tag of sw14_106a came off here (T-298)
table = [q for q in csv.DictReader(open(sys.argv[1])) if q["Focal"] == "1.0"]
files = {Path(f).name[5:9]: f for f in glob.glob(sys.argv[2] + "/**/*prh*.mat", recursive=True)}
first, codas = {}, []
for tag in sorted({q["Tag"] for q in table}):
    m = loadmat(files[tag[2:]])
    p, hz = m["p"].ravel(), float(m["fs"].ravel()[0])
    own = sorted((float(q["TsTo"]), int(q["nClicks"]), sum(float(q[f"ICI{j}"] or 0) for j in range(1, 5)), q["Date"]) for q in table if q["Tag"] == tag and (tag != "sw106a" or float(q["TsTo"]) < LOOSE))
    t = np.array([c[0] for c in own])
    d = np.array([p[int(s * hz)] if int(s * hz) < len(p) else np.nan for s in t])
    exchange = np.r_[0, np.cumsum(np.diff(t) > 60)]
    for i, c in enumerate(own):
        later = np.flatnonzero((t >= t[i] + NEXT) & (t <= t[i] + AHEAD))
        near = ((t >= t[i] - BACK) & (t <= t[i] + AHEAD)).sum()
        if c[1] < 5 or not len(later) or near < LEAST or not d[i] >= TOP:
            continue
        case = c[2] < .5, (d[later[-1]] - d[i]) / (t[later[-1]] - t[i]) >= RATE, (d[i] - p[max(0, int((t[i] - 20) * hz))]) / 20 >= .5, c[3]
        codas.append(case)
        first.setdefault((tag, exchange[i]), case)
for name, k in (("first call of an exchange", list(first.values())), ("every call", codas)):
    print(name)
    for fast in (True, False):
        u = [c for c in k if c[0] == fast]
        print("  fast  " if fast else "  slower", sum(c[1] for c in u), "of", len(u), "deeper,", len({c[3] for c in u}), "dates; already sinking", sum(c[2] for c in u))
    print("  right: start", sum(c[0] == c[1] for c in k), "earlier movement", sum(c[2] == c[1] for c in k), "of", len(k))
