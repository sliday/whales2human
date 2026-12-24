"""Independent check: scan backward from each possible target in integer time."""
import csv
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from math import isclose
from pathlib import Path
from statistics import mean, median

TICK = 10**18  # exact decimal representation, NOT the accuracy of the recorder
TAGS = ('106a', '114b', '119b', '061b', '078a', '085a', '090a')
HASHES = ('1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
          '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')


def ticks(value):
    scaled = Q(value)*TICK
    if scaled.denominator != 1:
        raise ValueError('Insufficient tick resolution')
    return int(scaled)


def rebuild(path, alt, offset=0):
    if sha256(path.read_bytes()).hexdigest() != HASHES[int(alt)]:
        raise ValueError('Wrong source version')
    events = defaultdict(dict)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        data = csv.reader(stream)
        header = next(data)
        for number, row in enumerate(data, 2):
            rec = row[header.index('REC')]
            if rec[2:6] not in TAGS:
                continue
            if alt and rec in ('sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'):
                continue
            role = int(row[header.index('Whale')])
            t = ticks(row[header.index('TsTo')]) + (offset*TICK//1000 if role != 1 else 0)
            peaks = [t]
            for k in range(1, int(row[header.index('nClicks')])):
                gap = ticks(row[header.index('ICI'+str(k))])
                if alt and gap == 0:
                    continue
                if gap <= 0:
                    raise ValueError(number)
                peaks.append(peaks[-1]+gap)
            events[rec][number] = role, peaks
    result, issued = [], Counter()
    for rec, calls in events.items():
        tag = rec[2:6]
        role = {k: v[0] for k, v in calls.items()}
        pos = {k: v[1] for k, v in calls.items()}
        start = {k: times[0] for k, times in pos.items()}
        counts = Counter(start.values())
        order = sorted(calls, key=lambda k: (start[k], k))
        # For each mark store the earliest competing mark in a different row.
        peaks = sorted((t, k) for k, times in pos.items() for t in times)
        collisions = {}
        left = 0
        for t, k in peaks:
            while peaks[left][0] < t-TICK//500:
                left += 1
            j = left
            while j < len(peaks) and peaks[j][0] <= t+TICK//500:
                if peaks[j][1] != k:
                    collisions[k, t] = peaks[j][0]
                    break
                j += 1
        ends = {k: ts[3] for k, ts in pos.items() if len(ts) >= 4 and
                ts[3]-ts[0] <= 2*TICK and counts[ts[0]] == 1}
        blocked = {k: min((collisions[k, x] for x in pos[k][:4] if (k, x) in collisions),
                          default=float('inf')) for k in ends}
        fraction = {k: Q(100*(pos[k][2]-pos[k][1]), ends[k]-start[k]) for k in ends}
        # One extra position after the last row accounts for a missing return.
        for j in range(2, len(order)+1):
            prev, cue = order[j-2:j]
            if prev not in ends or cue not in ends or role[prev] == role[cue]:
                continue
            cutoff = ends[cue]
            if ends[prev] >= start[cue] or start[cue]-start[prev] > 10*TICK:
                continue
            if min(blocked[prev], blocked[cue]) <= cutoff:
                continue
            if j < len(order) and start[order[j]] <= cutoff:
                continue
            issued[tag] += 1
            if j == len(order):
                continue
            b = order[j]
            if b not in ends or role[b] != role[prev] or blocked[b] != float('inf'):
                continue
            lag = start[b]-cutoff
            if not TICK//10 <= lag <= 5*TICK:
                continue
            ref = []
            for k in reversed(order[:j-1]):
                if start[k] < start[cue]-30*TICK:
                    break
                if k in ends and ends[k] < start[cue] and blocked[k] > cutoff:
                    distance = abs((ends[k]-start[k])-(cutoff-start[cue]))
                    ref.append((distance, -start[k], k))
            local = median(fraction[k] for _, _, k in sorted(ref)[:3])
            h, y = fraction[prev], fraction[b]
            preds = [h]+[h+(v-h)/5 for v in (local, Q(100, 3), fraction[cue])]
            result.append({'ids': [prev, cue, b], 'tag': tag, 'wait': str(Q(lag, TICK)),
                           'observed': str(y), 'predicted': list(map(str, preds)),
                           'errors': [str(abs(y-v)) for v in preds]})
    return result, issued


def compare_rows(expected, actual):
    remaining = {tuple(r['ids']): r for r in expected}
    if len(remaining) != len(expected):
        raise ValueError('Duplicate reference case')
    for row in actual:
        ids = tuple(row['ids'])
        ref = remaining.pop(ids, None)
        if ref is None or {**row, 'wait': Q(row['wait'])} != {**ref, 'wait': Q(ref['wait'])}:
            raise ValueError(f'Unexpected, repeated or altered case: {ids}')
    if remaining:
        raise ValueError(f'Missing {len(remaining)} cases')
    return len(expected)


def check(report, primary, alternate):
    for key, path, shift in [('S01', primary, 0), ('S19A', alternate, 0),
                             ('minus2', primary, -2), ('plus2', primary, 2)]:
        panel = report['panels'][key]
        cases, issued = rebuild(path, key == 'S19A', shift)
        if key == 'S01':
            print('Primary cases verified:', compare_rows(cases, report['cases']))
        losses = []
        for tag in TAGS:
            subset = [c for c in cases if c['tag'] == tag]
            ref = panel['by_day'][tag]
            if issued[tag] != panel['flow'][tag].get('issued', 0) or len(subset) != ref['n']:
                raise ValueError(f'Wrong issue or target count in {key}/{tag}')
            if not subset:
                continue
            errors = [[Q(v) for v in c['errors']] for c in subset]
            daily = [float(mean(vs)) for vs in zip(*errors, strict=True)]
            losses.append(daily)
            wins = sum(r[0] > r[3] for r in errors)
            ties = sum(r[0] == r[3] for r in errors)
            if (wins, ties, len(subset)-wins-ties) != (ref['wins'], ref['ties'], ref['losses']):
                raise ValueError(f'Wrong directions in {key}/{tag}')
            for name, value in zip('HCEF', daily, strict=True):
                if not isclose(value, ref[name], abs_tol=1e-12, rel_tol=0):
                    raise ValueError(f'Wrong daily error: {key}/{tag}/{name}')
        total = [mean(vs) for vs in zip(*losses, strict=True)]
        if len(cases) != panel['total']['n'] or len(losses) != panel['total']['days']:
            raise ValueError(f'Wrong total in {key}')
        for name, value in zip('HCEF', total, strict=True):
            if not isclose(value, panel['total'][name], abs_tol=1e-12, rel_tol=0):
                raise ValueError(f'Wrong average: {key}/{name}')
        print(key, sum(issued.values()), len(cases), 'H C E F', *[round(v, 9) for v in total])


if __name__ == '__main__':
    check(json.load(sys.stdin), Path(sys.argv[1]), Path(sys.argv[2]))
