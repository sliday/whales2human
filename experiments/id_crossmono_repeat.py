"""Estimate a shared lag from both raw intervals without an earlier track on 705."""
from pathlib import Path
import csv
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_crossmono as raw

L = raw.LAGS
EPS = raw.EPS


def votes(q, peaks):
    count = np.zeros(len(L), dtype=int)
    for t in q:
        d = (peaks-t)*1000
        d = d[abs(d) <= 2002.5+1e-7]
        keep = np.zeros(len(L), bool)
        for v in d:
            lo = max(0, int(np.ceil(v-2.5-1e-7))+2000)
            hi = min(4000, int(np.floor(v+2.5+1e-7))+2000)
            keep[lo:hi+1] = True
        count += keep
    return count


def search(queries, pools, verify=None, strongest=None):
    x, y = [votes(q, p) for q, p in zip(queries, pools)]
    scores = x+y
    candidates = np.flatnonzero(scores == scores.max())
    center = candidates[np.argmin(abs(L[candidates]))]
    empty = np.array([])
    if scores[center] - scores[abs(L-L[center]) > 20].max() < 2:
        return empty
    grid = np.flatnonzero(abs(L-L[center]) <= 10)
    for q, hits in zip(queries, [x, y]):
        best = hits[grid].max()
        if best < 4 or 10*best < len(q)*7:
            return empty
        choices = grid[hits[grid] == best]
        idx = choices[np.argmin(abs(choices-center))]
    picks, delays = [], []
    for mark in queries[1] + L[idx]/1000:
        diff = abs(pools[1]-mark)
        if diff.min() <= .0025+EPS:
            picks.append(pools[1][np.flatnonzero(diff <= diff.min()+EPS)[0]])
            delays.append(picks[-1] - (mark - L[idx]/1000))
    picks, selected = np.unique(picks, return_index=True)
    if verify is None:
        return picks
    delays = np.array(delays)[selected]
    if len(picks) < 4:
        return empty
    ok = np.ones(len(picks), bool)
    if verify in ('median', 'both'):
        ok &= np.array([abs(v - np.median(np.delete(delays, i))) <= .001+EPS
                        for i, v in enumerate(delays)])
    if verify in ('energy', 'both'):
        ok &= np.isin(picks, strongest)
    return picks[ok] if ok.sum() >= 4 else empty


def collect(src, study, tracks, folder, sparse, verify=None):
    with (study/'id-relink.csv').open() as f:
        selected = [r for r in csv.DictReader(f) if r['state']=='intact']
    with (src/'id-twoarrays.csv').open() as f:
        for record in csv.DictReader(f):
            stamp = record['first'].split('.')[1]
            rows = [r for r in selected if r['file']==stamp]
            if not rows:
                continue
            with np.load(tracks/(Path(record['first']).stem+'.npz')) as file:
                x, a = file['times'], file['labels']
            offset = int(record['offset'])-51
            with np.load(folder/(stamp+'.npz')) as file:
                stream = file['sparse' if sparse else 'ch2']-offset
                strongest = file['sparse']-offset
            top = [raw.cut(strongest, i, 9.01, 19) for i in range(9)]
            pools = [(raw.cut(stream, i, 0, 10), raw.cut(stream, i, 9.01, 19)) for i in range(9)]
            with np.load(tracks/(Path(record['second']).stem+'.npz')) as file:
                y, b = file['times']-offset, file['labels']
            for r in rows:
                j, ka, kb = [int(r[k]) for k in ('window', 'a', 'b')]
                q = [raw.cut(x[a==ka], j, lo, hi) for lo, hi in [(2,7),(11.02,16)]]
                assert min(map(len, q)) >= 5
                rev = [v[0]+v[-1]-v[::-1] for v in q]
                target = raw.cut(y[b==kb], j, 9.01, 19)
                others = raw.cut(y[b!=kb], j, 9.01, 19)
                counts = [raw.evaluate(search(train, pools[j], verify, top[j]), target, others) for train in (q, rev)]
                shifted = sum(bool(len(search(q, p, verify, top[i]))) for i,p in enumerate(pools) if i != j)
                yield r, np.array(counts), shifted


def summary(tag, rows):
    counts = sum(r[1] for r in rows)
    print(tag, len(rows), *counts[0], counts[1,-1], sum(r[2] for r in rows), 8*len(rows))


if __name__ == '__main__':
    print('sample queries issued picks correct other target recovered reverseHits shifted trials')
    verify_mode = '--verify' in sys.argv
    settings = [(False, v) for v in ('median','energy','both')] if verify_mode else [(False,None),(True,None)]
    for sparse, verify in settings:
        rows = list(collect(*map(Path, sys.argv[1:5]), sparse, verify))
        print('check', verify) if verify_mode else print('sparse', sparse)
        for sample in ['transfer','screen']:
            group = [r for r in rows if r[0]['sample']==sample]
            summary(sample, group)
            summary('first', [r for r in group if int(r[0]['first'])])
            for day in sorted({r[0]['day'] for r in group}):
                summary(day, [r for r in group if r[0]['day'] == day])
                rest = [r[1] for r in group if r[0]['day'] != day]
                if rest:
                    total = sum(rest)
                    print('omit', day, (total[0,-1]-total[-1,-1])/len(rest))
