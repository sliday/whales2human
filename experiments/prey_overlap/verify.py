"""Separate check: UTC dictionaries, scalar cross-counts, FFT and source-first join."""
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import UTC, datetime
from hashlib import sha256
from itertools import groupby, product
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study as s
import swap

FILES = [
    ('S160W/Supplementary_data.Rdata', 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8',
     [('sw19_241a','sw19_241b'), ('sw19_244a','sw19_245a'),
      ('sw19_255b','sw19_255c'), ('sw19_259a','sw19_259b')]),
    ('S148M/Manuscript_mtab_etab.Rd', '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb',
     [('sw17_182a','sw17_182b'), ('sw17_186a','sw17_186b'), ('sw05_199a','sw05_199b')])]


def check(x, y):
    np.testing.assert_allclose(x, y, rtol=0, atol=1e-12, equal_nan=True)


def raw(path, pin, pairs):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError('Check archive digest')
    obj = rdata.read_rda(path)
    m = obj['mtab']
    if 'ind' in m:
        cols = ['ind', 'datetime', 'BUZZ_pres', 'depth_first']
        mask = obj['fitBool_baseline']
    else:
        cols = ['Tag_ID', 'Start_UTC', 'nBUZZ', 'depth_first']
        mask = m.Session.eq('Baseline').fillna(False)
    names = {tag: {} for pair in pairs for tag in pair}
    cut = {'182': datetime(2017, 7, 1, 22, 18, tzinfo=UTC),
           '186': datetime(2017, 7, 6, 4, 12, tzinfo=UTC)}
    for (row, name, ts, mark, depth), valid in zip(m[cols].itertuples(name=None), mask, strict=True):
        if name not in names:
            continue
        if name[5:8] in cut and ts+60 > cut[name[5:8]].timestamp():
            valid = False
        t = round(ts*10)
        assert abs(t-ts*10) < 1e-4 and t not in names[name]
        names[name][t] = (int(row), float(depth) if valid else np.nan,
                          int(mark > 0) if valid and isfinite(mark) else np.nan)
    for a, b in pairs:
        yield a[5:8], {name[-4:]: dict(sorted(names[name].items())) for name in (a,b)}


def residual(rows):
    phases = [1 if end > start+10 else -1 if end < start-10 else 0 for start,end,_ in rows]
    labels = [m for _,_,m in rows]
    phase_totals = Counter(phases)
    hits = Counter(p for p, f in zip(phases, labels) if f)
    scale = 1/labels.count(1) + 1/labels.count(0)
    return [(f-hits[p]/phase_totals[p])*scale for p,f in zip(phases,labels)]


def independent(a, b):
    # Direct scalar accumulation by flag combination, no matrix scoring.
    counts = np.zeros((4,4))
    phase = 0.
    for ((x,y,f), u), ((z,w,h), v) in product(zip(a,residual(a)), zip(b,residual(b))):
        gap = abs((x+y)/2-(z+w)/2)
        counts[3-2*f-h] += (1, gap <= 100, 1/(1+(gap/100)**2), abs(x-z) <= 100)
        if gap <= 100:
            phase += u*v
    rates = counts[:,1:] / counts[:,0,None]
    score, smooth, start = rates[0] + rates[3] - rates[1] - rates[2]
    return np.array([*rates[:,0], score, rates[0,0] - counts[:,1].sum()/counts[:,0].sum(),
                     phase, smooth, start])


def fft_null(a, b):
    def normalized(rows):
        n = sum(x[2] for x in rows)
        return [1/n if f else -1/(len(rows)-n) for _,_,f in rows]
    k = [[abs((x+y)/2-(z+w)/2) <= 100 for z,w,_ in b] for x,y,_ in a]
    template = np.outer(normalized(a), normalized(b))
    return np.fft.ifft2(np.fft.fft2(k)*np.fft.fft2(template).conj()).real.flatten()


def segment(a, b, shift):
    # Search existing second-stream times, adding a sentinel on each side for ties.
    grid = [min(b)-600, *b, max(b)+600]
    for i, t in enumerate(list(a)[:-1]):
        target = t-10*shift
        hi = bisect_left(grid, target)
        u = min(grid[max(0,hi-1):hi+1], key=lambda z: abs(z-target))
        if u not in b or u+600 not in b or abs(u-target) > 300:
            yield 'outside', None
            continue
        x = (a[t][1], a[t+600][1], a[t][2])
        y = (b[u][1], b[u+600][1], b[u][2])
        if not all(map(isfinite, x+y)):
            yield 'masked', None
        elif min(*x[:2], *y[:2]) < 100:
            yield 'shallow', None
        else:
            yield 'deep', (i, (u-min(b))//600, x, y)


def profiles(data, tracks, shift, rng):
    a, b = data.values()
    source = list(segment(a, b, shift))
    spans, counts = s.join(*tracks.values(), shift)
    assert Counter(k for k,_ in source) == counts
    blocks = [[row for _,row in chunk] for k, chunk in groupby(source, lambda x: x[0]) if k == 'deep']
    assert [(z[0][0], z[0][1], len(z)) for z in blocks] == spans
    accepted, stats, draws = [], [], []
    for z, span in zip(blocks, spans, strict=True):
        x, y = [r[2] for r in z], [r[3] for r in z]
        if any(sum(t[2]==m for t in stream)<2 for stream in (x,y) for m in (0,1)):
            continue
        expected = independent(x,y)
        actual, phase, null = s.measure(*tracks.values(), span, shift == 0)
        check(expected, actual)
        assert phase == (any(residual(x)) and any(residual(y)))
        if shift == 0:
            ref = fft_null(x,y)
            check(ref, null)
            draws.append(rng.choice(ref, 9999, replace=True))
        accepted.append((x,y))
        stats.append(expected)
    return accepted, np.mean(stats, axis=0), np.mean(draws, axis=0) if draws else None


def directed(g, data, space):
    rows, excluded = [], Counter()
    for who, b in data.items():
        a = next(x for name,x in data.items() if name != who)
        timeline = list(b)
        last = -np.inf
        for u in a:
            i = bisect_left(timeline, u+600)
            if i >= len(b) or timeline[i]-u >= 1200:
                continue
            t = timeline[i]
            if t-1800 not in b or u-1800 not in a:
                continue
            depths, flags = [], []
            for stream, end in [(a,u), (b,t)]:
                depths.extend(stream[end-j*600][1] for j in range(4))
                flags.extend(stream[end-j*600][2] for j in (1,2,3))
            if not all(map(isfinite, depths+flags)):
                continue
            delta = depths[0]-depths[4]
            sign = 1 if delta > 0 else -1
            movement = sign*(depths[4]-depths[5])
            if (min(depths[0],depths[4]) < 30 or abs(delta) < 10 or abs(delta) > 150
                    or movement < 10 or (space and t-last < 1200)):
                continue
            last = t
            if t+1200 not in b or not all(isfinite(b[j][1]) for j in (t+600,t+1200)):
                excluded['lost'+str(flags[0])] += 1
                continue
            if not all(isfinite(b[j][2]) for j in (t,t+600)):
                excluded['flags'+str(flags[0])] += 1
                continue
            x, y = b[t][2], b[t+600][2]
            first = int(x and abs((depths[4]+b[t+600][1])/2-depths[0]) <= 100)
            second = int(y and abs((b[t+600][1]+b[t+1200][1])/2-depths[0]) <= 100)
            pre = b[t-2400][2] if t-2400 in b else np.nan
            key = (g, who, b[t][0], a[u-600][0])
            rows.append((key, (flags[0], sign, max(flags[3:]), pre, 2*movement >= abs(delta),
                               x or y, first or second, x, y, first, second)))
    return rows, excluded


def verify_match(rows, label):
    groups = defaultdict(lambda: [[], []])
    for (_, who, _, _), v in rows:
        cue, sign, prior, _, reach, start, near = v[:7]
        if label == 'among' and not start:
            continue
        groups[(who, sign, prior, reach)][cue].append(start if label=='start' else near)
    total, n, cells, represented = 0., 0, 0, 0
    for x, y in groups.values():
        if x and y:
            cells += 1
            represented += len(x)+len(y)
            size = min(len(x), len(y))
            n += size
            total += size*(mean(y)-mean(x))
    return n, cells, represented, total/n if n else np.nan


def verify_approach(g, data, tracks, space):
    pairs, excluded = directed(g, data, space)
    table, why = s.approaches(g, tracks, space)
    assert all(excluded[k] == why[k] for k in ['lost0','lost1','flags0','flags1'])
    assert len(pairs) == len(table) == len({k for k,_ in pairs})
    assert not table.duplicated(['b','br','ar']).any()
    lookup = dict(pairs)
    for b, br, ar, *v in table.itertuples(index=False, name=None):
        check(lookup[(g,b,br,ar)], v)
    for label in ('start','near','among'):
        tab = table if label != 'among' else table[table.start]
        result = s.match(tab, 'start' if label == 'start' else 'near')
        check(verify_match(pairs, label), result)
    return len(pairs)


def offsets(blocks):
    n = len(blocks)
    totals = np.zeros((n,4))
    for i, (a,_) in enumerate(blocks):
        for j, (_,b) in enumerate(blocks):
            scores = independent(a,b)
            totals[(j-i)%n] += scores[[4,6,0,5]]/n
    return totals


def main(root):
    tracks = {g: t for _,g,t in s.landing.records(root)}
    rng = np.random.default_rng(1636)
    for path, pin, names in FILES:
        observed, shuffles, effects, totals = [], [], [], Counter()
        for g, data in raw(root/path, pin, names):
            for who, track in tracks[g].items():
                r = data[who]
                assert list(r) == list(track.ticks) and len(set(track.rows)) == len(r)
                check(list(r.values()), np.column_stack([track.rows,track.depth,track.marks]))
            blocks, stats, draws = profiles(data, tracks[g], 0, rng)
            for delta in [-20,20]:
                profiles(data, tracks[g], delta, rng)
            observed.append(stats[4])
            shuffles.append(draws)
            other = offsets(blocks)
            check(other, swap.compare(tracks[g]))
            effects.append(other[:,0])
            cases, spaced = [verify_approach(g,data,tracks[g],mode) for mode in [False,True]]
            minutes = sum(len(a) for a,_ in blocks)
            totals.update(runs=len(blocks), minutes=minutes, approaches=cases, spaced=spaced)
            print(g, 'OK', len(blocks), 'runs', minutes, 'minutes', cases, 'approaches', spaced, 'spaced')
        effect = mean(observed)
        count = int(np.sum(np.mean(shuffles,axis=0) >= effect-1e-12))
        ref = [mean(p) for p in product(*effects)]
        tail = sum(v >= effect-1e-12 for v in ref)
        print('verified', dict(totals), f'S={effect:.7f} rotations={count}/9999 swap={tail}/{len(ref)}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
