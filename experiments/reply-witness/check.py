"""Independent S01 verifier for the nine window forecasts. Does not import the primary audit or historical scorers.

OPENBLAS_NUM_THREADS=1 python3 -I check.py DIALOGUES [--strict]
This uses the original programs' eligibility
and also marks the subset meeting the stricter overlap rule in the audit plan.
"""
from collections import Counter, defaultdict, namedtuple
from hashlib import sha256
from math import log, log1p
from pathlib import Path
from statistics import median
import argparse
import csv
import numpy as np
from scipy.special import expit
from scipy.optimize import brentq

SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATER = 'sw091b sw097a sw100b sw115b sw133b sw134a'.split()
TESTS = [254, 255, 258, 259, 260, 262, 263, 265, 267]
Call = namedtuple('Call', 'row rec tag role n start end dur gaps')


def read(source):
    if sha256(source.read_bytes()).hexdigest() != SHA:
        raise ValueError('Wrong S01 dialogue digest')
    by_rec, counts = defaultdict(list), defaultdict(Counter)
    with source.open(encoding='utf-8-sig', newline='') as f:
        for i, d in enumerate(csv.DictReader(f), 2):
            rec = d['REC']
            tag = rec[:6]
            if tag not in DEV + LATER:
                continue
            n, t = int(d['nClicks']), float(d['TsTo'])
            g = tuple(float(d['ICI%d' % j]) for j in range(1, n))
            by_rec[rec].append(Call(i, rec, tag, d['Whale'], n, t, t + sum(g), sum(g), g))
            counts[tag][n] += 1
    records = [sorted(by_rec[r], key=lambda c: (c.start, c.row)) for r in sorted(by_rec)]
    return records, counts


def rarity(counts, tag, n, held=None):
    pool = [counts[d] for d in DEV if d != tag and d != held]
    return -log((1 + sum(c[n] for c in pool)) / (1 + sum(c.total() for c in pool)))


def feature(k, c, past, own, other, origin, counts):
    if k == 254:
        return -log(c.dur / (c.n - 1))
    if k == 255:
        return sum(x.start >= c.start - 30 for x in own)
    if k == 258:
        if c.start - origin >= 10:
            return not any(x.end > c.start or x.start >= c.start - 10 for x in past)
    if k == 259:
        return log(c.gaps[0] / median(c.gaps[1:]))
    if k == 260 and other:
        gap = c.start - max(x.end for x in other)
        if 0 < gap <= 10:
            return -log(gap)
    if k == 262:
        return rarity(counts, c.tag, c.n)
    if k == 263:
        return -np.std(c.gaps) / np.mean(c.gaps)
    if k == 265:
        last = next((x for x in reversed(own) if x.n == c.n and x.start >= c.start - 60), None)
        if last and last.dur > 0:
            return -log(c.dur / last.dur)
    if k == 267:
        return len(own) >= 2 and own[-2].start >= c.start - 30 and own[-2].n == own[-1].n == c.n


def inventory(k, records, counts, tags, strict=False):
    h = 10 if k in (255, 267) else 2
    table = defaultdict(list)
    for a in records:
        if a[0].tag not in tags:
            continue
        for c in a:
            if c.n < (4 if k in (259, 263) else 3) or not all(0 < x <= 1 for x in c.gaps):
                continue
            if c.end + h > a[-1].start:
                continue
            oth = [x for x in a if x.role != c.role]
            # Historical programs allow another call starting earlier and ending inside the cue.
            if any(c.start <= x.start <= c.end or x.start < c.end < x.end for x in oth):
                continue
            clean = not any(x.start <= c.end and x.end > c.start for x in oth)
            if strict and not clean:
                continue
            past = [x for x in a if x.start < c.start]
            own = [x for x in past if x.role == c.role]
            other = [x for x in past if x.role != c.role]
            cue = feature(k, c, past, own, other, a[0].start, counts)
            if cue is None:
                continue
            since = min(60, c.end - other[-1].start) if other else 60
            X = [log1p(since), sum(x.start >= c.end-30 for x in other)]
            if k != 255:
                X.append(sum(x.start >= c.end-30 for x in own))
            if k != 254:
                X.append(log(c.dur))
            if k != 262:
                X += [c.n <= 3, c.n == 4, c.n == 5, 6 <= c.n <= 9, c.n >= 10]
            target = next((x for x in oth if x.start > c.end), None)
            response = target is not None and target.start <= c.end + h
            record = dict(row=c.row, rec=c.rec, tag=c.tag, role=c.role, n=c.n, start=c.start, end=c.end,
                          y=float(response != (h == 10)), target=target.row if target else -c.row,
                          clean=clean, cue=float(cue), X=np.array(X, float))
            for key, value in record.items():
                table[key].append(value)
    return {key: np.array(values) for key, values in table.items()}


def by_group(data, keys):
    groups = defaultdict(list)
    for i, group in enumerate(zip(*(data[key] for key in keys))):
        groups[group].append(i)
    return groups.values()


def forced(d, h):
    """Search retained cues, independently of the target crosswalk."""
    mask = np.zeros(len(d['row']), bool)
    for ix in by_group(d, ['rec']):
        s, t, r = (d[key][ix] for key in ['start', 'end', 'role'])
        mask[ix] = ((s > t[:, None]) & (s <= (t+h)[:, None]) & (r != r[:, None])).any(axis=1)
    return mask


def covered(d, h, positives):
    """All (left, right] atoms can be represented by their right endpoint.
    A claimed response is impossible iff no atom survives within its interval.
    """
    bad = np.zeros_like(positives)
    for ix in by_group(d, ['rec', 'role']):
        lo = d['end'][ix, None]
        points = np.unique(np.r_[lo[:, 0], lo[:, 0]+h])
        member = ((lo < points) & (points <= lo+h)).astype(float)
        yes = positives[:, ix]
        available = (~yes @ member) == 0
        bad[:, ix] = yes & ((available @ member.T) == 0)
    return bad


def design(x, training=slice(None)):
    scale = x[training].std(axis=0)
    return np.column_stack([np.ones(len(x)), (x - x[training].mean(axis=0)) / np.where(scale == 0, 1., scale)])


def estimate(z, y):
    """Unit ridge except intercept. Batched Newton with full pair products."""
    y = np.atleast_2d(y).astype(float)
    p = z.shape[1]
    beta = np.zeros((len(y), p))
    reg = np.eye(p)
    reg[0, 0] = 0
    products = (z[:, :, None] * z[:, None, :]).reshape(len(z), -1)
    for _ in range(60):
        prob = expit(beta @ z.T)
        grad = (prob - y) @ z + beta @ reg
        curvature = ((prob * (1 - prob)) @ products).reshape(-1, p, p) + reg
        move = np.linalg.solve(curvature, grad[:, :, None])[:, :, 0]
        beta -= move
        if np.max(np.abs(move)) < 1.e-9:
            return beta
    raise ArithmeticError('Fit failed to converge')


def replay(k, d, counts):
    X, y, cue = d['X'], d['y'], d['cue']
    d['pred'] = np.empty((len(y), 2))
    gains = []
    for tag in DEV:
        test = d['tag'] == tag
        if not test.any():
            continue
        f = cue if k != 262 else np.array([rarity(counts, t, n, tag) for t, n in zip(d['tag'], d['n'])])
        for j, raw in enumerate([X, np.column_stack([X, f])]):
            z = design(raw, ~test)
            coef = estimate(z[~test], y[~test])[0]
            d['pred'][test, j] = expit(z[test] @ coef)
        mse = np.mean((d['pred'][test] - y[test, None]) ** 2, axis=0)
        gains.append(mse[0] - mse[1])
    d['gains'] = np.array(gains)
    z = design(X)
    d['eta'] = z @ estimate(z, y)[0]
    return np.column_stack([z, (cue - cue.mean()) / cue.std()])


def run(k, records, counts, strict=False):
    d = inventory(k, records, counts, DEV, strict)
    later = inventory(k, records, counts, LATER, strict)
    h = 10 if k in (255, 267) else 2
    for t in (d, later):
        t['forced'] = forced(t, h)
        obs = t['y'].astype(bool) ^ (h == 10)
        if np.any(~obs & t['forced']) or covered(t, h, obs[None]).any():
            raise ValueError('Observed answers are inconsistent')
    z = replay(k, d, counts)
    d['beta'] = estimate(z, d['y'])[0, -1]
    tilted = d['eta'] + log(2) * z[:, -1]
    shift = brentq(lambda a: expit(tilted+a).mean() - d['y'].mean(), -30., 30.)
    d['p'] = expit(tilted + shift)
    labels = sorted(set(d['target']))
    lookup = {t:i for i, t in enumerate(labels)}
    d['cluster'] = np.array([lookup[t] for t in d['target']])
    u = np.array([np.random.default_rng([k0, 30, 1]).random(len(labels)) for k0 in range(1000)])
    d['draw'] = u[:, d['cluster']] < d['p']
    yes = d['draw'] ^ (h == 10)
    d['fixed_bad'] = ~yes & d['forced']
    d['covered'] = covered(d, h, yes)
    bad = d['fixed_bad'] | d['covered']
    after = yes | d['forced']
    after &= ~covered(d, h, after)
    if covered(d, h, after).any() or (~after & d['forced']).any():
        raise ValueError('Failed repair')
    d['after'] = after ^ (h == 10)
    d['free'] = (yes & ~d['covered']) ^ (h == 10)
    for name in ['draw','free','after']:
        d[name+'_slope'] = np.concatenate([estimate(z, y)[:, -1] for y in np.array_split(d[name], 10)])
    print(k, len(d['row']), len(later['row']), sum(~d['clean']), sum(~later['clean']),
          'gain %.7f beta %.7f' % (d['gains'].mean(), d['beta']), 'forced', sum(d['forced']),
          'worlds fixed/covered/either/no061b', *(a.any(1).sum() for a in
          [d['fixed_bad'], d['covered'], bad, bad[:, d['tag']!='sw061b']]),
          'median and <=obs', [(round(float(np.median(s)), 5), int(sum(s<=d['beta']))) for s in
          (d['draw_slope'],d['free_slope'],d['after_slope'])], flush=True)
    return d | {'later_'+key: v for key,v in later.items()}


def local_steps(ends, prob):
    """Preserve the circle law within every set of origins spanning at most 10 s."""
    from fractions import Fraction as F
    previous = {0: F(1)}
    for j, t in enumerate(ends):
        start = next(i for i in range(j+1) if ends[i]+10 >= t)
        mask = (1 << (j-start))-1  # newest answer in the low bit
        q = [F(float(p)) for p in prob[start:j+1]]
        left = [F(0)]
        for a, b in zip(q, q[1:]):
            left.append(left[-1]+max(0, a-b))
        assert left[-1] <= q[0]
        right = [a+b for a, b in zip(left, q)]
        edges = sorted({0, 1, *(v % 1 for v in left+right)})
        law = defaultdict(F)
        for lo, hi in zip(edges, edges[1:]):
            state = 0
            for r, p in zip(right, q):
                state = 2*state + ((r-hi) % 1 < p)
            law[state] += hi-lo
        prior = defaultdict(F)
        for state, mass in previous.items():
            prior[state & mask] += mass
        table = np.full(mask+1, np.nan)
        for state, mass in prior.items():
            hit = law.get(2*state+1, F(0))
            assert mass == hit + law.get(2*state, F(0))
            table[state] = float(hit/mass)
        assert sum(law.values()) == 1 and sum(v for k, v in law.items() if k & 1) == q[-1]
        previous = law
        yield mask, table


def check_split(records, counts, local=False):
    """Post hoc verification of the T-2623 deletion with a separate fit and random stream."""
    d = inventory(267, records, counts, DEV)
    z = replay(267, d, counts)
    keep = d['tag'] != 'sw061b'
    obs = estimate(z[keep], d['y'][keep])[0, -1]
    eta = d['eta'] + .693*z[:, -1]
    offset = brentq(lambda b: expit(eta+b).mean() - d['y'].mean(), -30., 30.)
    q = 1-expit(eta+offset)
    print(len(q), keep.sum(), obs, offset)
    steps = {}
    for block in ((2,) if local else (0, 1)):
        low = 0
        for batch in range(10):
            rng = np.random.default_rng([267, 429, 2720, block, 60267, batch])
            yes = np.zeros((10000, len(q)), bool)
            for ix in by_group(d, ['rec', 'role']):
                order = np.array(ix)[np.argsort(d['end'][ix])]
                if local:
                    if not batch:
                        steps[order[0]] = list(local_steps(d['end'][order], q[order]))
                    state = np.zeros(len(yes), int)
                    for i, (mask, table) in zip(order, steps[order[0]], strict=True):
                        state &= mask
                        p = table[state]
                        assert np.isfinite(p).all()
                        yes[:, i] = rng.random(len(yes)) < p
                        state = state*2 + yes[:, i]
                    continue
                cuts = np.flatnonzero(np.diff(d['end'][order]) > 10)+1 if block else []
                for ids in np.split(order, cuts):
                    left = np.r_[0., np.maximum(0, -np.diff(q[ids])).cumsum()]
                    right = left + q[ids]
                    u = 1-rng.random((len(yes), 1))
                    yes[:, ids] = np.floor(right-u) > np.floor(left-u)
            assert not covered(d, 10, yes).any()
            for chunk in np.array_split(yes, 100):
                low += (estimate(z[keep], ~chunk[:, keep])[:, -1] <= obs).sum()
        print(('role', 'chain', 'local')[block], low, 'of 100000', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('source', type=Path)
    options = cli.add_mutually_exclusive_group()
    options.add_argument('--strict', action='store_true')
    options.add_argument('--split', action='store_true', help='T-267 deletion on the pinned split table only')
    options.add_argument('--local', action='store_true', help='T-267 with active-window history only')
    args = cli.parse_args()
    if args.split or args.local:
        SHA = 'b7013c22dbb8baaf3d834ede29ca33bfa72933671dab76d5a277df52e5b1a1d2'
        check_split(*read(args.source), local=args.local)
        raise SystemExit
    records, counts = read(args.source)
    for k in TESTS:
        run(k, records, counts, args.strict)
