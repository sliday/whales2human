"""After the score: is the reversed tie real? Usage: attack.py S02.csv S01.csv ms | rhythm | loose | strict | counts"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(2)
way = sys.argv[3]
data = s.load(*sys.argv[1:3])
names = sorted(data)
long = np.log([np.mean([np.mean([np.exp(g).sum() for g in d]) for d in data[k]]) for k in names])
clicks = np.array([np.mean([np.mean([len(g) + 1 for g in d]) for d in data[k]]) for k in names])
if way in ("ms40", "ms70"):  # gaps alike within so many ms, whatever their length
    data = {k: [[np.exp(g) for g in d] for d in v] for k, v in data.items()}
    s.LIKE = int(way[2:]) / 1000
elif way == "rhythm":  # tempo taken out
    data = {k: [[g - np.log(np.exp(g).sum()) for g in d] for d in v] for k, v in data.items()}
elif way == "loose":
    s.LIKE = .30
elif way == "strict":
    s.LIKE = .08
elif way == "counts":  # only the number of clicks
    s.LIKE = 99
h = np.log([s.info(s.bits(data[k])) for k in names])
tie = lambda a, b: np.corrcoef(a, b)[0, 1]
r = tie(h, long)
null = np.array([tie(rng.permutation(h), long) for _ in range(20000)])
drop = [tie(np.delete(h, i), np.delete(long, i)) for i in range(len(h))]
pac = [i for i, k in enumerate(names) if not k.startswith("EC")]
print(f"{way:7s}: bits " + " ".join(f"{k} {np.exp(x):.2f}" for k, x in zip(names, h)) + f" | correlation with duration {r:+.2f}, two-sided p {np.mean(np.abs(null) >= abs(r) - 1e-12):.3f}, without one clan {min(drop):+.2f} to {max(drop):+.2f}, Pacific only {tie(h[pac], long[pac]):+.2f}; with mean clicks {tie(h, clicks):+.2f}")
