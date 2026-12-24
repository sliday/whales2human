"""Cross-date verification after withdrawing every example of two labels."""
from collections import Counter
import csv
from contextlib import redirect_stdout
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
from statistics import mean
import sys

import numpy as np


here = Path(__file__).resolve().parent
verifier = here / "id_verifier.py"
assert sha256(verifier.read_bytes()).hexdigest() == (
    "a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d")
v = runpy.run_path(str(verifier))
parent = here / "id_unknown.py"
assert sha256(parent.read_bytes()).hexdigest() == (
    "115013dee296b314b8eedde949dc33a1e3a045ec074d0a4ad2da214b4a2f69f1")
sys.argv = [str(parent), sys.argv[1], str(here/"id_waveform.py"), str(here/"id_pulse.py")]
with redirect_stdout(sys.stderr):
    u = runpy.run_path(str(parent))

day, y, keep = u["days"], u["y"], u["keep"]
x = v["features"](u["p"])
assert x.shape == (231, 40)
names = sorted(set(y[keep]))
assert names == ["5560", "5561", "5703", "5727"]
pairs = list(combinations(names, 2))
dates = sorted(set(day[keep]))
results = {}
for d in sorted(set(day)):
    print("available", d, *sorted(Counter(y[day == d]).items()))


def score(filename, extra):
    with (here/filename).open("w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["removed", "date", "clip", "label", "issued"])
        for omit in [()] + pairs:
            rows = results[omit] = []
            for d in dates:
                train = (day != d) & ~np.isin(y, omit + extra)
                test = (day == d) & keep
                assert set(y[train]) == set(y) - set(omit + extra)
                pred, support = v["verify"](x[train], y[train], day[train], x[test])
                for i, a, b in zip(np.array(u["g"]["idx"])[test], y[test], pred):
                    writer.writerow(["+".join(omit), d, i, a, b])
                    rows.append((d, a, b))
            assert len(rows) == 190


def rate(rows, labels, condition):
    return mean(mean(mean(int(condition(a, b)) for t, a, b in rows
                          if t == d and a == label)
                     for d in sorted({t for t, a, b in rows if a == label}))
                for label in sorted(labels))


def issued(a, b):
    return b is not None


def hit(a, b):
    return a == b


def report(pair, drop):
    rows = [r for r in results[pair] if r[0] != drop]
    rest = sorted(set(names) - set(pair))
    absent = [r for r in rows if r[1] in pair]
    known = [r for r in rows if r[1] in rest]
    false = sum(b is not None for t, a, b in absent)
    correct = sum(a == b for t, a, b in known)
    wrong = sum(a != b and b is not None for t, a, b in known)
    f = rate(rows, pair, issued)
    c = mean(rate([r for r in results[tuple(sorted([a, partner]))] if r[0] != drop],
                  [a], issued) for a in pair for partner in rest)
    h = rate(rows, rest, hit)
    n = rate(rows, rest, issued)
    print("+".join(pair), drop, len(absent), false, len(known), correct, wrong,
          *(f"{value:.5f}" for value in (f, c, c-f, h, h/n if n else np.nan)))


score("id-missingfamily-decisions.csv", ())
print("removed dropped absent false retained hit wrong equal_false control saved equal_hit equal_precision")
for pair in pairs:
    for drop in [None] + dates:
        report(pair, drop)
print("intact partition date pair_n other_n issued binary_hit exact_hit")
for pair in pairs[:3]:
    for d in [None] + dates:
        rows = [(a,b) for t,a,b in results[()] if t == d or d is None]
        n = sum(a in pair for a,b in rows)
        print("+".join(pair), d, n, len(rows)-n, sum(b is not None for a,b in rows),
              sum(b in names and (a in pair)==(b in pair) for a,b in rows),
              sum(a==b for a,b in rows))

print("primary confusion (actual issued count)")
for (a, b), n in sorted(Counter((str(a), str(b)) for _, a, b in results[pairs[0]]).items()):
    print(a, b, n)
print("diagnostic additionally remove 5130")
score("id-missingfamily-reduced.csv", ("5130",))
for pair in pairs:
    for drop in [None] + dates:
        report(pair, drop)
