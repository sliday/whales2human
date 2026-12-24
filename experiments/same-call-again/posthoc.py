"""Checks chosen after the score. Uses score.py. NumPy.
    python3 -I experiments/same-call-again/posthoc.py TABLE
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import score as S  # noqa: E402

DRAWS = 1000


def line(name, D, keep=None, X=None):
    """Effect, the 95% range by date jackknife, and p by moving the others."""
    rng = np.random.default_rng(S.SEED + 3)
    keep = np.ones(D.n, bool) if keep is None else keep
    X = D.design(D.oth) if X is None else X
    e = D.weights(X, keep) @ D.y
    null = np.array([D.weights(D.design(D.moved(rng)), keep) @ D.y for _ in range(DRAWS)])
    days = [d for d in D.days if (keep & (D.day == d)).any()]
    j = np.array([(D.weights(X, keep & (D.day != d)) @ D.y)[0] for d in days])
    se = np.sqrt((len(j) - 1) / len(j) * np.sum((j - j.mean()) ** 2))
    quiet = X[:, 0] == 1
    print(f"{name:44s} {100 * e[0]:+5.1f} ({100 * (e[0] - 1.96 * se):+.1f} to {100 * (e[0] + 1.96 * se):+.1f})"
          f"  p {S.pvalue(null[:, 0], e[0]):.2f}  chance +-{196 * null[:, 0].std():.1f}"
          f"  pairs {(keep & quiet).sum()} + {(keep & ~quiet).sum()}")


tags = S.load(sys.argv[1])
runs = S.sessions(tags)
D = S.Data(runs)
line("as planned", D)
X = D.design(D.oth)
line("only 1+1+3 first", D, np.array([q[2].type == "1+1+3" for q in D.pairs]))
line("other types first", D, np.array([q[2].type != "1+1+3" for q in D.pairs]))

y = D.y
D.y = np.array([q[2].n == q[3].n for q in D.pairs], float)
line("same number of clicks", D)
D.y = y

fixed = D.fixed
gap = np.array([q[5] for q in D.pairs])
D.fixed = np.c_[fixed, np.array([gap > g for g in (1.5, 2.5, 3.5, 5, 8, 14)], float).T]
line("silence in classes as well", D)
D.fixed = fixed

over = X[:, 3:5].sum(1) > 0
answered = X[:, 0] == 0
print("\nraw repeats, model-free")
for name, i in (("unanswered, no overlap", ~answered & ~over), ("unanswered, overlap", ~answered & over),
                ("answered, no overlap", answered & ~over), ("answered, overlap", answered & over)):
    print(f"  {name:26s} {int(D.y[i].sum())}/{i.sum()} = {100 * D.y[i].mean():.1f}%")
# How long has she been unanswered? Count of her last calls in a row that got nothing.
row = np.zeros(D.n, int)
for i, q in enumerate(D.pairs):
    if X[i, 0]:
        row[i] = 1 + (row[i - 1] if i and D.pairs[i - 1][3] is q[2] else 0)
for k in (0, 1, 2, 3, 4):
    i = row == k if k < 4 else row >= 4
    print(f"  {k}{'+' if k == 4 else ''} calls in a row unanswered  {int(D.y[i].sum())}/{i.sum()} = {100 * D.y[i].mean():.1f}%")

print()
for w in (15., 60.):
    S.WAIT = w
    line(f"pairs up to {w:.0f} s apart", S.Data(runs))
S.WAIT = 30.
