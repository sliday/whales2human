"""Unplanned, after the score: the nose of each whale against level, and the votes without mn10_132a, whose frame is wrong.

Usage: python3 -I experiments/rest-compass/without.py DIR      (NumPy, pandas, SciPy; DIR as for score.py)
"""
import itertools
import os
import sys

import numpy as np
import pandas as pd
import scipy.io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

BAD = "mn10_132a"
D = score.load(sys.argv[1])
whales = sorted({t for t, _ in D})

print("nose above level, degrees: median near the surface (depth below 1.5 m) and in rest, by eighths and quarters of the record; share of rest within 45 degrees")
for t in whales:
    m = scipy.io.loadmat(f"{sys.argv[1]}/{t}prh.mat", variable_names=["Aw", "p", "fs"])
    k = max(1, int(round(float(m["fs"].squeeze()))))
    n = len(m["Aw"]) // k * k
    a = np.nanmean(m["Aw"][:n].reshape(-1, k, 3), 1)
    depth = np.nanmean(m["p"].ravel()[:n].reshape(-1, k), 1)
    nose = np.degrees(np.arcsin(a[:, 0] / np.linalg.norm(a, axis=1)))
    d = pd.read_csv(f"{sys.argv[1]}/DiveInfo-{t}.csv")
    rest = np.zeros(len(a), bool)
    for r in d[d.behav_state == 1].itertuples():
        rest[int(r.start_cue):int(r.end_cue)] = True
    part = np.arange(len(a)) / len(a)

    def medians(which, k):
        return " ".join(f"{np.nanmedian(nose[w]):.0f}" if (w := which & (part >= i / k) & (part < (i + 1) / k)).sum() >= 30 else "-" for i in range(k))
    print(f"   {t}: surface {medians(depth < 1.5, 8)}; rest {medians(rest, 4)}; {100 * np.mean(np.abs(nose[rest]) < 45):.0f}%")

for name, keep in (("all eight", whales), (f"without {BAD}", [t for t in whales if t != BAD])):
    voice = {s: np.array([np.cos(np.angle(score.axis(D[t, s][0]))) for t in keep]) for s in score.STATE}
    out = []
    for s, word in score.STATE.items():
        x, p = score.vtest(np.array([score.axis(D[t, s][0]) for t in keep]))
        out.append(f"{word} {x:+.2f} (p {p:.3f})")
    gap = voice[2] - voice[1]
    flips = [abs(np.mean(gap * f)) for f in itertools.product((1, -1), repeat=len(gap))]
    a = [np.angle(score.axis(D[t, 1][0])) - np.angle(score.axis(D[t, 2][0])) for t in keep]
    print(f"{name}: " + ", ".join(out))
    print(f"   travel minus rest {gap.mean():+.2f}, above zero in {np.sum(gap > 0)} of {len(gap)}, two-sided p {np.mean(np.array(flips) >= abs(gap.mean()) - 1e-9):.2f} (every flip of signs); rest against travel of the same whale {np.mean(np.cos(a)):+.2f}")
