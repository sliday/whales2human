"""Three or more of her codas in a row without an answer, against one or two: how much of the gap in repeats is chance or a steady run?

After the score and after @solucas1 had published such a table for #2637, so not blind. Uses score.py. NumPy.
    python3 -I experiments/same-call-again/long_run.py TABLE

Unanswered pairs only. Chance: the others' codas moved in time (score.py, moved), then the runs without an answer counted again."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import score as S  # noqa: E402

D = S.Data(S.sessions(S.load(sys.argv[1])))
T = len(D.types)
F = D.fixed
one = np.ones((D.n, 1))
TERMS = (("raw", one), ("dates", F[:, 7 + T:]), ("dates and whether she had just repeated", np.c_[F[:, [0, 2]], F[:, 7 + T:]]),
         ("dates and the type of the first coda", F[:, 7:]),
         ("dates and all other terms but that one", np.delete(F, [0, 2], 1)), ("all terms of the planned model", F))


def gaps(oth):
    quiet = D.design(oth)[:, 0] == 1
    row = np.zeros(D.n, int)
    for i, q in enumerate(D.pairs):
        if quiet[i]:
            row[i] = 1 + (row[i - 1] if i and D.pairs[i - 1][3] is q[2] else 0)
    long = (row >= 3).astype(float)
    return [(np.linalg.pinv(np.c_[long, X][quiet])[0] @ D.y[quiet]) for _, X in TERMS], quiet, row


real, quiet, row = gaps(D.oth)
for name, i in (("three or more", row >= 3), ("one or two", quiet & (row < 3))):
    print(f"{name:14s} {int(D.y[i].sum())}/{i.sum()} = {100 * D.y[i].mean():.1f}%")
rng = np.random.default_rng(S.SEED + 11)
null = np.array([gaps(D.moved(rng))[0] for _ in range(S.SHIFTS)])
print(f"\n{'taken off':42s} points  chance median  p     95% of chance")
for k, (name, _) in enumerate(TERMS):
    lo, m, hi = 100 * np.percentile(null[:, k], [2.5, 50, 97.5])
    print(f"{name:42s} {100 * real[k]:+5.1f}   {m:+5.1f}         {S.pvalue(null[:, k], real[k]):.2f}  {lo:+.1f} to {hi:+.1f}")
