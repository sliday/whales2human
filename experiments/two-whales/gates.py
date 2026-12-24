"""Checks on invented data (plan.md, sections 11 and 16). Usage: gates.py [worlds]. Reads no recording."""
import datetime, sys
from multiprocessing import Pool
import numpy as np
import core

NAMES = [(w, d) for w, d, _ in core.BLOCKS]
BLOCK = np.repeat(np.arange(len(NAMES)), [n for _, _, n in core.BLOCKS])
DATES = sorted({d for _, d in NAMES})
DAY = np.array([DATES.index(NAMES[b][1]) for b in BLOCK])
REAL = core.design(NAMES)[0]
TEMPLATE = np.array([core.vector(t + [0] * (9 - len(t))) for t in
                     ([.2] * 3, [.3, .3, .1, .1], [.15] * 5, [.12] * 6)])
EVEN, M1, M2 = np.full(4, .25), np.array([.49, .01, .25, .25]), np.array([.01, .49, .25, .25])
WORLDS = {1: 'nothing', 2: 'nothing, strong day', 3: 'nothing, near dates alike', 4: 'voice .15',
          5: 'voice .12', 6: 'other mix', 7: 'voice .30 and other mix', 8: 'nothing, years differ'}


def near_dates():
    out, last, g = {}, None, -1
    for d in DATES:
        t = datetime.date.fromisoformat(d)
        if last is None or (t - last).days > 2:
            g += 1
        out[d], last = g, t
    return out


def world(kind, rng):
    conc = 1.2 if kind == 2 else 4
    voice = {4: .15, 5: .12, 7: .30}.get(kind, 0)
    shared = {3: near_dates(), 8: {d: d[:4] for d in DATES}}.get(kind)
    memo, X = {}, np.zeros((len(BLOCK), 8))
    for b, (w, d) in enumerate(NAMES):
        base = EVEN if kind not in (6, 7) else (M1 if w == core.A else M2)
        key = shared[d] if shared else b
        if key not in memo:
            memo[key] = rng.dirichlet(conc * base), rng.normal(0, .12 if kind == 8 else .06)
        mix, tempo = memo[key]
        if kind == 8:
            tempo = tempo + rng.normal(0, .06)
        i = np.where(BLOCK == b)[0]
        X[i] = TEMPLATE[rng.choice(4, len(i), p=mix)] * np.exp(tempo + (w == core.B) * voice)
    return X * np.exp(rng.normal(0, .04, X.shape))


def random_split(X, rng):
    """Share right when codas of a day are split at random over ten folds."""
    fold = rng.permutation(len(X)) % 10
    V = core.votes(X, fold, BLOCK, len(NAMES))
    return ((V @ REAL > core.K / 2) == REAL[BLOCK]).mean()


def one(job):
    kind, seed = job
    rng = np.random.default_rng([kind, seed])
    X = world(kind, rng)
    V = core.votes(X, DAY, BLOCK, len(NAMES))
    s = core.scores(V, BLOCK, REAL)[0]
    p = [(1 + (core.scores(V, BLOCK, core.some(NAMES, 1000, rng, y)) >= s - core.EPS).sum()) / 1001
         for y in (False, True)]
    return s, *p, random_split(X, rng) if kind == 1 else np.nan


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    ok = True
    print(f'{n} worlds each. Share of worlds with p<=.05 and p<=.01')
    print('world                          mean S   p.05   p.01  year.05 year.01  S>=.90  stands')
    with Pool() as pool:
        for k, label in WORLDS.items():
            r = np.array(pool.map(one, [(k, i) for i in range(n)], chunksize=20))
            s, p, y = r[:, 0], r[:, 1], r[:, 2]
            q = [(p <= .05).mean(), (p <= .01).mean(), (y <= .05).mean(), (y <= .01).mean(),
                 (s >= .9).mean(), ((p <= .01) & (s >= .9)).mean()]
            print(f'{k} {label:28s} {s.mean():.3f}  ' + '  '.join(f'{v:.4f}' for v in q), flush=True)
            if k in (1, 2, 3):
                ok &= q[0] <= .065 and q[1] <= .017
            if k in (1, 2, 3, 8):
                ok &= q[2] <= .065 and q[3] <= .017
            ok &= {4: q[1] >= .8, 5: q[0] >= .8, 6: q[0] >= .8, 7: q[5] >= .9}.get(k, True)
            if k == 1:
                print(f'  codas split at random: share right {r[:, 3].mean():.3f}, whole dates left out {s.mean():.3f}')
    print('gates', 'PASS' if ok else 'FAIL')
