"""tables.py FILE.hdf5   Writes the counts behind check.py as plain CSV. Needs numpy and h5py.
cells.csv: every unit, setting and click number. gaps_unit1.csv: every generated sound of unit 1 with 3 to 8 clicks. notebook.csv: the authors' 35 printed values beside ours."""
import csv, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, "check.py")).read().split("ti = np.where")[0]; exec(src)   # same loader as check.py: plain number arrays only
j0 = int(np.where(T > -1)[0][0]); FS = 32000
def rel(p): g = np.diff(np.asarray(p, float)) / FS; return g, g.mean(), g.std(ddof=1) if len(g) > 1 else 0.0
P = {}
with open(os.path.join(H, "cells.csv"), "w", newline="") as h:
    w = csv.writer(h, lineterminator="\n"); w.writerow("unit setting clicks sounds mean_gap_ms within_sd_ms relative_sd pooled_sd_ms".split())
    for b in range(5):
        for j in range(j0, len(T)):
            for k in range(2, 11):
                L = [rel(p) for p in V[bits.index(b)][j] if len(p) == k]
                if not L: w.writerow([b, f"{T[j]:.4f}", k, 0, "", "", "", ""]); continue
                pooled = np.std(np.concatenate([g for g, _, _ in L])); P[b, j, k] = pooled
                w.writerow([b, f"{T[j]:.4f}", k, len(L), f"{1000 * np.mean([m for _, m, _ in L]):.3f}"] + ([f"{1000 * np.mean([s for _, _, s in L]):.3f}", f"{np.mean([s / m for _, m, s in L]):.5f}"] if k > 2 else ["", ""]) + [f"{1000 * pooled:.3f}"])
with open(os.path.join(H, "gaps_unit1.csv"), "w", newline="") as h:
    w = csv.writer(h, lineterminator="\n"); w.writerow("step input gaps".split()); n = 0
    for j in range(j0, len(T)):
        for q, p in enumerate(V[bits.index(1)][j]):
            if 3 <= len(p) <= 8: w.writerow([j - j0, q, " ".join(str(int(round(g))) for g in np.diff(np.asarray(p, float)))]); n += 1
BOOK = {0: [-.004, .005, .023, .023, .019, .013, .016], 1: [-.013, -.009, -.007, -.006, -.005, -.003, -.001], 2: [-.019, -.014, -.003, .012, .022, .021, -.004], 3: [-.014, -.009, -.006, -.003, -.003, -.001, .001], 4: [-.017, -.012, -.005, .012, .016, .016, -.010]}   # printed under ICESDf.round(3) in ICI.ipynb
same = 0
with open(os.path.join(H, "notebook.csv"), "w", newline="") as h:
    w = csv.writer(h, lineterminator="\n"); w.writerow("unit clicks notebook_printed ours".split())
    for b in range(5):
        for k in range(2, 9):
            y = [P.get((b, j, k), np.nan) for j in range(j0, len(T))]; v = float(np.nanmean(np.diff(y)) / (T[1] - T[0])); w.writerow([b, k, f"{BOOK[b][k - 2]:.3f}", f"{v:.5f}"]); same += abs(round(v, 3) - BOOK[b][k - 2]) < 1e-9
print("sounds of unit 1:", n, "| notebook values equal after rounding:", same, "of 35")
