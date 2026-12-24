"""Second program for plan "coda-then-stays", written from the text of the plan alone.
Usage: python -I second.py page68.svg     Azores test, rules 1 to 6, and three "also reported" items."""
import math, re, sys

ZERO = {'211b': (699.01, 631.83), '222a': (605.76, 538.56), '222b': (512.49, 444.28), '226a': (419.22, 352.04),
        '228a': (325.94, 258.77), '228b': (232.68, 167.50), '230a': (142.43, 76.23)}
DATE = {w: w[:3] for w in ZERO}
X0, HOUR = 92.83, 56.324
BASE = dict(col='floor', order='path', fill=False, end='record', loo='drop', window=4, first=2, minimum=5)


def rgb(s):
    return tuple(float(v) for v in re.findall(r'([\d.]+)%', s or ''))


def near(c, target):
    return len(c) == 3 and all(abs(a - b) < 0.6 for a, b in zip(c, target))


def read(path):
    """Rule 1: pieces of the dive line and middles of the coda circles, in units of the drawing."""
    lines, marks = {w: [] for w in ZERO}, {w: [] for w in ZERO}
    for tag in re.findall(r'<path ([^>]*)/>', open(path, encoding='utf-8').read()):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        if a.get('fill') != 'none' or a.get('stroke-width') != '0.14':
            continue
        p = [(float(x), float(y)) for x, y in re.findall(r'(-?[\d.]+) (-?[\d.]+)', a['d'])]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        c = rgb(a.get('stroke'))
        if near(c, (31.4, 31.4, 31.4)) and 'C' not in a['d']:
            x, y, kind = min(xs), max(ys), 'line'
        elif near(c, (87.1, 49, 0)) and 'C' in a['d']:
            x, y, kind = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 'mark'
        else:
            continue
        if x > 1200 and y < 150:
            continue
        owner = [w for w, (z, _) in ZERO.items() if z - 88 <= y <= z + 7]
        assert len(owner) == 1, (kind, x, y, owner)
        w = owner[0]
        if kind == 'line':
            if w == '230a' and min(xs) - X0 >= 210 and max(xs) - X0 <= 272:
                continue
            lines[w].append(p)
        else:
            marks[w].append((x, y))
    return lines, marks


def build(lines, marks, o):
    column = (lambda u: math.floor(u)) if o['col'] == 'floor' else (lambda u: round(u))
    rests = []
    for w, (z, km) in ZERO.items():
        depth = lambda y: (z - y) / (z - km) * 1000
        pts = []
        for p in lines[w]:
            pts += [(x - X0, y) for x, y in p]
        if o['fill']:
            full = pts[:1]
            for a, b in zip(pts, pts[1:]):
                n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
                full += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
            pts = full
        if o['order'] == 'sorted':
            pts = sorted(pts, key=lambda q: column(q[0]))
        # Rule 2
        spans = [(-9, 1e9)]
        if w == '228a':
            spans = [(-9, 19.5 * HOUR)]
        if w == '230a':
            spans = [(-9, (3 + 46 / 60) * HOUR), ((4 + 47 / 60) * HOUR, 1e9)]
        surf = sorted(column(x - X0) for x, y in marks[w] if depth(y) <= 22.5)
        for lo, hi in spans:
            q = [(column(u), depth(y)) for u, y in pts if lo <= u <= hi]
            last = q[-1][0] if hi > 1e8 or o['end'] == 'point' else column(hi)
            # Rule 3: runs of points below the surface; deep if one reaches 200 m
            deep, i = [], 0
            while i < len(q):
                if q[i][1] <= 22.5:
                    i += 1
                    continue
                j = i
                while j < len(q) and q[j][1] > 22.5:
                    j += 1
                if max(d for _, d in q[i:j]) >= 200:
                    deep.append((i, j))
                i = j
            for k, (i, j) in enumerate(deep):
                if j >= len(q):
                    continue
                start = q[j][0]
                nxt = deep[k + 1][0] if k + 1 < len(deep) else None
                stop = q[nxt - 1][0] if nxt is not None else last
                rests.append(dict(whale=w, start=start, length=stop - start, left=nxt is not None,
                                  marks=[m - start for m in surf if start <= m <= stop]))
    return rests


def called(r, age, o):
    return any(m >= o['first'] and age - o['window'] <= m <= age for m in r['marks'])


def tail(shares, seen):
    dist = [1.0]
    for p in shares:
        dist = [(dist[i] * (1 - p) if i < len(dist) else 0) + (dist[i - 1] * p if i else 0) for i in range(len(dist) + 1)]
    return sum(dist[:seen + 1])


def score(rests, o, cases=None, same=False, minimum=None):
    minimum = minimum or o['minimum']
    shares, hits, unscored = [], [], []
    for r in rests if cases is None else cases:
        a = r['length']
        if not r['left'] or a < 2:
            continue
        pool = [s for s in rests if (s['length'] > a or s['length'] == a and s['left']) and (not same or s['whale'] == r['whale'])]
        yes = called(r, a, o)
        if len(pool) < minimum:
            unscored.append((r['whale'], a, yes, len(pool)))
            continue
        n = sum(called(s, a, o) for s in pool)
        shares.append(n / len(pool))
        if yes:
            hits.append((r['whale'], r['start'], a, n, len(pool), n / len(pool), [m for m in r['marks'] if m >= 2][-3:]))
    return dict(n=len(shares), seen=len(hits), expected=sum(shares), chance=tail(shares, len(hits)), hits=hits, unscored=unscored)


def once(rests, control, minimum):
    """One case per rest: leaves within four columns of its first surface coda from column 2 on?"""
    shares, seen, skipped, known = [], 0, 0, lambda r, c: r['left'] or r['length'] >= c + 4
    first = lambda r: min([m for m in r['marks'] if m >= 2], default=None)
    goes = lambda r, c: r['left'] and r['length'] <= c + 4
    for r in rests:
        c = first(r)
        if c is None:
            continue
        ok = {'by then': lambda s: first(s) is None or first(s) > c, 'never': lambda s: first(s) is None}[control]
        pool = [s for s in rests if s['length'] >= c and ok(s) and known(s, c)]
        if len(pool) < minimum or not known(r, c):
            skipped += 1
            continue
        shares.append(sum(goes(s, c) for s in pool) / len(pool))
        seen += goes(r, c)
    return dict(n=len(shares), skipped=skipped, seen=seen, expected=sum(shares), chance=tail(shares, seen))


def whole(lines, marks, **change):
    o = {**BASE, **change}
    rests = build(lines, marks, o)
    main = score(rests, o)
    outs = {}
    for d in sorted(set(DATE.values())):
        keep = [r for r in rests if DATE[r['whale']] != d]
        outs[d] = score(keep, o) if o['loo'] == 'drop' else score(rests, o, cases=keep)
    if main['expected'] < 3:
        verdict = 'No decision'
    elif main['chance'] <= .05 and main['seen'] <= main['expected'] / 2 and all(v['seen'] < v['expected'] for v in outs.values()):
        verdict = 'Held'
    else:
        verdict = 'Not held'
    return rests, main, outs, verdict


def show(name, s):
    print(f"{name:34s} scored {s['n']:3d}  after a coda {s['seen']:2d}  expected {s['expected']:6.2f}  chance {s['chance']:.4f}")


if __name__ == '__main__':
    lines, marks = read(sys.argv[1])
    print('marks', {w: len(m) for w, m in marks.items()}, 'pieces of line', {w: len(p) for w, p in lines.items()})
    rests, main, outs, verdict = whole(lines, marks)
    left = [r for r in rests if r['left']]
    print('rests', len(rests), 'departures', len(left), 'at age 2 or more', sum(r['length'] >= 2 for r in left), 'open', len(rests) - len(left))
    for w in ZERO:
        own = [r for r in rests if r['whale'] == w]
        print(' ', w, 'rests', len(own), 'departures', sum(r['left'] for r in own))
    # what the plan says it already knew: rests with a surface coda two columns or more after coming up, before the column of departure
    pre = [r for r in rests if any(m >= 2 and (m < r['length'] or not r['left']) for m in r['marks'])]
    print('check: such rests', len(pre), {w: sum(r['whale'] == w for r in pre) for w in ZERO}, 'columns with a coda in the last four',
          sum(called(r, a, BASE) for r in pre for a in range(2, r['length'] + 1)), 'without the column of departure',
          sum(called(r, a, BASE) for r in pre for a in range(2, r['length'] + (not r['left']))))
    show('Rule 5', main)
    print('unscored', main['unscored'])
    print('decision:', verdict)
    for d, s in outs.items():
        show('without ' + d, s)
    print('departures after a coda (whale, age, n called, n rests, share, ages of last marks)')
    for h in main['hits']:
        print('  ', h[0], h[2], h[3], h[4], round(h[5], 3), h[6])
    show('same whale only', score(rests, BASE, same=True, minimum=3))
    for control in ('by then', 'never'):
        for m in (1, 3, 5):
            s = once(rests, control, m)
            show(f'one case per rest, {control}, min {m}', s)
            print('   skipped', s['skipped'])
    print('\nother readings')
    for change in (dict(col='round'), dict(order='sorted'), dict(fill=True), dict(end='point'), dict(loo='keep'),
                   dict(col='round', fill=True), dict(col='round', order='sorted'), dict(window=3), dict(minimum=1)):
        r, s, v, verdict = whole(lines, marks, **change)
        show(' '.join(f'{k}={x}' for k, x in change.items()), s)
        print('   rests', len(r), 'departures', sum(x['left'] for x in r), verdict, {d: (x['seen'], round(x['expected'], 2), round(x['chance'], 4)) for d, x in v.items()})
