"""Audit focal five-click scaling on the pinned S19A annotation table."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
from statistics import mean

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TAGS = dict(zip('2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 '
                '2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 '
                '2016-04-12 2016-04-24 2016-05-12 2016-05-13'.split(),
                'sw106a sw114b sw119b sw061b sw078a sw085a sw090b sw091b '
                'sw097a sw100b sw103a sw115b sw133b sw134a'.split(), strict=True))


@dataclass(frozen=True)
class Mark:
    line: int
    day: str
    tag: str
    rec: str
    onset: int | None
    focal: bool
    role1: bool
    gaps: tuple[int, ...]


def number(s):
    try:
        value = Decimal(s)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def ticks(value):
    return round(value * 10**7)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Unexpected S19A digest')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            day = datetime.strptime(row['Date'].replace('מרץ', '03').replace('מאי', '05'), '%d-%m-%Y')
            if not row['Tag']:
                raise ValueError(f'Missing tag at {line}')
            focal, role1 = (number(row[column]) == 1 for column in ('Focal', 'Whale'))
            onset = number(row['TsTo'])
            onset = ticks(onset) if onset is not None and onset >= 0 else None
            if onset is None and (focal or role1):
                raise ValueError(f'Unplaceable focal candidate at {line}')
            n = number(row['nClicks'])
            gaps = ()
            if n is not None and 2 <= n <= 41 and int(n) == n:
                values = [number(row[f'ICI{i}']) for i in range(1, int(n))]
                if all(v is not None and v > 0 and ticks(v) > 0 for v in values):
                    gaps = tuple(map(ticks, values))
            yield Mark(line, day.date().isoformat(), row['Tag'], row['REC'], onset, focal, role1, gaps)


def screen(marks):
    by_count = defaultdict(list)
    times = Counter((r.day, r.tag, r.onset) for r in marks if r.onset is not None)
    for r in marks:
        if r.role1 and len(r.gaps) >= 2:
            by_count[r.day, len(r.gaps)].append(r)
    disputed = set()
    for rows in by_count.values():
        for a, b in combinations(rows, 2):
            if a.tag != b.tag and all(abs(x-y) <= 20_000 for x, y in zip(a.gaps, b.gaps)):
                disputed.update((a.line, b.line))
    return times, disputed


def candidates(marks, times, disputed):
    by_day = defaultdict(list)
    flow = Counter(rows=len(marks), invalid_starts=sum(r.onset is None for r in marks),
                   invalid_intervals_or_count=sum(not r.gaps for r in marks), disputed=len(disputed))
    for r in marks:
        if TAGS.get(r.day) == r.tag and (r.focal or r.role1):
            by_day[r.day].append(r)
    pairs = []
    for day, rows in sorted(by_day.items()):
        flow['focal_candidates'] += len(rows)
        for a, b in pairwise(sorted(rows, key=lambda r: (r.onset, r.line))):
            flow['adjacent'] += 1
            if not (a.focal and a.role1 and b.focal and b.role1):
                flow['flag_disagreement'] += 1
            elif not a.rec or a.rec != b.rec:
                flow['rec_break'] += 1
            elif a.line in disputed or b.line in disputed:
                flow['disputed_pair'] += 1
            elif max(times[r.day, r.tag, r.onset] for r in (a, b)) > 1:
                flow['coincident_start'] += 1
            elif len(a.gaps) != 4 or len(b.gaps) != 4:
                flow['other_count_or_gaps'] += 1
            elif b.onset <= a.onset + sum(a.gaps):
                flow['overlap_or_touch'] += 1
            else:
                pairs.append((day, a, b))
    flow['eligible'] = len(pairs)
    return pairs, flow


def tv(x, y):
    return sum(abs(Fraction(a, sum(x))-Fraction(b, sum(y))) for a, b in zip(x, y))/2


def score(a, b):
    x, y = sorted((a.gaps, b.gaps), key=lambda g: g[0])
    opening = Fraction(y[0], x[0])
    if opening < Fraction(5, 4):
        return None
    suffix = Fraction(sum(y[1:]), sum(x[1:]))
    agree = tv(x[1:], y[1:]) <= Fraction(1, 20)
    rankable = len(set(x)) == len(set(y)) == 4
    rank = all((x[i] < x[j]) == (y[i] < y[j]) for i, j in combinations(range(4), 2))
    strict = (suffix >= Fraction(5, 4) and Fraction(sum(y), sum(x)) >= Fraction(5, 4)
              and rankable and rank and tv(x, y) <= Fraction(1, 20))
    magnitude = Fraction(10, 11) * opening <= suffix <= Fraction(11, 10) * opening
    return agree, strict, magnitude, not rankable


def disjoint(pairs):
    used = set()
    for day, a, b in pairs:
        if a.line not in used and b.line not in used:
            used.update((a.line, b.line))
            yield day, a, b


def describe(label, pairs, details=False):
    daily = defaultdict(lambda: [Counter(), Counter()])
    for day, a, b in pairs:
        result = score(a, b)
        if result is None:
            continue
        agree, strict, magnitude, unrankable = result
        out = daily[day][agree]
        out.update(n=1, strict=int(strict), magnitude=int(magnitude), unrankable=int(unrankable))
        if details:
            print('case', label, day, a.line, b.line, *(int(value) for value in result))
    n = sum(row[1]['n'] for row in daily.values())
    agree_dates = sum(row[1]['n'] > 0 for row in daily.values())
    shared = [row for row in daily.values() if all(arm['n'] for arm in row)]
    print(label, 'eligible', len(pairs), 'large', sum(arm['n'] for row in daily.values() for arm in row))
    for day, row in sorted(daily.items()):
        print(day, *([arm[k] for k in ('n', 'strict', 'magnitude', 'unrankable')] for arm in reversed(row)))
    for agree in (True, False):
        arms = [row[agree] for row in daily.values() if row[agree]['n']]
        print('concordant' if agree else 'discordant', sum(arms, Counter()))
        for metric in ('strict', 'magnitude'):
            shares = [Fraction(arm[metric], arm['n']) for arm in arms]
            if shares:
                omissions = [mean(shares[:i]+shares[i+1:]) for i in range(len(shares)) if len(shares) > 1]
                print(metric, 'equal_date', float(mean(shares)), 'omit',
                      tuple(map(float, (min(omissions), max(omissions)))) if omissions else None)
    supported = n >= 20 and agree_dates >= 6 and len(shared) >= 6
    meets_scores = True
    for metric in ('strict', 'magnitude'):
        contrasts = [Fraction(b[metric], b['n']) - Fraction(a[metric], a['n']) for a, b in shared]
        print('paired', metric, len(contrasts), float(mean(contrasts)) if contrasts else None)
        shares = [Fraction(row[1][metric], row[1]['n']) for row in daily.values() if row[1]['n']]
        meets_scores &= (bool(shares and contrasts) and mean(shares) > Fraction(1, 2)
                         and all(mean(shares[:i]+shares[i+1:]) > Fraction(1, 2)
                                 for i in range(len(shares)) if len(shares) > 1)
                         and mean(contrasts) > 0)
    if label == 'adjacent':
        print('verdict', ('rescue' if meets_scores else 'failed') if supported else 'inconclusive',
              'support', n, agree_dates, len(shared))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    marks = list(read(args.source))
    pairs, flow = candidates(marks, *screen(marks))
    print('flow', dict(flow))
    describe('adjacent', pairs, args.details)
    describe('disjoint', list(disjoint(pairs)), args.details)


if __name__ == '__main__':
    main()
