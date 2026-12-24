"""Replay paired-rebound-plan.md. Redirect stdout for the labeled audit trail."""
from collections import Counter
from decimal import Decimal
from math import ceil, floor
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

import numpy as np

q = runpy.run_path(str(Path(__file__).with_name('paired_quiet.py')))


def D(n):
    return Decimal(str(n))


def mask(n, marks):
    blocked = np.zeros(n, bool)
    for m in marks:
        lo = ceil(10*D(m.start)-D(7.5))
        hi = floor(10*(D(m.start)+D(m.duration))+D(8.5))
        blocked[max(0, lo):max(0, hi+1)] = True
    return blocked


def share(data, k, vector=False, blocked=None):
    if k < 49 or k >= len(data):
        return None
    means = []
    for end in (k-25, k):
        half = data[end-24:end+1]
        if not np.isfinite(half).all():
            return None
        if vector:
            steps = np.linalg.norm(np.diff(half, axis=0), axis=1)
        else:
            steps = np.abs(np.diff(np.linalg.norm(half, axis=1)))
        if blocked is not None:
            steps = steps[~blocked[end-23:end+1]]
        if len(steps) < 8:
            return None
        means.append(float(steps.mean()))
    total = sum(means)
    return means[1]/total if total and np.isfinite(total) else None


def history(A, B, ja, jb, vector=False, masks=(None, None)):
    return tuple(share(data, end-lag, vector, blocked) for lag in (50, 0)
                 for data, end, blocked in zip((A, B), (ja, jb), masks))


def predictions(a, b, regular, rotated):
    m = .25+(a+3*b)/8
    return m, m+.05*regular, b, m+.05, m+.05*rotated, m+.05*(not regular)


def forecasts(h, regular, rotated):
    # Keep the first six and pre-call six in paired_quiet.report order.
    return (predictions(*h[2:], regular, rotated)
            + predictions(*h[:2], regular, rotated) + (.5, .5))


class Issue(NamedTuple):
    key: tuple
    prior: tuple
    t: int
    ja: int
    jb: int
    flag_a: bool
    flag_b: bool
    regular: bool
    h: tuple
    rotated: bool = False
    burst: tuple = ()
    first: bool = False
    pred: tuple = ()


def group(kept):
    for i, case in enumerate(kept):
        first = i == 0 or case.t-kept[i-1].t >= 50
        if first:
            burst = case.key[2:]
        rotated = kept[i-1].regular
        yield case._replace(rotated=rotated, burst=burst, first=first,
                            pred=forecasts(case.h, case.regular, rotated))


def tick(mark):
    return floor(10*(D(mark.start)+sum(map(D, mark.gaps))+1))


def freeze(A, B, pairs, caller, tag, dt=0, dj=0, use_b=False, vector=False):
    kept = []
    losses = Counter()
    for u, v in sorted(pairs, key=lambda p: (tick(p[1]), p[1].line)):
        key = caller, u.line, tag, v.line
        previous = q['predecessor'](pairs, u, v)
        if previous is None:
            print('no_prior', *key)
            continue
        x, y = previous
        fa, fb = q['regularizes'](x, u), q['regularizes'](y, v)
        if fa != fb:
            print('disagree', *key, x.line, y.line, fa, fb)
        t = tick(v)+dt
        ja, jb = (ceil(10*D(m.start))-9+dj for m in (u, v))
        h = history(A, B, ja, jb, vector)
        c = Issue(key, (x.line, y.line), t, ja, jb, fa, fb, fb if use_b else fa, h)
        if None in h:
            losses[c.regular] += 1
            print('history_loss', c)
        else:
            kept.append(c)
    issues = list(group(kept))
    print('B linked no_prior history_loss_control history_loss_regular eligible',
          tag, len(pairs), len(pairs)-len(kept)-sum(losses.values()),
          losses[False], losses[True], len(issues))
    changed = B.copy()
    for c in issues:
        changed[c.t:] = np.nan
        for h in (history(A[:c.ja+1], B[:c.jb+1], c.ja, c.jb, vector),
                  history(A, changed, c.ja, c.jb, vector)):
            assert h == c.h and forecasts(h, c.regular, c.rotated) == c.pred
        changed[c.t:] = B[c.t:]
    return issues


def score(issues, data, vector=False, masks=None):
    rows, counts = {}, Counter()
    for c in issues:
        a, _, b, _ = c.key
        B, depth = data[b]
        h, pred = c.h, c.pred
        if masks is not None:
            h = history(data[a][0], B, c.ja, c.jb, masks=(masks[a], masks[b]))
            if None not in h:
                pred = forecasts(h, c.regular, c.rotated)
        y = share(B, c.t+50, vector, None if masks is None else masks[b])
        if None in h or y is None:
            print('missing', c, 'histories', *h, 'outcome', y)
            counts[b, c.regular, 'missing'] += 1
            continue
        counts[b, c.regular, 'scored'] += 1
        start = q['run_start'](depth, c.t)
        phase = None if start is None else int(np.sign(depth[c.t]-depth[c.t-50]))
        targets = (y,)*6+(h[3],)*6+(y, h[3])
        errors = tuple(abs(p-z) for p, z in zip(pred, targets))
        r = q['Row'](b, c.regular, start, c.prior, h, y, c.rotated, errors,
                     c.burst, c.first, phase)
        rows[c.key] = r
        print('masked' if masks is not None else 'case', *c.key, *c.prior,
              c.t, c.ja, c.jb, c.flag_a, c.flag_b, c.regular, c.rotated,
              c.burst[1], c.first, start, phase, *h, *pred, y, *errors,
              r.gain, errors[6]-errors[7], share(B, c.t, vector))
    for b in sorted(data):
        for flag in (False, True):
            print('filter B regular missing scored', b, flag,
                  counts[b, flag, 'missing'], counts[b, flag, 'scored'])
    return rows


def verdict(rows, overall, checks):
    dates = q['by_date'](rows)
    balanced = sum(all(sum(r.regular == flag for r in group) >= 5 for flag in (0, 1))
                   for group in dates.values())
    runs = {r.run for r in rows if r.regular and r.start is not None}
    print('balanced dates, assigned regular runs', balanced, len(runs))
    if len({r.burst for r in rows}) < 20 or balanced < 2 or len(runs) < 2:
        return 'insufficient'
    _, cue, b, always, rotation, complement = overall[:6]
    gain, prior = overall[-2:]
    if gain <= 0 or cue >= always:
        return 'retire'
    if (gain >= .01 and gain > prior and cue < min(b, rotation, complement, overall[12])
            and all(s is not None and s[-2] > 0 for s in checks)):
        return 'candidate'
    return 'inconclusive'


def compare(main, rows):
    common = main.keys() & rows.keys()
    changed = sorted(k for k in common if np.sign(main[k].gain) != np.sign(rows[k].gain))
    print('lost', sorted(main.keys()-rows.keys()), 'added', sorted(rows.keys()-main.keys()))
    print('sign_changed', len(changed), changed)


def main(root):
    calls = q['swing']['markers'](root)
    data = {tag: q['sensors'](root, tag) for x, y, _ in q['PAIRS'] for tag in (x, y)}
    print('verified ticks', {tag: len(A) for tag, (A, _) in data.items()})
    names = ('base', 'cue', 'b', 'always', 'rotation', 'complement')
    models = names + tuple('pre_'+n for n in names) + ('constant', 'pre_constant')
    errors = tuple('err_'+n for n in models) + ('gain', 'pre_gain')
    print('case A A_line B B_line prior_A prior_B t jA jB flag_A flag_B regular rotated',
          'burst_B_line first start phase a0 b0 a b', *('pred_'+n for n in models),
          'y', *errors, 'context_B_t')
    print('summary N bursts regular W T L', *errors)
    for name, dt, dj, limit in [('main', 0, 0, .5), ('B', 0, 0, .5),
            ('vector', 0, 0, .5), ('tight', 0, 0, .1),
            ('t-', -5, 0, .5), ('t+', 5, 0, .5),
            ('j-', 0, -5, .5), ('j+', 0, 5, .5)]:
        print('scenario', name, dt, dj, limit)
        vector = name == 'vector'
        issues = {}
        for x, y, offset in q['PAIRS']:
            print('tags', x, y)
            links = q['links'](calls[x], calls[y], offset, limit)
            for a, b in ((x, y), (y, x)):
                pairs = [(u, v) if a == x else (v, u) for u, v in links]
                directed = [(u, v) for u, v in pairs if u.role == 'A']
                frozen = freeze(data[a][0], data[b][0], directed, a, b, dt, dj,
                                name == 'B', vector)
                issues.update((c.key, c) for c in frozen)
        print('cutoff checks passed', len(issues))
        rows = score(issues.values(), data, vector)
        scores, omissions = q['report'](list(rows.values()))
        if name == 'main':
            original, nominal, overall, checks = issues, rows, scores, omissions
            checks.extend(q['summary']('date gate '+d, g)
                          for d, g in q['by_date'](rows.values()).items())
        else:
            checks.append(scores)
            print('eligible lost', sorted(original.keys()-issues.keys()),
                  'added', sorted(issues.keys()-original.keys()))
            compare(nominal, rows)
            if overall is not None and scores is not None:
                print('overall sign changed', bool(np.sign(scores[-2]) != np.sign(overall[-2])))
    print('scenario masked')
    masks = {tag: mask(len(A), calls[tag]) for tag, (A, _) in data.items()}
    retained = score([original[k] for k in nominal], data, masks=masks)
    compare(nominal, retained)
    print('original retained')
    q['report']([nominal[k] for k in retained])
    print('masked retained')
    masked, _ = q['report'](list(retained.values()))
    checks.append(masked if len(q['by_date'](retained.values())) >= 2 else None)
    print('verdict', verdict(list(nominal.values()), overall, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
