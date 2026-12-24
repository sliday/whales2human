"""Plan 5: how far does the verdict hang on the random draw? Usage: t05.py EXPERIMENTS_FOLDER S01_CSV S19A_CSV
The published functions choose the calls; only the draws of whole days are repeated here."""
import inspect, random, sys
import numpy as np
sys.path.insert(0, sys.argv[1] + "/tempo-agreement-windows")
import score as p
seen = {}
def keep(rows, vals, groups, records):
    by = {}
    for day, _, i, near, ref in records:
        d = lambda js: sum(abs(vals[i] - vals[j]) for j in js) / len(js)
        by.setdefault(day, []).append(d(ref) - d(near))
    return [sum(v) / len(v) for _, v in sorted(by.items())]
p.score_contrast = keep
for name, load, path in (("S01", p.load_s01_keep_one, sys.argv[2]), ("S19A", p.load_s19a_keep_one, sys.argv[3])):
    out = load(p.Path(path)) if "Path" in str(inspect.signature(load)) else load(path)
    seen[name] = p.analyze_corpus(name, *out)["contrasts"]


def low(steps, seed, draws=1000):
    """The published way: Python's own generator, whole days, the 26th smallest of 1,000 means."""
    r, n = random.Random(seed), len(steps)
    return sorted(sum(steps[r.randrange(n)] for _ in range(n)) / n for _ in range(draws))[int(.025 * draws)]


def other(steps, seed, draws=1000):
    r = np.random.default_rng(seed)
    return np.quantile(np.array(steps)[r.integers(0, len(steps), (draws, len(steps)))].mean(1), .025)


for name, c in seen.items():
    for w in ("W_0_5", "W_5_15"):
        s = c[w]
        a, b = [np.array([f(s, k) for k in range(1000)]) for f in (low, other)]
        long = other(s, 1, 400000)
        print(f"{name:5s}{w:7s} days {len(s)} step {np.mean(s):+.5f} | lower limit: published seed {low(s, p.SEED):+.5f}, NumPy with that seed {other(s, p.SEED):+.5f}, "
              f"400,000 draws {long:+.5f} | above zero with {100 * (a > 0).mean():.1f}% and {100 * (b > 0).mean():.1f}% of 1,000 other seeds", flush=True)
