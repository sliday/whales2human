"""T02: partial matching of the middle share in a returning four-click opening."""
import argparse
import csv
import io
import json
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path
from statistics import fmean, median
from typing import NamedTuple

DATES = dict(zip(['106a', '114b', '119b', '061b', '078a', '085a', '090a'],
                 ['2014-04-16', '2014-04-24', '2014-04-29', '2015-03-02', '2015-03-19', '2015-03-26', '2015-03-31'],
                 strict=True))
DIGEST = {'S01': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
          'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'}
EXCLUDED = {'sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'}


def load(path, alternate):
    panel = 'S19A' if alternate else 'S01'
    if sha256(path.read_bytes()).hexdigest() != DIGEST[panel]:
        raise ValueError(f'Expected pinned {panel}')
    records, discarded = defaultdict(list), Counter()
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            rec = r['REC']
            if rec[2:6] not in DATES:
                discarded['outside'] += 1
                continue
            if alternate and rec in EXCLUDED:
                discarded[rec] += 1
                continue
            n, role = int(r['nClicks']), int(r['Whale'])
            gaps = [D(r[f'ICI{i}']) for i in range(1, n)]
            if n < 1 or role < 1 or any(g < 0 for g in gaps) or (not alternate and 0 in gaps):
                raise ValueError(f'Bad call at line {line}')
            discarded['zero_gaps'] += gaps.count(0)
            marks = tuple(accumulate([D(r['TsTo']), *(g for g in gaps if g)]))
            records[rec].append((line, role, marks))
    return records, discarded


def span(row):
    return row[2][3] - row[2][0]


def share(row):
    ts = row[2]
    return 100 * F(ts[2] - ts[1]) / F(span(row))


def mix(h, other):
    return (4*h + other) / 5


class Clock:
    def __init__(self, rows):
        self.rows = sorted(rows, key=lambda r: (r[2][0], r[0]))
        self.count = Counter(r[2][0] for r in rows)
        self.marks = sorted((x, i) for i, _, ts in rows for x in ts)

    def clean(self, row, through):
        for x in row[2][:4]:
            left = bisect_left(self.marks, (x-D('.002'),))
            right = bisect_right(self.marks, (min(through, x+D('.002')), math.inf))
            if any(owner != row[0] for _, owner in self.marks[left:right]):
                return False
        return True

    def history(self, row, before, t):
        ts = row[2]
        return (len(ts) >= 4 and ts[3] < before and span(row) <= 2
                and self.count[ts[0]] == 1 and self.clean(row, t))


class Forecast(NamedTuple):
    h: F
    c: F
    e: F
    f: F
    q: F | None
    a: F


def issue(clock, i):
    rows = clock.rows
    a = rows[i]
    if len(a[2]) < 4:
        return 'short_A'
    start, t = a[2][0], a[2][3]
    if span(a) > 2:
        return 'long_A'
    if clock.count[start] != 1:
        return 'tied_A'
    if i+1 < len(rows) and rows[i+1][2][0] <= t:
        return 'intervening'
    if not i:
        return 'no_P'
    p = rows[i-1]
    if p[1] == a[1]:
        return 'same_role'
    if start-p[2][0] > 10 or not clock.history(p, start, t):
        return 'bad_P'
    if not clock.clean(a, t):
        return 'contested_A'
    local = [r for r in rows[:i] if start-r[2][0] <= 30 and clock.history(r, start, t)]
    local.sort(key=lambda r: (abs(span(r)-span(a)), -r[2][0], r[0]))
    typical = median(share(r) for r in local[:3])
    first = p[2][0]
    old = next((r for r in reversed(rows[:i-1]) if r[1] == p[1] and r[2][0] < first), None)
    prev = None
    if old and first-old[2][0] <= 20 and clock.history(old, first, t):
        prev = share(old)
    h, cue = share(p), share(a)
    return Forecast(h, mix(h, typical), mix(h, F(100, 3)), mix(h, cue), prev, cue)


class Case(NamedTuple):
    rec: str
    roles: tuple
    ids: tuple
    gap: D
    forecast: Forecast
    y: F

    @property
    def tag(self):
        return self.rec[2:6]

    def errors(self):
        return tuple(abs(v-self.y) for v in self.forecast[:4])


def follow(clock, i, d, rec):
    if i+1 == len(clock.rows):
        return 'no_next'
    p, a, b = clock.rows[i-1:i+2]
    ts = b[2]
    if clock.count[ts[0]] != 1:
        return 'tied_B'
    if b[1] != p[1]:
        return 'other_role'
    wait = ts[0] - a[2][3]
    if not D('.1') <= wait <= 5:
        return 'outside_window'
    if len(ts) < 4:
        return 'short_B'
    if span(b) > 2:
        return 'long_B'
    if not clock.clean(b, ts[3]+D('.002')):
        return 'contested_B'
    return Case(rec, (a[1], b[1]), (p[0], a[0], b[0]), wait, d, share(b))


def extract(records, shift=0):
    cases, flow = [], defaultdict(Counter)
    for rec, raw in sorted(records.items()):
        offset = D(shift)/1000
        clock = Clock([(i, r, ts if r == 1 else tuple(t+offset for t in ts))
                       for i, r, ts in raw])
        counts = flow[rec[2:6]]
        for i, (line, _, ts) in enumerate(clock.rows):
            counts['rows'] += 1
            d = issue(clock, i)
            if len(ts) >= 4:
                # Rebuild the clock without *any* observations after A4.
                cut = ts[3]
                prefix = Clock([(j, r, tuple(x for x in marks if x <= cut))
                                for j, r, marks in clock.rows if marks[0] <= cut])
                if prefix.rows[i][0] != line or issue(prefix, i) != d:
                    raise ValueError(f'Prefix mismatch at {line}')
                counts['masked'] += 1
            if isinstance(d, str):
                counts[d] += 1
                continue
            counts['issued'] += 1
            result = follow(clock, i, d, rec)
            if isinstance(result, str):
                counts[result] += 1
            else:
                cases.append(result)
                counts['scored'] += 1
    if len({c.ids[2] for c in cases}) != len(cases):
        raise ValueError('Reused next start')
    return cases, flow


def day_means(values):
    groups = defaultdict(list)
    for tag, measures in values:
        groups[tag].append(measures)
    return {tag: tuple(map(fmean, zip(*rows, strict=True))) for tag, rows in groups.items()}


def balanced(values, names):
    days = day_means(values)
    out = {'n': len(values), 'days': len(days)}
    if days:
        out.update(zip(names, map(fmean, zip(*days.values(), strict=True)), strict=True))
    return out


def summary(cases):
    values = [(r.tag, r.errors()) for r in cases]
    result = balanced(values, 'HCEF')
    wins = sum(h > f for _, (h, c, e, f) in values)
    ties = sum(h == f for _, (h, c, e, f) in values)
    result.update(wins=wins, ties=ties, losses=len(cases)-wins-ties,
                  better_dates=sum(h > f for h, c, e, f in day_means(values).values()),
                  up=sum(r.forecast.a > r.forecast.h for r in cases),
                  down=sum(r.forecast.a < r.forecast.h for r in cases))
    return result


def rotation(cases):
    blocks = defaultdict(list)
    for r in cases:
        blocks[r.rec, r.roles].append(r)
    values = []
    for block in blocks.values():
        if len({r.forecast.a for r in block}) < 2:
            continue
        for i, r in enumerate(block):
            # Across all nonzero rotations, each other cue appears once here.
            loss = fmean(abs(mix(r.forecast.h, other.forecast.a)-r.y)
                         for j, other in enumerate(block) if j != i)
            values.append((r.tag, (abs(r.forecast.f-r.y), loss)))
    return balanced(values, ('real', 'shifted'))


def backwards(cases):
    values = []
    for r in cases:
        h, _, _, f, previous, cue = r.forecast
        if previous is not None:
            values.append((r.tag, (abs(r.y-h)-abs(r.y-f),
                                   abs(h-previous)-abs(h-mix(previous, cue)))))
    return balanced(values, ('forward', 'backward'))


def flips(gains):
    observed = math.fsum(gains)
    scores = (math.fsum(x*s for x, s in zip(gains, signs, strict=True))
              for signs in product((-1, 1), repeat=len(gains)))
    return sum(value >= observed for value in scores), 2**len(gains)


def verdict(p, controls, delayed, rotated, pre):
    if p['n'] < 50 or p['days'] < 4 or min(p['up'], p['down']) < 10:
        return 'INSUFFICIENT'
    if (p['better_dates'] * 2 <= p['days']
            or any(p[key]-p['F'] < .25 for key in 'HCE')):
        return 'RETIRE'
    if (not controls or any(not c['n'] or c['F'] >= min(c['H'], c['C']) for c in controls)
            or not delayed['n'] or delayed['H'] <= delayed['F']
            or rotated['n'] < 20 or rotated['real'] >= rotated['shifted']
            or pre['n'] < 20 or pre['forward'] <= pre['backward']):
        return 'INCONCLUSIVE'
    return 'CANDIDATE'


def analyze(primary, alternate):
    panels = {}
    for key, records, offset in [('S01', primary, 0), ('S19A', alternate, 0),
                                 ('minus2', primary, -2), ('plus2', primary, 2)]:
        rows, flow = extract(records, offset)
        days = {tag: summary([r for r in rows if r.tag == tag]) for tag in DATES}
        panels[key] = {'by_day': days, 'flow': dict(flow), 'total': summary(rows),
                           'excerpts': len(records), 'scored_excerpts': len({r.rec for r in rows})}
        if key == 'S01':
            cases = rows
            original = {r.ids for r in rows}
        elif key != 'S19A':
            ids = {r.ids for r in rows}
            panels[key].update(added=len(ids-original), lost=len(original-ids))
    groups = {tag: {tag} for tag in DATES}
    groups['078a+085a'] = {'078a', '085a'}
    omitted = {k: summary([r for r in cases if r.tag not in tags]) for k, tags in groups.items()}
    pre, rotated = backwards(cases), rotation(cases)
    delayed = summary([r for r in cases if r.gap >= D('.25')])
    gains = [d['H']-d['F'] for d in panels['S01']['by_day'].values() if d['n']]
    controls = list(omitted.values()) + [panels[k]['total'] for k in ('S19A', 'minus2', 'plus2')]
    result = verdict(panels['S01']['total'], controls, delayed, rotated, pre)
    public = {'panels': panels, 'omitted': omitted, 'delayed': delayed, 'rotated': rotated,
                  'pre': pre, 'sign_tail': flips(gains) if gains else None, 'verdict': result}
    private = [{'ids': list(r.ids), 'tag': r.tag, 'wait': str(r.gap), 'observed': str(r.y),
                    'predicted': list(map(str, r.forecast[:4])), 'errors': list(map(str, r.errors()))}
               for r in cases]
    return public, private


def as_csv(public):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['panel', 'date', 'tag', 'rows', 'issued', 'censored', 'scored',
                     'H_mae', 'C_mae', 'E_mae', 'F_mae', 'wins', 'ties', 'losses'])
    for key, panel in public['panels'].items():
        for tag, date in DATES.items():
            flow = panel['flow'].get(tag, Counter())
            m = panel['by_day'][tag]
            writer.writerow([key, date, tag, flow['rows'], flow['issued'], flow['issued']-m['n'],
                             m['n'], *(format(m[k], '.9f') if m['n'] else '' for k in 'HCEF'),
                             m['wins'], m['ties'], m['losses']])
    return stream.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('primary', type=Path)
    parser.add_argument('alternate', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--details', action='store_true', help='include private S01 case audit')
    mode.add_argument('--csv', action='store_true', help='print just the date table')
    args = parser.parse_args()
    main_data, main_drop = load(args.primary, False)
    other_data, other_drop = load(args.alternate, True)
    report, details = analyze(main_data, other_data)
    report['excluded'] = {'S01': main_drop, 'S19A': other_drop}
    if args.details:
        report['cases'] = details
    if args.csv:
        print(as_csv(report), end='')
    else:
        print(json.dumps(report, indent=2, allow_nan=False))
