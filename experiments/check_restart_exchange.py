"""Cross-check T-1962 with forward matching and fresh arrays for every exchange."""
from io import StringIO
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
import rdata
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import restart_repeat_check as audit


def align(a, b):
    # A and B have already passed coverage regardless of buzz status.
    t = np.rint(b.t.to_numpy()*10).astype(int)
    pos = np.searchsorted(t, np.rint(a.t.to_numpy()*10).astype(int)+900)
    left = a.iloc[pos < len(t)]
    right = b.iloc[pos[pos < len(t)]]
    lag = np.rint((right.t.to_numpy()-left.t.to_numpy())*10)/10
    keep = (lag < 150) & (right.z >= 100).to_numpy() & right.flag.notna().to_numpy()
    return left[keep], right[keep], lag[keep]


def direction(pair, a, b, flags, original, m, q):
    left, right, lag = pair
    i, j = right.index.to_numpy(int), left.index.to_numpy(int)
    # Here source row names are consecutive within each tag (checked below).
    B = flags if b else original
    A = flags if a == 'donor' else original
    r = (B[i-2] + B[i-3] == 0)
    use = (B[i-1] == 1) & r
    x = (flags if a else original)[j-1]
    v = np.column_stack([np.stack(right.vec)[:, :7], B[i[:, None]-[5, 4, 3, 2]], r,
                         np.stack(left.vec)[:, :7], A[j[:, None]-[5, 4, 3, 2]],
                         abs(right.z.to_numpy()-left.z.to_numpy()), lag, x])[use]
    y = B[i[use]]
    logits = m(v)
    extra = np.log(1.5)*(x[use]-expit(q(v)))
    losses = -np.log(expit((2*y-1)[:, None]*np.column_stack([logits, logits+extra])))
    return np.column_stack([x[use], y, losses]), int(((B[i-1] == 1) & ~r).sum())


def verify(folder, output):
    train = audit.rebuild(audit.read(folder, 0), 0)
    models = audit.refit(train, 26, 'y'), audit.refit(train, 25, 'x')
    tags = audit.read(folder, 1)  # verifies digest before second read
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        raw = rdata.read_rda(folder / audit.FILES[1][0])
    rows = raw['mtab']
    base = pd.Series(np.asarray(raw['fitBool_baseline'], bool), index=rows.index)
    marks = rows.BUZZ_pres.astype(float).reindex(range(max(rows.index)+1))
    original = marks.fillna(np.nan).to_numpy().copy()
    original[np.isnan(original)] = np.nan  # normalize R missing values before arithmetic
    groups = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]
    pairs = {(a, b): align(tags[a], tags[b]) for g in groups for a, b in (g, g[::-1])}

    def evaluate(group, tag=None, mode=None, flags=None):
        pieces, established = [], 0
        for a, b in (group, group[::-1]):
            donor = ('cue' if mode == 'cue' else 'donor') if tag == a else None
            part, n = direction(pairs[a, b], donor, tag == b and mode == 'full',
                                flags, original, *models)
            pieces.append(part)
            established += n
        d = np.vstack(pieces)
        assert established >= 10
        assert np.all(np.minimum(d[:, :2].sum(0), (1-d[:, :2]).sum(0)) >= 5)
        return len(d), *d[:, 2:].mean(0)

    fixed = {g: evaluate(g) for g in groups}
    text = output.read_text().split('group,tag,row,next_row', 1)[1].split('\n\n')[0]
    table = pd.read_csv(StringIO('group,tag,row,next_row'+text)).set_index(['tag', 'row', 'mode'])
    assert table.index.is_unique and table.support.all()
    tests = []
    for group in groups:
        for tag in group:
            ids = rows[rows.ind.str.endswith('_'+tag)].sort_values('datetime').index.to_numpy(int)
            assert np.all(np.diff(ids) == 1)
            ok = base.loc[ids].to_numpy()
            marks = original[ids]
            known = np.isfinite(marks)
            eligible = ok & known
            unequal = marks[1:] != marks[:-1]
            for i in ids[:-1][eligible[1:] & eligible[:-1] & unequal]:
                flags = original.copy()
                flags[i], flags[i+1] = original[i+1], original[i]
                for mode in ('cue', 'donor', 'full'):
                    updated = fixed | {group: evaluate(group, tag, mode, flags)}
                    counts, m, f = np.array(list(updated.values())).T
                    tests.append((tag, i, mode, counts.sum(), m.mean(), f.mean(),
                                  sum(m > f), 1-f.mean()/m.mean()))
    rebuilt = pd.DataFrame(tests, columns='tag row mode n M F wins saving'.split())
    rebuilt = rebuilt.set_index(['tag', 'row', 'mode']).sort_index()
    assert rebuilt.index.equals(table.sort_index().index)
    np.testing.assert_allclose(rebuilt, table.sort_index()[rebuilt.columns], rtol=0, atol=1e-6)
    passes = (rebuilt.wins >= 3) & (rebuilt.saving >= .01)
    assert passes.equals(table.sort_index().clears)
    print('verified', len(table), 'comparisons', passes.groupby(level='mode').sum().to_dict())


if __name__ == '__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
