"""Second calculation for the second plan, no shared code. Usage: species_check.py sw17_196a_data.mat Grampus.xlsx mb_data.zip

Last gap before a pause against the one before it: longer or shorter? The same ten gaps earlier.
"""
import csv
import io
import statistics as st
import sys
import zipfile

import openpyxl
import scipy.io

series = {}
for r in scipy.io.loadmat(sys.argv[1], squeeze_me=True)["whale"]:
    t = sorted(float(x) for x in r["CLclean"])
    series.setdefault(("sperm whale", "sw17_196a"), []).append([b - a for a, b in zip(t, t[1:])])
dolphins = {}
for tag, gap, *_ in openpyxl.load_workbook(sys.argv[2], read_only=True)["Click_classification"].iter_rows(min_row=2, values_only=True):
    if tag is not None:
        dolphins.setdefault(tag, [[]])
        if isinstance(gap, (int, float)) and gap > 0:
            dolphins[tag][-1].append(gap)
        else:
            dolphins[tag].append([])
for tag, v in dolphins.items():
    if tag != 14:  # the same numbers as 13
        series["Risso's dolphin", tag] = v
with zipfile.ZipFile(sys.argv[3]) as z:
    for name in z.namelist():
        if "echolocation" in name:
            out, last, broken = [[]], None, False
            for t, _, kind in sorted(((float(a), b, c) for a, b, c in list(csv.reader(io.TextIOWrapper(z.open(name))))[1:])):
                if kind != "click":
                    broken = True
                    continue
                if last is not None:
                    if broken:
                        out.append([])
                    else:
                        out[-1].append(t - last)
                last, broken = t, False
            series["Sowerby's beaked whale", name.split("/")[-1][:9]] = out
total = {}
for (kind, tag), parts in series.items():
    low, high, pause = (.2, 2.5, 3) if kind == "sperm whale" else (None,) * 3
    if low is None:
        base = {"Risso's dolphin": .02}.get(kind, .06)
        usual = st.median([g for p in parts for g in p if g >= base] or [1])
        low, high, pause = max(base, .4 * usual), 5 * usual, 6 * usual
    end, mid = [], []
    for p in parts:
        run = []
        for g in p:
            if low <= g <= high:
                run.append(g)
                continue
            if g >= pause and len(run) >= 21:
                for a, b, o in ((run[-2], run[-1], end), (run[-12], run[-11], mid)):
                    if .6 < b / a < 1.67 and a != b:
                        o.append(b > a)
            run = []
    if len(end) >= 8:
        x = total.setdefault(kind, [])
        x.append((st.fmean(end), st.fmean(mid), len(end)))
for kind, v in total.items():
    n = sum(x[2] for x in v)
    print(f"{kind}: tags {len(v)}, pauses {n}, last gap longer than the one before in {100 * sum(x[0] * x[2] for x in v) / n:.0f}%, ten gaps earlier {100 * sum(x[1] * x[2] for x in v) / n:.0f}%, tags with more at the end {sum(x[0] > x[1] for x in v)}")
