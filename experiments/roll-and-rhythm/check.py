"""Refit the three forecasts with scikit-learn and the pinned T-2368 cohort."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from social import audit, pose


def rows(folder):
    observations, _ = audit(folder)
    for tag, subset in observations.groupby('Tag'):
        file, = folder.glob(f'sw??_{tag[2:]}prh*.mat')
        data = loadmat(file, squeeze_me=True, variable_names=['head', 'p', 'pitch', 'roll', 'fs'])
        for r in subset.itertuples():
            if r.guy_coda_type != '1+1+3' or r.nClicks != 5 or r.Duration >= 8:
                continue
            lo, hi = np.floor((r.TsTo + np.array([-1, 0])) * data['fs']).astype(int)
            roll = np.rad2deg(np.median(data['roll'][lo:hi]))
            end = pose(data, r.TsTo, 8, 10)
            if not (10 <= abs(roll) <= 90 and np.isfinite(end)):
                continue
            side = np.sign(roll)
            motion = [roll, abs(roll), side, r.heading_change_deg, r.depth_m,
                      r.vertical_ms, r.pitch_deg]
            sound = np.log([r.ICI1 / r.ICI4, r.ICI2 / r.ICI4, r.ICI3 / r.ICI4, r.Duration])
            turn = np.angle(np.exp(1j * (end - r.now)), deg=True)
            yield tag, r.IDN, turn, np.r_[motion, sound, side * sound]


def score(records):
    tags, ids, y, x = map(np.array, zip(*records))
    dates = np.array([tag[:-1] for tag in tags])
    print('rows, tags, dates, IDN, positive rolls:', len(y), len(set(tags)),
          len(set(dates)), len(set(ids)), sum(x[:, 0] > 0))
    per_date = []
    for day in sorted(set(dates)):
        test = dates == day
        train = ~np.isin(ids, ids[test])
        assert not np.any(test & train)
        losses = [abs(y[test])]
        for width in (7, 11, 15):
            fit = make_pipeline(StandardScaler(), Ridge(alpha=10, solver='svd'))
            fit.fit(x[train, :width], y[train])
            prediction = np.clip(fit.predict(x[test, :width]), -180, 180)
            losses.append(abs(np.angle(np.exp(1j * np.deg2rad(prediction - y[test])), deg=True)))
        err = np.column_stack(losses)
        avg = np.mean([err[tags[test] == tag].mean(axis=0) for tag in np.unique(tags[test])], axis=0)
        print(day, int(sum(test)), avg)
        per_date.append(avg)
    mae = np.mean(per_date, axis=0)
    print('no turn, base, additive, mirror:', mae)
    print('mirror gain:', mae[2] - mae[3], 'wins:', sum(z[3] < z[2] for z in per_date))


if __name__ == '__main__':
    source = list(rows(Path(sys.argv[1])))
    names, counts = np.unique([tag[:-1] for tag, *_ in source], return_counts=True)
    largest = names[counts.argmax()]
    both = {tag for tag, *_, x in source if x[0] > 0} & {tag for tag, *_, x in source if x[0] < 0}
    score(source)
    score([r for r in source if r[0][:-1] != largest])
    score([r for r in source if r[0] in both])
