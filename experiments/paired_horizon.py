"""Replay paired-horizon-plan.md. Redirect stdout for the labeled audit trail."""
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
import csv
import runpy
import sys
from typing import NamedTuple

import numpy as np

q = runpy.run_path(str(Path(__file__).with_name('paired_quiet.py')))


def D(n):
    return Decimal(str(n))


s06 = runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/s06.py'))
INTERVALS = {'078a': (0, 35538), '078c': (0, 36143), '090a': (0, 36851),
             '090b': (0, 32423), '091a': (0, 31504), '091b': (5373, 29500)}


def same(x, y):
    return len(x.gaps) == len(y.gaps) >= 2 and all(
        abs(a-b) <= Decimal('.002000000001') for a, b in zip(x.gaps, y.gaps))


# Keep the inclusive decimal threshold in this private runpy copy of links.
q['swing']['same'] = same


def markers(root):
    # Same roles as paired_swing, with decimal endpoints for links and ticks.
    swing = q['swing']
    calls = {tag: [] for tag in INTERVALS}
    with swing['checked'](root, 'S14/'+swing['TABLE']).open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r['Tag'][2:]
            if tag not in calls:
                continue
            n = int(r['nClicks'])
            gaps = tuple(D(r[f'ICI{k}']) for k in range(1, n)) if 3 <= n <= 41 else ()
            role = 'A' if (r['Focal'], r['Whale']) == ('1.0', '1') else (
                'B' if r['Focal'] == '0.0' and r['Whale'] not in ('1', '') else '?')
            calls[tag].append(swing['Mark'](i, D(r['TsTo']), None, gaps, role, r['REC']))
    return calls


def sensors(root, tag):
    path = q['swing']['checked'](root, f'S06/sw15_{tag}prh10.mat')
    d = s06['loadmat'](path, repair=('faults', 'end'), squeeze_me=True,
                       variable_names=['p', 'fs'])
    assert d['fs'] == 10
    depth = d['p'].astype(float)
    lo, hi = INTERVALS[tag]
    depth[:lo*10] = np.nan
    depth[hi*10:] = np.nan
    if tag in ('078c', '091a'):
        depth[163460 if tag == '078c' else 64320] = np.nan
    return depth


def window(data, k, means=False):
    if k < 49 or k >= len(data):
        return None
    samples = data[k-49:k+1].reshape(5, 10)
    if not np.isfinite(samples).all():
        return None
    d = (np.mean if means else np.median)(samples, axis=1)
    return float(d[4]-d[0])


def changed(previous, current):
    x, y = (tuple(map(Fraction, m.gaps)) for m in (previous, current))
    X, Y = sum(x), sum(y)
    return 25*sum(abs(a*Y-b*X) for a, b in zip(x, y)) >= X*Y


def history(A, B, ja, jb, means=False):
    return tuple(window(data, j-lag, means) for data, j in ((A, ja), (B, jb))
                 for lag in range(0, 250, 50))


def contrast(p, q, r):
    return abs(r-p)-abs(q-p)


def predictions(u, v, flag, rotated, step):
    m = (u+3*v)/4
    return (m, m+step*flag, v, m+step, m+step*rotated, m+step*(not flag))


def forecasts(h, flag, rotated, step=.10):
    # paired_quiet.report expects history and cue at 0/1 and 6/7.
    a0, a1, a2, a3, a4, b0, b1, b2, b3, b4 = h
    u, v = contrast(a2, a1, a0), contrast(b2, b1, b0)
    u0, v0 = contrast(a4, a3, a2), contrast(b4, b3, b2)
    return (predictions(u, v, flag, rotated, step)
            + predictions(u0, v0, flag, rotated, step) + (0., 0.))


class Issue(NamedTuple):
    key: tuple
    prior: tuple
    t: int
    ja: int
    jb: int
    flag_a: bool
    flag_b: bool
    flag: bool
    h: tuple
    rotated: bool = False
    burst: tuple = ()
    first: bool = False
    pred: tuple = ()


def group(kept, step=.10):
    for i, case in enumerate(kept):
        first = i == 0 or case.t-kept[i-1].t >= 100
        if first:
            burst = case.key[2:]
        rotated = kept[i-1].flag
        yield case._replace(rotated=rotated, burst=burst, first=first,
                            pred=forecasts(case.h, case.flag, rotated, step))


def tick(mark):
    return floor(10*(mark.end+1))


def freeze(A, B, pairs, caller, tag, dt=0, dj=0, use_b=False, means=False, step=.10):
    kept = []
    losses = Counter()
    for u, v in sorted(pairs, key=lambda p: (tick(p[1]), p[1].line)):
        key = caller, u.line, tag, v.line
        previous = q['predecessor'](pairs, u, v)
        if previous is None:
            print('no_prior', *key)
            continue
        x, y = previous
        fa, fb = changed(x, u), changed(y, v)
        if fa != fb:
            print('disagree', *key, x.line, y.line, fa, fb)
        t = tick(v)+dt
        ja, jb = (ceil(10*(m.start-D('.8')))-1+dj for m in (u, v))
        h = history(A, B, ja, jb, means)
        c = Issue(key, (x.line, y.line), t, ja, jb, fa, fb, fb if use_b else fa, h)
        if None in h:
            losses[c.flag] += 1
            print('history_loss', c)
        else:
            kept.append(c)
    issues = list(group(kept, step))
    print('B linked no_prior history_loss_control history_loss_flag eligible',
          tag, len(pairs), len(pairs)-len(kept)-sum(losses.values()),
          losses[False], losses[True], len(issues))
    for c in issues:
        for h in (history(A[:c.ja+1], B[:c.jb+1], c.ja, c.jb, means),
                  history(A, B[:c.t], c.ja, c.jb, means)):
            assert h == c.h and forecasts(h, c.flag, c.rotated, step) == c.pred
    return issues


def score(issues, data, means=False):
    rows, counts = {}, Counter()
    for c in issues:
        b = c.key[2]
        B = data[b]
        h, pred = c.h, c.pred
        early, late = (window(B, c.t+k, means) for k in (50, 100))
        context = window(B, c.t, means)
        start = q['run_start'](B, c.t) if 0 <= c.t < len(B) else None
        phase = None if start is None else int(np.sign(B[c.t]-B[c.t-50]))
        if early is None or late is None:
            print('missing', c, 'early late', early, late, 'context', context, 'run', start, 'phase', phase)
            counts[b, c.flag, 'missing'] += 1
            continue
        counts[b, c.flag, 'scored'] += 1
        v = pred[2]
        y = contrast(h[5], early, late)
        targets = (y,)*6+(v,)*6+(y, v)
        errors = tuple(abs(p-z) for p, z in zip(pred, targets))
        r = q['Row'](b, c.flag, start, c.prior, h, y, c.rotated, errors,
                     c.burst, c.first, phase)
        rows[c.key] = r
        print('case', *c.key, *c.prior,
              c.t, c.ja, c.jb, c.flag_a, c.flag_b, c.flag, c.rotated,
              c.burst[1], c.first, start, phase, *h, *pred, early, late, y, *errors,
              r.gain, errors[6]-errors[7], context)
    for b in sorted(data):
        for flag in (False, True):
            print('filter B flag missing scored', b, flag,
                  counts[b, flag, 'missing'], counts[b, flag, 'scored'])
    return rows


def later_calls(rows, issues, calls):
    groups = {False: [], True: []}
    for key, row in rows.items():
        t = issues[key].t
        later = any(t < 10*m.start <= t+100 for m in calls[row.tag])
        print('later_mark', *key, later)
        groups[later].append(row)
    for later, group in groups.items():
        q['summary'](f'later={later}', group)
        for flag in (False, True):
            q['summary'](f'later={later} flag={flag}', [r for r in group if r.regular == flag])
    return groups


def verdict(rows, overall, checks):
    dates = q['by_date'](rows)
    balanced = sum(all(sum(r.regular == flag for r in group) >= 5 for flag in (0, 1))
                   for group in dates.values())
    runs = {r.run for r in rows if r.regular and r.start is not None}
    print('balanced dates, assigned flag runs', balanced, len(runs))
    if len({r.burst for r in rows}) < 20 or balanced < 2 or len(runs) < 2:
        return 'insufficient'
    _, cue, v, always, rotation, complement = overall[:6]
    gain, prior = overall[-2:]
    if gain <= 0 or cue >= always:
        return 'retire'
    if (gain >= overall[0]/20 and gain > prior and cue < min(v, rotation, complement, overall[12])
            and all(s is not None and s[-2] > 0 for s in checks)):
        return 'candidate'
    return 'inconclusive'


def compare(main, rows):
    common = main.keys() & rows.keys()
    changed = sorted(k for k in common if np.sign(main[k].gain) != np.sign(rows[k].gain))
    print('lost', sorted(main.keys()-rows.keys()), 'added', sorted(rows.keys()-main.keys()))
    print('sign_changed', len(changed), changed)
    print('class_changed', sorted(k for k in common if main[k].regular != rows[k].regular))


def main(root):
    calls = markers(root)
    data = {tag: sensors(root, tag) for x, y, _ in q['PAIRS'] for tag in (x, y)}
    print('verified ticks', {tag: len(A) for tag, A in data.items()})
    names = ('history', 'cue', 'v', 'always', 'rotation', 'complement')
    models = names + tuple('pre_'+n for n in names) + ('zero', 'pre_zero')
    errors = tuple('err_'+n for n in models) + ('gain', 'pre_gain')
    print('case A A_line B B_line prior_A prior_B t jA jB flag_A flag_B flag rotated',
          'burst_B_line first start phase a0 a1 a2 a3 a4 b0 b1 b2 b3 b4', *('pred_'+n for n in models),
          'D_B_t50 D_B_t100 y', *errors, 'context_B_t')
    print('paired_quiet regular=1 means rhythm change, start is B run tick')
    print('summary N bursts flag W T L', *errors)
    for name, dt, dj, limit in [('main', 0, 0, .5), ('B', 0, 0, .5),
            ('means', 0, 0, .5), ('tight', 0, 0, .1),
            ('t-', -5, 0, .5), ('t+', 5, 0, .5),
            ('j-', 0, -5, .5), ('j+', 0, 5, .5), ('small', 0, 0, .5)]:
        step = .05 if name == 'small' else .10
        print('scenario', name, dt, dj, limit, step)
        means = name == 'means'
        issues = {}
        for x, y, offset in q['PAIRS']:
            print('tags', x, y)
            links = q['links'](calls[x], calls[y], D(offset), D(limit))
            for a, b in ((x, y), (y, x)):
                pairs = [(u, v) if a == x else (v, u) for u, v in links]
                directed = [(u, v) for u, v in pairs if u.role == 'A']
                frozen = freeze(data[a], data[b], directed, a, b, dt, dj,
                                name == 'B', means, step)
                issues.update((c.key, c) for c in frozen)
        print('cutoff checks passed', len(issues))
        rows = score(issues.values(), data, means)
        scores, omissions = q['report'](list(rows.values()))
        if name == 'main':
            original, nominal, overall, checks = issues, rows, scores, omissions
            later_calls(rows, issues, calls)
        else:
            checks.append(scores)
            print('eligible lost', sorted(original.keys()-issues.keys()),
                  'added', sorted(issues.keys()-original.keys()))
            compare(nominal, rows)
            if overall is not None and scores is not None:
                print('overall sign changed', bool(np.sign(scores[-2]) != np.sign(overall[-2])))
    print('verdict', verdict(list(nominal.values()), overall, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
