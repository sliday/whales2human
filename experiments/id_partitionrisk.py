"""Transfer selective seven-mark worksheet partitioning across corpora."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import tempfile

import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

here = Path(__file__).resolve().parent


def replay():
    # Keep upstream outputs inside a temporary directory.
    source = Path(sys.argv[2]).read_bytes()
    if sha256(source).hexdigest() != "2ff49e89f8f3d46ac97771563ae2f5f1d13fff8cba8ed5a3472f69bb6feb74bf":
        raise ValueError("Unexpected #2166 source SHA-256")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'id_trackcount.py'
        path.write_bytes(source)
        for manifest in ('paired-opening', 'inputs', 'may-audio'):
            (path.parent / f'{manifest}.sha256').write_bytes((here / f'{manifest}.sha256').read_bytes())
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            upstream = runpy.run_path(str(path))
        data = (path.parent / 'id-trackcount-decisions.csv').read_bytes()
        if sha256(data).hexdigest() != "e2c8eb56f34f48ffe7831e0d5498279b942f6fc3f599332acde358087fdf7db1":
            raise ValueError("Unexpected #2166 data SHA-256")
        return list(rows_for_test(upstream))


def rows_for_test(upstream):
    rng = np.random.default_rng(2163)
    records = iter(upstream['records'])
    splits = upstream['splits']
    for panel in ('Remote', 'S04'):
        for meta, labels, cuts, _ in upstream['examples'](panel):
            order = rng.permutation(7)
            baseline, control, _ = next(records), next(records), next(records)
            assert all(baseline[k] == control[k] == v for k, v in meta.items())
            if meta['clipped']:
                continue
            z = cuts[order] - cuts[order].mean(axis=1, keepdims=True)
            v = upstream['spectrum'](z)
            level = np.log(np.sqrt((z*z).mean(axis=1, keepdims=True)))
            score, spec_groups = upstream['score'](v)
            lev, level_groups = upstream['score'](level)
            assert score == baseline['score'] and lev == control['score']
            # Compute within-centroid residuals independently of the distance shortcut.
            cost = np.zeros(len(splits))
            for g in (splits, ~splits):
                means = g @ v / g.sum(axis=1)[:, None]
                cost += np.sum(((v - means[:, None]) * g[:, :, None])**2, axis=(1, 2))
            assert abs(cost.min() - cost[np.all(splits == spec_groups[0], axis=1)][0]) < 1e-9
            gap = np.diff(np.sort(cost)[:2])[0]
            m = spec_groups[0]
            distance = np.linalg.norm(v[m].mean(axis=0) - v[~m].mean(axis=0))
            agree = int(len(spec_groups) == len(level_groups) == 1 and np.array_equal(m, level_groups[0]))
            yield dict(**meta, spectrum=score, level=lev, distance=distance if len(spec_groups)==1 else 0,
                       gap=gap, agree=agree, credit=baseline['credit'], level_credit=control['credit'],
                       original=baseline['issued'], level_original=control['issued'])
    assert not list(records)


def fit(x, y, files, test):
    counts = Counter(files)
    w = np.array([1/counts[f] for f in files])
    w *= len(w)/w.sum()
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1

    def design(a):
        return np.column_stack((np.ones(len(a)), (a-center)/sd))

    z = design(x)

    def loss(b):
        h = z @ b
        value = w @ (np.logaddexp(0, h) - y*h) + 0.5 * (b[1:] @ b[1:])
        grad = z.T @ (w * (expit(h)-y)) + np.r_[0, b[1:]]
        return value, grad

    model = minimize(loss, np.zeros(z.shape[1]), method='BFGS', jac=True, tol=1e-8)
    assert np.abs(model.jac).max() < 1e-5
    return expit(design(test) @ model.x), model.x


def calibrate(x, y, files, tracks, test):
    held = np.empty(len(y))
    for f in np.unique(files):
        i = files != f
        held[~i], _ = fit(x[i], y[i], files[i], x[~i])
    single = tracks == 1
    cut = np.inf
    for value in np.unique(held):
        keep = held >= value
        if (keep.sum() >= 20 and len(set(files[keep])) >= 3 and
                y[keep].mean() >= .90 and keep[single].mean() <= .10):
            cut = value
            break
    prob, coef = fit(x, y, files, test)
    chosen = held >= cut
    print('calibration', cut, chosen.sum(), y[chosen].sum(), chosen[single].sum(), 'coef', coef.tolist())
    return prob, cut, held


def rank(score, budget):
    if not budget:
        return np.zeros(len(score))
    border = np.sort(score)[-budget]
    top = score > border
    return top + (score == border) * ((budget - top.sum()) / (score == border).sum())


def report(rows):
    def col(k):
        return np.array([r[k] for r in rows])

    tracks, files = col('tracks'), col('stem')
    active = col('issued').astype(bool)
    spectral, level = col('credit'), col('level_credit')
    scores = ['full', 'spectrum', 'level', 'no_agree', 'fraction']

    def stats(w, hit):
        correct = w @ hit
        return [float(round(v, 5)) for v in
                (w.sum(), correct, w[tracks == 1].sum(), w[tracks > 2].sum(),
                 1-correct/w.sum() if w.sum() else np.nan, correct/(tracks == 2).sum(),
                 w.mean())]

    print('proposals correct single 3+ error recovery coverage')
    for key in ['original', 'level_original', 'issued', 'no_agree_issued', 'fraction_issued']:
        print(key, stats(col(key).astype(float), level if key == 'level_original' else spectral))
    for k in scores:
        hit = level if k == 'level' else spectral
        for n in sorted(set([int(col(key).sum()) for key in ['original', 'level_original', 'issued']]
                            + [int(len(rows)*p) for p in [.1, .25, .5, 1]])):
            print('rank', k, n, stats(rank(col(k), n), hit))
        w = np.zeros(len(rows))
        for f in np.unique(files):
            i = files == f
            w[i] = rank(col(k)[i], active[i].sum())
        print('within', k, stats(w, hit))
    print('omit n singles doubles issued correct false 3+ matched_correct_spectrum matched_correct_level')
    for key in ('stem', 'block'):
        for f in np.unique(col(key)):
            keep = col(key) != f
            n = active[keep].sum()
            print(key, f, keep.sum(), (tracks[keep] == 1).sum(), (tracks[keep] == 2).sum(),
                  n, active[keep] @ spectral[keep], active[keep & (tracks == 1)].sum(),
                  active[keep & (tracks > 2)].sum(), rank(col('spectrum')[keep], n) @ spectral[keep],
                  rank(col('level')[keep], n) @ level[keep])


data = replay()
for panel in ('Remote', 'S04'):
    train = [r for r in data if r['panel'] != panel]
    test = [r for r in data if r['panel'] == panel]
    print(panel, 'test', len(test), Counter(r['tracks'] for r in test))
    for name, width in [('full', 4), ('no_agree', 3), ('fraction', 1)]:
        print(name)
        keys = ['spectrum', 'distance', 'gap', 'agree'][:width]
        x = np.array([[r[k] for k in keys] for r in train+test])
        y, files, tracks = [np.array([r[k] for r in train]) for k in ('credit', 'stem', 'tracks')]
        prob, cut, held = calibrate(x[:len(y)], y, files, tracks, x[len(y):])
        for r, p in zip(test, prob):
            r[name] = p
            r[name + '_cut'] = cut
            r['issued' if name == 'full' else name + '_issued'] = int(p >= cut)
        for r, p in zip(train, held):
            r[name + '_oof'] = p
    report(test)

with (here/'id-partitionrisk-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
