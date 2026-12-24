"""Independent reverse scan of B's older calls and ordered bootstrap check."""
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import fmean
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history import panel, parent, limits, issue, folds, project  # noqa: E402

recs = parent.load(Path(sys.argv[1]))
calls = {c['line']:c for seq in recs.values() for c in seq}
for lead in (.3, 0., 1.):
    rows = panel(recs, lead)
    by_date = defaultdict(list)
    for r in rows:
        t,p,h = (calls[i] for i in r['lines'])
        seen = []
        for c in reversed(recs[t['rec']]):
            if c['t0'] < t['t0']-300:
                break
            if c['t0'] >= p['t0'] or c['role'] != p['role'] or c['n'] != p['n']:
                continue
            if 0 < c['dur'] and c['dur']+c['t0'] < t['t0']:
                seen.append(c)
                if len(seen)==3:
                    break
        assert [c['line'] for c in seen] == list(reversed(r['old']))
        x = r['x']+(fmean(math.log(c['dur']) for c in (seen or [p])),)
        by_date[t['date']].append((x+(math.log(h['dur']),),math.log(t['dur'])))
    gains = []
    for day, test in sorted(by_date.items()):
        train = [pair for d,session in by_date.items() if day!=d for pair in session]
        errors = []
        for width in [7,8]:
            b = parent.ols([x[:width] for x,_ in train], [y for _,y in train])
            errors.append(fmean((y-math.fsum(u*v for u,v in zip(x,b)))**2 for x,y in test))
        gains.append(errors[0]-errors[1])
    draws = sorted(fmean(v) for v in product(gains,repeat=6))
    ci = tuple(draws[int(p*len(draws))] for p in (.025,.975))
    assert all(abs(x-y)<1e-12 for x,y in zip(ci,limits(gains)))
    print(lead,len(rows),sum(bool(r['old']) for r in rows),
          'gain %.7f interval %.7f %.7f' % (fmean(gains),*ci))

# Can the handling of 60 missing histories account for different gains?

rows = panel(recs, .3)
for r in rows:
    t = calls[r['lines'][0]]
    seq = [c for c in recs[t['rec']] if c['t0'] < t['t0']]
    args = t['role'], t['t0'], .3
    original = issue(seq, *args)
    assert not isinstance(original, str)
    for dt in (0, .001, -.001):
        shifted = sorted(seq+[dict(t, t0=t['t0']+dt)], key=lambda c: (c['t0'], c['line']))
        assert (issue(shifted, *args) == original) == (dt >= 0)
print('cutoff (at, after unchanged, before changed)',len(rows))
splits = folds(rows)
targets = [r['y'] for r in rows]
for label in ['P+flag','constant+flag']:
    x = [r['x']+(r['avg'] if r['old'] or label=='P+flag' else 0.,float(bool(r['old']))) for r in rows]
    base = project(x,splits)(targets)
    with_h = project([v+(r['z'],) for v,r in zip(x,rows)],splits)(targets)
    saving = [(t-u)**2-(t-v)**2 for u,v,t in zip(base,with_h,targets)]
    gains = [fmean(saving[i] for i in ix) for ix in splits]
    print(label,'date gains',*(f'{v:+.7f}' for v in gains))
    print(label,'gain %.7f [%.7f,%.7f]' % (fmean(gains),*limits(gains)),
          'wins',sum(u>0 for u in gains),'start %.7f' % fmean(saving))
