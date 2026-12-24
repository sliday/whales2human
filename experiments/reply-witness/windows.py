"""Can simulated labels share one timeline? Replays T-2103, fixed version in plan.md."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reply_power import TESTS, Test

IDS = [263, 254, 262, 260, 265, 258, 259, 255, 267]
N = 1000


def covered(y, end, groups, horizon):
    """Flag a positive interval covered by negative intervals of the same length.

    y[world, query] is presence, not silence. In increasing order of cue end
    we only need the nearest negative on either side. A tie alone suffices.
    """
    bad = np.zeros_like(y)
    for ids in groups:
        if len(ids) < 2:
            continue
        at = np.argsort(end[ids], kind="stable")
        ix = np.asarray(ids)[at]
        a = end[ix]
        z = y[:, ix]
        left = np.maximum.accumulate(np.where(z, -np.inf, a + horizon), axis=1)
        right = np.minimum.accumulate(np.where(z, np.inf, a)[:, ::-1], axis=1)[:, ::-1]
        bad[:, ix] = z & ((left >= a + horizon) | (right <= a) | (left >= right))
    return bad


def screen(y, forced, end, groups, horizon):
    """Separate violations on the original rows from edits in a two-step sensitivity."""
    fixed = forced & ~y
    free = covered(y, end, groups, horizon)
    keep = y | forced
    edited = keep & ~covered(keep, end, groups, horizon)
    if (forced & ~edited).any() or covered(edited, end, groups, horizon).any():
        raise ValueError("The edited labels still conflict")
    return fixed, free, edited


def geometry(cases, recs, h):
    """Only eligible cues may witness one another. No unmarked event is assumed absent."""
    rows = {c["row"]: c for calls in recs.values() for c in calls}
    cues = [rows[c["row"]] for c in cases]
    ends = np.array([c["end"] for c in cues])
    by_rec, by_role = defaultdict(list), defaultdict(list)
    for i, c in enumerate(cues):
        by_rec[c["rec"]].append(i)
        by_role[c["rec"], c["role"]].append(i)
    forced = np.zeros(len(cues), bool)
    robust = forced.copy()
    target = []
    for i, c in enumerate(cues):
        def other(d):
            return d["role"] != c["role"] and d["start"] > c["end"]
        target.append(next((o["row"] for o in recs[c["rec"]] if other(o)), -c["row"]))
        for j in by_rec[c["rec"]]:
            d = cues[j]
            if not other(d) or d["start"] > c["end"] + h:
                continue
            forced[i] = True
            if c["end"] + .01 < d["start"] <= c["end"] + h - .01:
                a, b = (v["start"] + np.cumsum([0.] + v["gaps"]) for v in (c, d))
                if (abs(a[:, None] - b).min(1) <= .01).sum() < 2:
                    robust[i] = True
    return (forced, ends, list(by_role.values()), h), robust, np.array(target), list(by_rec.values())


def predictions(t):
    """Compare fold-specific predictions as well as mean scores."""
    p = np.empty((len(t.y), 2))
    for cs, tr, te, _ in t.m.folds(t.views).values():
        x = np.array([c["base"] for c in cs])
        for j, z in enumerate((x, np.column_stack((x, t.m.cue_values(cs))))):
            p[te, j] = t.m.fit(z[tr], t.y[tr])[0](z[te])
    return p


def slopes(t, ys):
    """Batch refits of the original unit-ridge logit, unpenalized intercept."""
    x = np.column_stack((t.X, t.cue))
    x = (x - x.mean(0)) / np.where(x.std(0) == 0, 1, x.std(0))
    x = np.column_stack((np.ones(len(x)), x))
    ridge = np.eye(x.shape[1])
    ridge[0, 0] = 0
    xx = (x[:, :, None] * x[:, None, :]).reshape(len(x), -1)
    w = np.zeros((len(ys), len(x.T)))
    for _ in range(60):
        p = expit(w @ x.T)
        h = ((p * (1 - p)) @ xx).reshape(len(w), *ridge.shape) + ridge
        delta = np.linalg.solve(h, ((ys - p) @ x - w @ ridge)[..., None])[..., 0]
        w += delta
        if abs(delta).max() < 1e-9:
            if not np.isfinite(w).all():
                break
            return w[:, -1]
    raise ArithmeticError("Failed batch. Do not drop draws.")


def draws(t, shared, w):
    # Cache the historical intercept once per panel. Compare to Test.draw below.
    z = (t.cue - t.cue.mean()) / t.cue.std()
    first = t.draw(w, shared, np.random.default_rng([0, 30, shared]))
    lo, hi = -30., 30.
    for _ in range(40):
        b = (lo + hi) / 2
        if t.squash(t.base + w * z + b).mean() < t.y.mean():
            lo = b
        else:
            hi = b
    prob = t.squash(t.base + w * z + b)
    ids = t.cluster if shared else np.arange(len(prob))
    y = np.array([np.random.default_rng([k, 30, shared]).random(ids.max()+1)[ids] < prob
                  for k in range(N)])
    np.testing.assert_array_equal(first, y[0])
    np.testing.assert_array_equal(t.draw(w, shared, np.random.default_rng([999, 30, shared])), y[-1])
    return y, prob


def toy():
    rng = np.random.default_rng(429)
    ends = np.array([0., 1., 2., 0.])
    geo = np.array([False, False, False, True]), ends, [[0,1,2], [3]], 2.
    y = []
    for _ in range(N):
        pts = 4 * (1 - rng.random(rng.poisson(2)))
        y.append([any((e < pts) & (pts <= e+2)) for e in ends[:3]] + [True])
    f, c, z = screen(np.array(y), *geo)
    assert not (f | c).any() and np.array_equal(z, y)
    f, c, _ = screen(np.tile([False, True, False, False], (N, 1)), *geo)
    assert f.sum() == c.sum() == N and f[:, 3].all() and c[:, 1].all()


def replay(track, name, path, strict, details, check=None):
    m = __import__(name)
    original = m.busy
    if strict:
        m.busy = lambda calls, c: any(o["start"] <= c["end"] and o["end"] > c["start"]
                                      for o in m.others_of(calls, c))
    try:
        t = Test(name, path)
        recs = m.read(path)
        later = m.collect(recs, m.LATER, m.frequencies(recs), Counter())
    finally:
        m.busy = original
    flip = track in (255, 267)
    geom, robust, target, recordings = geometry(t.cs, recs, m.H)
    forced, end, groups, _ = geom
    later_geo = geometry(later, recs, m.H)[0]
    for cs, geo in [(t.cs, geom), (later, later_geo)]:
        observed = np.array([[c["y"] for c in cs]], bool) ^ flip
        a, b, _ = screen(observed, *geo)
        if (a | b).any():
            raise ValueError("Contradiction on observed data")
    np.testing.assert_array_equal(np.unique(target, return_inverse=True)[1], t.cluster)
    pred = predictions(t)
    gain = (pred[:, 0]-t.y)**2 - (pred[:, 1]-t.y)**2
    days = [np.flatnonzero(t.tag == d) for d in m.DEV]
    gains = np.array([gain[ix].mean() for ix in days])
    np.testing.assert_allclose(gains, t.gains(t.y, [np.arange(len(t.y))], t.start(t.y))[0], atol=1e-8)
    obs = t.slope(t.y)
    if check:
        exact = np.testing.assert_array_equal
        close = lambda x, y: np.testing.assert_allclose(x, y, rtol=0, atol=1e-7)
        for cs, part, shape in [(t.cs, "", geom), (later, "later_", later_geo)]:
            for field in ("rec", "row", "tag", "role", "y"):
                exact([c[field] for c in cs], check[part+field])
            close([c["base"] for c in cs], check[part+"X"])
            close(m.cue_values(cs), check[part+"cue"])
            exact(shape[0], check[part+"forced"])
            exact(shape[1], check[part+"end"])
        exact(target, check["target"])
        exact(t.cluster, check["cluster"])
        close(pred, check["pred"])
        close(gains, check["gains"])
        close(obs, check["beta"])
    for shared, effect in ([(1, 1)] if strict else [(1, 1), (1, 0), (0, 1), (0, 0)]):
        y, prob = draws(t, shared, effect*np.log(2))
        fixed, free, edited = screen(y ^ flip, *geom)
        bad = fixed | free
        original, loose, joint = y, y ^ free, edited ^ flip
        raw = slopes(t, original)
        relaxed = slopes(t, loose) if free.any() else raw
        repaired = slopes(t, joint)
        if check and shared and effect:
            close(t.base, check["eta"])
            close(prob, check["p"])
            for label, vals in zip(("draw", "fixed_bad", "covered", "after"), (y, fixed, free, joint)):
                exact(vals, check[label])
            for label, vals in zip(("draw_slope", "free_slope", "after_slope"), (raw, relaxed, repaired)):
                close(vals, check[label])
        if shared and effect:
            cut = {}
            for key, blocks in zip(('date','rec','role'), (days, recordings, groups)):
                total = bad.sum(1)
                cut[key] = min(int((total > bad[:, i].sum(1)).sum()) for i in blocks)
            if details:
                for tag, ix in zip(m.DEV, days):
                    print('date', track, int(strict), tag, len(ix), forced[ix].sum(),
                          fixed[:, ix].sum(), free[:, ix].sum(), sep='\t')
        if not shared or not effect:
            cut = dict.fromkeys(('date', 'rec', 'role'), '-')
        # Post hoc independent probability check under the specified quantile coupling.
        q = 1-prob if flip else prob
        labels = t.cluster if shared else np.arange(len(q))
        factors = np.ones(labels.max()+1)
        np.minimum.at(factors, labels[forced], q[forced])
        med = lambda a: f"{np.median(a):+.5f}"
        print(track, int(strict), shared, effect, len(y.T), len(recordings), len(groups),
              f"{gains.mean():+.7f}", f"{obs:+.5f}", forced.sum(), robust.sum(),
              len(later), later_geo[0].sum(), fixed.sum(), free.sum(), bad.sum(),
              fixed.any(1).sum(), free.any(1).sum(), bad.any(1).sum(),
              bad[:, t.tag != 'sw061b'].any(1).sum(), *cut.values(),
              fixed[:, robust].any(1).sum(), f"{np.log10(factors).sum():.3f}",
              med(raw), med(relaxed), med(repaired),
              (raw <= obs).sum(), (relaxed <= obs).sum(), (repaired <= obs).sum(), sep='\t', flush=True)
        if shared and effect:
            if details:
                for label, hits in [("full", bad.any(1)), ("no061b", bad[:, t.tag != "sw061b"].any(1))]:
                    bound = binomtest(hits.sum(), N).proportion_ci(1-.05/18)
                    print("interval", track, int(strict), label, f"{bound.low:.6f}", f"{bound.high:.6f}", sep="\t")
            planted = raw, repaired
        elif shared and details:
            # Exploratory calibration. Different draws to set and test each cutoff.
            for mode, ref, null, alt in [('before',raw,raw,planted[0]),
                                         ('old',raw,repaired,planted[1]),
                                         ('new',repaired,repaired,planted[1])]:
                limit = np.sort(ref[:500])[475]
                print('calibration', track, mode, f'{limit:+.5f}', (null[500:]>limit).sum(),
                      (alt[500:]>limit).sum(), sep='\t')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--verify', action='store_true', help="independent CSV replay, compare arrays in memory")
    args = parser.parse_args()
    if args.verify:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import check
        recs, counts = check.read(args.csv)
    toy()
    print("track strict shared doubled cases REC roles gain beta forced robust later later_forced "
          "fixed_rows free_rows union_rows fixed_worlds free_worlds union_worlds no061b "
          "min_no_date min_no_rec min_no_role robust_worlds log10_clear "
          "raw free both raw_low free_low both_low".replace(' ', '\t'))
    for track, name in zip(IDS, TESTS):
        for strict in (False, True):
            ref = check.run(track, recs, counts, strict) if args.verify else None
            replay(track, name, args.csv, strict, args.details, ref)
    if args.verify:
        print("Shared doubled panels agree under both overlap rules.")


if __name__ == '__main__':
    main()
