"""Split the ungated #1295 log score by the direction of its update."""

import argparse
from itertools import product

import numpy as np
import pandas as pd


def contributions(d):
    """Per-minute savings. Do not use #1295's agreement-gated gain column."""
    d = d.sort_values(['B', 'br'])
    x, y = d.X.to_numpy(), d.Y.to_numpy()
    p, q = d.p.to_numpy(), d.q.to_numpy()
    assert np.isin([x, y], [0, 1]).all()
    assert np.all((0 < p) & (p < 1) & (0 < q) & (q < 1))

    def saving(cue):
        delta = np.log(1.5) * (cue - q)
        return y * delta - np.log1p(p * np.expm1(delta))

    g = saving(x)
    ratio = np.where(y, d.ungated / p, (1 - d.ungated) / (1 - p))
    np.testing.assert_allclose(g, np.log(ratio), atol=1e-11, rtol=0)
    # Each position sees a one in exactly this fraction of the circular cuts.
    # R row names in these grids advance by one per minute within tag.
    run = (d.B.ne(d.B.shift()) | d.br.diff().ne(1)).cumsum()
    freq = d.groupby(run).X.transform('mean').to_numpy()
    return pd.DataFrame(dict(R=x*g, L=(1-x)*g, rotated_R=freq*saving(1),
                             rotated_L=(1-freq)*saving(0)), index=d.index)


def stats(a):
    raises, cuts, rot_raises, rot_cuts = a
    lead = raises - cuts
    return np.array([raises, cuts, raises + cuts, lead, rot_raises, rot_cuts,
                     raises - rot_raises, lead - (rot_raises - rot_cuts)])


def sensitivity(table):
    settings = np.array(list(product(*table)))
    values = np.array([stats(a) for a in settings.mean(axis=1)])
    passed = (values[:, [0, 3, 6, 7]] > 0).all(axis=1)
    print('R > L', (values[:, 3] > 0).sum(), 'of', len(values))
    print('min / max / passes', values.min(axis=0), values.max(axis=0),
          passed.sum(), '/', len(values))
    return passed.all()


def calibration(d):
    """Post hoc. Move both log odds together while preserving both rankings."""
    p, u, x, y = (d[k].to_numpy() for k in ['p', 'ungated', 'X', 'Y'])
    weights = 1 / (d.pair.nunique() * d.groupby('pair').X.transform('size').to_numpy())

    def shifted(a):
        factor = np.exp(a)
        c, v = (r * factor / (1 - r + r * factor) for r in [p, u])
        g = weights * np.log(np.where(y, v / c, (1 - v) / (1 - c)))
        return ((2*x - 1)*g).sum(), g.sum(), (weights*(c-p)).sum()

    # Derivative of each signed gain is -abs(v-c), so there is at most one root.
    lo, hi = -1., 1.
    if shifted(lo)[0] < 0 or shifted(hi)[0] > 0:
        print('Post hoc: no crossing in bracket')
        return
    for _ in range(50):
        mid = (lo + hi) / 2
        if shifted(mid)[0] > 0:
            lo = mid
        else:
            hi = mid
    print('Post hoc odds multiplier, D / total / mean C change', np.exp(mid), *shifted(mid))


def report(rows):
    assert not rows.duplicated(['B', 'br', 'shift']).any()
    assert rows.groupby(['B', 'br']).size().eq(3).all()
    assert rows.groupby(['B', 'br']).Y.nunique().eq(1).all()
    groups = rows.groupby(['pair', 'shift'], sort=True)
    gains = pd.concat([contributions(d) for _, d in groups])
    rows = rows.join(gains)
    rows['g'] = rows.R + rows.L
    rows['fixed'] = rows.miss_C & ~rows.miss_ungated
    rows['broke'] = ~rows.miss_C & rows.miss_ungated
    cols = ['R', 'L', 'rotated_R', 'rotated_L']
    table, supported = [], True
    assert set(rows.pair) == {241, 245, 255, 259}
    for _, group in rows.groupby('pair'):
        grid = group.groupby('shift')
        assert list(grid.groups) == [-15, 0, 15]
        counts = pd.crosstab(group['shift'], group.X).reindex(columns=[0, 1], fill_value=0)
        supported &= counts.sum(axis=1).min() >= 100 and counts.min().min() >= 20
        table.append(grid[cols].mean().to_numpy())
    table = np.array(table)
    d = rows[rows['shift'] == 0].copy()
    assert (len(d), d.Y.sum()) == (2871, 1172)
    for model in ['H', 'p', 'ungated']:
        d['loss_'+model] = -np.log(np.where(d.Y, d[model], 1-d[model]))
    losses = d.groupby('pair')[['loss_H', 'loss_p', 'loss_ungated']].mean()
    print(losses, '\nequal pair losses', losses.mean().to_numpy())
    print('C and updated misses', d.miss_C.sum(), d.miss_ungated.sum())
    for by in [['X'], ['pair', 'X'], ['B', 'X'], ['agree', 'X']]:
        print(d.groupby(by).agg(n=('Y','size'), before=('earlier','sum'), last=('last','sum'),
              starts=('Y','sum'), C=('p','mean'), updated=('ungated','mean'),
              mean_gain=('g','mean'), fixed=('fixed','sum'), broke=('broke','sum')).to_string())
    print('agreement x cue, contribution per target at equal pair weight')
    weighted = d.g / d.groupby('pair').X.transform('size') / d.pair.nunique()
    print(weighted.groupby([d.agree, d.X]).sum())
    print('nominal lag range', d.lag.min(), d.lag.max())
    print('R, L, total, D, rotated R, rotated L, excess R, excess D')
    base = table[:, 1]
    names = sorted(d.pair.unique())
    nominal = stats(base.mean(axis=0))
    print('nominal', nominal)
    assert np.isclose(nominal[2], losses.loss_p.mean()-losses.loss_ungated.mean(), atol=1e-12, rtol=0)
    clocks = [stats(np.mean(s, axis=0))[2] for s in product(*table)]
    np.testing.assert_allclose([min(clocks), max(clocks)], [.000165, .001901], atol=5.01e-7, rtol=0)
    robust = sensitivity(table)
    for i, name in enumerate(names):
        print(name, stats(base[i]), 'omit', stats(np.delete(base, i, axis=0).mean(axis=0)))
        robust &= sensitivity(np.delete(table, i, axis=0))
    samples = [stats(np.mean(s, axis=0)) for s in product(base, repeat=4)]
    print('resample endpoints', np.quantile(samples, [.025, .975], axis=0))
    quiet = d[d.quiet]
    quiet_mean = quiet.groupby('pair')[cols].mean().mean().to_numpy()
    print('two B zeros', len(quiet), quiet.Y.sum(), stats(quiet_mean)[:4])
    print(quiet.groupby('X').agg(n=('Y', 'size'), before=('earlier', 'sum'),
                                 last=('last', 'sum'), starts=('Y', 'sum')))
    for x, group in d.groupby('X'):
        examples = group[group.fixed | group.broke]
        print('changed decision examples', x)
        print(examples.sort_values('g').iloc[[0, -1]][['A','ar','B','br','X','Y','p','ungated','g']])
    calibration(d)
    if not supported:
        print('Inconclusive coverage')
    elif nominal[0] <= 0 or nominal[3] <= 0:
        print('Retire start dominance on these records')
    else:
        print('Robust on these records' if robust else 'Descriptive only, robustness inconclusive')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rows', help='local CSV from buzz-agreement/score.py --rows')
    np.set_printoptions(precision=9, suppress=True)
    pd.set_option('display.precision', 8)
    report(pd.read_csv(parser.parse_args().rows))
