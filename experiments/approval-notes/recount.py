"""Four of the notes, counted again from the tables. See README.md.

python3 experiments/approval-notes/recount.py INPUTS > experiments/approval-notes/recount.txt
INPUTS holds S01, S02, S03, S19A and S782M as experiments/arrows.py and experiments/greeting/score.py name them. The two programs
are used without a change and check the versions of their files. Needs NumPy and pandas.
"""
import collections
import contextlib
import csv
import hashlib
import importlib.util
import io
import pathlib
import sys

import numpy as np

root, inputs = pathlib.Path(__file__).resolve().parents[1], pathlib.Path(sys.argv[1])


def load(name):
    spec = importlib.util.spec_from_file_location(pathlib.Path(name).stem, root / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


arrows = load("arrows.py")
cases, gain, falls = arrows.features(arrows.releases(inputs, inputs)["S19A"], False)
right = {"smoother": np.where(gain == 0, .5, gain < 0), "descending": (falls > 0) * 1.}
days = sorted({c[0] for c in cases})
lead = np.array([np.mean([(right["smoother"] - right["descending"])[k] for k, c in enumerate(cases) if c[0] == d]) for d in days]) * 100
top = lead.argmax()
print(f"#791   smoother minus descending, {len(days)} dates: {lead.mean():+.2f} points. {days[top]}: {lead[top]:+.1f}. Mean of the others: {np.delete(lead, top).mean():+.2f}")

rows = [line.split() for line in (root / "id-tailgate-results.txt").read_text(encoding="utf8").splitlines()]
for r in rows:
    if r[:2] in (["all", "profile"], ["clean", "profile"]) and r[2:4] == ["none", ".10"]:
        print(f"#1802  {'without overlaps' if r[0] == 'clean' else 'all clips':16} {r[4]}: {r[7]} of {r[6]} known clips named rightly, {int(r[7]) / int(r[6]):.0%}, goal 25%")

path = inputs / "S19A" / "retag.csv"
assert hashlib.sha256(path.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
with path.open(encoding="utf-8-sig", newline="") as f:
    marks = list(csv.DictReader(f))
stray = [(i, m["Tag"], m["nClicks"], m["ICI40"]) for i, m in enumerate(marks, 2) if int(m["nClicks"]) < 41 and float(m["ICI40"] or 0) > 0]
print("#1244  calls of fewer than 41 clicks with a value in ICI40 (row, tag, clicks, seconds):", stray)
print("       calls of 42 clicks or more (row, tag, clicks):", [(i, m["Tag"], m["nClicks"]) for i, m in enumerate(marks, 2) if int(m["nClicks"]) > 41])

greeting = load("greeting/score.py")
sys.argv = sys.argv[:1]
with contextlib.redirect_stdout(io.StringIO()):
    kept = greeting.read([inputs / "S02" / "pacific_coda_data.csv", next((inputs / "S782M").glob("*.csv"))])
kinds = [k for sea, _, k in kept if sea == "Pacific"]
print(f"#1479  Pacific days scored: {len(kinds)}, calls without a type on them: {sum((k == 'none').sum() for k in kinds)}")

onset = load("onset-and-form.py")
with (onset.CONTEXT / "retag_context.csv").open(encoding="utf-8-sig") as f:
    context = list(csv.DictReader(f))
with (onset.CONTEXT / "deployments.csv").open(encoding="utf-8-sig") as f:
    tags = {t["tag"]: t for t in csv.DictReader(f)}


class Kept(collections.Counter):
    """Notes the flag of each call that the program counts as disputed."""
    flags = collections.Counter()

    def __setitem__(self, key, value):
        if key == "dual":
            self.flags[sys._getframe(1).f_locals["c"]["dual_credit"]] += 1
        super().__setitem__(key, value)


list(onset.segments(marks, context, tags, Kept()))
print("#1244  flags of the calls counted as disputed:", dict(Kept.flags), "blank flags in the file:", [(c["row"], c["tag"]) for c in context if c["dual_credit"] == ""])
