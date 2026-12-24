"""Independent row-level recount for the zero-candidate T-1443 extension."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

data = Path(sys.argv[1])
if sha256(data.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    raise ValueError("Expected the pinned S19A table")
tags = set("sw106a sw114b sw119b sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw115b sw134a".split())
recognized = {"1+1+3", "5R1", "4R2", "10i", "5R2"}
streams = defaultdict(list)
with data.open(encoding="utf-8", newline="") as handle:
    for line, mark in enumerate(csv.DictReader(handle), 2):
        tag = mark["Tag"]
        if tag not in tags:
            continue
        start = float(mark["TsTo"])
        if tag == "sw106a" and start >= 30_655:
            continue
        rec = mark["REC"]
        if rec == "sw061b00":
            rec += str(2 + (start >= 15_000) + (start >= 24_000))
        clicks = int(mark["nClicks"])
        gap_columns = [mark.get("ICI" + str(i), "0") for i in range(1, clicks)]
        numeric = list(map(float, (g or "0" for g in gap_columns)))
        finish = start + sum(numeric) if numeric and all(g > 0 for g in numeric) else None
        streams[tag, rec].append((start, finish, line, mark["Focal"], mark["guy_coda_type"].strip()))

for margin in (0.5, 1):
    stages = Counter()
    reasons = Counter()
    observations = []
    outside = Counter()
    for marks in streams.values():
        focal = sorted([m for m in marks if m[3] == "1.0"], key=lambda m: (m[0], m[2]))
        stages["anchor"] += bool(focal)
        for p, x in zip(focal, focal[1:]):
            if p[1] is None or not (1 <= x[0] - p[1] <= 20) or not p[4] or "NOISE" in p[4].upper():
                stages["anchor"] += 1
                continue
            if any(
                c[2] != boundary[2] and (
                    c[0] == boundary[0] or c[0] < boundary[0] < (c[1] or float("-inf"))
                    or c[1] is None and 0 < boundary[0] - c[0] <= 10
                )
                for boundary in (p, x) for c in marks
            ):
                stages["boundary"] += 1
                continue
            inside = sorted([v for v in marks if p[1] < v[0] < x[0]], key=lambda v: (v[0], v[2]))
            if len({v[0] for v in inside}) < len(inside):
                stages["ties"] += 1
                continue
            if len(inside) <= 1:
                stages["count"] += 1
                continue
            earlier, later = inside[-2:]
            if not (earlier[3] == later[3] == "0.0" and earlier[1] is not None
                    and later[1] is not None and earlier[1] < later[0] and x[0] >= later[1] + margin):
                stages["timing"] += 1
                continue
            form = earlier[4], later[4]
            if form[0] == form[1] and form[0] in recognized:
                reasons["same recognized type"] += 1
            elif all(typ in recognized for typ in form):
                reasons["eligible pair before duplicate checks"] += 1
            elif any(not typ or "NOISE" in typ.upper() for typ in form):
                reasons["blank/noise"] += 1
            else:
                outside[form] += 1
                reasons["typed outside five-form vocabulary"] += 1
            observations.append((x[2], earlier[2], later[2]))
    expected = Counter(anchor=124, boundary=358, count=519, timing=7 if margin == .5 else 11)
    assert stages == expected, (stages, expected)
    assert len(observations) == (11 if margin == .5 else 7)
    assert reasons == Counter({"same recognized type": 9 if margin == .5 else 5,
                               "typed outside five-form vocabulary": 2}), reasons
    assert outside == Counter({("3D", "3D"): 2}), outside
    print(margin, "outside vocabulary:", dict(outside))
    print(margin, "recount:", dict(stages), "last-two forms:", dict(reasons))


# Exercise the prediction and reversal on fictitious opportunities. This is a
# code check, separate from the independent archive recount above.
from dataclasses import replace
from runpy import run_path

method = run_path(str(Path(__file__).with_name("score.py")))
Mark, Case = method["Mark"], method["Case"]
fiction = []
for day in range(1, 5):
    date = f"2026-01-{day:02d}"
    for index in range(10):
        old, latest = ("5R1", "1+1+3") if index % 2 else ("1+1+3", "5R1")
        p = Mark(1, "test", date, 0, .2, (.2,), "4R2", "1.0")
        a = replace(p, row=2, start=1, end=1.2, focal="0.0", form=old)
        b = replace(a, row=3, start=2, end=2.2, form=latest)
        x = replace(p, row=4, start=3, end=3.2, form=latest)
        fiction.append(Case(x, p, a, b, 2.8, 2, Counter(), Counter()))
groups = {case.target.date: case.target.date for case in fiction}
assert all(base > order and reverse > base for _, _, base, order, reverse in method["forecast"](fiction, groups))
fit = method["fit_baseline"](fiction[:-1])
original = fiction[-1]
changed = replace(original, target=replace(original.target, form="10i", end=None))
assert method["baseline"](original, fit) == method["baseline"](changed, fit)
print("Fictitious latest-cue plant and target-feature invariance passed.")
