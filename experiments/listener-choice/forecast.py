"""Reconstruct the two recipient grids and compare them with T-1372."""
from dataclasses import dataclass, replace
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sonar_clearance as old


@dataclass(frozen=True)
class Minute:
    time: float
    z: float
    w: float
    change: float
    flags: tuple

    @property
    def away(self):
        return int(np.sign(self.z - self.w))

    def depth(self, step=0, speed=1, along=False):
        direction = np.sign(self.change) if along else self.away
        return max(0., self.z + speed*self.change + step*direction)


def minute(other, own, k, mask):
    """Predictors only. k is the latest available recipient minute."""
    if not 3 <= k < len(own[0]):
        return
    t = own[0][k]
    j = other[0].searchsorted(t, side='right') - 1
    if j < 3 or t - other[0][j] >= 60:
        return
    if any(np.any(np.diff(q[0][i-3:i+1]) != 60)
           for q, i in [(own, k), (other, j)]):
        return
    return Minute(t, own[1][k], other[1][j], own[1][k]-own[1][k-1],
                  (mask[own[2][k]-1], mask[other[2][j]-1]))


def followed(own, k):
    return k+1 < len(own[0]) and own[0][k+1] - own[0][k] == 60


def comparison(other, own, mask, now, first, at_end=True):
    choices = []
    for k in np.flatnonzero((first-own[0] >= 180+60*at_end)
                            & (first-own[0] <= 3600+60*at_end)):
        past = minute(other, own, k, mask)
        if past is None or not followed(own, k):
            continue
        if (past.away == now.away and past.flags == now.flags
                and np.sign(past.change) == np.sign(now.change)):
            cost = (abs(past.z-now.z)/100 + abs(past.change-now.change)/20
                    + abs(past.w-now.w)/200)
            choices.append((cost, -past.time, k))
    if choices:
        return min(choices)[2]


def prefix(own, t):
    n = own[0].searchsorted(t, side='right')
    return tuple(x[:n] for x in own[:3])


def reconstruct(data, mask, runs, rows, shift):
    """Rows are locators from T-1372. Check them without using its predictions."""
    result = {}
    for role, selected in enumerate(rows):
        for row in selected:
            n = row['run']
            caller = 'ab'.index(row['caller'])
            own, other = data[1-caller], data[caller]
            g = runs[n-1]
            start = old.ORIGIN + shift + min(g[0, 0], sum(g[0]))
            ready = old.ORIGIN + shift + max(g[11, 0], sum(g[11])) + 10
            k = own[0].searchsorted(ready)
            prior = own[0].searchsorted(start) - 2
            now = minute(other, own, k, mask)
            pre = minute(other, own, prior, mask)
            assert pre and now and followed(own, k) and followed(own, prior)
            assert pre.time+60 < start and now.time >= ready
            assert row['issue'] == now.time and row['bid'] == own[2][k]
            assert row['sign'] == now.away
            assert now == minute(prefix(other, now.time), prefix(own, now.time), k, mask)
            assert pre == minute(prefix(other, pre.time), prefix(own, pre.time), prior, mask)
            # Mask is an archived context check only. No forecast uses it.
            for at_end, key in [(True, 'matched'), (False, 'issue_match')]:
                m = comparison(other, own, mask, now, start, at_end)
                if m is not None:
                    assert own[0][m+1] < start
                    assert m == comparison(prefix(other, now.time), prefix(own, now.time),
                                           mask, now, start, at_end)
                    result[n, caller, key] = minute(other, own, m, mask), own[1][m+1]
            result[n, caller, 'now'] = now, own[1][k+1]
            result[n, caller, 'before'] = pre, own[1][prior+1]
            result[n, caller, 'early'] = replace(now, change=pre.change), own[1][k+1]
            if not role:
                result[n, 'opening'] = caller
    return result


def verify_cases(rows, current):
    ids, rev = [sorted(r['run'] for r in group) for group in rows]
    if ids != rev or len(ids) != 26 or len(set(ids)) != len(ids):
        raise ValueError("Different retained cases")
    occupied = {}
    for group in rows:
        for row in group:
            n = row['run']
            if occupied.setdefault(row['minute'], n) != n:
                raise ValueError("A mixed choice can collide")
    for n in ids:
        a, b = [current[n, who, 'now'][0] for who in range(2)]
        assert a.time != b.time
    opening = [current[n, 'opening'] for n in ids]
    assert sum(opening) == 13
    print("Directions before scoring, by caller (up, unchanged, down, already moving away)")
    for c in range(2):
        pts = [current[n, c, 'now'][0] for n in ids]
        print('ab'[c], *(sum(p.away == s for p in pts) for s in (-1, 0, 1)),
              sum(p.change*p.away > 0 for p in pts))
    print("Same sign across both roles", sum(current[n, 0, 'now'][0].away ==
                                              current[n, 1, 'now'][0].away for n in ids))
    return ids, np.array(opening, dtype=bool)


def timing(data, runs, ids):
    seconds, lags, depths = [], [], []
    for n in ids:
        t, d = runs[n-1][11]
        seconds.append(t+d-4230)
        lags.append(d)
        z = []
        for tag, stamp in zip(data, (t, t+d-4230)):
            i = np.argmin(abs(tag[3] - stamp))
            assert abs(tag[3][i] - stamp) < 1e-8
            z.append(tag[4][i])
        depths.append(z)
    return tuple(map(np.array, (seconds, lags, depths)))


def read(root):
    # T-505 verifies both source digests before parsing.
    data = list(old.pressure.read(root).values())
    mask = np.asarray(old.rdata.read_rda(root/'S160W/Supplementary_data.Rdata')
                      ['fitBool_baseline'], bool).ravel()
    x, y = data[0][3], data[1][3]+4230
    cache = old.prefixes(x, y)
    runs = old.chains(cache, np.inf)
    assert len(runs) == 50 and sum(map(len, runs)) == 2050
    assert sum(old.vote(x, y, g) is not None for g in runs) == 30
    return data, mask, runs, cache, x, y


def check_windows(args, ids, current):
    """Also look for openings present in an issue prefix that disappear on the full lists."""
    data, _, runs, cache, x, y = args
    signatures = {g[:12].tobytes(): n for n, g in enumerate(runs, 1)}
    possible = {old.ORIGIN + max(t, t+d) + 10 for _, group in cache for t, d in group}
    seen = set()
    for caller in (0, 1):
        times = data[1-caller][0]
        for k in sorted(set(times.searchsorted(list(possible)))):
            if k == len(times):
                continue
            end = times[k] - old.ORIGIN
            for g in old.chains(cache, end):
                t, d = g[11]
                if times.searchsorted(old.ORIGIN + max(t, t+d) + 10) != k:
                    continue
                vote = old.vote(x[x <= end], y[y <= end], g)
                if vote is None:
                    continue
                n = signatures[g[:12].tobytes()]
                assert vote == old.vote(x, y, runs[n-1])
                if n in ids:
                    assert current[n, caller, 'now'][0].time == times[k]
                    seen.add((n, caller))
    assert len(seen) == 2*len(ids)
    print('Verified candidate issues on prefixes', len(seen))


def issues(args, shift=0):
    data, mask, runs, *_ = args
    rows = [old.select(*args, shift=shift, swap=s) for s in (False, True)]
    current = reconstruct(data, mask, runs, rows, shift)
    ids, opening = verify_cases(rows, current)
    return rows, ids, opening, current
