"""Does the merged result T-1376 (neighbouring pauses are alike) need pauses so long that a whole dive may be missing? long_pauses.py CLALL.TXT

Pauses above a limit are taken out together with their two neighbour pairs. Chance: the remaining pauses of a tag in random order."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dive-memory"))
import dive_memory as d  # noqa: E402


def alike(x, keep, rng, n=4999):
    if keep.sum() < 4:
        return None
    r, place = d.ranks(x[keep]), np.cumsum(keep) - 1
    pair = np.flatnonzero(keep[1:] & keep[:-1])
    if len(pair) < 2:
        return None
    a, b, R = place[pair], place[pair + 1], rng.permuted(np.tile(r, (n, 1)), axis=1)
    return (r[a] * r[b]).mean(), (R[:, a] * R[:, b]).mean(1)


data = {t: v["pause"] / 60 for t, v in d.load(sys.argv[1]).items()}
for limit in (np.inf, 180, 120, 90, 60):
    rng, q = np.random.default_rng(1), []
    for x in data.values():
        q.append(alike(x, x <= limit, rng))
    q = [v for v in q if v]
    got, null = np.mean([v[0] for v in q]), np.mean([v[1] for v in q], 0)
    print(f"pauses up to {limit} min ({sum((x > limit).sum() for x in data.values())} left out), {len(q)} tags: "
          f"neighbours {got:+.3f}, random order {null.mean():+.3f}, p {(1 + (null >= got - 1e-12).sum()) / 5000:.4f}")
