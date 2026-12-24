"""Second scorer. Original T-1338 matcher, separate selection and movement code."""
import csv
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import runpy
from statistics import median, mean
import sys
import numpy as np
import rdata

root = Path(__file__).resolve().parents[1]
cm = runpy.run_path(str(root/'click-maker'/'click_maker.py'))
for line, path in zip((root/'pressure-time.sha256').read_text().splitlines(), sys.argv[2:0:-1]):
    with open(path, 'rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == line.split()[0]
clicks = {'sw19_241a': [], 'sw19_241b': []}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, name, z = line.split()
        if name[1:-1] in clicks and z != 'NA':
            clicks[name[1:-1]].append(float(t))
x, y = [np.unique(v) for v in clicks.values()]
y += 4230
runs = cm['bouts'](x, y)
with open('selection.csv') as f:
    ledger = list(csv.DictReader(f))
assert [int(r['pairs']) for r in ledger] == list(map(len, runs))
print('runs, paired marks', len(runs), sum(map(len, runs)))
origin = datetime(2019, 8, 29, 8, 32, 45, 400000, tzinfo=timezone.utc).timestamp()
obj = rdata.read_rda(sys.argv[2])
mask = np.ravel(obj['fitBool_baseline'])
data = {}
for r, obs in enumerate(obj['mtab'].itertuples(), 1):
    if obs.ind in clicks:
        data.setdefault(obs.ind[-1], []).append(
            (obs.datetime, obs.depth_first, obs.fluken, obs.state, bool(mask[r-1]), r))
for tag in data:
    data[tag].sort()


def movements(tag):
    a = data[tag]
    b = data['b' if tag == 'a' else 'a']
    out = {}
    i = 0
    for k in range(3, len(b)):
        time, z, count, state, _, row = b[k]
        while i+1 < len(a) and a[i+1][0] <= time:
            i += 1
        if i < 3 or not 0 <= time-a[i][0] < 60:
            continue
        assert b[k-3][0] == time-180 and a[i-3][0] == a[i][0]-180
        center = median(s[2] for s in b[k-3:k])
        out[k] = dict(time=time, z=z, depth=a[i][1], travel=z-b[k-1][1], center=center,
                      lastcount=b[k-1][2], from_last=count-b[k-1][2],
                      trend=b[k-1][2]-b[k-2][2], diff=count-center, prev=b[k-1][3], state=state, row=row,
                      base=all(s[4] for s in a[i-3:i+1]+b[k-3:k+1]))
    return b, out


grids = {tag: movements(tag) for tag in 'ab'}
issues = []
for number, group in enumerate(runs, 1):
    t, lag = group[0]
    a, b = [cm['breaks'](marks, start, start)[0] for marks, start in [(x, t), (y, t+lag)]]
    tag = 'a' if a < .1 and b > .2 else 'b' if b < .1 and a > .2 else None
    if not tag:
        assert ledger[number-1]['gate'] == 'unclear'
        continue
    rec, grid = grids[tag]
    u, d = group[11]
    k = next((i for i in grid if grid[i]['time'] >= origin+u+max(d, 0)+10), None)
    if k is None:
        assert ledger[number-1]['gate'] == 'grid'
        continue
    issues.append((grid[k]['time'], number, tag, k, origin+t+min(lag, 0), origin+t+max(lag, 0)))
issues.sort()
assert len(set(i[0]//60 for i in issues)) == len(issues)
with open('cases.csv') as f:
    published = {int(r['run']): r for r in csv.DictReader(f)}


def measure(seq, k):
    return seq[k][2]-median(m[2] for m in seq[k-3:k])


def sign(v):
    return (v > 0)-(v < 0)


def gain(delta):
    return abs(delta)-abs(1-delta)


checks = []
for time, number, tag, k, first, later in issues:
    rec, table = grids[tag]
    r = table[k]
    prev = max(i for i in range(len(rec)-1) if rec[i+1][0] < first)
    start = min(i for i in range(len(rec)) if rec[i][0] >= later)
    eligible = []
    for c in table.values():
        if abs(time-c['time']) > 3600 or any(abs(c['time']-u[0]) <= 120 for u in issues):
            continue
        if c['base'] != r['base'] or sign(c['travel']) != sign(r['travel']):
            continue
        distance = (abs(r['z']-c['z'])+5*abs(r['travel']-c['travel'])+
                    .5*abs(r['depth']-c['depth'])+50*abs(r['center']-c['center']))
        eligible.append((distance, abs(c['time']-time), c['time'], c))
    controls = [min(eligible)[-1]]
    for keys in [('prev',), ('prev', 'state')]:
        options = [e for e in eligible if all(e[-1][f] == r[f] for f in keys)]
        controls.append(min(options)[-1] if options else None)
    trend_matched = [(cost+100*(abs(c['trend']-r['trend'])+abs(c['lastcount']-r['lastcount'])),
                      dt, when, c) for cost, dt, when, c in eligible
                     if c['prev'] == r['prev'] and sign(c['trend']) == sign(r['trend'])]
    controls.append(min(trend_matched)[-1] if trend_matched else None)
    middle = (runs[0][0, 0]+runs[-1][0, 0])/2
    order = [all((1 if tag == 'a' else -1)*(lag+shift+rate*(t-middle)) > 0
                 for shift in (-1, 1) for rate in (-.00005, .00005))
             for t, lag in runs[number-1][:12]]
    nominal12 = all((1 if tag == 'a' else -1)*lag > 0 for t, lag in runs[number-1][:12])
    old = measure(rec, prev)
    diff = r['diff']
    last = rec[k][2]-rec[k-1][2]
    ref = published.pop(number)
    assert int(ref['stable']) == int(order[0])
    assert tag == ref['A'] and int(ref['B_row']) == r['row']
    assert int(ref['control']) == controls[0]['row'] and int(ref['baseline']) == r['base']
    for field, expected in dict(change=diff, error=abs(diff), plus_one=abs(1-diff), gain=gain(diff),
                                last_gain=gain(last), pre_gain=gain(old),
                                control_gain=gain(controls[0]['diff'])).items():
        assert float(ref[field]) == expected
    checks.append(dict(run=number, lag=time-first, actual=diff, pre=old, last=last,
                       prior=rec[k-1][2]-rec[k-2][2], transition=r['prev'] != r['state'],
                       early=rec[start][2]-rec[prev][2], earlier=rec[prev][2]-rec[prev-1][2],
                       controls=controls, stable=order[0], all12=all(order), nominal12=nominal12, info=r))
assert not published


def stats(values):
    return (len(values), sum(v > 0 for v in values), sum(v < 0 for v in values),
            round(mean(values), 4))


print('delay range, median', min(r['lag'] for r in checks), max(r['lag'] for r in checks),
      median(r['lag'] for r in checks))
for name in ['actual', 'pre', 'last', 'prior', 'early', 'earlier']:
    print(name, stats([r[name] for r in checks]))
for change in [True, False]:
    print('transition', change, stats([r['actual'] for r in checks if r['transition'] == change]))
for i in range(4):
    ok = [r for r in checks if r['controls'][i]]
    print('control', i, 'cases', stats([r['actual'] for r in ok]),
          'controls', stats([r['controls'][i]['diff'] for r in ok]),
          'paired', stats([r['actual']-r['controls'][i]['diff'] for r in ok]))

print('trend check, last-count change vs control', stats([r['last'] for r in ok]),
      stats([r['controls'][3]['from_last'] for r in ok]),
      stats([r['last']-r['controls'][3]['from_last'] for r in ok]))
print('median absolute differences', {key: round(median(abs(r['info'][key]-r['controls'][3][key])
       for r in ok), 2) for key in ['trend', 'lastcount', 'z', 'travel']})
for key in ['stable', 'all12']:
    print(key, [r['run'] for r in checks if r[key]])
nominal = [r for r in checks if r['nominal12']]
print('all first 12 in nominal order', stats([r['actual'] for r in nominal]),
      'vs controls', stats([r['controls'][0]['diff'] for r in nominal]))
