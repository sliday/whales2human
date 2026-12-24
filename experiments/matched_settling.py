"""Exploratory paired motion check following #1112. No raw tracks exported."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from functools import lru_cache
import itertools
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat
from recount_quiet import select, verify, HASHES, BREAK, STOP


def mean(v):
    x = list(v)
    return math.fsum(x) / len(x)


@lru_cache(maxsize=8)
def track(root, tag):
    y = '14' if tag.startswith('119') else '15'
    path = root / 'S06' / ('sw%s_%sprh10.mat' % (y, tag))
    verify(path, HASHES[tag])
    mat = loadmat(path, variable_names=['pitch', 'p', 'A', 'fs'], squeeze_me=True)
    assert mat['fs'] == 10 and mat['A'].shape == (len(mat['p']), 3)
    return np.column_stack([np.degrees(mat['pitch']), mat['p'], mat['A']])


def valid(a, tag, center, origin):
    lo, hi = center-100, center+40
    edge = 10*BREAK.get(tag, -1)
    return (lo >= 0 and hi <= min(len(a), 10*STOP.get(tag, 999999))-300
            and not min(lo, origin-100) <= edge < max(hi, origin+40)
            and np.isfinite(a[lo:hi]).all())


def tilt(x):
    return float(np.mean(np.abs(np.diff(x[:, 0]))))


def jerk(x):
    return float(np.sqrt(np.mean(np.sum(np.diff(x[:, 2:], axis=0)**2, axis=1))))


def magnitude(x):
    return float(np.std(np.linalg.norm(x[:, 2:], axis=1)))


def phase(v):
    return 1 if v > .3 else -1 if v < -.3 else 0


def context(block):
    """Only [-4,0). Features are depth, vertical speed, pitch, and log changes."""
    assert block.shape == (40, 5)
    times = (np.arange(40)-19.5)/10
    v = times @ (block[:, 1]-block[:, 1].mean()) / (times @ times)
    rates = [tilt(block[:20]), tilt(block[20:]), jerk(block[20:])]
    return np.array([block[:, 1].mean(), v, block[:, 0].mean(),
                     *(math.log(max(r, 1.e-10)) for r in rates)])


def distance(x, y):
    if any(phase(i[1]) != phase(j[1]) for i, j in zip(x, y)):
        return None
    d = abs(x-y)
    if np.max(d[:, 0]) > 15 or np.max(d[:, 2]) > 20:
        return None
    return d / [10, .3, 10, math.log(2), math.log(2), math.log(2)]


def choose(candidates):
    best = []
    for _, _, s, gaps in sorted(candidates, key=lambda x: x[:3]):
        if all(abs(s-t) >= 8 for t, _ in best):
            best.append((s, gaps))
            if len(best) == 3:
                break
    return best


def match(traces, tags, anchors, stops):
    def features(centers):
        if not all(valid(a, tag, t, u) for a, tag, t, u in zip(traces, tags, centers, anchors)):
            return None
        return np.stack([context(a[t-40:t]) for a, t in zip(traces, centers)])

    original = features(anchors)
    if original is None:
        return [], {'invalid_source': 1}
    candidates = []
    flow = Counter()
    for s in range(-120, 121):
        points = anchors + 10*s
        if np.any(np.abs(stops-points) < 80):
            flow['too_close'] += 1
            continue
        alternate = features(points)
        if alternate is None:
            flow['uncovered'] += 1
            continue
        gaps = distance(original, alternate)
        if gaps is None:
            flow['phase_or_calipers'] += 1
            continue
        flow['eligible'] += 1
        candidates.append((float((gaps**2).sum()), abs(s), s, gaps))
    return choose(candidates), dict(flow)


BLOCKS = {'early': (-10, -6), 'previous': (-6, -4), 'before': (-4, -2),
          'old_pre': (-6, -2), 'immediate': (-2, 0), 'pitch': (-2, 2)}
METRICS = [*BLOCKS, 'sd_norm', 'rms_delta', 'all_three']


def observe(traces, points):
    flags = {k: True for k in METRICS[:-1]}
    series = []
    for a, t in zip(traces, points):
        def block(s, duration=2):
            return a[t+10*s:t+10*(s+duration)]
        levels = {s: tilt(block(s)) for s in (-10, -6, -4, -2, 0, 2)}
        for name, (u, v) in BLOCKS.items():
            flags[name] &= levels[v] < .8*levels[u]
        for name, function in [('sd_norm', magnitude), ('rms_delta', jerk)]:
            flags[name] &= function(block(2)) < .8*function(block(-2))
        series.append([tilt(block(s, dur)) / levels[-2] if levels[-2] else None
                       for s, dur in PROFILE])
    flags['all_three'] = all(flags[k] for k in ['pitch', 'sd_norm', 'rms_delta'])
    return {k:int(v) for k,v in flags.items()}, series


PROFILE = [(-6,2), (-4,2), (-2,2), (0,2), (2,2)] + [(s,1) for s in range(4)]


def pitch_pair(traces, points):
    return int(all(tilt(a[t+20:t+40]) < .8*tilt(a[t-20:t]) for a,t in zip(traces, points)))


def classify(rows, i, j):
    def fast(idx):
        return sum(Decimal(rows[idx]['ICI%d' % k]) for k in range(1, 5)) < Decimal('.5')
    assert rows[i]['nClicks'] == rows[j]['nClicks']
    speed = 'discordant' if fast(i) != fast(j) else 'fast' if fast(i) else 'slower'
    return speed, 'five' if int(rows[i]['nClicks']) == 5 else 'longer'


def collect(root):
    table = root/'retagged.csv'
    sample = select(table)
    with table.open(encoding='utf-8-sig', newline='') as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    stop = defaultdict(list)
    for day, _, _, t, u, _, _ in sample:
        stop[day].append([math.ceil(10*t), math.ceil(10*u)])
    events, withheld = [], []
    for day, l, r, t, u, i, j in sample:
        date = datetime.strptime(day, '%Y%j').date().isoformat()
        traces = [track(root, tag) for tag in [l, r]]
        anchors = np.array([math.ceil(10*t), math.ceil(10*u)])
        picks, flow = match(traces, [l, r], anchors, np.array(stop[day]))
        if not picks:
            withheld.append(dict(date=date, rows=[i,j], flow=flow))
            continue
        points = [anchors]+[anchors+10*s for s, _ in picks]
        flags, profiles = zip(*(observe(traces,p) for p in points))
        clocks = {}
        for dx,dy in itertools.product([-1,0,1],repeat=2):
            shifted = [p+[dx,dy] for p in points]
            assert all(valid(a,tag,v,w) for p in shifted for a,tag,v,w in
                       zip(traces,[l,r],p,anchors))
            clocks[f'{dx},{dy}'] = [pitch_pair(traces,k) for k in shifted]
        old = [pitch_pair(traces, anchors+s) for s in [-120, 120]]
        speed, size = classify(rows, i, j)
        events.append(dict(date=date, rows=[i,j], points=points, flow=flow, speed=speed,
                           size=size, shifts=[s for s,_ in picks], gaps=[d for _,d in picks],
                           clocks=clocks, old=old, flags=flags, profiles=profiles))
    return events, withheld


def stats(events, key='pitch', method='all'):
    groups = defaultdict(list)
    for e in events:
        y = [f[key] for f in e['flags']]
        controls = y[1:]
        if method == 'nearest':
            controls = controls[:1]
        elif method == 'close':
            controls = [v for v,d in zip(controls,e['gaps']) if d.max() <= 1]
        elif method == 'old':
            controls = e['old']
        elif ',' in method:
            y = e['clocks'][method]
            controls = y[1:]
        if controls:
            groups[e['date']].append((y[0],mean(controls),sum(controls),len(controls)))
    if not groups:
        return {'n':0}
    days = {}
    for d, group in groups.items():
        a,b,c,n = zip(*group)
        days[d] = dict(n=len(a), yes=sum(a), control_yes=sum(c), controls=sum(n),
                       rate=mean(a), control=mean(b), gain=mean(a)-mean(b))
    def avg(name):
        return mean(v[name] for v in days.values())
    diff = {k:v['gain'] for k,v in days.items()}
    leave = {k:mean(v for d,v in diff.items() if d != k) for k in days} if len(days)>1 else {}
    nz = [v for v in diff.values() if abs(v)>1.e-12]
    flips = [sum(w*x for w,x in zip(s,nz)) for s in itertools.product((-1,1),repeat=len(nz))]
    return dict(n=sum(v['n'] for v in days.values()), yes=sum(v['yes'] for v in days.values()),
                control_yes=sum(v['control_yes'] for v in days.values()),
                controls=sum(v['controls'] for v in days.values()), days=days, rate=avg('rate'),
                control=avg('control'), gain=avg('gain'), omit=leave,
                signflip=[sum(x>=sum(nz)-1e-12 for x in flips),len(flips)])


def composition(events, field, labels):
    groups = {k:stats([e for e in events if e[field]==k]) for k in labels}
    both = set.intersection(*(set(g.get('days',{})) for g in groups.values()))
    days = {d:[groups[k]['days'][d]['n'] for k in labels] for d in sorted(both)}
    return dict(groups=groups, paired_days=days,
                sufficient=sum(min(v)>=3 for v in days.values())>=3)


def overlap(events):
    def intersect(a,b):
        return a['date']==b['date'] and any(np.any(abs(x-y)<80)
            for x in a['points'][1:] for y in b['points'][1:])
    pairs = sum(intersect(a,b) for a,b in itertools.combinations(events,2))
    retained = []
    for e in events:
        if not any(intersect(e,t) for t in retained):
            retained.append(e)
    return dict(overlapping_sets=pairs, thinned=stats(retained))


def profile(events):
    def summarize(date, which):
        data = [u for e in events if e['date']==date for sample in
                (e['profiles'][:1] if which=='case' else e['profiles'][1:]) for u in sample]
        return np.nanmedian(np.array(data,dtype=float),axis=0)
    return dict(blocks=PROFILE, **{which:np.mean([summarize(d,which)
                 for d in sorted(set(e['date'] for e in events))], axis=0).tolist()
                 for which in ['case','control']})


def summarize(events, withheld):
    scores = {k:stats(events,k) for k in METRICS}
    s = scores['pitch']
    if s['n']<26 or len(s['days'])<4:
        verdict = 'inadequate support'
    elif (s['gain']>=.1-1e-12 and min(s['omit'].values())>=.1-1e-12 and
          sum(v['gain']>1e-12 for v in s['days'].values())>=3):
        verdict = 'exploratory pass'
    else:
        verdict = 'failed robustness criterion'
    gaps = np.vstack([v for e in events for v in e['gaps']])
    return dict(verdict=verdict, metrics=scores, withheld=withheld,
                checks={k:stats(events, method=k) for k in ['nearest','close','old']},
                clocks={s:stats(events,method=s) for s in events[0]['clocks']},
                overlap=overlap(events), profile=profile(events),
                balance_abs_scaled=np.quantile(gaps,[.5,.9,1],axis=0).tolist(),
                speed=composition(events,'speed',['fast','slower']),
                size=composition(events,'size',['five','longer']),
                events=[{**{k:e[k] for k in ['date','rows','flow','shifts','flags','size','speed']},
                         'close':[bool(d.max()<=1) for d in e['gaps']]} for e in events])


if __name__ == '__main__':
    data = summarize(*collect(Path(sys.argv[1])))
    Path(sys.argv[2]).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    print(data['verdict'], data['metrics']['pitch'])
