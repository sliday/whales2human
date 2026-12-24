"""After the score: longest run of slope stations with whales in each year. python3 -I runs.py TABLE REPORT_DIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from follow import *

day, S, H, pos = load(sys.argv[1], sys.argv[2], True); V = Survey(day, pos)
def longest(S):
    out = []
    for k, o in enumerate(V.order):
        b = c = 0
        for i in o: c = c + 1 if S[k, i] else 0; b = max(b, c)
        out.append(b)
    return np.array(out)
r = longest(S); print('real', dict(zip(YEARS, r.tolist())), 'mean', round(float(r.mean()), 2), 'years with 8 or more', int((r >= 8).sum()))
for nm, w in (('no following, roam 60 km', {}), ('no following, groups of 3', dict(group=3)), ('30% follow, .9 a day, lost in port', dict(f=.9, who=.3, port=0))):
    sea = Sea(V, S, np.random.default_rng(3)); s = sea.tune(**w); q = np.array([longest(sea.survey(s, **w)) for _ in range(300)])
    print(f'{nm:36s} mean {q.mean():.2f}  years with 8 or more {(q >= 8).sum(1).mean():.1f} of 27')
