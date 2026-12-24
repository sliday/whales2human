"""After the independent check: is the change larger at the turn than at false turns in the same rests?

Usage: false_turns.py S06_DIR   Pieces of 60 or 90 s, 20 s away from the (false) turn. False turns before the true one lie
wholly in the time head down, those after it wholly head up. Sign flips over rests.
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np

sys.argv.append("--none")
spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rests = [r for r in s.rests(s.TURN) if r[2] not in s.WEAK]
for piece in (60, 90):
    s.NEAR, s.FAR = 20, 20 + piece
    rows = []
    for r in rests:
        a, d, t = r[4], r[5], r[6]
        true = s.step(r, t)
        before = [s.step(r, x) for x in range(a + 30 + s.FAR, t - 20 - s.FAR + 1, 10)]
        after = [s.step(r, x) for x in range(t + 20 + s.FAR, a + d - 30 - s.FAR, 10)]
        rows.append((true, np.nanmean(before) if np.isfinite(before).any() else np.nan, np.nanmean(after) if np.isfinite(after).any() else np.nan))
    q = 100 * np.array(rows)
    print(f"pieces of {piece} s: at the turn {np.nanmean(q[:, 0]):+.1f}%, false turns head down {np.nanmean(q[:, 1]):+.1f}% ({np.isfinite(q[:, 1]).sum()} rests), head up {np.nanmean(q[:, 2]):+.1f}% ({np.isfinite(q[:, 2]).sum()} rests)")
    for k, word in ((1, "head down"), (2, "head up")):
        v = q[:, 0] - q[:, k]
        v = v[np.isfinite(v)]
        signs = np.array(list(itertools.product((1, -1), repeat=len(v))))
        print(f"   true turn above false ones {word}: {v.mean():+.1f}% in {len(v)} rests, larger in {(v > 0).sum()}, two-sided p {np.mean(np.abs(signs @ v) >= abs(v.sum()) - 1e-9):.4f}")
