"""Fixed-mask temporal controls. Paths and replay in id-partitiontempo.md."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent
keys = ('spectrum', 'distance', 'gap', 'agree')


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def times(root, panel):
    remote = panel == 'Remote'
    files = runpy.run_path(str(here/'id_bootstrap.py'))['paths'](root, remote)
    out = {}
    for stem, file in files.items():
        fs = sf.info(file['.wav' if remote else '.flac']).samplerate
        sheet = xlrd.open_workbook(str(file['.xls'])).sheet_by_index(0)
        rows = {tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                      if isinstance(v, (int, float))) for j in range(0 if remote else 1, sheet.nrows)}
        raw = np.array(sorted(v for row in rows for v in row))
        ok = np.diff(raw) > fs//100
        out[stem] = (raw[np.r_[True, ok] & np.r_[ok, True]], fs)
    return out


def features(acoustic, t, mask):
    """Last axis is chronological. No access to row labels or file attributes."""
    gaps = np.log(np.diff(t, axis=-1))
    T = np.stack((gaps.mean(-1), gaps.std(-1), gaps.min(-1)), axis=-1)
    groups = []
    for g in (mask, ~mask):
        n = g.sum(-1)
        rank = (g @ np.arange(7))/n
        ordered = np.sort(np.where(g, t, np.inf), axis=-1)
        valid = np.arange(6) < n[..., None]-1
        logs = np.log(np.where(valid, ordered[..., 1:], 1) - np.where(valid, ordered[..., :-1], 0))
        mean = logs.sum(-1)/np.maximum(1, n-1)
        sse = ((logs-mean[..., None]*valid)**2).sum(-1)
        span = np.max(np.where(g, t, -np.inf), axis=-1)-ordered[..., 0]
        groups.append((n, rank, mean, sse, span))
    n, rank, mean, sse, span = groups[0]
    m, rank2, mean2, sse2, span2 = groups[1]
    k = np.minimum(n, m)
    O = np.stack((k, np.diff(mask, axis=-1).sum(-1), abs(rank-rank2)), axis=-1)
    W = np.stack(((sse+sse2)/5, abs(mean-mean2)*(k>1),
                  abs(span-span2)/(t[..., -1]-t[..., 0])), axis=-1)
    return dict(A=acoustic, T=T, O=O, W=W)


# Objective and optimizer from #2167.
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


def select(scores, budget):
    if budget == 0:
        return np.zeros_like(scores)
    cutoff = np.sort(scores, axis=-1)[..., -budget, None]
    above = scores > cutoff
    ties = scores == cutoff
    return above + ties*((budget-above.sum(-1, keepdims=True))/ties.sum(-1, keepdims=True))


def design(x, code):
    return np.concatenate([x[c] for c in code], axis=-1)


def acoustics(rows):
    return np.array([[float(r[key]) for key in keys] for r in rows])


def bits(rows):
    return np.array([[v == '1' for v in row.replace(' ', '')] for row in rows])


def run(root, risk, orig, support, test):
    ref = read(risk, 'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    raw = read(orig, 'b512dfcafd46a7bccb99202e71403db4a90e7f42e27ec6a326733ddf6618ea4e')
    masks = {(r['panel'],r['stem'],r['start']):r['mask'] for r in raw}
    sup = read(support, 'af0f5a75687033bbe81b794e35ab164e4caa845094f31188aced256eb4e00863')
    marks = {r['component']:list(map(int,r['times'].split())) for r in sup if r['clipped']=='0'}
    rows = read(test, '63906f6fda8dba25186f5ffede66919f9240d930907f525323495d9e66074c51')
    assert len(rows)==len(marks)==67 and set(marks)=={r['component'] for r in rows}
    t = np.array([marks[r['component']] for r in rows])/44100
    mask = bits([r['spectral_masks'] for r in rows])
    x = features(acoustics(rows), t, mask)
    rng = np.random.default_rng(2167)
    perm = np.array([[rng.permutation(m) for m in mask] for _ in range(999)])
    xp = features(np.broadcast_to(x['A'], (999,67,4)), np.broadcast_to(t, perm.shape), perm)
    assert np.array_equal(xp['O'][...,0], np.broadcast_to(x['O'][:,0], (999,67)))
    days = np.array([r['day'] for r in rows])
    count = np.array([int(r['rows']) for r in rows])
    correct = np.array([float(r['rows_spectrum']) for r in rows])
    metrics = np.array([correct, count==1, (count==2)-correct, count>=3]).T
    decisions = []
    for panel, size in [('S04',146), ('Remote',391)]:
        data = [r for r in ref if r['panel']==panel]
        assert len(data)==size
        byfile = times(root, panel)
        train_times, train_masks = [], []
        for r in data:
            seq, fs = byfile[r['stem']]
            i = int(r['start'])
            window = seq[i:i+7]
            assert window[-1]-window[0]==int(r['span_samples'])
            train_times.append(window/fs)
            train_masks.append(masks[panel,r['stem'],r['start']])
        train = features(acoustics(data), np.array(train_times), bits(train_masks))
        y = np.array([float(r['credit']) for r in data])
        files = [r['stem'] for r in data]
        gate = np.array([int(r[panel+'_issue']) for r in rows])
        print(panel, size, 'cases', len(set(files)), 'files')
        print('scope model selected exact single wrong_pair multi missed_exact')
        for code in ('A','T','AO','AT','ATOW'):
            a = design(train, code)
            score, beta = fit(a, y, files, design(x, code))
            if code=='A':
                np.testing.assert_allclose(score, [float(r[panel]) for r in rows], atol=1e-10, rtol=0)
            global_w = select(score, gate.sum())
            if code=='A':
                np.testing.assert_array_equal(global_w, gate)
            matched = np.zeros_like(score)

            def show(scope, weights, idx):
                stats = weights @ metrics[idx]
                values = [weights.sum(), *stats, correct[idx].sum()-stats[0]]
                print(scope, code, *(f'{v:.5g}' for v in values))

            all_cases = np.ones(67, bool)
            show('all', global_w, all_cases)
            for day in np.unique(days):
                idx = days == day
                matched[idx] = select(score[idx], gate[idx].sum())
                show('date_'+day, matched[idx], idx)
                show('global_'+day, global_w[idx], idx)
                show('omit_'+day, select(score[~idx], gate[~idx].sum()), ~idx)
            show('matched', matched, all_cases)
            for r, s, g, d in zip(rows, score, global_w, matched):
                decisions.append(dict(training=panel, model=code, component=r['component'],
                                      day=r['day'], rows=r['rows'], credit=r['rows_spectrum'],
                                      score=s, chosen=g, date_chosen=d))
            if code=='ATOW':
                sd = a.std(0)
                sd[sd==0] = 1
                null = expit(beta[0]+((design(xp, code)-a.mean(0))/sd)@beta[1:])
                hits = select(null, gate.sum()) @ correct
                print('shuffled exact counts', sorted(Counter(hits.tolist()).items()),
                      'p95', np.quantile(hits,.95), 'at least observed', int((hits>=global_w@correct).sum()))
    with (here/'id-partitiontempo-decisions.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=decisions[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(decisions)


if __name__ == '__main__':
    run(*map(Path,sys.argv[1:]))
