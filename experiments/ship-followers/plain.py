"""Asked by the review: how far do the plain percentages differ between short and long gaps when nobody follows?

python3 -I plain.py TABLE REPORT_DIR [n]      needs numpy; chosen after the score, uses the made-up whales of follow.py

Extra points = % of western neighbours with whales after whales at the eastern one, less the same % after none.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from follow import *

day, S, H, pos = load(sys.argv[1], sys.argv[2], True); V = Survey(day, pos); n = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
SHORT, LONG = [V.v & V.near & m for m in (V.gap == 1, V.gap >= 3)]


def points(S, f):
    a, b = S[:, V.i][f] == 1, S[:, V.j][f]
    return 100 * (b[a].mean() - b[~a].mean())


a, b = points(S, SHORT), points(S, LONG)
print(f'real survey: extra points 1 day apart {a:.0f}, 3 or more {b:.0f}, difference {a - b:.0f}; {n} made-up surveys a line')
for nm, w in (('no following, roam 60 km', {}), ('no following, groups of 3', dict(group=3)), ('5% follow, .9 a day, lost in port', dict(f=.9, who=.05, port=0)),
              ('30% follow, .9 a day, lost in port', dict(f=.9, who=.3, port=0)), ('30% follow, .9 a day, kept in port', dict(f=.9, who=.3))):
    sea = Sea(V, S, np.random.default_rng(hash_('plain ' + nm))); s = sea.tune(**w)
    q = np.array([(points(X, SHORT), points(X, LONG)) for X in (sea.survey(s, **w) for _ in range(n))]); d = q[:, 0] - q[:, 1]
    print(f'{nm:36s} 1 day {q[:, 0].mean():3.0f}, 3 or more {q[:, 1].mean():3.0f}, difference {d.mean():3.0f} (middle 95% {np.quantile(d, .025):.0f} to {np.quantile(d, .975):.0f}) | '
          f'as large as the real difference {(d >= a - b).mean():.3f} | 1 day as low as real {(q[:, 0] <= a).mean():.3f}, as high {(q[:, 0] >= a).mean():.3f}', flush=True)
