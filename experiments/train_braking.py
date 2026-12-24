"""Replay train-braking-plan.md. Keep per-issue diagnostics local."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sonar_clearance as sc


def issues(data, offset):
    x, y = data[0][3], data[1][3] + 4230 + offset
    cache = sc.prefixes(x, y)
    print('chains', offset, len(sc.chains(cache, np.inf)))
    for b, (times, z, ids, *_) in enumerate(data):
        seen = set()
        counts = Counter()
        previous = -np.inf
        dive = None
        for k, now in enumerate(times):
            if z[k] > 20 and (not k or z[k-1] <= 20 or now-times[k-1] != 60):
                dive = int(ids[k])
            end = now - sc.ORIGIN - 10
            if not any(previous < done <= end for done, _ in cache):
                continue
            previous = end
            used = False
            for g in sc.chains(cache, end):
                key = tuple(g[0])
                if key in seen:
                    continue
                seen.add(key)
                t, lag = g[:12].T
                u = t + lag
                if min(np.diff(t).min(), np.diff(u).min()) <= 0:
                    counts['unordered'] += 1
                    continue
                maker = sc.vote(x[x <= end], y[y <= end], g)
                if maker != 1-b:
                    counts['unclear' if maker is None else 'other direction'] += 1
                    continue
                margin = (2*b-1)*lag
                if margin.min() <= 0:
                    counts['order'] += 1
                    continue
                pre = times.searchsorted(sc.ORIGIN + min(t[0], u[0])) - 1
                if z[k] <= 20 or pre < 3 or now-times[pre-3] != (k-pre+3)*60:
                    counts['surface/history'] += 1
                    continue
                if used:
                    counts['repeat'] += 1
                    continue
                used = True
                gaps = np.diff(u if b else t)
                short = bool(np.median(gaps[-3:]) < np.median(gaps[:3]))
                if k+1 == len(times) or times[k+1]-now != 60:
                    counts['lost', short] += 1
                    continue
                counts['issued'] += 1
                robust = bool(np.all(margin > 1 + .00005*(u-4230-offset)))
                if offset == 0:
                    # Post hoc necessary condition under the direct-path model.
                    # Each depth belongs to the click on its own list.
                    za = data[0][4][np.searchsorted(x, t)]
                    zb = data[1][4][np.searchsorted(y, u)]
                    slack = margin - np.abs(za-zb)/1600
                    worst = slack - (1 + .00005*(u-4230))
                    print('vertical path slack, row, nominal, stressed (s)',
                          int(ids[k]), round(float(slack.min()), 4),
                          round(float(worst.min()), 4))
                yield (b, dive, int(ids[k]), short, robust, k, pre, float(margin.min()))
        print('B', b, counts)


def score(data, rows, detail=False):
    errors = []
    for i, (b, dive, row, short, robust, k, pre, margin) in enumerate(rows):
        z = data[b][1]
        w, v, actual = abs(np.diff(z[k-2:k+2]))
        old, before = abs(np.diff(z[pre-2:pre+1]))
        tags = [r for r in rows if r[0] == b]
        rotated = tags[tags.index(rows[i])-1][3]
        predicted = [v, v*(1-.25*short), .75*v, v*(1-.25*rotated), (v+w)/2]
        e = [abs(p-actual) for p in predicted]
        e += [abs(old-before), abs(old*(1-.25*short)-before)]
        errors.append(e)
        if detail:
            print('B dive row short robust margin v actual gain', b, dive, row,
                  int(short), int(robust), *np.round([margin,v,actual,e[0]-e[1]], 3).tolist())
    if not rows:
        return
    a = np.array(errors)
    gain = a[:,0]-a[:,1]
    dives = sorted(set(r[:2] for r in rows))
    print('n dives short robust wins ties', len(rows), len(dives), sum(r[3] for r in rows),
          sum(r[4] for r in rows), sum(gain>0), sum(gain==0))
    print('prior cue always rotated mean2 prePrior preCue', a.mean(axis=0).round(5))
    if detail:
        for d in dives:
            mask = np.array([r[:2] == d for r in rows])
            print('dive n gain without', d, mask.sum(), gain[mask].mean(), gain[~mask].mean())
        for b in range(2):
            score(data, [r for r in rows if r[0]==b])
        score(data, [r for r in rows if r[4]])


if __name__ == '__main__':
    data = list(sc.pressure.read(Path(sys.argv[1])).values())
    for times, _, _, marks, _ in data:
        print('grid and mark spans', times[[0,-1]], marks[[0,-1]])
    for shift in (0,-1,1):
        cases = list(issues(data, shift))
        keys = {(r[2],r[3]) for r in cases}
        if shift == 0:
            base = keys
        print('removed added', base-keys, keys-base)
        score(data, cases, shift == 0)
    for shift in (-60,60):
        cache = sc.prefixes(data[0][3],data[1][3]+4230+shift)
        print('decoy', shift, len(sc.chains(cache,np.inf)))
