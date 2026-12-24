"""Replay dive-coupling-plan.md. Keep per-issue diagnostics local."""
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
                at, az = data[1-b][:2]
                indices = [k, pre-1, pre]
                j = at.searchsorted(times[indices], side='right') - 1
                if min(j)<1 or any(times[indices]-at[j]>=60) or any(at[j]-at[j-1]!=60):
                    counts['A history'] += 1
                    continue
                # Rematch from truncated click lists and check the whole ordered prefix.
                cut = sc.prefixes(x[x<=end], y[y<=end])
                assert cut == [pair for pair in cache if pair[0]<=end]
                closing = bool(np.median(margin[-3:]) < np.median(margin[:3]))
                if k+1 == len(times) or times[k+1]-now != 60:
                    counts['lost', closing] += 1
                    continue
                i, l = x.searchsorted(t), y.searchsorted(u)
                assert np.array_equal(y[l], u)
                dz = abs(data[0][4][i]-data[1][4][l])
                robust = bool(np.all(margin > dz/1600 + 1 + .00005*(u-4230-offset)))
                counts['issued'] += 1
                changes = [(az[h]-az[h-1], z[n]-z[n-1], z[n+1]-z[n])
                           for n,h in zip(indices,j)]
                yield b, dive, int(ids[k]), closing, robust, changes
        print('B', b, counts)


def score(rows):
    if not rows:
        return
    b, dive, ids, close, robust, changes = zip(*rows)
    rotated = np.array(close)
    for tag in set(b):
        mask = np.array(b)==tag
        rotated[mask] = np.roll(rotated[mask], 1)
    a, prior, actual = np.asarray(changes).transpose(2,1,0)
    own = abs(actual-prior)
    always = abs(actual-(prior+a)/2)
    cue = np.where(close, always, own)
    gain = own[0]-cue[0]
    print('n dives closing robust wins ties losses', len(rows), len(set(dive)),
          sum(close), sum(robust), sum(gain>0), sum(gain==0), sum(gain<0))
    print('T pre P prior cue gains', own.mean(1), cue.mean(1), (own-cue).mean(1))
    print('always rotated', always[0].mean(), np.where(rotated, always[0], own[0]).mean())
    print('B dive row closing robust A B actual own cue gain without-dive')
    for n,r in enumerate(rows):
        other = np.array(dive)!=dive[n]
        print(*r[:5], *np.round([*r[5][0],own[0,n],cue[0,n],gain[n],
                                 gain[other].mean() if other.any() else np.nan],4).tolist())


def hindsight(rows):
    """Post hoc upper bound for any fixed weight on the same closing cases."""
    residuals = []
    weights = [0., 1.]
    for _, _, _, closing, _, changes in rows:
        a, b, actual = changes[0]
        gap = a-b if closing else 0.
        residuals.append((b-actual, gap))
        if gap and 0 < (actual-b)/gap < 1:
            weights.append((actual-b)/gap)

    def gain(w):
        return sum(abs(r)-abs(r+w*g) for r, g in residuals)/len(rows)

    best = max(weights, key=gain)
    print('post hoc best fixed weight and gain', best, gain(best))


if __name__ == '__main__':
    data = list(sc.pressure.read(Path(sys.argv[1])).values())
    for shift in (0,-1,1):
        cases = list(issues(data, shift))
        keys = {(r[2],r[3]) for r in cases}
        if shift == 0:
            base = keys
            hindsight(cases)
        print('removed added', base-keys, keys-base)
        score(cases)
        for tag in range(2):
            score([r for r in cases if r[0]==tag])
    for shift in (-60,60):
        cache = sc.prefixes(data[0][3],data[1][3]+4230+shift)
        print('decoy', shift, len(sc.chains(cache,np.inf)))
