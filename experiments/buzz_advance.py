"""T01 #1746. Supply the pinned S160W Rdata file."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata

path = Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest() != 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8':
    raise ValueError('Wrong S160W version')
data = rdata.read_rda(path)
table = data['mtab'].copy()
table['base'] = data['fitBool_baseline']
pairs = [('241a','241b'), ('244a','245a'), ('255b','255c'), ('259a','259b')]
tags = {}
for name in sum(pairs, ()):
    m = table[table.ind == 'sw19_' + name].sort_values('datetime')
    t = np.rint(m.datetime.to_numpy(float)*10).astype(int)
    assert np.all(np.diff(t) == 600)
    flags = m.BUZZ_pres.to_numpy(float)
    flags = np.where(m.base & np.isin(flags, [0,1]), flags, np.nan)
    tags[name] = t, flags, m.depth_first.to_numpy(float)


def windows(a, b, offset, counts):
    at, x, z = tags[a]
    bt, y, w = tags[b]
    for i, t in enumerate(bt):
        j = (t-600-at[0]-offset*10)//600
        if "--carry" in sys.argv:
            j = min(j, len(x)-1)
        if i < 3 or j < 2 or j >= len(x):
            counts['edge'] += 1
            continue
        features = [1, *y[i-3:i], w[i-3], w[i], *x[j-2:j], z[j-2], z[j]]
        if not np.isfinite(features + [x[j]]).all():
            counts['history'] += 1
        elif i+1 >= len(y) or not np.isfinite(y[i:i+2]).all():
            counts['follow', int(x[j])] += 1
        else:
            yield [*features, x[j], y[i]-y[i+1], t, ord(b[-1])]


def verify(a, b):
    # Independent join by timestamp dictionary, no row arithmetic.
    def lookup(name):
        t, flags, depth = tags[name]
        return dict(zip(t, zip(flags, depth)))
    left, right = lookup(a), lookup(b)
    result = Counter()
    for t in right:
        s = max((u for u in left if u <= t-600), default=None)
        if s is None or ("--carry" not in sys.argv and t-s >= 1200):
            continue
        try:
            p = [left[s-k] for k in (1200,600,0)]
            q = [right[t+k] for k in (-1800,-1200,-600,0,600)]
        except KeyError:
            continue
        if all(np.isfinite(v[0]) for v in p+q) and all(
                np.isfinite(v[1]) for v in (p[0],p[2],q[0],q[3])):
            result[p[2][0], q[3][0]-q[4][0]] += 1
    return result


np.set_printoptions(precision=7)
for offset in (0, -1, 1):
    counts = Counter()
    sets = []
    for a,b in pairs:
        rows = list(windows(a,b,offset,counts)) + list(windows(b,a,offset,counts))
        if not offset:
            tally = Counter((r[10], r[11]) for r in rows)
            assert tally == verify(a,b) + verify(b,a)
            print(a, [tally[c,y] for c in (0,1) for y in (-1,0,1)])
        sets.append(np.array(rows))
    scores = []
    for k, test in enumerate(sets):
        train = np.vstack(sets[:k]+sets[k+1:])
        def predict(n):
            beta = np.linalg.lstsq(train[:,:n], train[:,11], rcond=None)[0]
            return test[:,:n] @ beta
        shared = predict(10)
        guesses = np.array([predict(6), shared, shared+.05*test[:,10], shared+.05*test[:,7]])
        loss = (guesses-test[:,11])**2
        scores.append(loss.mean(axis=1))
        if not offset:
            print(pairs[k], len(test), scores[-1])
            i = np.argmax(loss[2]-loss[1])
            print('miss', int(test[i,12]), chr(int(test[i,13])), shared[i], test[i,11])
    all_rows = np.vstack(sets)
    print(offset, counts, len(all_rows), np.mean(scores, axis=0),
          np.delete(scores,np.argmax(list(map(len,sets))),axis=0).mean(axis=0))
    for c in (0,1):
        r = all_rows[all_rows[:,10]==c]
        print(c,len(r),np.mean(r[:,1]-r[:,2]),r[:,11].mean())
