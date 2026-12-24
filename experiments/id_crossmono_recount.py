"""Recount raw and pooled links without importing T-1615 detection or scoring."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt, hilbert, find_peaks
import soundfile as sf

GRID = np.arange(-2000, 2001)
EPS = 1e-10


def extract(x):
    sos = butter(4, [2000, 7500], fs=16000, btype='bandpass', output='sos')
    env = abs(hilbert(sosfiltfilt(sos, x.astype(float)).astype('f')))
    out = np.zeros_like(env)
    z = 10**.4
    for i in range(0, len(env), 32000):
        e = env[i:i+32000]
        m = np.median(e)
        dev = np.float32(float(np.median(abs(e-m)))*1.4826+1e-12)
        out[i:i+32000] = np.where((e > m+dev*z) & (e/(m+1e-12) >= z), e, 0)
    p = find_peaks(out, distance=192)[0]
    p = p[(p >= 80) & (p+80 < len(env))]
    order = np.lexsort((p, -env[p], p//16000))
    indices = p[order]
    starts = np.r_[0, np.flatnonzero(np.diff(indices//16000))+1]
    short = np.concatenate([indices[k:min(k+8, end)] for k, end in zip(starts, np.r_[starts[1:], len(p)])])
    return p/16000, np.sort(short)/16000


def vote(q, b, tol):
    votes = np.zeros(4001, int)
    for t in q:
        d = 1000*(b-t)
        idx = np.floor(d).astype(int)[:, None]+np.arange(-6, 7)
        keep = (abs(idx-d[:, None]) <= tol+EPS*1000) & (abs(idx) <= 2000)
        # Repeated grid indices contribute once per anchor.
        votes[idx[keep]+2000] += 1
    return votes


def select(queries, stream, w):
    ts = stream-20*w
    pools = [ts[(ts >= 0) & (ts < 10)], late(stream, w)][-len(queries):]
    tol = 2.5 if len(queries) == 2 else 5
    votes = [vote(q, b, tol) for q, b in zip(queries, pools)]
    total = sum(votes)
    center = GRID[np.lexsort((GRID, abs(GRID), -total))[0]]
    if total.max()-total[abs(GRID-center) > 20].max() < 2:
        return []
    for q, b, v in zip(queries, pools, votes):
        dist = abs(GRID-center)
        ix = np.lexsort((GRID, dist, -np.where(dist <= 10, v, -1)))[0]
        if v[ix] < max(4, .7*len(q)):
            return []
    # The final loop iteration is always the late query.
    picks = set()
    for t in q+GRID[ix]/1000:
        delta = abs(b-t)
        if delta.min() <= tol/1000+EPS:
            picks.add(b[np.where(delta <= delta.min()+EPS)[0][0]])
    return sorted(picks)


def matches(q, b):
    pos = hits = 0
    for x in q:
        while pos < len(b) and b[pos] < x-.001-EPS:
            pos += 1
        if pos < len(b) and b[pos] <= x+.001+EPS:
            pos += 1
            hits += 1
    return hits


def late(b, w):
    t = b-20*w
    return t[(t >= 9.01) & (t < 19)]


def recount(manifest, table, folder):
    cases = defaultdict(list)
    with table.open() as f:
        for r in csv.DictReader(f):
            if r['state'] == 'intact':
                cases[r['file']].append(r)
    results = defaultdict(list)
    with manifest.open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        stamp = row['first'].split('.')[1]
        if stamp not in cases:
            continue
        a, b = [dict(np.load(folder/'twoarrays'/(Path(row[k]).stem+'.npz'), allow_pickle=False))
                for k in ('first', 'second')]
        off = float(row['offset'])-51
        x, fs = sf.read(folder/'dual-audio'/row['second'], dtype='float32')
        assert fs == 16000
        dense, sparse = [z-off for z in extract(x[:, 1])]
        ch1 = extract(x[:, 0])[0]-off
        bt = b['times']-off
        for r in cases[stamp]:
            w = int(r['window'])
            t = a['times'][a['labels'] == int(r['a'])]-20*w
            q = t[(t >= 11.02) & (t < 16)]
            assert len(q) == int(r['n'])
            truth = late(bt[b['labels'] == int(r['b'])], w)
            both = [t[(t >= 2) & (t < 7)], q]
            for key, pool, queries in [
                ('ch2', dense, [q]), ('ch1', ch1, [q]), ('pooled', bt, [q]),
                ('reverse', dense, [q[0]+q[-1]-q[::-1]]),
                ('two', dense, both), ('twoSparse', sparse, both)
            ]:
                pred = select(queries, pool, w)
                hit = matches(pred, truth)
                recovered = hit >= 4 and hit >= .8*len(pred)
                shifted = sum(bool(select(queries, pool, k)) for k in range(9) if k != w)
                for group in ('all', r['day']):
                    results[r['sample'], key, group].append(
                        [1, bool(pred), len(pred), hit, len(truth), recovered, shifted])
    print('sample method subset queries issues picks hits available recovered shifted')
    for key, values in sorted(results.items()):
        print(*key, *np.sum(values, axis=0))


if __name__ == '__main__':
    recount(*map(Path, sys.argv[1:]))
