"""Does a long interruption improve prediction of count persistence?"""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

from experiments.return_identity import EARLY, LATER, S, events, load
from experiments.return_identity_transfer import sheets

PANELS = (EARLY, LATER, ['140', '143'], ['103a'])
DAYS = sum(PANELS, [])
DISPUTED = {'sw140b_Coda_27', 'sw143a_Coda_8'}


def group(rows, key):
    out = defaultdict(list)
    for x in rows:
        out[key(x)].append(x)
    return out


def dec(values):
    return ' '.join(f'{float(x):.6f}' for x in values)


def repertoire(rows, size):
    # Average over all target permutations analytically, with fixed points.
    for d in DAYS:
        strata = group([e for e in rows if e.b.tag == d], lambda e: (e.b.rec, e.b.role))
        total = 0
        weight = F()
        sums = [F()] * 5
        for g in strata.values():
            arms = [[e for e in g if e.long == bit] for bit in (True, False)]
            if min(map(len, arms)) < 2:
                continue
            total += len(g)
            w = F(len(arms[0])*len(arms[1]), len(g))
            weight += w
            for j, arm in enumerate(arms):
                hist = Counter(size[e.b] for e in arm)
                n = len(arm)
                sums[2*j] += w * F(sum(size[e.p] == size[e.b] for e in arm), n)
                sums[2*j+1] += w * F(sum(hist[size[e.p]] for e in arm), n*n)
                diff = sum(n*int(size[e.b] == size[e.p])-hist[size[e.p]] for e in arm)
                sums[4] += (1-2*j) * w * F(diff, n*(n-1))
        if weight:
            a, b, c, f, corrected = [x/weight for x in sums]
            print('shuffle', d, total, dec([a, b, c, f, (a-b)-(c-f), corrected]))


def run(root, *, compact=False, keep_ties=False):
    tags, _ = load(root, compact=compact)
    tags.update(sheets(root))
    with (root/'retagged/codas.csv').open() as f:
        counts = {i: int(r['nClicks']) for i, r in enumerate(csv.DictReader(f), 2)}
    marks = [c for d in DAYS for c in tags[d]]
    size = {c: len(c.gaps)+1 if c.tag in PANELS[2] else counts[c.row] for c in marks}
    streak = defaultdict(bool)
    for g in group(marks, lambda c: (c.tag, c.rec, c.role)).values():
        g.sort(key=lambda c: (c.start, c.row))
        for q, p in zip(g, g[1:]):
            streak[p] = (q.end is not None and q.end <= p.start
                         and 0 < p.start-q.start <= 60*S and size[p] == size[q])

    def key(e, cue):
        return size[e.p] == 5, streak[e.p], cue and size[e.a] == size[e.p]

    def hit(e):
        return size[e.b] == size[e.p]

    rows = []
    for d in DAYS:
        part, skip = events(tags, [d], keep_ties=keep_ties)
        rows.extend(part)
        print('sample', d, len(tags[d]), sum(size[c] for c in tags[d]),
              len(set(c.rec for c in tags[d])), len(part), dict(skip))

    train = {}
    for d in DAYS:
        for cue in (False, True):
            eligible = [e for e in rows if e.b.tag in EARLY and e.b.tag != d]
            cells = group(eligible, lambda e: key(e, cue))
            train[d, cue] = {k: F(1+sum(map(hit, g)), 2+len(g)) for k, g in cells.items()}

    def losses(e):
        costs = []
        for cue in (False, True):
            p = train[e.b.tag, cue].get(key(e, cue), F(1, 2))
            q = p/(2-p) if e.long else p
            costs.extend([(p-hit(e))**2, (q-hit(e))**2])
            if cue and '--rows' in sys.argv:
                print('case', e.b.tag, e.b.rec, e.b.row, e.p.row, e.a.row,
                      int(e.long), int(hit(e)), p, q)
        return costs

    def score(label, sample):
        result = {}
        by_day = {}
        for d, g in group(sample, lambda e: e.b.tag).items():
            values = [losses(e) for e in g]
            longs = [v for e, v in zip(g, values) if e.long]
            by_day[d] = (values, longs)
            if label == 'primary':
                print('all', d, len(g), dec(map(mean, zip(*values))))
            if longs:
                u, v, b, q = map(mean, zip(*longs))
                result[d] = b-q
                print(label, d, sum(hit(e) for e in g if e.long), len(longs),
                      dec([b, q, b-q, u, v]))
        for panel in PANELS:
            gains = [result[d] for d in panel if d in result]
            if not gains:
                continue
            if label == 'primary' or compact:
                for i in (0, 1):
                    samples = [by_day[d][i] for d in panel if d in by_day and by_day[d][i]]
                    pooled = sum(samples, [])
                    means = [tuple(map(mean, zip(*g))) for g in samples]
                    print('panel', panel[0], 'long' if i else 'all', len(pooled),
                          dec(map(mean, zip(*means))), 'pooled', dec(map(mean, zip(*pooled))))
            flips = [F()]
            for x in gains:
                flips = [s+y for s in flips for y in (x, -x)]
            drop = [(sum(gains)-x)/(len(gains)-1) for x in gains] if len(gains)>1 else []
            print('gain', label, panel[0], len(gains), dec([mean(gains)]),
                  'tail', sum(x >= sum(gains) for x in flips), len(flips),
                  'drop', dec([min(drop), max(drop)]) if drop else '-')

    if compact or keep_ties:
        # Refit each reading on its own early-date training rows.
        score('compact+ties' if keep_ties else 'compact', rows)
        return
    if '--prefix' in sys.argv:
        # Hide the target's full series, later starts and the endings of
        # ongoing other calls. Keep only already assigned roles and onsets.
        records = group(marks, lambda c: (c.tag, c.rec))
        for e in rows:
            b = e.b
            prefix = [c._replace(end=b.start+1, gaps=(), ident=False)
                      if c.end is not None and c.end > b.start else c
                      for c in records[b.tag, b.rec] if c.start < b.start]
            prefix.append(b._replace(end=None, gaps=(), ident=False))
            result = events({b.tag: prefix}, [b.tag], target=b.row)[0][0]
            assert (result.b.row, result.p, result.a, result.long) == (
                b.row, e.p, e.a, e.long)
        print('verified prefixes', len(rows))
        return
    score('primary', rows)
    repertoire(rows, size)
    if '--rows' in sys.argv:
        return
    score('available', events(tags, DAYS, skip_unknown=True)[0])
    score('idle', [e for e in rows if not e.busy])
    score('clean', [e for e in rows if e.b.rec not in DISPUTED])
    score('full', [e for e in rows if e.b.rec != 'sw061b00'])
    score('role1', [e for e in rows if e.b.role == 1])
    for dt in (-S//10, S//10):
        score(str(dt), events(tags, DAYS, shift=dt)[0])


if __name__ == '__main__':
    if sys.argv[2:] == ['--review']:
        for keep in (False, True):
            print('post-score compact gaps, keep ties:', keep)
            run(Path(sys.argv[1]), compact=True, keep_ties=keep)
    else:
        run(Path(sys.argv[1]))
