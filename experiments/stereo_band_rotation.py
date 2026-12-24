"""Exact conditional timing controls for stereo-bands-plan.md and its extension.

Call report(path, sha256_hex, records) with S19A and fixed acoustic summaries.
A record is a mapping with screen, budget, line, accepted and interval endpoints
lo, hi, first_lo, first_hi, rest_lo, rest_hi in doubled lag ticks. Use None or
an empty string for missing endpoints. Supply all 218 lines per setting.
"""

from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from typing import NamedTuple


def sweep(start, end, rows, second):
    """Integer masses by target count. Each row gives t and its allowed cue times."""
    size = end - start
    if not size:
        return Counter({sum(any(t-second < s <= t for s in cues) for t, cues in rows): 1})
    delta = Counter({0: 0, size: 0})
    for t, cues in rows:
        # Only cues wrap. Translate the clipped target window to shift space.
        length = min(t - start, second)
        pieces = []
        for s in cues:
            left = (t - s - length) % size
            pieces.append((left, min(size, left + length)))
            if left + length > size:
                pieces.append((0, left + length - size))
        # Union before accumulation so several offers can earn only one hit.
        stop = 0
        for lo, hi in sorted(pieces):
            if hi > stop:
                delta[max(stop, lo)] += 1
                delta[hi] -= 1
                stop = hi
    mass = Counter()
    count = last = 0
    for point, change in sorted(delta.items()):
        if point > last:
            mass[count] += point - last
        count += change
        last = point
    assert count == 0 and sum(mass.values()) == size
    return mass


def convolve(parts):
    """Independent clusters. Keep complete integer weights until the last step."""
    mass = Counter({0: 1})
    for part in parts:
        new = Counter()
        for i, x in mass.items():
            for j, y in part.items():
                new[i+j] += x*y
        mass = new
    total = sum(mass.values())
    mean = Fraction(sum(k*w for k, w in mass.items()), total)
    tail = {}
    above = 0
    for k in range(max(mass)+1, -1, -1):
        above += mass[k]
        tail[k] = Fraction(above, total)
    cutoff = min(k for k in tail if tail[k] <= Fraction(1, 20))
    return mean, cutoff, tail


class Lag(NamedTuple):
    full: tuple
    first: tuple
    rest: tuple
    step: int


def possible(a, b):
    """A is lower. The full median can vary independently of the other two."""
    x, y = a.first[0], b.first[1]
    if min(b.full[1] - a.full[0], y - x) < 31:
        return False
    # Moving x down and y up helps both separation and 2x < u+v < 2y.
    for u in range(a.rest[0], a.rest[1]+1, a.step):
        low = max(b.rest[0], u+31, 2*x-u+1)
        high = min(b.rest[1], 2*y-u-1)
        if low + (b.rest[0] - low) % b.step <= high:
            return True
    return False


def certified(a, b):
    """Require one orientation and protect both own versus other margins."""
    if min(b.full[0] - a.full[1], b.first[0] - a.first[1], b.rest[0] - a.rest[1]) < 31:
        return False
    for own, other in ((a, b), (b, a)):
        worst = max(abs(x-y) for x, y in product(own.first, own.rest))
        best = max(0, own.first[0] - other.rest[1], other.rest[0] - own.first[1])
        if worst >= best:
            return False
    return True


def flags(a, b):
    full = any(x.full and y.full and y.full[0] - x.full[1] >= 31
               for x, y in ((a, b), (b, a)))
    available = bool(a.first and b.first)
    geometry = available and (possible(a, b) or possible(b, a))
    opening = available and (certified(a, b) or certified(b, a))
    assert not opening or (geometry and full)
    return True, full, opening, available, geometry


def synthetic():
    """Direct midpoint counts and exhaustive small integer interval checks."""
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert sweep(0, 0, [(0, [0])], 2) == {1: 1}
    assert sweep(0, 10, [(1, [3, 3])]*2, 2) == {0: 9, 2: 1}
    assert convolve([{0: 1, 1: 1}]*2)[:2] == (1, 3)
    low = Lag((0, 0), (0, 0), (0, 0), 2)
    high = Lag((32, 32), (32, 32), (32, 32), 2)
    assert all(flags(low, high)) and all(flags(high, low))
    assert flags(low, high._replace(first=(30, 32))) == (True, True, False, True, True)
    assert flags(low, high._replace(first=(), rest=())) == (True, True, False, False, False)
    assert flags(low, high._replace(first=(30, 30))) == (True, True, False, True, False)
    rng = Random(625817)

    def box():
        def interval(step):
            lo = step*rng.randint(-36, 36)
            return lo, lo + step*rng.randint(0, 4)
        step = rng.choice((1, 2))
        return Lag(interval(3-step), interval(2), interval(step), step)

    def points(bounds, step):
        return range(bounds[0], bounds[1]+1, step)

    for _ in range(500):
        start = rng.randrange(10)
        end = start + rng.randrange(1, 21)
        second = rng.randrange(1, 11)
        rows = [(rng.randint(start, end), [rng.randint(start, end) for _ in range(rng.randrange(8))])
                for _ in range(rng.randrange(8))]
        direct = Counter()
        # With integer boundaries every unit cell has a constant count.
        for shift in range(end-start):
            def hit(t, cues):
                return any(2*(t-second) < 2*start + (2*(s-start+shift)+1) % (2*(end-start)) <= 2*t
                           for s in cues)
            direct[sum(hit(t, cues) for t, cues in rows)] += 1
        assert direct == sweep(start, end, rows, second)
    feasible = 0
    for _ in range(5000):
        a, b = box(), box()
        grid = product(points(a.first, 2), points(b.first, 2),
                       points(a.rest, a.step), points(b.rest, b.step))
        ok = b.full[1] - a.full[0] >= 31 and any(
            y-x >= 31 and v-u >= 31 and abs(x-u) < abs(x-v) and abs(y-v) < abs(y-u)
            for x, y, u, v in grid)
        assert possible(a, b) == ok
        feasible += ok
    assert 0 < feasible < 5000


def summaries(records):
    groups = defaultdict(dict)
    for row in records:
        def interval(prefix, n):
            lo, hi = row[prefix+'lo'], row[prefix+'hi']
            if lo in (None, ''):
                assert hi in (None, '')
                return ()
            lo, hi = int(lo), int(hi)
            assert -306 <= lo <= hi <= 306
            assert not n % 2 or not (lo % 2 or hi % 2)
            return lo, hi

        n = int(row['accepted'])
        full = interval('', n) if n >= 3 else ()
        first = interval('first_', 1) if n >= 4 else ()
        rest = interval('rest_', n-1) if first else ()
        assert bool(full) == (n >= 3) and bool(rest) == bool(first)
        for key, value in (('pass_full', full), ('pass_open', first)):
            if key in row:
                assert int(row[key]) == bool(value)
        line = int(row['line'])
        group = groups[int(row['screen']), str(row['budget'])]
        assert line not in group
        group[line] = Lag(full, first, rest, 2 if n % 2 == 0 else 1)
    assert groups and all(set(g) == set(range(2, 220)) for g in groups.values())
    return groups


class Event(NamedTuple):
    line: int
    rec: str
    time: int
    cluster: int
    focal: bool
    eligible: bool


def roster(text, binary=False):
    """Use every sw061b row for reach and history, then limit roles to the block."""
    scale = 1 if binary else 10**18

    def ticks(value):
        if binary:
            return float(value)
        x = Fraction(value) * scale
        assert x.denominator == 1
        return x.numerator

    source = [(ticks(r['TsTo']), line, r) for line, r in enumerate(csv.DictReader(text.splitlines()), 2)
              if r['Tag'] == 'sw061b']
    previous = {}
    spans, events = [], []
    for t, line, row in sorted(source):
        n = int(row['nClicks'])
        reach, have = t, 1
        for k in range(1, min(n, 41)):
            gap = ticks(row['ICI'+str(k)] or '0')
            if gap <= 0:
                break
            reach += gap
            have += 1
        if not spans or t - spans[-1][1] > 30*scale:
            spans.append((t, reach))
        else:
            lo, hi = spans[-1]
            spans[-1] = lo, max(hi, reach)
        cluster = len(spans)-1
        assert row['Focal'] in ('1.0', '0.0')
        focal = row['Focal'] == '1.0'
        key = None if focal else (row['REC'], int(row['Whale']))
        prior = previous.get(key)
        ok = (prior is not None and prior[0] == cluster and prior[1]
              and 0 < t - prior[2] <= 60*scale)
        previous[key] = cluster, n <= 40 and n == have, reach
        if 2 <= line <= 219:
            events.append(Event(line, row['REC'], t, cluster, focal, ok))
    assert len(events) == 218
    return spans, events, scale


def pairs(events, focal, second):
    return [(t.line, s.line) for t in events if t.focal == focal and t.eligible
            for s in events if s.focal != focal and t.time-second < s.time <= t.time]


def analyze(setting, lags, focal, spans, events, second):
    targets = [t for t in events if t.focal == focal and t.eligible]
    offers = {t: [(s, flags(lags[t.line], lags[s.line])) for s in events
                  if s.focal != focal and s.cluster == t.cluster] for t in targets}
    cases = [('all', (), (), 0)]
    cases.extend((rec, (rec,), (), 0) for rec in sorted({t.rec for t in events}))
    if setting == (3, '3') and focal:
        # Post hoc concentration and annotation checks. Hold cluster spans fixed.
        a, b = 'sw061b001_124', 'sw061b001_3872'
        cases.extend([('both', (a, b), (), 0),
                      ('withhold-110', (), (), 1),
                      ('124-withhold-110', (a,), (), 1),
                      ('124-remove-110', (a,), (110,), 0),
                      ('124-remove-incomplete', (a,), (110, 156, 182), 0)])
    for name, drop, omit, subtract in cases:
        # Deletions preserve eligibility, acoustic availability and cluster clocks.
        kept = {t: [(s.time, f) for s, f in offers[t] if s.rec not in drop and s.line not in omit]
                for t in targets if t.rec not in drop and t.line not in omit}
        counts = [sum(any(f[i] and t.time-second < s <= t.time for s, f in cues)
                      for t, cues in kept.items()) for i in range(5)]
        if subtract:
            # Remove only full and opening credit in the observed pairs.
            a, b = lags[110], lags[111]
            assert flags(a, b)[1:3] == (True, True)
            assert (111, 110) in pairs(events, focal, second)
            assert any(t.line == 111 for t in kept)
            counts[1] -= 1
            counts[2] -= 1
        prefix = (*setting, 'J737' if focal else 'J548', name, *counts)
        outer = None
        for i, label in ((0, 'unrestricted'), (3, 'availability'), (4, 'geometry')):
            grouped = defaultdict(list)
            for t, cues in kept.items():
                allowed = [s for s, f in cues if f[i]]
                if allowed:
                    grouped[t.cluster].append((t.time, allowed))
            mean, cutoff, tail = convolve(sweep(*spans[g], rows, second)
                                          for g, rows in grouped.items())
            if outer is not None:
                assert all(p <= outer.get(j, 0) for j, p in tail.items())
            outer = tail
            # Only the unrestricted law also bounds full-coda separations.
            tests = [('opening', counts[2])]
            if i == 0:
                tests.insert(0, ('full', counts[1]))
            for kind, k in tests:
                values = mean, tail[cutoff-1], tail[cutoff], tail.get(k, 0), k-mean
                print(*prefix, label, kind, k, cutoff, *('%.12g' % x for x in values),
                      '%.12g' % (k/mean) if mean else '-', sep='\t')


def report(path, sha256_hex, records):
    synthetic()
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 5_000_000:
        raise ValueError('Expected a local S19A table')
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != sha256_hex:
        raise ValueError('S19A hash mismatch')
    text = raw.decode()
    spans, events, second = roster(text)
    _, binary, one = roster(text, binary=True)
    assert [r._replace(time=0) for r in binary] == [r._replace(time=0) for r in events]
    for focal, expected in ((True, 37), (False, 18)):
        current = pairs(events, focal, second)
        assert current == pairs(binary, focal, one)
        assert len({t for t, _ in current}) == expected
    print('screen budget effect omitted hits full opening available feasible envelope test K cutoff '
          'mean tail_before tail_cutoff tail_K surplus_min ratio_min'.replace(' ', '\t'))
    for setting, lags in summaries(records).items():
        for focal in (True, False):
            analyze(setting, lags, focal, spans, events, second)
