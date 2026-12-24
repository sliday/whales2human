"""Post hoc, hold fitted marginals fixed on two conversation-split samples."""
import sys
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from intervals import coupling
from windows import IDS, TESTS, Test, geometry, draws, slopes, covered


def check_cells(e, p, h):
    """Reconstruct all circle cells with endpoint incidence and recover every marginal."""
    q = [Fraction(float(x)) for x in p]
    deficit, _, sample = coupling(e, q, h)
    assert not deficit
    left = [Fraction(0)]
    for a, b in zip(q, q[1:]):
        left.append(left[-1]+max(a-b, 0))
    edges = sorted({0, 1, *(a % 1 for a in left), *((a+b) % 1 for a, b in zip(left, q))})
    points = np.unique(np.r_[e, e+h])
    covers = (points > e[:, None]) & (points <= e[:, None]+h)
    mass = [Fraction(0)]*len(q)
    for lo, hi in zip(edges, edges[1:]):
        hits = np.array(sample(hi))
        possible = ~covers[~hits].any(0)
        np.testing.assert_array_equal(covers[:, possible].any(1), hits)
        for i in np.flatnonzero(hits):
            mass[i] += hi-lo
    assert mass == q
    return len(edges)-1


def partitions(groups, ends, h, q, split):
    cluster = np.full(len(q), -1)
    right = np.zeros(len(q))
    label = cells = 0
    for idx in groups:
        order = np.array(sorted(idx, key=ends.__getitem__))
        cuts = np.flatnonzero(np.diff(ends[order]) > h) + 1 if split else []
        for block in np.split(order, cuts):
            deficit, _, sample = coupling(ends[block], q[block], h)
            assert not deficit
            p = q[block]
            cells += check_cells(ends[block], p, h)
            shift = np.cumsum(np.r_[0., np.maximum(0., -np.diff(p))])
            cluster[block] = label
            right[block] = p + shift
            np.testing.assert_array_equal((right[block]-.375) % 1 < p, sample(.375))
            label += 1
    assert (cluster >= 0).all()
    return cluster, right, cells


def challenge(t, ends, groups, h):
    """Reproduce the near-boundary T-267 reading in T-2623 at its exact .693."""
    from scipy.stats import binomtest
    q = 1 - draws(t, 0, .693)[1]
    keep = t.tag != 'sw061b'
    obs = t.slope(t.y, keep)
    print("T-2623", len(q), keep.sum(), t.slope(t.y), obs)
    # Keep the full design scaling in the deletion fit as in Test.slope.
    x = t.X
    z = np.column_stack([np.ones(len(q)), (x-x.mean(0))/np.where(x.std(0)==0, 1, x.std(0))])
    f = ((t.cue-t.cue.mean())/t.cue.std())[keep]
    for code, mode in enumerate(('own', 'shared', 'overlap', 'role')):
        if code < 2:
            ids = t.cluster if code else np.arange(len(q))
        else:
            ids, right, _ = partitions(groups, ends, h, q, code == 2)
        low, full = [], 0
        for start in range(0, 110000, 250):
            u = np.array([np.random.default_rng([k, 30, code]).random(ids.max()+1)
                          for k in range(start, start+250)])[:, ids]
            y = u < 1-q if code < 2 else (right-u) % 1 >= q
            if code >= 2:
                assert not covered(~y, ends, groups, h).any()
            if start < 10000:
                full += (slopes(t, y) <= t.slope(t.y)).sum()
            fit = t.fit(z[keep], np.broadcast_to(f, (len(y), len(f))), y[:, keep], None)[:, -1]
            np.testing.assert_allclose(fit[0], t.slope(y[0], keep), atol=1e-7)
            low.extend(fit <= obs)
        count = int(sum(low[10000:]))
        ci = binomtest(count, 100000).proportion_ci(confidence_level=1-.05/4)
        print(mode, full, sum(low[:400]), sum(low[:10000]), count, ci, flush=True)


def replay(track, path, strict=True):
    total = 10000
    name = TESTS[IDS.index(track)]
    m = __import__(name)
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != "b7013c22dbb8baaf3d834ede29ca33bfa72933671dab76d5a277df52e5b1a1d2":
        raise ValueError("Expected the conversation split from T-2623")
    busy, pin = m.busy, m.SHA
    if strict:
        m.busy = lambda calls, c: any(o['start'] <= c['end'] and o['end'] > c['start']
                                  for o in m.others_of(calls, c))
    try:
        m.SHA = digest
        t = Test(name, path)
        (forced, ends, groups, h), *_ = geometry(t.cs, m.read(path), m.H)
    finally:
        m.busy, m.SHA = busy, pin
    if not strict:
        return challenge(t, ends, groups, h)
    obs = t.slope(t.y)
    print(track, len(t.y), obs)
    print("mode groups cells free0 free1 fixed0 fixed1 low sd0 sd1 own_cut null planted")
    design = [1 - draws(t, 0, w)[1] for w in (0., np.log(2.))]
    for mode in ('own', 'shared', 'overlap', 'role'):
        estimates, flags, fixed = [], [], []
        cells = 0
        for q in design:
            if mode in ('overlap', 'role'):
                ids, right, cells = partitions(groups, ends, h, q, mode == 'overlap')
            else:
                ids = t.cluster if mode == 'shared' else np.arange(len(q))
            rng = np.random.default_rng(2720)
            sampled, bad, retained = [], 0, 0
            for _ in range(total // 250):
                u = rng.random((250, ids.max()+1))[:, ids]
                hit = u < q if mode in ('own', 'shared') else (right-u) % 1 < q
                bad += covered(hit, ends, groups, h).any(1).sum()
                retained += (~hit[:, forced]).any(1).sum()
                sampled.append(slopes(t, ~hit))
            estimates.append(np.concatenate(sampled))
            if cells and bad:
                raise ValueError("Incompatible circle draw")
            flags.append(int(bad))
            fixed.append(int(retained))
        null, planted = estimates
        n = total//2
        threshold = np.sort(null[:n])[int(np.ceil(.95*(n+1))) - 1]
        if mode == 'own':
            private_cut = threshold
        print(mode, ids.max()+1, cells, *flags, *fixed, (planted <= obs).sum(),
              round(null.std(), 5), round(planted.std(), 5),
              (null[n:]>private_cut).sum(), (null[n:]>threshold).sum(), (planted[n:]>threshold).sum(), flush=True)


if __name__ == '__main__':
    for k in (255, 267):
        replay(k, Path(sys.argv[1]))
    replay(267, Path(sys.argv[1]), strict=False)
