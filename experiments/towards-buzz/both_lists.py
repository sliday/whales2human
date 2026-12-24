"""Chosen after the scores: do the click lists of two tags ever hold the same buzz?

python -I both_lists.py D

Ten gaps in a row under 0.1 s on one list, each repeated by the other list to 2 ms, less than 2.5 s away. Stretches less than 1 s apart are one.
The true clock is set beside clocks wrong by 61 and 307 s, both ways. No click time is printed."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_dates as od  # noqa: E402

RUN, EXACT = 10, .002


def stretches(x, y):
    gx, gy, hit = np.diff(x), np.diff(y), []
    fast = [np.flatnonzero(np.convolve(g < .1, np.ones(RUN), "valid") == RUN) for g in (gx, gy)]
    when = y[fast[1]]
    for i in fast[0]:
        for j in fast[1][np.searchsorted(when, x[i] - 2.5):np.searchsorted(when, x[i] + 2.5)]:
            if abs(gx[i] - gy[j]) < EXACT and (abs(gx[i:i + RUN] - gy[j:j + RUN]) < EXACT).all():
                hit.append(x[i])
                break
    return int(len(hit) > 0) + int((np.diff(hit) > 1).sum())


folder = Path(sys.argv[1])
clicks, _ = od.tb.read(folder)
more, _, dates, _ = od.load(folder)
for lists, groups in ((clicks, od.tb.NEAR), (more, dates)):
    for group in groups.values():
        names = list(group)
        for n, a in enumerate(names):
            for b in names[n + 1:]:
                x, y = lists[a][0] + group[a], lists[b][0] + group[b]
                print(f"   {a} and {b[5:]}: {stretches(x, y)} at the true clock, {[stretches(x, y + w) for w in (61, -61, 307, -307)]} at wrong ones", flush=True)
