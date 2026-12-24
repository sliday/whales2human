"""Second program, no shared code: hunts from the silences alone, ranks. Usage: check.py clall.txt ListOfTagsUsed.txt sizefromIPIs.xlsx   (also openpyxl)

A hunt here is clicking without a silence of 8 minutes that lasts 10 minutes or more and reaches 300 m. The gap is its time over its number.
"""
import csv
import sys

import numpy as np
import openpyxl
import scipy.stats

sheet = openpyxl.load_workbook(sys.argv[3], read_only=True).worksheets[0].iter_rows(values_only=True)
head = list(next(sheet))
i, j = head.index("tag"), head.index("Body length (Growcott) (m)")
size = {}
for r in sheet:
    try:
        size[r[i]] = float(r[j])
    except (TypeError, ValueError):
        pass
used = {x.split()[1].strip('"') for x in open(sys.argv[2]).read().split("\n")[1:] if len(x.split()) > 2}
data = {}
with open(sys.argv[1]) as f:
    next(f)
    for x in csv.reader(f, delimiter=" "):
        if x[2] in used and x[2] in size and x[3] != "NA":
            data.setdefault(x[2], []).append((float(x[1]), float(x[3])))
rows = []
for tag, v in data.items():
    v = np.array(sorted(v))
    e = np.concatenate([[0], np.flatnonzero(np.diff(v[:, 0]) > 480) + 1, [len(v)]])
    h = [(v[b - 1, 0] - v[a, 0], b - a) for a, b in list(zip(e, e[1:]))[1:-1] if v[b - 1, 0] - v[a, 0] > 600 and v[a:b, 1].max() > 300]
    if len(h) >= 2:
        t, n = np.median(h, 0)
        rows.append((size[tag], t, n, np.median([a / b for a, b in h])))
r = np.array(rows)
print(f"{len(r)} tags; rank correlation with length: " + ", ".join(f"{w} {scipy.stats.spearmanr(r[:, 0], r[:, k])[0]:+.2f} (p {scipy.stats.spearmanr(r[:, 0], r[:, k])[1]:.4f})" for w, k in (("time", 1), ("number", 2), ("time for one click", 3))))
big = r[:, 0] > np.median(r[:, 0])
print("larger half against smaller half: " + ", ".join(f"{w} {100 * (np.median(r[big, k]) / np.median(r[~big, k]) - 1):+.0f}%" for w, k in (("length", 0), ("time", 1), ("number", 2), ("time for one click", 3))))
