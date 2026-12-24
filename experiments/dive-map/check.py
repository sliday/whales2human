"""Recount bounded dives and refit the observed forecasts from T-2368's cohort."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import find_objects, label
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from social import audit


def dives(data):
    p, fs = data['p'], data['fs']
    z = p[np.floor(fs * np.arange(int(len(p)/fs))).astype(int)]
    groups, _ = label(np.isfinite(z) & (z >= 20))
    for obj, in find_objects(groups):
        start, end = obj.start, obj.stop
        if start == 0 or end == len(z) or end - start < 300 or z[obj].max() < 100:
            continue
        if not (np.isfinite(z[[start-1, end]]).all() and max(z[start-1], z[end]) < 20):
            continue
        size, remainder = divmod(end-start, 4)
        counts = size + (np.arange(4) < remainder)
        profile = np.add.reduceat(z[obj], np.r_[0, counts.cumsum()[:-1]]) / counts
        yield start, end, profile


def gather(folder):
    events, _ = audit(folder)
    total = 0
    for tag, rows in events.groupby('Tag'):
        file, = folder.glob(f'sw??_{tag[2:]}prh*.mat')
        runs = list(dives(loadmat(file, squeeze_me=True, variable_names=['p', 'fs'])))
        total += len(runs)
        for k, (start, end, target) in enumerate(runs):
            limit = end + 900
            if k + 1 < len(runs):
                limit = min(limit, runs[k+1][0])
            selected = rows[(rows.TsTo >= end) & (rows.TsTo < limit)]
            if selected.empty:
                continue
            r = selected.sort_values(['TsTo', 'row']).iloc[0]
            x = [np.log1p(r.TsTo-end), r.depth_m, r.vertical_ms, r.pitch_deg, r.roll_abs_deg,
                 np.cos(r['now']), np.sin(r['now']), np.log(r.nClicks), np.log(r.ICI1),
                 np.log(r.typical), np.log(r.Duration)]
            options = [(abs((b-a)-(end-start)), a, profile)
                       for a, b, profile in runs if a != start]
            alt = min(options)[2] if options else np.full(4, np.nan)
            yield tag, r.IDN, x, target, alt
    print('complete dives:', total)


def check(dataset):
    tags, ids, x, targets, alt = map(np.array, zip(*dataset))
    dates = np.array([t[:-1] for t in tags])
    print('dives, tags, dates, IDN:', len(dataset), len(set(tags)), len(set(dates)), len(set(ids)))
    errors = []
    for day in sorted(set(dates)):
        test = dates == day
        train = ~np.isin(ids, ids[test])
        assert not np.any(test & train)
        if not train.any():
            print('empty training fold:', day)
            return
        preds = [np.tile(targets[train].mean(axis=0), (test.sum(), 1))]
        for width in (3, 7, 11):
            fit = make_pipeline(StandardScaler(), Ridge(alpha=10, solver='svd'))
            fit.fit(x[train, :width], targets[train])
            preds.append(fit.predict(x[test, :width]))
        preds.append(preds[-1][:, ::-1])
        losses = [abs(p - targets[test]).mean(axis=1) for p in preds]
        for j in (2, 3):
            competitor = abs(preds[j] - alt[test]).mean(axis=1)
            outcome = (1 + np.sign(competitor - losses[j])) / 2
            losses.append(outcome)
        by_row = np.column_stack(losses)
        mae = np.nanmean([np.nanmean(by_row[tags[test] == tag], axis=0)
                          for tag in np.unique(tags[test])], axis=0)
        print(day, int(test.sum()), int(train.sum()), mae)
        errors.append(mae)
    avg = np.nanmean(errors, axis=0)
    print('mean, context, motion, all, reversed, two retrieval rates:', avg)
    print('gain:', avg[2] - avg[3])


if __name__ == '__main__':
    obs = list(gather(Path(sys.argv[1])))
    counts = Counter(t[:-1] for t, *_ in obs)
    print(Counter(t for t, *_ in obs))
    if counts:
        check(obs)
        largest = min(counts, key=lambda day: (-counts[day], day))
        if len(counts) > 1:
            print('dropping', largest)
            check([r for r in obs if r[0][:-1] != largest])
