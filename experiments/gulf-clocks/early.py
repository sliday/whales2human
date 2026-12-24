"""After the review of #1669: is the clustering without the leaning pair strongest soon after tagging? early.py DIR

Depth with each tag's surface at zero, events within 120 s. First the five pairs without 4405841 and 4405963, then, asked for in the review of #1795, all six pairs and
that pair alone. Hours count from the start of the window, which is three hours
after the last tagging.
"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gulf_clocks as m  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    from after import corrected  # noqa: E402

ev = corrected(sys.argv[1])[0]
LEANS = (1, 3)
rng = np.random.default_rng(m.SEED + 4)
moves = [m.slide(rng) for _ in range(4999)]


def hours(pairs, kind, move=(0, 0, 0, 0)):
    """hours in the window of all events, and which of them have the companion's within 120 s"""
    t, hit = [], []
    for i, j in pairs:
        a, b = ev[i][kind] + move[i], ev[j][kind] + move[j]
        a = a[(a >= m.START) & (a < m.STOP)]
        t.append((a - m.START) / 3600)
        hit.append(abs(b[None] - a[:, None]).min(1) <= 120)
    return np.concatenate(t), np.concatenate(hit)


for name, pairs in (("without the pair 4405841 and 4405963", [p for p in m.PAIRS if p != LEANS]), ("all six pairs", m.PAIRS), ("that pair alone", [LEANS])):
    print(name)
    for kind, what in enumerate(("departures", "arrivals")):
        t, hit = hours(pairs, kind)
        null = [hours(pairs, kind, v) for v in moves]
        for lo, hi in ((0, 51), (0, 6), (6, 51), (0, 12), (12, 51), (0, 25), (25, 51)):
            n = hit[(t >= lo) & (t < hi)].sum()
            c = np.array([h[(s >= lo) & (s < hi)].sum() for s, h in null])
            print(f"  {what}, hour {lo:2d} to {min(hi, 50):2d}: {n} of {((t >= lo) & (t < hi)).sum()}, by chance {c.mean():.1f}, p {(1 + (c >= n).sum()) / 5000:.4f}")
