"""Rebuild H03 from the H02 case list and S19A, without importing either validator."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from math import log
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_surprise as audit


def read(path):
    with open(path, newline='') as stream:
        rows = list(csv.DictReader(stream))
    result = {int(r['B_next']): r for r in rows}
    assert len(result) == len(rows)
    return result


def ratio(marks):
    if len(marks) < 3:
        return None
    a, b = audit.intervals(marks)
    if min(a, b) < Decimal('.015') or max(a, b) > Decimal('.600'):
        return None
    return Fraction(b) / Fraction(a)


def rebuild(row, records):
    seq = records[row['rec']]
    audit.features(row, seq)
    times = {i: marks for i, _, marks, _ in seq}
    onset = times[int(row['A'])][0]
    i, j = int(row['B_last']), int(row['B_next'])
    x, y = ratio(times[i]), ratio(times[j])
    if not x or not y or times[i][2] >= onset:
        return None
    before = times[int(row['B_before'])] if row['B_before'] else []
    prev = ratio(before)
    known = prev is not None and before[2] < onset
    v = [log(float(times[i][2] - times[i][0])), log(x), abs(log(x)),
         abs(log(x) - log(prev)) if known else 0., int(not known)]
    row['x'] = row['x'][:4] + v + row['x'][4:]
    row['y'] = int(max(y / x, x / y) >= Fraction(5, 4))
    row['delta'] = abs(log(x) - log(y))
    row['overlap'] = any(abs(t - u) <= audit.EPS for k in (i, j)
                         for t in times[k][:3] for other, marks in times.items()
                         if k != other for u in marks)
    return row


def probability(x):
    return max(0., min(x, 1.))


def refit(rows, ids):
    development = [r for r in rows if r['tag'] in audit.DEV]
    for tag in sorted({r['tag'] for r in rows}):
        train = [r for r in development if ids[r['tag']] != ids[tag]]
        test = [r for r in rows if r['tag'] == tag]
        models = {}
        for key, width in [('pace', 9), ('raw', 15), ('marginal', 17), ('conditional', 18)]:
            models[key], _ = audit.fit(train, range(width), transform=probability)
        changes = [dict(r, y=r['delta']) for r in train]
        for key, width in [('change_marginal', 17), ('change_conditional', 18)]:
            models[key], _ = audit.fit(changes, range(width), transform=float)
        blocks = defaultdict(list)
        for r in test:
            r['pred'] = {key: model(r) for key, model in models.items()}
            r['pred']['frequency'] = mean(c['y'] for c in train)
            blocks[r['rec'], r['role']].append(r)
        for block in blocks.values():
            bits = [r['x'][-1] for r in block]
            if len(set(bits)) == 1:
                continue
            for i, r in enumerate(block):
                shifted = [r['x'][:-1] + [bits[(i+k) % len(bits)]] for k in range(1, len(block))]
                r['pred']['rotation_loss'] = mean((models['conditional']({'x': x}) - r['y'])**2
                                                  for x in shifted)
    return audit.fit(development, range(18), transform=probability)[1]


def report(rows):
    dates = sorted({r['tag'] for r in rows})
    print(len(rows), 'cases, switches per date', {t: sum(r['y'] for r in rows if r['tag'] == t)
                                                  for t in dates})
    def mse(key):
        target = 'delta' if key.startswith('change_') else 'y'
        return mean(mean((r['pred'][key] - r[target])**2 for r in rows if r['tag'] == t)
                    for t in dates)
    for key in ('frequency', 'pace', 'raw', 'marginal', 'conditional',
                'change_marginal', 'change_conditional'):
        print(key, f'{mse(key):.9f}')
    print('gain %', 100 * (1 - mse('conditional') / mse('marginal')))


def main(source, inherited, predictions):
    records, ids = audit.source(source)
    original, saved = read(inherited), read(predictions)
    assert len(original) == 186
    eligible = {i: r for i, c in original.items() if (r := rebuild(c, records))}
    assert eligible.keys() == saved.keys()
    rows = list(eligible.values())
    print('development slope', refit(rows, ids))
    errors = Counter()
    for i, r in eligible.items():
        s = saved[i]
        for key in ('tag', 'rec', 'role', 'B_before', 'B_last', 'A', 'B_next', 'lead_s',
                    'agree', 'marginal_bits', 'bits'):
            assert s[key] == r[key], (i, key)
        assert int(s['switch']) == r['y'] and int(s['collision']) == r['overlap'], i
        assert ('rotation_loss' in r['pred']) == bool(s['rotation_loss']), i
        for key, value in dict(r['pred'], change=r['delta']).items():
            error = abs(value - float(s[key]))
            assert error < 1e-8, (i, key, error)
            errors[key] = max(error, errors[key])
    print(len(original), 'screened,', len(rows), 'verified, largest absolute errors', dict(errors))
    for dev in (True, False):
        report([r for r in rows if (r['tag'] in audit.DEV) == dev])


if __name__ == '__main__':
    main(*sys.argv[1:])
