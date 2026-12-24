"""T-2017. Replay signed heading predictions on the paired 2015 tags."""
from collections import Counter, defaultdict
from itertools import product
from math import ceil, floor
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat

swing = runpy.run_path(str(Path(__file__).with_name('paired_swing.py')))


def links(xs, ys, offset, limit):
    valid = [(x, y) for x in xs for y in ys
             if swing['same'](x, y) and min(x.gaps+y.gaps) > 0]
    double = {x for u, v in valid if u.role == v.role == 'A' for x in (u, v)}
    edges = [(x, y) for x, y in valid
             if max(abs(y.start-x.start-offset), abs(y.end-x.end-offset)) <= limit]
    degree = Counter(m for pair in edges for m in pair)
    credited = all(any(m.role == 'A' for m in seq) for seq in (xs, ys))
    out, counts = [], Counter()
    for x, y in edges:
        if max(degree[x], degree[y]) > 1:
            counts['ambiguous'] += 1
        elif {x.role, y.role} != {'A', 'B'} or not credited:
            counts['role'] += 1
        elif x in double or y in double:
            counts['double'] += 1
        else:
            out.append((x, y))
    print('links', len(xs), len(ys), len(valid), len(edges), dict(counts), len(out))
    return out


def sensors(root, tag):
    path = swing['checked'](root, f'S06/sw15_{tag}prh10.mat')
    d = loadmat(path, squeeze_me=True, variable_names=['p', 'pitch', 'head', 'fs'])
    assert d['fs'] == 10
    stop = {'078a': 355700, '090b': 324550}.get(tag)
    return np.column_stack([d[k] for k in ('p', 'pitch', 'head')])[:stop].astype(float)


def wrap(x):
    return (x+180) % 360-180


def headings(data, end, steps):
    start = end-50*steps-9
    if start < 0 or end >= len(data) or not np.isfinite(data[start:end+1]).all():
        return
    angles = []
    for i in range(start+9, end+1, 50):
        block = data[i-9:i+1]
        z = np.exp(1j*block[:, 2]).mean()
        if np.max(abs(np.degrees(block[:, 1]))) >= 60 or abs(z) < .5:
            return
        angles.append(float(np.angle(z, deg=True)))
    return angles


def history(data, end):
    h = headings(data, end, 2)
    if h:
        return wrap(h[1]-h[0]), wrap(h[2]-h[1]), h[2]


def precall(data, mark, shift):
    h = headings(data, ceil(mark.start*10)-1+shift, 1)
    return wrap(h[1]-h[0]) if h else None


def excursion(p, t):
    start = t
    while start >= 0 and np.isfinite(p[start]) and p[start] >= 20:
        start -= 1
    if t-start >= 100 and start >= 0 and np.isfinite(p[start]):
        return start+1


def errors(a, b, y, quick, rotated):
    m = b/2+a/4
    return [abs(wrap(y-f)) for f in (m, m+quick*a/4, 0, b, m+a/4, m+rotated*a/4)]


def select(A, B, pairs, shift, tag):
    kept, funnel = [], Counter()
    for u, v in sorted(pairs, key=lambda uv: (floor(10*(uv[1].end+1)), uv[1].line)):
        if len(u.gaps) != 4:
            continue
        q = int(u.gaps[-1] < u.gaps[0])
        funnel[q, 'five'] += 1
        s, t = floor(10*u.end)+shift, floor(10*(v.end+1))+shift
        ha, hb = history(A, s), history(B, t)
        if not ha or not hb:
            def steep(data, tick):
                return any(np.any(abs(np.degrees(data[j-9:j+1, 1])) >= 60)
                           for j in (tick, tick-50, tick-100))
            print('history loss', tag, u.line, v.line, q, steep(A, s), steep(B, t))
            continue
        funnel[q, 'history'] += 1
        if kept and t-kept[-1][0] < 50:
            continue
        assert (ha, hb) == (history(A[:s+1], s), history(B[:t+1], t))
        kept.append((t, u, v, ha, hb, q))
        funnel[q, 'kept'] += 1
    rows = {}
    for i, (t, u, v, (ap, a, _), (bp, b, h), q) in enumerate(kept):
        rot = kept[i-1][-1]
        after = headings(B, t+50, 1)
        if not after:
            print('missing', tag, u.line, v.line, q)
            continue
        funnel[q, 'scored'] += 1
        y = wrap(after[-1]-h)
        run = excursion(B[:, 0], t)
        e = errors(a, b, y, q, rot)
        prior = errors(ap, bp, b, q, rot)
        key = (tag, u.line, v.line)
        rows[key] = (q, run, e[:5]+[e[0]-e[1], e[0]-e[5], prior[0]-prior[1]])
        print('case', *key, t, q, rot, run, precall(A, u, shift), precall(B, v, shift),
              a, b, y, *e, *prior[:2])
    for q in (0, 1):
        print('funnel', tag, q, *(funnel[q, k] for k in ('five', 'history', 'kept', 'scored')))
    return rows


def summary(label, rows):
    groups = defaultdict(list)
    for (tag, *_), (_, _, scores) in rows.items():
        groups[tag[:3]].append(scores)
    if not groups:
        print(label, 'empty')
        return
    scores = np.mean([np.mean(g, axis=0) for g in groups.values()], axis=0)
    gains = [r[2][5] for r in rows.values()]
    print(label, len(rows), *(sum(np.sign(g) == s for g in gains) for s in (1, 0, -1)),
          *scores.round(7))
    return scores


def report(rows):
    summary('overall', rows)
    dates = sorted({k[0][:3] for k in rows})
    gains = []
    for day in dates:
        block = {k: r for k, r in rows.items() if k[0][:3] == day}
        gains.append(summary(day, block)[5])
        summary('omit '+day, {k: r for k, r in rows.items() if k not in block})
        for tag in sorted({k[0] for k in block}):
            for q in (0, 1):
                summary(f'{tag} q={q}', {k: r for k, r in block.items() if k[0] == tag and r[0] == q})
    for q in (0, 1):
        summary(f'class {q}', {k: r for k, r in rows.items() if r[0] == q})
    flips = [sum(s*g for s, g in zip(signs, gains)) for signs in product((-1, 1), repeat=len(gains))]
    print('tail', sum(x >= sum(gains) for x in flips), len(flips))
    runs = defaultdict(dict)
    for k, r in rows.items():
        runs[k[0], r[1]][k] = r
    for key, block in runs.items():
        summary(f'run {key} quick={sum(r[0] for r in block.values())}', block)
    assigned = [key for key in runs if key[1] is not None]
    if assigned:
        biggest = min(assigned, key=lambda key: (-len(runs[key]), key))
        summary(f'drop {biggest}', {k: r for k, r in rows.items() if k not in runs[biggest]})


def main(root):
    calls = swing['markers'](root)
    pairs = [(x[3:], y[3:], d) for x, y, d in swing['PAIRS'][1:4]]
    data = {tag: sensors(root, tag) for x, y, _ in pairs for tag in (x, y)}
    for tag, series in data.items():
        print('ticks', tag, len(series))
    for shift, limit in [(0, .5), (-5, .5), (5, .5), (0, .1)]:
        print('scenario', shift, limit)
        rows = {}
        for x, y, d in pairs:
            matched = links(calls[x], calls[y], d, limit)
            for a, b in [(x, y), (y,x)]:
                oriented = [(u, v) if a == x else (v,u) for u, v in matched]
                rows.update(select(data[a], data[b], [(u, v) for u, v in oriented if u.role == 'A'], shift, b))
        if (shift, limit) == (0,.5):
            nominal = rows
            report(rows)
        else:
            summary('stress', rows)
            print('lost', sorted(nominal.keys()-rows.keys()), 'added', sorted(rows.keys()-nominal.keys()))
            print('reversed', sorted(k for k in rows.keys() & nominal.keys()
                                     if rows[k][2][5]*nominal[k][2][5] < 0))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
