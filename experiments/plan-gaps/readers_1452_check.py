"""Run the published program of #1452 with its two unstated rules changed: the depth that starts a stay, and raw pressure.

    python3 -I experiments/plan-gaps/readers_1452_check.py D

Changes nothing on disk. The program checks the SHA-256 of its own inputs. D is laid out as in readers-inputs.sha256.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

E, D = Path(__file__).resolve().parents[1], Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(E / "last-minute-new-pair"))
import new_pair  # noqa: E402

m, A, B = new_pair.m, "sw16_133a", "sw16_133b"
TABLE = D / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
raw, codas = new_pair.new(D / "S06", TABLE)


def smooth(depth, seconds):
    return {t: (median_filter(p, int(seconds * fs) | 1, mode="reflect"), fs) for t, (p, fs) in depth.items()}


p, fs = raw[B]
edge = np.flatnonzero(np.diff(np.r_[0, (p >= m.DEEP).astype(int), 0]))
print("133b at 200 m or deeper, start and length in s of its own time: "
      + ", ".join(f"{a / fs:.0f} ({(b - a) / fs:.2f})" for a, b in zip(edge[::2], edge[1::2])))
near = p[int(20460 * fs):int(20463 * fs)]
print(f"133b from 20460 to 20463 s: least {near.min():.0f} m, most {near.max():.0f} m")
v = loadmat(D / "S06/sw16_133bprh13.mat", variable_names=["A", "M"])
t = np.arange(len(p)) / fs
fault, around = (t > 20461.1) & (t < 20461.8), (abs(t - 20461.5) < 900) & (abs(t - 20461.5) > 1.5)
for k, name in (("A", "accelerometer"), ("M", "magnetometer")):
    size = np.linalg.norm(v[k], axis=1)
    print(f"  {name}: length of the vector {np.median(size[fault]):.2f} in the fault, median {np.median(size[around]):.2f} "
          f"and most {size[around].max():.2f} in the 15 min on either side")
print(f"  depth in the 15 min on either side: {p[around].min():.1f} to {p[around].max():.1f} m\n")

print("pressure       stay from  stays  joint  coda before  coda after  minutes between departures")
for name, depth in (("raw", raw), ("median 1 s", smooth(raw, 1)), ("median 5 s", smooth(raw, 5)), ("median 11 s", smooth(raw, 11))):
    for under in (10, 15, 25, 50, 100, 200) if name in ("raw", "median 1 s") else (50, 200):
        m.UNDER = float(under)
        k, _ = new_pair.count(depth, codas)
        gaps = [abs(a1 - b1) / 60 for a0, a1 in m.stays(A, *depth[A]) for b0, b1 in m.stays(B, *depth[B])
                if min(a1, b1) - max(a0, b0) >= m.LAST]
        n = [x + y for x, y in zip(k[True], k[False])]
        print(f"{name:13s}{under:7d} m{n[0]:7d}{k[True][0]:7d}{n[1]:13d}{n[2]:12d}  " + ", ".join(f"{g:.1f}" for g in gaps)
              + ("   (program)" if (name, under) == ("raw", 50) else ""))
m.UNDER = 50.0

# checks.py does its work on import, so it is given the smoothed pressure first
new_pair.new = lambda *_: (smooth(raw, 1), codas)
sys.argv = ["checks.py", str(D / "S06"), str(TABLE)]
print("\nchecks.py of #1452 on the pressure with a 1 s median:")
sys.path.insert(0, str(E / "last-minute-new-pair"))
import checks  # noqa: E402,F401
