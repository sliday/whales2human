"""After the score: is lateness better measured against the jitter of the same whale? Exploration.

Usage: python3 -I experiments/late-click/after.py clall.txt ListOfTagsUsed.txt
Same clicks, folds, baseline and scoring as score.py. Lateness is divided by the usual size of the lateness of
the same tag so far (only clicks already past), and the model is given no other new information.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
data = s.read(*sys.argv[1:3])
for d in data:
    x = d["cue"][:, [0, 2]]
    past = np.cumsum(np.abs(x[:, 0])) - np.abs(x[:, 0])
    size = (past + 50 * .04) / (np.arange(len(x)) + 50)  # starts at 4%, a guess worth 50 clicks
    z = np.clip(x / size[:, None], -6, 6)
    d["own"] = np.c_[z[:, 0], np.maximum(z[:, 0], 0) ** 2, z[:, 1], np.maximum(z[:, 1], 0) ** 2]
    d["jitter"] = np.abs(x[:, 0]).mean()
rng = np.random.default_rng(1)
blocks = sorted({d["block"] for d in data})
fold = dict(zip(rng.permutation(blocks), np.arange(len(blocks)) % 5))
rows = [dict(tag=d["tag"], sea=d["sea"], block=d["block"], jitter=d["jitter"]) for d in data]
for name, parts in (("base", ("base",)), ("late", ("base", "own"))):
    join = [np.hstack([d[p] for p in parts]) for d in data]
    for f in range(5):
        train = [i for i, d in enumerate(data) if fold[d["block"]] != f]
        x, y = np.vstack([join[i] for i in train]), np.concatenate([data[i]["stop"] for i in train]).astype(float)
        m, sd = x.mean(0), x.std(0)
        b = s.fit(np.c_[np.ones(len(x)), (x - m) / sd], y)
        for i, d in enumerate(data):
            if fold[d["block"]] == f:
                p = np.clip(1 / (1 + np.exp(-np.c_[np.ones(len(join[i])), (join[i] - m) / sd] @ b)), 1e-6, 1 - 1e-6)
                y1 = d["stop"]
                rows[i][name + "_loss"] = -np.mean(np.where(y1, np.log(p), np.log(1 - p)))
                rows[i][name + "_area"] = s.area(p, y1)
                rows[i][name + "_right"] = y1[np.argsort(-p, kind="stable")[: y1.sum()]].mean()
r = pd.DataFrame(rows)
code = pd.factorize(r.block)[0]


def show(label, v):
    draws = []
    for _ in range(4000):
        w = np.bincount(rng.integers(code.max() + 1, size=code.max() + 1), minlength=code.max() + 1)[code]
        draws.append((w * v).sum() / w.sum())
    lo, hi = np.quantile(draws, [.025, .975])
    print(f"{label:50} {v.mean():+.3f} ({lo:+.3f} to {hi:+.3f}), above zero in {100 * (v > 0).mean():.0f}% of tags")


show("gain in log loss, thousandths of a nat per click", 1000 * (r.base_loss - r.late_loss).values)
show("rise of the area under the curve", (r.late_area - r.base_area).values)
print(f"area {r.base_area.mean():.3f} to {r.late_area.mean():.3f}, right alarms {100 * r.base_right.mean():.1f}% to {100 * r.late_right.mean():.1f}%")
for sea, q in r.groupby("sea"):
    print(f"   {sea:14} tags {len(q):2}, jitter of the beat {100 * q.jitter.mean():.1f}%, area {q.base_area.mean():.3f} to {q.late_area.mean():.3f}, right alarms {100 * q.base_right.mean():.0f}% to {100 * q.late_right.mean():.0f}%")
# the same chance as in check.py, but only against clicks of the same tag, length of series and depth
out = []
for d in data:
    late = d["cue"][:, 0] > np.log(1.05)
    cell = np.floor(d["base"][:, 0] * 4).astype(int) * 100 + np.floor(d["base"][:, 4] * 5).astype(int)
    seen = want = 0
    for c in np.unique(cell[d["stop"] & late]) if (d["stop"] & late).any() else []:
        m = cell == c
        if (~late[m]).sum() >= 20:
            seen += (d["stop"] & late & m).sum()
            want += late[m].sum() * d["stop"][m & ~late].mean()
    if want > 0:
        out.append(seen / want)
print(f"same tag, same length of the series and depth: a pause after a late gap is {np.median(out):.1f} times as likely (median of {len(out)} tags), above 1 in {np.sum(np.array(out) > 1)}")
