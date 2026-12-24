"""Reviewer's attack on the error rates. Uses the author's own made-up whales (follow.py) and changes one thing at a time.
python3 -I review_worlds.py TABLE REPORT_DIR [n]      needs numpy
Columns: mean day link | share called YES, NO | mean likeness 1 day apart and 3 or more | share with 1-day likeness as low as the real one"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from follow import *

day, S, H, pos = load(sys.argv[1], sys.argv[2], True); V = Survey(day, pos); n = int(sys.argv[3]) if len(sys.argv) > 3 else 400
z1, _, z3 = V.simple(S)

class Shy(Sea):
    """As Sea, but each whale at the ship is seen only with chance `show` that day. It still goes along."""
    def year(self, k, scale, f=0, who=1., port=1., roam=60, days=5, reach=15, show=1., copy=0.):
        R, V = self.R, self.V; c = None
        m = R.poisson(self.dens.sum() * 5 / (2 * reach) * self.yf[k] * scale); c = R.choice(self.grid, m, p=self.dens / self.dens.sum())
        dev = R.normal(0, roam, m); w = np.zeros(m, bool); goes = R.random(m) < who; a = math.exp(-1 / days); pv = None; out = {}
        for i in V.order[k]:
            if pv is not None:
                g = int(V.day[k, i] - V.day[k, pv]); w &= goes & (R.random(m) < f ** g * (port if g > 3 else 1))
                r = a ** g; dev = dev * r + R.normal(0, roam * math.sqrt(1 - r * r), m)
            w = w | (np.abs(c + dev - V.x[i]) < reach); c = np.where(w, V.x[i], c); dev = np.where(w, 0, dev)
            out[i] = bool((w & (R.random(m) < show)).any())
            if copy and pv is not None and i == pv + 1 and V.day[k, i] - V.day[k, pv] > 2 and R.random() < copy: out[i] = out[pv]
            pv = i
        return out

F = dict(f=.9, who=.3, port=0)
W = [('no following (author: roam 60 km)', {}),
     ('30% follow, .9 a day, lost in port (author)', F),
     ('30% follow, .7 a day (about 3 days)', dict(F, f=.7)), ('30% follow, .5 a day (about 2 days)', dict(F, f=.5)),
     ('30% follow, .9, each seen on half its days', dict(F, show=.5)), ('30% follow, .9, each seen 1 day in 4', dict(F, show=.25)),
     ('30% follow, .9, whales reach the ship from 30 km', dict(F, reach=30)), ('30% follow, .9, reach 30 km, roam 100 km', dict(F, reach=30, roam=100)),
     ('PLANT 30% follow, long-gap places alike, 1 in 3 copied', dict(F, copy=1 / 3)), ('PLANT 30% follow, long-gap places alike, 1 in 2 copied', dict(F, copy=.5)),
     ('PLANT no following, long-gap places alike, 1 in 3', dict(copy=1 / 3))]
print(f'real survey: day link {V.link(S):.3f}, likeness 1 day apart {z1:.3f}, 3 or more {z3:.3f}; {n} made-up surveys a line')
for nm, w in W:
    sea = Shy(V, S, np.random.default_rng(hash_('review ' + nm))); s = sea.tune(**w); q = []; c = collections.Counter()
    for _ in range(n):
        X = sea.survey(s, **w); a = V.verdict(X); z = V.simple(X); c[a[0]] += 1; q.append((a[1], z[0], z[2], X.sum() / V.ok.sum()))
    q = np.array(q)
    print(f"{nm:56s} days {q[:, 3].mean():.2f} | link {q[:, 0].mean():5.2f} | YES {c['YES'] / n:.3f} NO {c['NO'] / n:.3f} | 1 day {q[:, 1].mean():.2f}, 3+ {q[:, 2].mean():.2f} | "
          f"as low as real, 1 day {(q[:, 1] <= z1).mean():.3f}; 3+ as high as real {(q[:, 2] >= z3).mean():.3f}", flush=True)
