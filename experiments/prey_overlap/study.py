"""Shared hunting-depth profiles and approach specificity; see PLAN.md."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'landing'))
import run as landing

N = 9999
COLUMNS = ['b', 'sign', 'prior', 'reach']


def nearest(t, origin):
    return (int(t) - int(origin) + 299) // 600


def profiles(k, a, b):
    p, q, r, s = [k[np.ix_(a == x, b == y)].mean()
                  for x, y in ((1, 1), (1, 0), (0, 1), (0, 0))]
    return p, q, r, s, p - q - r + s, p - k.mean()


def weights(a, move=None):
    n1 = a.sum()
    if move is None:
        w = a - a.mean()
    else:
        phase = (move > 10).astype(int) - (move < -10).astype(int)
        w = a.astype(float).copy()
        for z in np.unique(phase):
            w[phase == z] -= a[phase == z].mean()
    return w * (len(a) / (n1 * (len(a) - n1)))


def rotations(k, a, b):
    def shifts(w):
        return np.stack([np.roll(w, i) for i in range(len(w))])
    return (shifts(weights(a)) @ k @ shifts(weights(b)).T).ravel()


def strata(tab, outcome):
    for _, group in tab.groupby(COLUMNS):
        x, y = (group.loc[group.cue == c, outcome] for c in [1, 0])
        if len(x) and len(y):
            yield min(len(x), len(y)), len(group), x.mean() - y.mean()


def match(tab, outcome):
    cells = list(strata(tab, outcome))
    if not cells:
        return 0, 0, 0, np.nan
    w, n, d = zip(*cells)
    return sum(w), len(w), sum(n), np.average(d, weights=w)


def join(a, b, shift):
    offset = nearest(a.ticks[0], b.ticks[0] + 10 * shift)
    assert abs(a.ticks[0] - b.ticks[0] - 10 * shift - 600 * offset) <= 300
    spans, counts = [], Counter()
    for i in range(len(a.ticks) - 1):
        j = i + offset
        if not 0 <= j < len(b.ticks) - 1:
            counts['outside'] += 1
            continue
        z = (*a.depth[i:i+2], *b.depth[j:j+2])
        if not np.isfinite((*z, a.marks[i], b.marks[j])).all():
            counts['masked'] += 1
        elif min(z) < 100:
            counts['shallow'] += 1
        else:
            counts['deep'] += 1
            if spans and spans[-1][0] + spans[-1][2] == i:
                start, other, n = spans.pop()
                spans.append((start, other, n+1))
            else:
                spans.append((i, j, 1))
    assert sum(counts.values()) == len(a.ticks) - 1
    return spans, counts


def measure(a, b, span, shuffle):
    i, j, n = span
    z, d = a.depth[i:i+n+1], b.depth[j:j+n+1]
    f, h = a.marks[i:i+n], b.marks[j:j+n]
    x, y = (z[1:]+z[:-1])/2, (d[1:]+d[:-1])/2
    dist = abs(x[:, None] - y)
    k = (dist <= 100).astype(float)
    out = profiles(k, f, h)
    w, v = weights(f, np.diff(z)), weights(h, np.diff(d))
    phase = bool(w.any() and v.any())
    start = abs(z[:-1, None] - d[:-1]) <= 100
    out += (w @ k @ v, profiles(1/(1+(dist/100)**2), f, h)[4], profiles(start, f, h)[4])
    null = rotations(k, f, h) if shuffle else None
    if shuffle:
        assert abs(null[0] - out[4]) < 1e-12 and abs(null.mean()) < 1e-12
    return np.array(out), phase, null


def avg(values, omit=None):
    rows = [v for g, v in values.items() if g != omit]
    return np.mean(rows, axis=0) if rows else np.nan


def fmt(x):
    return ' '.join(f'{v:.7f}' for v in np.atleast_1d(x))


def verdict(scores, counts, shifted, tail):
    if (counts['241'][0] < 2 or sum(n >= 2 for n, _ in counts.values()) < 3
            or sum(v > 0 for _, v in counts.values()) < 3):
        return 'inconclusive'
    x = avg(scores)
    if x[4] <= 0:
        return 'failed'
    lead = (x[4] >= .05 and scores['241'][4] > 0 and tail <= .05
            and sum(z[4] > 0 for z in scores.values()) >= 3
            and all(avg(scores, g)[4] > 0 for g in counts) and min(x[6:]) > 0
            and all(s.keys() == scores.keys() and avg(s)[4] > 0 for s in shifted))
    return 'lead' if lead else 'mixed'


def panel(groups, rng, shift):
    scores, counts, draws = {}, {}, {}
    print('second clock', shift, 'seconds; run grid starts i:j/length/marksA:marksB (* used)')
    print('scores P11 P10 P01 P00 S P11-all phase smooth start')
    for g, tracks in groups.items():
        a, b = tracks.values()
        spans, counts_by_reason = join(a, b, shift)
        results, samples, log = [], [], []
        varied = 0
        minutes = 0
        for i, j, n in spans:
            x = int(a.marks[i:i+n].sum())
            y = int(b.marks[j:j+n].sum())
            good = min(x, y, n-x, n-y) >= 2
            log.append(f'{i}:{j}/{n}/{x}:{y}' + ('*' if good else ''))
            if not good:
                continue
            out, phase, null = measure(a, b, (i, j, n), shift == 0)
            results.append(out)
            minutes += n
            varied += phase
            if shift == 0:
                samples.append(null[rng.integers(len(null), size=N)])
        counts[g] = len(results), varied
        print(g, dict(counts_by_reason), 'used/total', f'{len(results)}/{len(spans)}',
              'minutes', minutes, 'phase', varied)
        print('runs', *log)
        if results:
            scores[g] = np.mean(results, axis=0)
            print(g, fmt(scores[g]))
            if samples:
                draws[g] = np.mean(samples, axis=0)
    print('equal pairs', len(scores), fmt(avg(scores)))
    if '182' in groups:
        print('2017 only', fmt(avg(scores, '199')))
    tail = np.nan
    if draws:
        for g in groups:
            print('omit', g, fmt(avg(scores, g)))
        n = np.count_nonzero(avg(draws) >= avg(scores)[4] - 1e-12)
        tail = (1 + n)/(1 + N)
        print(f'rotations {n}/{N} add-one {tail:.4f}')
    return scores, counts, tail


def primary(groups, rng):
    x, counts, tail = panel(groups, rng, 0)
    other = []
    for shift in (-20, 20):
        change, coverage, _ = panel(groups, rng, shift)
        if {g for g in groups if counts[g][0] >= 2} != {g for g in groups if coverage[g][0] >= 2}:
            print('two-run coverage changed')
            change = {}
        other.append(change)
    if '241' in groups:
        print('primary', verdict(x, counts, other, tail))


def approaches(g, tracks, space):
    why, rows = Counter(), []
    for who, b in tracks.items():
        a = next(v for k, v in tracks.items() if k != who)
        for r in landing.cases(g, who, b, a, why, space):
            i = np.searchsorted(b.ticks, r.time)
            j = np.searchsorted(a.ticks, r.time - 600, side='right') - 1
            assert (b.rows[i], a.rows[j-1]) == (r.b_row, r.a_row)
            flags = b.marks[i:i+2]
            if not np.isfinite(flags).all():
                why['flags'+str(r.mark)] += 1
                continue
            mid = (b.depth[i:i+2] + b.depth[i+1:i+3])/2
            pre = b.marks[i-4] if i >= 4 else np.nan
            assert b.ticks[i-3] < a.ticks[j-1]
            hit = (flags == 1) & (abs(mid - a.depth[j]) <= 100)
            rows.append({'b': who, 'br': r.b_row, 'ar': r.a_row, 'cue': r.mark,
                         'sign': int(r.x[1]), 'prior': int(any(r.x[6:9])), 'pre': pre,
                         'reach': 2*r.x[4] >= r.x[2], 'start': bool(flags.any()), 'near': bool(hit.any()),
                         'm1': int(flags[0]), 'm2': int(flags[1]), 'h1': int(hit[0]), 'h2': int(hit[1])})
    assert sum(why.values()) - why['flags0'] - why['flags1'] == sum(len(b.ticks) for b in tracks.values())
    assert len(rows) + why['flags0'] + why['flags1'] == why['scored']
    return pd.DataFrame(rows, columns=['b', 'br', 'ar', 'cue', 'sign', 'prior', 'pre', 'reach', 'start', 'near', 'm1', 'm2', 'h1', 'h2']), why


def rates(tab):
    for c in (1, 0):
        f = tab[tab.cue == c]
        print('cue', c, 'n', len(f), 'any', f.start.sum(), 'near', f.near.sum(),
              'pre', f'{int(f.pre.sum())}/{f.pre.count()}', 'prior3', f.prior.sum())


def secondary(groups):
    totals = Counter()
    tables, spaced = {}, {}
    for g, tracks in groups.items():
        for flag, dest in [(False, tables), (True, spaced)]:
            dest[g], why = approaches(g, tracks, flag)
            print(g, 'spaced' if flag else 'all', dict(why))
            rates(dest[g])
            if not flag:
                totals.update(why)
    main = '241' in groups
    assert totals['scored'] == (241 if main else 171)
    print('pooled', dict(totals))
    all_rows = pd.concat(tables.values(), ignore_index=True)
    rates(all_rows)
    print('pooled spaced')
    rates(pd.concat(spaced.values()))
    misses = all_rows[(all_rows.cue == 1) & all_rows.start & ~all_rows.near]
    if len(misses):
        m = misses.iloc[0]
        print('first marked miss among starts (tag order then time): B', m.b, m.br, 'A', m.ar,
              'B flags', m.m1, m.m2)
    support, estimates = {}, {}
    for label, outcome, data in [('any', 'start', tables), ('near', 'near', tables),
                                 ('among', 'near', tables), ('spaced', 'near', spaced)]:
        scores = {}
        supported = 0
        for g, tab in data.items():
            if label == 'among':
                tab = tab.loc[tab.start.astype(bool)]
            w, cells, n, d = match(tab, outcome)
            unchanged = sum(abs(v) < 1e-12 for _, _, v in strata(tab, outcome))
            print(label, g, 'mass', w, 'cells', cells, 'tied', unchanged,
                  'rows', f'{n}/{len(tab)}', 'diff', fmt(d))
            if w:
                scores[g] = d
            supported += int(w >= 5)
        print(label, 'equal pairs', len(scores), fmt(avg(scores)), '>=5:', supported,
              'omit', *(f'{g}:{fmt(avg(scores, g))}' for g in groups))
        if not main:
            print(label, '2017 only', fmt(avg(scores, '199')))
        support[label] = supported >= 3
        estimates[label] = scores
    if main:
        x = estimates['near']
        criteria = (sum(d > 0 for d in x.values()) >= 3 and all(avg(x, g) > 0 for g in groups)
                    and avg(estimates['spaced']) > 0 and avg(estimates['among']) > 0)
        if not (support['near'] and support['among']):
            print('secondary inconclusive: near and/or among-start support')
        else:
            print('secondary', 'lead' if criteria else 'inconsistent')


def main(root):
    src = {g: tracks for _, g, tracks in landing.records(root)}
    rng = np.random.default_rng(1636)
    for names in [('241', '244', '255', '259'), ('182', '186', '199')]:
        groups = {g: src[g] for g in names}
        print('Panel', *names)
        primary(groups, rng)
        secondary(groups)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
