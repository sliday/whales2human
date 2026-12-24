"""Post hoc S06 carryover sensitivity using pressure repair and tag release."""

import argparse
import csv
import hashlib
import math
from pathlib import Path
import runpy
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import maximum_filter1d, median_filter


HERE = Path(__file__).resolve().parent
DEPLOYMENTS_SHA = 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'


def release_times():
    path = HERE / 'behaviour-labels' / 'deployments.csv'
    if hashlib.sha256(path.read_bytes()).hexdigest() != DEPLOYMENTS_SHA:
        raise ValueError('Release inventory SHA-256 mismatch')
    with path.open(encoding='utf-8', newline='') as stream:
        return {row['tag']: float(row['off_whale_s']) for row in csv.DictReader(stream)
                if row['off_whale_s']}


def repair(depth, fs):
    finite = np.isfinite(depth)
    safe = np.where(finite, depth, 0.0)
    local = median_filter(safe, size=int(5 * fs) | 1, mode='reflect')
    flagged = ~finite | (safe < -5) | (safe > 2000) | (np.abs(safe - local) > 5)
    step = round(fs)
    # A one-second jump flags each sample from its start through its end.
    jumps = np.zeros(len(depth), dtype=bool)
    jumps[:-step] = np.abs(np.subtract(safe[step:], safe[:-step])) > 10
    limits = np.flatnonzero(flagged | maximum_filter1d(
        jumps, size=step + 1, origin=step // 2, mode='constant'))
    repaired = np.ones(len(depth), dtype=bool)
    for group in np.split(limits, np.flatnonzero(np.diff(limits) >= 10 * fs) + 1):
        if group.size:
            repaired[max(0, group[0] - step):group[-1] + step + 1] = False
    index = np.arange(len(depth))
    result = depth.copy()
    result[~repaired] = np.interp(index[~repaired], index[repaired], depth[repaired])
    return result


def direct_maxima(pressure, fs):
    if not np.isfinite(pressure).all():
        raise ValueError('Direct recount expects finite pinned/repaired input')
    # Independently follow the five-sample median and close each shallow run.
    depth = [median(window) for window in np.lib.stride_tricks.sliding_window_view(pressure, 5)]
    minimum = math.ceil(5 * fs)
    prior_end = None
    run_start = None
    maxima = []
    for i, z in enumerate([*depth, math.inf]):
        if z <= 10:
            if run_start is None:
                run_start = i
        elif run_start is not None:
            if i - run_start >= minimum:
                if prior_end is not None and prior_end < run_start:
                    maximum = max(depth[prior_end:run_start])
                    if maximum >= 200:
                        maxima.append(maximum)
                prior_end = i
            run_start = None
    return maxima


def shuffled(series, score):
    observed = score(series)
    rng = np.random.default_rng(20261223)
    null = [score({tag: rng.permutation(values) for tag, values in series.items()})
            for _ in range(4999)]
    exceedances = np.count_nonzero(np.asarray(null) >= observed)
    return observed, np.mean(null), (1 + exceedances) / 5000


def report(name, series, original, checker):
    date_scores = checker['date_scores'] if checker else original['aggregate']

    def score(data, transform=None):
        if transform is not None:
            data = {tag: transform(values) for tag, values in data.items()}
        values = list(date_scores(data).values())
        # Use the original arithmetic in the main readout and the direct
        # checker arithmetic when verifying reconstructed scores.
        return sum(values) / len(values) if checker else float(np.mean(values))

    dates = date_scores(series)
    counts = sum(map(len, series.values()))
    print(f'{name}: dates={len(dates)} deployments={len(series)} dives={counts}')
    omit = [np.mean([v for d, v in dates.items() if d != drop]) for drop in dates]
    print(f'  omit-one-date range={min(omit):.8f} .. {max(omit):.8f}')
    implementation = checker if checker else original
    for label, key in (('adjacent', None),
                       ('detrended', 'residual' if checker else 'detrender'),
                       ('plain residual', 'plain_residual' if checker else 'residualize')):
        transform = implementation[key] if key else None
        observed, null, p = shuffled(series, lambda data: score(data, transform))
        print(f'  {label}: observed={observed:.8f} shuffled={null:.8f} p={p:.4f}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--check', action='store_true', help='Recount with direct rolling windows')
    args = parser.parse_args()
    original = runpy.run_path(str(HERE / 's06_depth_carryover.py'))
    checker = runpy.run_path(str(HERE / 's06_depth_carryover_check.py')) if args.check else None
    releases = release_times()
    maxima = direct_maxima if args.check else original['episodes']
    panels = {name: {} for name in ('Original', 'Pressure mended', 'Mended and cut at release')}
    for path in original['checked_files'](args.directory):
        data = loadmat(path, squeeze_me=True, variable_names=['p', 'fs'])
        raw = np.asarray(data['p'], dtype=float).reshape(-1)
        fs = float(data['fs'])
        mended = repair(raw, fs)
        release = releases[path.name[:9]]
        cutoff = min(len(raw), math.ceil(release * fs))
        for (name, series), depth in zip(panels.items(), (raw, mended, mended[:cutoff])):
            complete = maxima(depth, fs)
            if path.name.startswith('sw16_134a'):
                print(f'{name}, sw16_134a: {len(complete)} complete deep episodes before dropping first')
            if len(complete) - 1 >= 4:
                series[path.name] = original['zrank'](complete[1:])
    for name, panel in panels.items():
        report(name, panel, original, checker)


if __name__ == '__main__':
    main()
