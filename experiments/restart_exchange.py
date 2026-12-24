"""T-1962. Exchange one adjacent pair of baseline buzz labels at a time."""
import argparse
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import restart_repeat as parent
import restart_repeat_check as check

source = parent.source
MODES = ('cue', 'donor', 'full')


def edits(tags):
    for group, names in source.LATE.items():
        for name in names:
            tag = tags[name]
            for k in range(len(tag.t)-1):
                if tag.base[k:k+2].all() and tag.mark[k] + tag.mark[k+1] == 1:
                    yield (group, name, k)


def variants(tags, train, changes):
    # Index all edits touching a window. Even non-anchors can enter the sample.
    touching = defaultdict(set)
    for edit in changes:
        _, tag, k = edit
        for i in (k, k+1):
            touching[tag, i].add(edit)
    rows, original, patch = [], {}, defaultdict(dict)

    def add(xmarks, ymarks):
        if not ymarks[-2]:
            return None
        restart = int(not ymarks[-4:-2].any())
        own = h[:7] + tuple(ymarks[:4]) + (restart,)
        both = own + g[:7] + tuple(xmarks[:4]) + (abs(g[0]-h[0]), lag)
        x = int(xmarks[-1])
        rows.append(dict(group=group, a=a, b=b, ar=A.row[j-1], br=B.row[i],
                         R=restart, x=x, y=int(ymarks[-1]), own=own,
                         both=both, common=both+(x,)))
        return len(rows)-1

    for group, names in source.LATE.items():
        for a, b in (names, names[::-1]):
            A, B = tags[a], tags[b]
            for i, t in enumerate(B.t):
                h = parent.history(B, i)
                if h is None or B.z[i] < 100 or not np.isfinite(B.mark[i]):
                    continue
                j = A.before(t, 900)+1
                g = parent.history(A, j)
                if g is None or t-A.t[j] >= 1500:
                    continue
                lag = (t-A.t[j])/10
                key = (b, B.row[i])
                x, y = A.mark[j-5:j], B.mark[i-5:i+1]
                pos = add(x, y)
                if pos is not None:
                    original[key] = pos
                for role, window, start in ((a, x, j-5), (b, y, i-5)):
                    indices = np.arange(start, start+len(window))
                    for edit in sorted(set().union(*(touching[role, r] for r in indices))):
                        k = edit[2]
                        changed = np.where((indices == k) | (indices == k+1), 1-window, window)
                        if role == a:
                            idx = add(changed, y)
                            patch[edit, 'donor'][key] = idx
                            if x[-1] != changed[-1]:
                                patch[edit, 'cue'][key] = add(np.r_[x[:-1], changed[-1]], y)
                        else:
                            idx = add(x, changed)
                        patch[edit, 'full'][key] = idx
    return parent.predict(train, pd.DataFrame(rows)), original, patch


def select(rows, original, updates):
    mapping = original | updates
    return rows.iloc[[i for i in mapping.values() if i is not None]]


def score(frame):
    d = frame[frame.R == 1]
    n = len(d)
    return dict(n=n, established=len(frame)-n, x=int(d.x.sum()), y=int(d.y.sum()),
                xy=int(d.x @ d.y), M=d.loss_M.mean(), F=d.loss_updated.mean(),
                misses=int((d.gain < 0).sum()))


def summary(parts):
    d = pd.DataFrame(parts).T
    enough = min(d.x.min(), (d.n-d.x).min(), d.y.min(), (d.n-d.y).min()) >= 5
    support = enough and d.established.min() >= 10
    wins = (d.M > d.F).sum()
    saving = 1-d.F.mean()/d.M.mean()
    gap = d.xy.sum()/d.x.sum() - (d.y-d.xy).sum()/(d.n-d.x).sum()
    return dict(support=support, n=int(d.n.sum()), gap=gap, M=d.M.mean(), F=d.F.mean(),
                saving=saving, wins=wins, clears=support and saving >= .01 and wins >= 3)


def verify(tags, edit, frame, models):
    # Scan from the beginning with T-810 after replacing the two source flags.
    # Refit independently using T-810's forward enumeration and BFGS.
    _, tag, k = edit
    flags = tags[tag].mark.copy()
    flags[k:k+2] = flags[k:k+2][::-1].copy()
    new = tags | {tag: replace(tags[tag], mark=flags)}
    ref = parent.trials(new, source.LATE).sort_values(['b', 'br'])
    d = frame.sort_values(['b', 'br'])
    for col in ('a', 'b', 'ar', 'br', 'R', 'x', 'y'):
        np.testing.assert_array_equal(ref[col].values, d[col].values)
    v = np.stack(ref.common)
    np.testing.assert_allclose(v, np.stack(d.common))
    m, q = (model(v) for model in models)
    f = m + np.log(1.5)*(v[:, -1]-expit(q))
    for logits, col in ((m, 'loss_M'), (f, 'loss_updated')):
        np.testing.assert_allclose(-np.log(expit(logits*(2*ref.y.values-1))),
                                   d[col].values, rtol=0, atol=1e-6)


def run(folder, cases):
    tags = source.read(folder, False)
    train = parent.trials(tags, source.EARLY)
    base = parent.trials(tags, source.LATE)
    changes = list(edits(tags))
    rows, original, patch = variants(tags, train, changes)
    sample = select(rows, original, {})
    assert set(zip(base.b, base.br)) == set(original) and len(base) == len(original)
    nominal = {g: score(d) for g, d in sample.groupby('group')}
    print(pd.DataFrame(nominal).T.to_string(), summary(nominal))
    for group in nominal:
        omit = summary({g: s for g, s in nominal.items() if g != group})
        print('omit', group, omit['M']-omit['F'])
    cols = 'group a b ar br R x y p_M p_updated gain'.split()
    if cases:
        print(sample[cols].to_csv(index=False))
    result = []
    for edit in changes:
        g, tag, k = edit
        for mode in MODES:
            updates = patch[edit, mode]
            part = select(rows, original, updates)
            stats = summary(nominal | {g: score(part[part.group == g])})
            result.append(dict(group=g, tag=tag, row=tags[tag].row[k],
                               next_row=tags[tag].row[k+1], k=k, mode=mode, **stats))
    data = pd.DataFrame(result)
    if cases:
        print(data.to_csv(index=False))
    for mode, d in data.groupby('mode'):
        print(mode, len(d), 'unsupported', sum(~d.support))
        print(d.groupby('group').agg(edits=('tag', 'size'), low=('saving', 'min'),
              high=('saving', 'max'), both=('clears', 'sum')).to_string())
        print('nonpositive, 1%, 3 pairs, both', sum(d.saving <= 0), sum(d.saving >= .01),
              sum(d.wins >= 3), d.clears.sum(), 'gap', d.gap.min(), d.gap.max())
    pivot = data.pivot(index=['group', 'tag', 'k'], columns='mode', values='clears')
    print(pivot.value_counts())
    full = data[data['mode'] == 'full']
    extrema = full.loc[[full.saving.idxmin(), full.saving.idxmax()]]
    selected = [(r.group, r.tag, r.k) for r in extrema.itertuples()]
    selected.extend(pivot[pivot.full].index[:1])
    selected.extend(pivot[pivot.full & ~pivot.donor].index[:1])
    fit = check.rebuild(check.read(folder, 0), 0)
    models = check.refit(fit, 26, 'y'), check.refit(fit, 25, 'x')
    for edit in dict.fromkeys(selected):
        _, tag, k = edit
        print(data[(data.tag == tag) & (data.k == k)].to_string(index=False))
        d = select(rows, original, patch[edit, 'full'])
        verify(tags, edit, d, models)
        for label, frame in [('before', sample), ('after', d)]:
            mapping = original if label == 'before' else patch[edit, 'full']
            hit = frame.index.intersection([mapping.get(key) for key in patch[edit, 'full']])
            print(label, frame.loc[hit].query('R == 1')[cols].to_string(index=False))
    print('verified full rescans and independent fits')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--cases', action='store_true')
    args = parser.parse_args()
    run(args.folder, args.cases)
