"""Axial movement after spacing widens. Fold structure adapted from T-1547."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

S = 10**9


def paths(m, offset, t, step, sign):
    """Eight seconds from t, on the original sample grid."""
    j = 10*t[:, None]-offset//(S//10)+np.arange(0, 80, step)
    inside = (j[:, 0] >= 0) & (j[:, -1] < len(m['p']))
    j[~inside] = 0
    poses = np.stack((m['head'][j], sign*m['pitch'][j], m['roll'][j]), axis=-1)
    ok = inside & np.isfinite(poses).all((1, 2))
    poses[~ok] = 0
    # Body coordinates. Do not join adjacent windows.
    r = Rotation.from_euler('ZYX', poses.reshape(-1, 3))
    starts = np.arange(len(r)).reshape(j.shape)[:, :-1].ravel()
    v = (r[starts].inv()*r[starts+1]).as_rotvec().reshape(len(t), -1, 3)
    x = abs(v[:, :, 0]).sum(1)
    y = np.linalg.norm(v[:, :, 1:], axis=2).sum(1)
    return x, y, ok


def build(api, data, day, b, shift, step, sign, limit):
    left, right, origin = api['PAIRS'][day]
    delay = {day+left: 0, day+right: origin*10**7+shift*S}
    a, = delay.keys()-{b}
    x, y = [data[k][0]+delay[k] for k in (a, b)]
    q = np.arange(0, x[-1]//S+4, 5)
    q = q[(q-60)*S >= max(x[0], y[0])]
    last = x.searchsorted((q-1)*S, 'right')-1
    recent = (last >= 3) & (x[last] > (q-3)*S)
    recent &= y.searchsorted(q*S, 'right') > y.searchsorted((q-60)*S, 'right')
    flow = [len(q), recent.sum()]
    q = q[recent]
    g = np.diff(x[last[recent, None]+np.arange(-3, 1)])
    reg = ((g >= S//5) & (g <= 3*S//2)).all(1)
    q, g = q[reg], g[reg]
    keep = np.array([not api['copies'](x, y, t) for t in q])
    flow += [len(q), keep.sum()]
    q, g = q[keep], g[keep]
    A, B = [api['bins'](data[k][1], delay[k], q) for k in (a, b)]
    own, vb = api['history'](B)
    extra, va = api['history'](A)
    valid = va & vb
    if limit:
        valid &= (abs(A[1][:, :20]) <= limit).all(1) & (abs(B[1][:, :20]) <= limit).all(1)
    trend = np.sign(B[0][valid, 19]-B[0][valid, 14])
    q, g = q[valid], g[valid]
    trigger = (np.diff(g) > 0).all(1)

    def history(k, features, stamps):
        u, v, ok = paths(data[k][1], delay[k], q-8, step, sign)
        count = stamps.searchsorted(q*S, 'right')-stamps.searchsorted((q-10)*S, 'right')
        share = np.divide(u, u+v, out=np.zeros_like(u), where=u+v > 0)
        return [f[valid] for f in features]+[count/10, share, u+v], ok, u <= v

    own, good, prior = history(b, own, y)
    extra, other, _ = history(a, extra, x)
    eligible = good & other & prior
    u, v, complete = paths(data[b][1], delay[b], q[eligible], step, sign)
    print('flow', shift, step, sign, limit, b, *flow, len(q), eligible.sum(),
          *[int((mask & h).sum()) for mask in (~complete, complete)
            for h in (trigger[eligible], ~trigger[eligible])])
    info = np.column_stack((q[eligible], trigger[eligible], trend[eligible], u > v))
    features = np.column_stack(own+extra+[np.median(g, axis=1)/S])
    return info.astype(int)[complete], features[eligible][complete]


def predict(test, train):
    count = np.ones(len(test), int)
    for x, y in train:
        j = np.argsort(cdist(test, x, 'cityblock'), kind='stable')[:, :12]
        count += y[j].sum(1)
    return count


def rotate(m, step):
    flags = np.zeros(len(m), bool)
    for sign in (-1, 0, 1):
        idx = m[:, 2] == sign
        flags[idx] = np.roll(m[idx, 1], step)
    return flags


def errors(y, shared, own):
    p = shared/26
    return np.column_stack([(y-v)**2 for v in (.95*p+.05, p, own/26)])


def run(api, data, extract, vote, shuffle, score, *, screen=None):
    settings = [(0, 1, -1, 0), (0, 2, -1, 0), (0, 1, 1, 0), (0, 1, -1, 45),
                (-1, 1, -1, 0), (1, 1, -1, 0)]
    for setting in settings[:1] if screen else settings:
        bank = {b: extract(api, data, d, b, *setting) for d, (l, r, _) in api['PAIRS'].items()
                for b in (d+l, d+r)}
        if screen:
            # Post-score review check. Remove outcomes before building any fold.
            del bank['sw14_119b']
            for b in ('sw15_078b', 'sw15_078c'):
                m, x = bank[b]
                # Last eligible decision on the first clock, in whole seconds.
                before = m[:, 0] <= screen
                bank[b] = m[before], x[before]
        results = []
        for d in api['PAIRS']:
            training = []
            for day in sorted(set(api['PAIRS'])-{d}):
                pairs = [bank[b] for b in sorted(bank) if b.startswith(day)]
                x = np.vstack([f for m, f in pairs])
                assert len(x) >= 12
                training.append((x, np.concatenate([m[:, 3] for m, f in pairs])))
            rows = []
            for b in sorted(k for k in bank if k.startswith(d)):
                m, x = bank[b]
                shared = vote(x, training)
                own = vote(x[:, :9], [(f[:, :9], y) for f, y in training])
                prior, later = [shuffle(m, s) for s in (1, -1)]
                e = score(m[:, 3], shared, own)
                for i in range(len(m)):
                    print('case', *setting, b, *m[i], int(prior[i]), int(later[i]),
                          shared[i], own[i], *(f'{v:.8f}' for v in e[i]))
                print('direction', *setting, b, m[:, 1].sum(), m[:, 1] @ m[:, 3])
                rows.append((m, e, prior, later))
            m, e, prior, later = map(np.concatenate, zip(*rows))
            cue = m[:, 1] > 0
            gain = e[:, 1]-e[:, 0]
            values = [*e[cue].mean(0), gain[prior].mean(), gain[later].mean()]
            results.append(values)
            print('day', *setting, d, len(m), cue.sum(), m[cue, 3].sum(), m[~cue, 3].sum(),
                  int((cue & prior).sum()), *(f'{v:.8f}' for v in values))
        print('mean', *setting, *(f'{v:.8f}' for v in np.mean(results, axis=0)))


if __name__ == '__main__':
    api = runpy.run_path(sys.argv[1])
    run(api, api['load'](*map(Path, sys.argv[2:])), build, predict, rotate, errors)
