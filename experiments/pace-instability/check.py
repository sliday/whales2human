"""Independent table-based check. No imports from score.py."""
import csv
import json
from collections import defaultdict
from math import log
from pathlib import Path
from statistics import mean, median

import numpy as np

root = Path(__file__).resolve().parents[1]
noise = {}
eligible = 0
for line in (root / "california-rate-coupling-pairs.jsonl").read_text().splitlines():
    p = json.loads(line)
    noise[p["file"]] = p["noise_db"]
    for t in range(12, 108, 2):
        if t+13 <= p["dur_s"] and all(sum(t-12 <= s < t for s in p[r]) >= 2
                                      for r in ("tA", "tB")):
            eligible += 1

cells = defaultdict(list)
with (root / "california-rate-coupling-rows.tsv").open() as f:
    for r in csv.DictReader(f, delimiter="\t"):
        cells[r["date"], r["file"], r["pair_id"].split(">")[1], int(float(r["t0"]))].append(r)
print("active and published", eligible, sum(map(len, cells.values())))
assert eligible == sum(map(len, cells.values())) == 4008 and len(cells) == 1895


def level(r, column):
    return log((int(r[column])+.5)/6)


days = defaultdict(list)
for (d, file, role, t), group in cells.items():
    e, l, y = [level(group[0], k) for k in ("cB_e", "cB_l", "cB_p")]
    n = noise[file]
    a = [level(r, "cA_e") for r in group]
    b = [level(r, "cA_l") for r in group]
    days[d].append([1, e, l, abs(e-l), median(n[t-12:t-6]), median(n[t-6:t]),
                    log(len(group)), mean(a), mean(b), mean(abs(x-z) for x, z in zip(a, b)),
                    abs(y-l), int(group[0]["cB_p"]) == 0])

# Average normal equations over dates. Partition loss differences after scoring.
results = []
for d, test in sorted(days.items()):
    train = [np.array(rows) for name, rows in days.items() if name[:4] != d[:4]]
    test = np.array(test)
    loss = []
    for width in (9, 10):
        gram = sum(m[:, :width].T @ m[:, :width]/len(m) for m in train)
        rhs = sum(m[:, :width].T @ m[:, 10]/len(m) for m in train)
        coef = np.linalg.solve(gram, rhs)
        loss.append((test[:, 10] - test[:, :width] @ coef)**2)
    gain = loss[0]-loss[1]
    empty = test[:, 11].astype(bool)
    results.append([loss[0].mean(), loss[1].mean(), gain[empty].sum()/len(test),
                    gain[~empty].sum()/len(test), empty.sum()])
    print(d, len(test), f"{gain.mean():+.7f}", int(empty.sum()))
scores = np.mean(results, axis=0)
print("MSEs, gain contributions zero / nonzero", *[f"{v:.8f}" for v in scores[:4]])
print("zero outcomes", int(sum(row[-1] for row in results)))
np.testing.assert_allclose(scores[:2], [0.63796732, 0.64667970], atol=1e-8, rtol=0)

# Supplement: cross-reference each published key against track birth times.
ready = {}
for line in (root / "california-rate-coupling-pairs.jsonl").read_text().splitlines():
    p = json.loads(line)
    ready[p["file"], p["pair_id"]] = max(
        next((x for x in p[k][14:] if x-p[k][0] >= 30), float("inf"))
        for k in ("tA", "tB"))
mature = [sum(t > ready[file, r["pair_id"]] for r in group)
          for (_, file, _, t), group in cells.items()]
print("prior support: windows and recipient times", sum(mature), sum(map(bool, mature)))
assert (sum(mature), sum(map(bool, mature))) == (2006, 1012)
