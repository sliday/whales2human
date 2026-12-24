"""Recount skipped replies from S299R with haversine chords and interval DP.

python3 -IB experiments/recount_skipped.py Supplement_data.csv > independent.json
"""
import csv
import json
import sys
from bisect import bisect_left, bisect_right
from datetime import datetime
from hashlib import sha256
from math import cos, radians, sin, sqrt
from pathlib import Path

SHA = '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
U = 1_000_000
SPAN = 120 * U
LIMIT = 122 * U
OFFSETS = [0] + [i * U for i in range(-120, 121) if abs(i) >= 20]


def starts(path, day, letter):
    zero, other, end = {'182': (60953, 62236, 108052),
                        '186': (61431, 83338, 128792)}[day]
    origin = zero if letter == 'a' else other
    midnight = datetime(2017, 7, 1 if day == '182' else 5)
    valid = {}
    with path.open(newline='', encoding='utf8') as f:
        for r in csv.DictReader(f):
            if r['ind'] != 'sw17_' + day + letter:
                continue
            t = origin * U + 1000 * round(1000 * float(r['sfromtot']))
            assert (datetime.fromisoformat(r['GMTtime']) - midnight).total_seconds() == t // U
            duration = round(1000 * float(r['duration']))
            if not duration and not float(r['ClickN']):
                continue
            assert duration > 0 and r['label'] in ('RC', 'BUZZ')
            if r['label'] != 'RC' or not (other + 150) * U <= t < (end - 150) * U:
                continue
            p = None
            xyz = [r[k] for k in ('Lat_whale', 'Lon_whale', 'depth_first')]
            if not {'NA', ''}.intersection(xyz):
                la, lo, depth = map(float, xyz)
                p = (radians(la), radians(lo), 6371000 - depth)
            assert valid.setdefault(t, (p, duration)) == (p, duration)
    return {t: valid[t][0] for t in sorted(valid)}


def transit(p, q):
    a, b, r = p
    x, y, s = q
    h = sin((a-x)/2)**2 + cos(a) * cos(x) * sin((b-y)/2)**2
    return round(sqrt((r-s)**2 + 4*r*s*h) * U / 1500)


def candidates(outer, inner, move_outer, groups, audit):
    # Work in the outer tag's frame. Let z shift the middle start only.
    T, M = list(outer), list(inner)
    for j, middle in enumerate(M):
        left, right = [], []
        for i in range(bisect_left(T, middle - SPAN - LIMIT),
                       bisect_right(T, middle + SPAN + LIMIT)):
            t = T[i]
            if outer[t] and inner[middle]:
                tau = transit(outer[t], inner[middle])
                if tau <= SPAN:
                    # Earliest and latest z for the two possible leg roles.
                    low, high = max(tau, 1), min(SPAN, tau + 10*U)
                    x = t - middle
                    left.append((i, t, x + low, x + high, -x - tau))
                    right.append((i, t, x - high, x - low, x - tau))
        # Uncorrected opportunity count before checking latency.
        for arr, k in [(T, 'timed'), ([t for t in T if outer[t]], 'timed_located')]:
            if k == 'timed_located' and not inner[middle]:
                continue
            n_before = bisect_left(arr, middle) - bisect_left(arr, middle - SPAN)
            n_after = bisect_right(arr, middle + SPAN) - bisect_right(arr, middle)
            audit[k] += n_before * n_after

        for i, t, a, b, r1 in left:
            for k, u, c, d, r2 in right:
                lo, hi = max(a, c, -LIMIT), min(b, d, LIMIT)
                if i >= k or lo > hi:
                    continue

                def add(kind, l, h):
                    if l <= h:
                        if move_outer:
                            l, h = -h, -l
                        groups[kind].append((l, h, t, u, move_outer))

                add('all', lo, hi)
                # Residual two minus residual one is r2 - r1 - 2*z.
                add('short', max(lo, (r2-r1 + 2*U + 1)//2), hi)
                add('long', lo, min(hi, (r2-r1 - 2*U)//2))
                if k == i+1:
                    # Other middle-tag starts must fall strictly outside [t,u].
                    if j:
                        hi = min(hi, t - M[j-1] - 1)
                    if j+1 < len(M):
                        lo = max(lo, u - M[j+1] + 1)
                    add('adjacent', lo, hi)


def packing(valid, shift):
    spans = sorted((end + m*shift, start + m*shift)
                   for _, _, start, end, m in valid)
    finishes, counts = [], [0]
    for end, start in spans:
        predecessor = bisect_left(finishes, start)
        counts.append(max(counts[-1], 1 + counts[predecessor]))
        finishes.append(end)
    return counts[-1]


def solve(rows, offset):
    low, high = offset - 2*U, offset + 2*U
    nearby = [row for row in rows if row[0] <= high and low <= row[1]]
    test = {low, offset, high}
    for l, h, start, end, moving in nearby:
        test.update((l-1, l, h, h+1))
        # Intervals can change from disjoint to overlapping only at
        # cross-tag endpoint ties. Test the tie and both nearest ticks.
        if not moving:
            for _, _, s, e, m in nearby:
                if m:
                    for tie in (start-e, end-s):
                        test.update((tie-1, tie, tie+1))
    choices = []
    for z in test:
        if low <= z <= high:
            usable = [row for row in nearby if row[0] <= z <= row[1]]
            choices.append((-packing(usable, z), abs(z-offset), z-offset))
    minus_k, _, correction = min(choices)
    return -minus_k, correction


def recount(path, day):
    a, b = [starts(path, day, tag) for tag in 'ab']
    groups = {key: [] for key in ('all', 'adjacent', 'short', 'long')}
    result = dict(located=[sum(map(bool, tag.values())) for tag in (a, b)],
                  timed=0, timed_located=0)
    candidates(a, b, 0, groups, result)
    candidates(b, a, 1, groups, result)
    eligible = [r for r in groups['all'] if r[0] <= 0 <= r[1]]
    result['latency'] = len(eligible)
    result['zero'] = packing(eligible, 0)
    result['results'] = {str(s//U): {k: solve(g, s) for k, g in groups.items()}
                         for s in OFFSETS}
    return result


if __name__ == '__main__':
    source = Path(sys.argv[1])
    if sha256(source.read_bytes()).hexdigest() != SHA:
        raise ValueError('Check S299R digest')
    print(json.dumps({d: recount(source, d) for d in ('182', '186')}, indent=2))
