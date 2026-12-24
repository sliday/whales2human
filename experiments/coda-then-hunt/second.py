"""Second program for the Azores test, written from plan.md only.
Does a hunt start 7.5-52.5 m below the caller's own coda more often than on descents as deep and still silent?
The first point of every line is drawn at 92.826, just before hour 0 at 92.83. Rule 1 says points outside are not used,
and only without it do the descents match the counts printed in the plan (93, 17 with a coda). So it is left out here
(slack=0). Every result is also given with it kept (slack=.01): two dives more, 211b and 228a, both under way at hour 0.
A list of every descent with its codas was taken out of the printout. Nothing else was changed.
Usage: python -I second.py page68.svg clall.txt"""
import re, sys
from math import floor
import numpy as np

HOUR0, HOUR = 92.83, 56.324
SCALE = {'211b': (699.01, 631.83), '222a': (605.76, 538.56), '222b': (512.49, 444.28), '226a': (419.22, 352.04),
         '228a': (325.94, 258.77), '228b': (232.68, 167.50), '230a': (142.43, 76.23)}
PIECES = {'228a': [(0, 19.5)], '230a': [(0, 3 + 46 / 60), (4 + 47 / 60, 99)]}
CALLERS = ('211b', '222a', '222b', '226a', '228a')
BASE = dict(slack=0, col='floor', clickshift=0, surface=22.5, surfstrict=False, ngaps=20, runover=False, startin='dive', piececol=False,
            lo=7.5, hi=52.5, strict=False, rows=False, order=None, nostart=False, deepest=True, atleast=5)


def read_drawing(path):
    lines, circles = {w: [] for w in SCALE}, {w: [] for w in SCALE}
    for tag in re.finditer(r'<path ([^>]*)>', open(path).read()):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag[1]))
        rgb = [float(v) for v in re.findall(r'([\d.]+)%', a.get('stroke', ''))]
        if a.get('stroke-width') != '0.14' or len(rgb) != 3:
            continue
        num = [float(v) for v in re.findall(r'-?\d+\.?\d*', a['d'])]
        pts, curved = list(zip(num[::2], num[1::2])), 'C' in a['d']
        xs, ys = zip(*pts)
        grey, orange = all(abs(v - 31.4) < .1 for v in rgb), abs(rgb[0] - 87.1) < .1 and abs(rgb[1] - 49) < .1 and rgb[2] < .1
        if grey and not curved:
            x, y = xs, max(ys)
        elif orange and curved:
            x, y = ((min(xs) + max(xs)) / 2,), (min(ys) + max(ys)) / 2
        else:
            continue
        if (min(x) > 1200 and y < 150) or max(x) < HOUR0 - 8:                     # legend, axis numbers
            continue
        for w, (y0, _) in SCALE.items():
            if y0 - 88 <= y <= y0 + 7:
                if grey and not (w == '230a' and min(xs) >= HOUR0 + 210 and max(xs) <= HOUR0 + 272):
                    lines[w].append(pts)
                elif orange:
                    circles[w].append((x[0], y))
    return lines, circles


def read_clicks(path):
    out = {w: [] for w in SCALE}
    with open(path) as f:
        next(f)
        for line in f:
            if 'pm10_' in line:
                _, s, tag, z = line.split()
                if tag[6:-1] in out and z != 'NA':
                    out[tag[6:-1]].append((float(s), float(z)))
    return {w: np.array(sorted(v)) for w, v in out.items()}


def column(x, how):
    return {'floor': lambda: floor(x), 'hour0': lambda: floor(x - HOUR0), 'hour0+.01': lambda: floor(x - HOUR0 + .01),
            'nearest': lambda: floor(x + .5)}[how]()


def descents(lines, circles, clicks, p):
    out = []
    for w, (y0, y1) in SCALE.items():
        depth = lambda y: (y0 - y) / (y0 - y1) * 1000
        line = [q for piece in lines[w] for q in piece]
        sc = np.array([column(HOUR0 + s / 3600 * HOUR, p['col']) for s in clicks[w][:, 0]]) + p['clickshift']
        for h0, h1 in PIECES.get(w, [(0, 99)]):
            a, b = HOUR0 + h0 * HOUR, HOUR0 + h1 * HOUR
            inside = (lambda x: a - p['slack'] <= x and floor(x) <= floor(b)) if p['piececol'] else (lambda x: a - p['slack'] <= x <= b)
            pts = [(column(x, p['col']), depth(y)) for x, y in line if inside(x)]
            codas = [(column(x, p['col']), depth(y)) for x, y in circles[w] if inside(x)]
            up = [d < p['surface'] if p['surfstrict'] else d <= p['surface'] for _, d in pts]
            i = 0
            while i < len(pts):
                j = i
                while j < len(pts) and not up[j]:
                    j += 1
                if j > i and i > 0 and max(d for _, d in pts[i:j]) >= 300:
                    deep = max(d for _, d in pts[i:j])
                    c0, c1 = pts[i - 1][0], next(c for c, d in pts[i:j] if d == deep)
                    c2 = pts[j][0] if j < len(pts) else pts[-1][0]
                    use = np.where((sc >= c0) & (sc <= (c1 if p['startin'] == 'descent' else c2)))[0]
                    out.append(dict(whale=w, date=w[:3], c0=c0, c1=c1, deep=deep, codas=sorted((c, d) for c, d in codas if c0 <= c <= c1 and d > p['surface']),
                                    start=hunt(clicks[w], use, sc, p)))
                i = max(j, i + 1)
    return out


def hunt(clicks, use, sc, p):
    """First click after which 20 gaps in a row are each <= 2 s with a median >= 0.4 s: (depth, column)."""
    n = p['ngaps']
    if not len(use):
        return None
    t = clicks[use[0]:(use[-1] + 1 + (n if p['runover'] else 0)), 0]
    gap = np.diff(t)
    for k in range(min(len(gap) - n + 1, len(use))):
        if gap[k:k + n].max() <= 2 and np.median(gap[k:k + n]) >= .4:
            return clicks[use[k], 1], int(sc[use[k]])


def cue(d, x, p):
    """The codas of descent d that lie in the window above depth x."""
    if p['rows']:
        return [c for _, c in d['codas'] if 1 <= round(x / 15) - round(c / 15) <= 3]
    lo, hi = p['lo'], p['hi']
    keep = [c for k, c in d['codas'] if not p['order'] or d['start'] is None or k <= d['start'][1]]
    return [c for c in keep if (lo < x - c < hi if p['strict'] else lo <= x - c <= hi)]


def older(d, x, p):
    return [c for _, c in d['codas'] if x - c > 52.5] if not any(-7.5 <= x - c <= 52.5 for _, c in d['codas']) else []


def score(ds, p, test=cue, same=False):
    rows = []
    for d in ds:
        if d['start'] is None or d['start'][0] < 30:
            continue
        x = d['start'][0]
        fit = lambda e: (e['start'][0] >= x if e['start'] else p['nostart']) and (e['deep'] >= x or not p['deepest'])
        pool = [e for e in ds if e is d or (fit(e) and (not same or e['whale'] == d['whale']))]
        if len(pool) >= (2 if same else p['atleast']):
            rows.append((d, bool(test(d, x, p)), sum(bool(test(e, x, p)) for e in pool) / len(pool), len(pool)))
    dist = np.ones(1)
    for r in rows:
        dist = np.convolve(dist, [1 - r[2], r[2]])
    seen = sum(r[1] for r in rows)
    return rows, len(rows), seen, sum(r[2] for r in rows), min(1, dist[seen:].sum())


def decide(ds, p):
    _, n, seen, exp, chance = score(ds, p)
    gates = [score([d for d in ds if d['date'] != k], p) for k in sorted({d['date'] for d in ds})] + [score(ds, p, same=True)]
    ok = [g[2] > g[3] for g in gates]
    verdict = 'NO DECISION' if exp < 3 else 'HELD' if chance <= .05 and seen >= 1.5 * exp and all(ok) else 'NOT HELD'
    return n, seen, exp, chance, verdict, ok


def main():
    global BASE
    lines, circles = read_drawing(sys.argv[1])
    clicks = read_clicks(sys.argv[2])
    report(lines, circles, clicks)
    print('\n' + '=' * 30 + ' THE SAME WITH THE FIRST POINT OF EACH LINE KEPT ' + '=' * 30)
    BASE = {**BASE, 'slack': .01}
    report(lines, circles, clicks)


def report(lines, circles, clicks):
    run = lambda **k: descents(lines, circles, clicks, {**BASE, **k})
    ds = run()
    print('whale  strokes circles clicks descents with-coda with-start')
    for w in SCALE:
        mine = [d for d in ds if d['whale'] == w]
        print(f"{w}  {len(lines[w]):6} {len(circles[w]):7} {len(clicks[w]):6} {len(mine):7} {sum(bool(d['codas']) for d in mine):8} {sum(d['start'] is not None for d in mine):9}")
    print('all', len(ds), sum(bool(d['codas']) for d in ds), sum(d['start'] is not None for d in ds))

    show = lambda name, s: print(f'{name:46} {s[1]:4} {s[2]:5} {s[3]:7.2f} {s[4]:8.4f}')
    print(f"\n{'':46} {'n':>4} {'seen':>5} {'expect':>7} {'chance':>8}")
    main_ = score(ds, BASE)
    show('THE RULE', main_)
    show('same whale only', score(ds, BASE, same=True))
    for k in sorted({d['date'] for d in ds}):
        show(f'without {k}', score([d for d in ds if d['date'] != k], BASE))
    five = [d for d in ds if d['whale'] in CALLERS]
    show('five calling whales', score(five, BASE))
    show('five calling whales, same whale', score(five, BASE, same=True))
    for lo, hi in ((-7.5, 37.5), (-7.5, 52.5), (7.5, 37.5), (7.5, 67.5), (7.5, 82.5), (7.5, 112.5)):
        show(f'{lo} to {hi} m', score(ds, {**BASE, 'lo': lo, 'hi': hi}))
    show('older codas only', score(ds, BASE, older))
    for w in SCALE:
        r = [r for r in main_[0] if r[0]['whale'] == w]
        print(f'  {w}: starts {len(r)}, seen {sum(q[1] for q in r)}, expected {sum(q[2] for q in r):.2f}')
    n, seen, exp, chance, verdict, ok = decide(ds, BASE)
    print(f'DECISION {verdict}: expected>=3 {exp >= 3}, chance<=.05 {chance <= .05}, seen/expected {seen / exp:.2f}, gates without dates {ok[:-1]}, same whale {ok[-1]}')

    print('\nother readings')
    V = {'columns from hour 0: floor(x-92.83)': dict(col='hour0'), 'columns from hour 0 with .01 slack': dict(col='hour0+.01'), 'nearest column': dict(col='nearest'),
         'clicks one column later': dict(clickshift=1), 'clicks one column earlier': dict(clickshift=-1), 'record limits by column': dict(piececol=True),
         'surface strictly < 22.5': dict(surfstrict=True), 'surface up to 15 m': dict(surface=16), 'surface up to 30 m': dict(surface=31), '19 gaps (20 clicks)': dict(ngaps=19), '21 gaps': dict(ngaps=21),
         'run may pass the end of the dive': dict(runover=True), 'start only within the descent': dict(startin='descent'),
         'strict distance limits': dict(strict=True), 'window by rows, 1-3 above': dict(rows=True), 'row of the start counts': dict(lo=-7.5),
         'codas not after the column of the start': dict(order=1), 'descents without a start also compared': dict(nostart=True),
         'no deepest-point condition': dict(deepest=False), 'at least 2 in the comparison': dict(atleast=2)}
    for name, k in V.items():
        p = {**BASE, **k}
        e = run(**k)
        n, seen, exp, chance, verdict, ok = decide(e, p)
        print(f"{name:42} descents {len(e):3} coda {sum(bool(d['codas']) for d in e):3} | {n:3} {seen:3} {exp:6.2f} {chance:.4f} {verdict} gates {['-+'[g] for g in ok]}")


main()
