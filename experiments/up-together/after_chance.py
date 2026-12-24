"""Which chance can be trusted? Chosen after the score. Made-up whales with no link, and with one, judged by both dealings.
python3 -I after_chance.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import up_together as u  # noqa: E402

src = Path(__file__).with_name("after.py").read_text()
space = dict(u=u, np=np)
exec(src[src.index("def fitting("):src.index("def line(")], space)      # the same function, without running after.py
fitting = space["fitting"]


def meet_on(d, rng, q, reach=10.0):
    """Whales that meet, and then rest for as long as they would have: all later dives of the one that came up early move along"""
    d = {w: v.copy() for w, v in d.items()}
    at = {w: 0 for w in d}
    while any(at[w] < len(v) for w, v in d.items()):
        w = min((x for x in d if at[x] < len(d[x])), key=lambda x: d[x][at[x], 1])       # the next end of all
        i, end = at[w], d[w][at[w], 1]
        for x, v in d.items():
            k = at[x]
            if x != w and k < len(v) and v[k, 0] < end < v[k, 1] < end + reach and rng.random() < q:
                cut = min((v[k, 1] - end) * rng.uniform(.8, 1), v[k, 1] - v[k, 0] - 8)
                if cut > 0:
                    v[k, 1] -= cut
                    v[k + 1:] -= cut
        at[w] += 1
    return d


d, lo, hi = u.load(u.MARCH)
rng = np.random.default_rng(3)
worlds = [("no link, whole records slid", lambda w: w), ("meet in 16%", lambda w: u.meet(w, rng, .16)), ("meet in 16%, later dives move along", lambda w: meet_on(w, rng, .16)),
          ("meet in 30%, later dives move along", lambda w: meet_on(w, rng, .3)), ("no link below, wait at the surface, 0.9", lambda w: u.leave(w, rng, .9))]
for name, world in worlds:
    got = []
    for _ in range(100):
        w = world(u.slid(d, rng))
        r = u.joint(w, lo, hi)[1]
        row = [r]
        for f in (u.deal, fitting):
            null = np.array([u.joint(f(w, rng), lo, hi)[1] for _ in range(150)])
            row += [null.mean(), u.tail(r, null)]
        got.append(row)
    g = np.array(got)
    print(f"{name:42s} apart {g[:, 0].mean():.1f}; planned dealing {g[:, 1].mean():.1f}, p <= .025 in {(g[:, 2] <= .025).mean():.0%}, <= .05 in {(g[:, 2] <= .05).mean():.0%}; "
          f"fitting dealing {g[:, 3].mean():.1f}, {(g[:, 4] <= .025).mean():.0%}, {(g[:, 4] <= .05).mean():.0%}", flush=True)
