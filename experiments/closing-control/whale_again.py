"""T-1661 on whales once more, without the listener's own last kind in the model. Rule: whale-plan.md. whale_again.py retag.csv"""
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "closing-word"))
import closing_word as cw  # noqa: E402

D = cw.load(sys.argv[1])
for name, limit in (("as published, ten minute rule on", cw.NEXT), ("ten minute rule off, decides nothing", np.inf)):
    cw.NEXT = limit
    rows = cw.decisions(D)
    for how, R in (("own kind in the model", rows), ("own kind out", [(*r[:5], [*r[5][:4], 0.0, 0.0], r[6]) for r in rows])):
        S = cw.Score(R)
        z, p, r = S.test(np.random.default_rng(20261224))
        print(f"{name}, {how}: {len(S.y)} decisions, {int(S.y.sum())} silences, p {p:.4f}, gain {S.gain()[1]:+.4f}")
        for c, q in enumerate(cw.KINDS):
            x = S.k == c
            print(f"   {q:22s} {int(S.y[x].sum()):3d}/{x.sum():3d}  {100 * S.points(r)[c]:+.1f} points, z {z[c]:+.2f}")
