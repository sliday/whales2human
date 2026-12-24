"""Second program for the main row, written from plan.md: own reader, own bouts, own moved marks.

  python3 -I check.py Results.xlsx [draws]
"""
import re
import sys
import zipfile
from itertools import groupby
from xml.etree import ElementTree as ET

import numpy as np
from sklearn.model_selection import GroupKFold, StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def sheet(path, want):
    """Reads one sheet straight from the zipped XML."""
    z = zipfile.ZipFile(path)
    words = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    book = ET.fromstring(z.read("xl/workbook.xml"))
    names = [s.get("name") for s in book.iter(NS + "sheet")]
    rid = [s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id") for s in book.iter(NS + "sheet")]
    rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    target = rel[rid[names.index(want)]].lstrip("/")
    root = ET.fromstring(z.read(target if target.startswith("xl/") else "xl/" + target))
    head = None
    for r in root.iter(NS + "row"):
        cells = {}
        for c in r:
            v = c.find(NS + "v")
            if v is not None:
                cells[re.match("[A-Z]+", c.get("r")).group()] = words[int(v.text)] if c.get("t") == "s" else v.text
        if head is None:
            head = cells
        else:
            yield {head[k]: v for k, v in cells.items() if k in head}


def num(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else 0.0
    except (TypeError, ValueError):
        return 0.0


rows = [r for r in sheet(sys.argv[1], "allcodas") if r.get("URN") in ("0", "1") and num(r.get("Focal")) == 1]
rows.sort(key=lambda r: (r["Tag"], num(r["TsTo"])))
X = np.array([[num(r.get(k)) for k in ("nClicks", "Duration", "ICI1", "ICI2", "ICI3", "ICI4")] for r in rows])
y = np.array([int(r["URN"]) for r in rows])
tags = [r["Tag"] for r in rows]
t = np.array([num(r["TsTo"]) for r in rows])
bouts, stretch, s = [], np.zeros(len(rows), int), -1            # bouts: per tag a list of index lists
for tag, ix in groupby(range(len(rows)), key=lambda i: tags[i]):
    ix, mine = list(ix), []
    for a, i in enumerate(ix):
        far = np.inf if a == 0 else t[i] - t[ix[a - 1]]
        if far > 60:
            mine.append([])
        s += far > 300
        mine[-1].append(i)
        stretch[i] = s
    bouts.append(mine)
print("codas", len(rows), "noise", y.sum(), "bouts", sum(map(len, bouts)), "stretches", s + 1)


def moved(rng):
    out = y.copy()
    for mine in bouts:
        k = rng.integers(len(mine))
        for j, b in enumerate(mine):
            src = y[mine[(j + k) % len(mine)]]
            for a, i in enumerate(b):
                out[i] = src[int((2 * a + 1) * len(src) / (2 * len(b)))]
    return out


def score(lab, seed):
    m = make_pipeline(StandardScaler(), SVC(C=10, gamma=1))
    res = []
    for cv, g in ((StratifiedKFold(10, shuffle=True, random_state=seed), None), (GroupKFold(10, shuffle=True, random_state=seed), stretch)):
        p = cross_val_predict(m, X, lab, cv=cv, groups=g)
        res.append(50 * ((p[lab == 1] == 1).mean() + (p[lab == 0] == 0).mean()))
    return res


draws = int(sys.argv[2]) if len(sys.argv) > 2 else 199
rng = np.random.default_rng(5)
true = np.mean([score(y, i) for i in range(5)], 0)
sham = np.array([score(moved(rng), i) for i in range(draws)])
for j, n in enumerate(("random test codas", "stretches kept out (twins not dropped)")):
    print(f"{n}: true {true[j]:.1f}, moved marks {np.quantile(sham[:, j], [.025, .5, .975]).round(1)}, p {(1 + (sham[:, j] >= true[j]).sum()) / (1 + draws):.3f}")
