"""Every planned check without the last survey years, asked for by @DenisSergeevitch in review. Chosen after the score.

python3 -I years.py checks TABLE REPORT_DIR [n]      needs numpy; about 2 min for n = 1000
python3 -I years.py rows   TABLE REPORT_DIR          the rows read from the reports of 2023 and 2025, as csv

Years are dropped before anything is computed, so chances by station and year come from the years that are left.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from follow import *

mode, table, d = sys.argv[1:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
day, S, H, pos = load(table, d, True)

if mode == 'rows':
    print('year,station,date,whales,damaged_fish')
    for y in (2023, 2025):
        k = YEARS.index(y)
        for i in np.argsort(day[k], kind='stable'):
            if day[k, i] > 0: print(y, ST[i], dt.date.fromordinal(int(day[k, i])), int(S[k, i]), int(H[k, i]), sep=',')
    sys.exit()

WORLD = [('nobody follows, roam 60 km', {}), ('nobody follows, groups of 3', dict(group=3)), ('20% follow, .9 a day, lost in port', dict(f=.9, who=.2, port=0)),
         ('30% follow, .9 a day, lost in port', dict(f=.9, who=.3, port=0))]
for nm, out in (('all 27 years', ()), ('without 2025', (2025,)), ('without 2023', (2023,)), ('without 2023 and 2025', (2023, 2025))):
    keep = [k for k, y in enumerate(YEARS) if y not in out]; ys = [YEARS[k] for k in keep]
    V = Survey(day[keep], pos); X = S[keep]; name, b, y, c, e = V.verdict(X); z = V.simple(X); h = V.verdict(H[keep])
    print(f'{nm}: station-days {int(V.ok.sum())}, with whales {int(X.sum())}, verdict {name}')
    print(f'   day link {b:.3f}; without one more year {min(y):.3f} ({ys[int(np.argmin(y))]}) to {max(y):.3f} ({ys[int(np.argmax(y))]})')
    print('   without one section, east to west', ' '.join(f'{q:.3f}' for q in c), f'; only pairs inside a section {e:.3f}')
    print(f'   damaged fish ({int(H[keep].sum())}): day link {h[1]:.3f}, inside {h[4]:.3f}; likeness 1 day {z[0]:.3f}, 2 days {z[1]:.3f}, 3 or more {z[2]:.3f}', flush=True)
    if len(out) == 1: continue
    for wn, w in WORLD:
        sea = Sea(V, X, np.random.default_rng(hash_('years ' + nm + wn))); s = sea.tune(**w); q = []
        for _ in range(n):
            M = sea.survey(s, **w); q.append((V.link(M), V.link(M, V.drops()[2]), V.simple(M)[0]))
        q = np.array(q)
        print(f'      {wn:36s} link {q[:, 0].mean():5.2f}, as low as real {(q[:, 0] <= b).mean():.3f} | inside {q[:, 1].mean():5.2f} sd {q[:, 1].std():.2f}, '
              f'as high as real {(q[:, 1] >= e).mean():.3f}, as low {(q[:, 1] <= e).mean():.3f} | 1-day likeness as low {(q[:, 2] <= z[0]).mean():.3f}', flush=True)
