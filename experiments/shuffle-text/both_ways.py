"""T-1038 with its control cue turned both ways. The study's own functions and fits. Needs NumPy.

python3 -B experiments/shuffle-text/both_ways.py Supplementary_data.Rdata
The decoder checks the SHA-256 of the file.
"""
import collections
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import buzz_time_direction as study
from buzz_rdx import read_table

events, _ = study.select(read_table(pathlib.Path(sys.argv[1])))
study.score(events)
rmse = lambda name: float(np.sqrt(study.weights_mse(events, name)))
print("published: joint {:.3f}, past {:.3f}, rotated {:.3f}".format(*map(rmse, ("pred_joint", "pred_past", "pred_rotated"))))

rows = []                                                 # one sequence for each recipient, with the fit that did not see its pair
for pair, names in study.PAIRS.items():
    predict = study.fit([e for e in events if e["pair"] != pair], "past")[0]
    for who in names:
        seq = sorted((e for e in events if e["pair"] == pair and e["recipient"] == who), key=lambda e: e["t"])
        if seq:
            for e in seq:
                e["by"] = [predict({**e, "past": v}) for v in (0, 1)]
            rows.append(seq)


def turned(k):
    """Each row gets the buzz of the row k places earlier (k < 0: later) within its recipient."""
    for seq in rows:
        for i, e in enumerate(seq):
            e["turned"] = e["by"][seq[(i - k) % len(seq)]["past"]]
    return rmse("turned")


gaps = collections.Counter("one minute" if abs(b["t"] - a["t"] - 60) <= .001 else "longer" for seq in rows for a, b in zip(seq, seq[1:]))
gaps["wrap"] = len(rows)
print("next scored row:", dict(gaps), "of", len(events))
moved = [sum(seq[i]["past"] != seq[(i + d) % len(seq)]["past"] for seq in rows for i in range(len(seq))) for d in (1, -1)]
print(f"rows whose flag differs: from the next row {moved[0]}, from the row before {moved[1]}")
print(f"buzz of the next row {turned(-1):.4f}, of the row before {turned(1):.4f}, own {turned(0):.4f}")
short = min(map(len, rows))
errors = np.array([turned(k) for k in range(1, short)])
print(f"all offsets 1 to {short - 1}: {errors.min():.4f} to {errors.max():.4f}, median {np.median(errors):.4f}; "
      f"as good as the own buzz or better in {(errors <= turned(0) + 1e-12).sum()} of {len(errors)}")
print(f"offsets -10 to 10: " + " ".join(f"{k}:{turned(k):.4f}" for k in range(-10, 11)))
