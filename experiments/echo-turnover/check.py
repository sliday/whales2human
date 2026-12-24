"""Independently reconstruct and check echo turnover from native MAT structs."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isclose, isfinite
import os
from pathlib import Path
from statistics import mean, median
import subprocess
import sys

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[variable] = '1'

import numpy as np
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parents[1]


def check_inputs(path):
    for manifest in ('echo-clock.sha256', 'echo-audit.sha256'):
        for entry in (ROOT / manifest).read_text(encoding='utf-8').splitlines():
            digest, name = entry.split()
            if sha256((path / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f'Hash mismatch for {name}')


def read(path, stem, key):
    return loadmat(path / f'sw17_196a_{stem}.mat', squeeze_me=True, struct_as_record=False)[key]


def events(path):
    check_inputs(path)
    echoes, whales = read(path, 'echo', 'echo'), read(path, 'data', 'whale')
    assert len(echoes) == len(whales) == 27
    total = Counter()
    found = []
    for dive, (echo, whale) in enumerate(zip(echoes, whales), 1):
        assert echo.dive_no == whale.dive_no == dive
        clock = list(map(float, whale.CLclean))
        assert np.array_equal(echo.CLclean, clock) and all(b > a for a, b in zip(clock, clock[1:]))
        indices = {time: i for i, time in enumerate(clock)}
        regular = set(np.atleast_1d(whale.CLreg))
        absent = np.isscalar(echo.prey)
        marks = defaultdict(dict)
        total.update({'dives': 1, 'dives_without_traces': int(absent)})
        tracks = [] if absent else [[tuple(map(float, k[:2])) for k in v] for v in echo.prey]
        for label, track in enumerate(tracks):
            for time, delay in track:
                assert time in indices and label not in marks[time]
                marks[time][label] = delay
            assert all(a[0] < b[0] for a, b in zip(track, track[1:]))
        scenes = [t for t in clock if len(marks.get(t, ())) == 2]
        total.update({'doublets': len(scenes), 'previous_doublet': max(0, len(scenes) - 1)})

        def arrived(time, delay):
            index = indices[time] + 1
            return isfinite(delay) and delay > 0 and index < len(clock) and time + delay < clock[index]

        donors = []
        for label, track in enumerate(tracks):
            if len(track) < 2:
                continue
            (time, initial), (next_time, second) = track[:2]
            if (len(marks[time]) == 2 and 0.15 <= next_time - time <= 3
                    and time in regular and next_time in regular
                    and arrived(time, initial) and arrived(next_time, second)):
                donors.append((label, time, (second - initial) / (next_time - time)))
        staged = []
        for early, late in zip(scenes, scenes[1:]):
            m0, m1 = marks[early], marks[late]
            ids0, ids1 = set(m0), set(m1)
            common = ids0 & ids1
            if len(common) != 1:
                total['shared_id'] += 1
                continue
            b = common.pop()
            a, = ids0 - {b}
            c, = ids1 - {b}
            tail, head = tracks[a], tracks[c]
            if not (len(tail) > 1 and len(head) > 1 and tail[-1][0] == early and head[0][0] == late):
                total['end_start_or_flank'] += 1
                continue
            left, al = tail[-2]
            right, cr = head[1]
            a0, b0, b1, c1 = m0[a], m0[b], m1[b], m1[c]
            gap = late - early
            if not (0.15 <= early - left <= 3 and 0.15 <= gap <= 1.5 and 0.15 <= right - late <= 3):
                total['gaps'] += 1
                continue
            if not {left, early, late, right} <= regular:
                total['nonregular'] += 1
                continue
            if not all(arrived(t, v) for t, v in [(left, al), (early, a0), (early, b0),
                                                   (late, b1), (late, c1), (right, cr)]):
                total['arrival'] += 1
                continue
            if min(abs(750 * a0 - 750 * b0), abs(750 * c1 - 750 * b1)) < 1:
                total['separation'] += 1
                continue
            controls = sorted((abs(t - late), t, label, slope) for label, t, slope in donors
                              if label not in {a, b, c} and 5 <= abs(t - late) <= 120)[:8]
            if len(controls) < 4:
                total['donors'] += 1
                continue
            forward = a0 + (a0 - al) * gap / (early - left)
            backward = c1 + (c1 - cr) * gap / (right - late)
            real = 375 * (abs(forward - c1) + abs(backward - a0))
            alternative = 375 * (abs(forward - b1) + abs(backward - b0))
            decoy = 375 * (abs(forward - c1) + median(abs(c1 - s * gap - a0) for _, _, _, s in controls))
            crossed = (a0 < b0) != (c1 < b1)
            speed = 750 * max(abs(c1 - a0), abs(b1 - b0)) / gap
            staged.append((right, left, early, late, a, b, c, real, alternative, decoy, crossed, speed,
                           [x[2] for x in controls], crossed or a0 < b0))
        latest = -float('inf')
        for right, left, early, late, a, b, c, real, alternative, decoy, cross, speed, donor_ids, near in sorted(staged):
            if left <= latest:
                total['overlap'] += 1
                continue
            latest = right
            total['retained'] += 1
            found.append(dict(locator=[dive, indices[early], indices[late], a, b, c],
                              flanks=[indices[left], indices[right]], donors=donor_ids,
                              real=real, swap=alternative, decoy=decoy, rank_cross=cross,
                              speed=speed, nearer_changed=near))
    return total, found


def verify(path):
    counts, rows = events(path)
    proc = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(ROOT / 'echo-turnover/run.py'),
                           str(path), '--rows'], capture_output=True, text=True, check=True, encoding='utf-8')
    result = json.loads(proc.stdout)
    assert counts == Counter(result['counts'])
    assert len(rows) == result['count']
    by_dive = defaultdict(list)
    for row, replay in zip(rows, result['rows'], strict=True):
        for key, value in row.items():
            if key in {'real', 'swap', 'decoy', 'speed'}:
                assert isclose(value, replay[key], abs_tol=1e-10), (row['locator'], key)
            else:
                assert value == replay[key], (row['locator'], key)
        by_dive[row['locator'][0]].append(row)
    cross = [x for x in rows if x['rank_cross']]
    assert len(cross) == result['rank_cross']
    assert len({x['locator'][0] for x in cross}) == result['rank_cross_dives']
    assert sum(x['nearer_changed'] for x in rows) == result['nearer_changed']
    for threshold in (8, 12, 16):
        valid = [x for x in cross if x['real'] <= 3 and x['swap'] > x['real'] + 1 and x['speed'] <= threshold]
        assert len(valid) == result['rank_witnesses'][str(threshold)]
    if rows:
        groups = sorted(by_dive.items())
        actual = mean(mean(x['real'] for x in g) for _, g in groups)
        control = mean(mean(x['decoy'] for x in g) for _, g in groups)
        assert isclose(actual, result['equal_real'], abs_tol=1e-10)
        assert isclose(control, result['equal_decoy'], abs_tol=1e-10)
        gains = np.array([mean(x['decoy'] - x['real'] for x in g) for _, g in groups])
        if len(groups) > 1:
            for i, (d, loss) in enumerate(result['omit']):
                assert d == groups[i][0]
                assert isclose(loss, (sum(gains) - gains[i]) / (len(gains) - 1), abs_tol=1e-10)
        generator = np.random.default_rng(624)
        draws = generator.integers(len(groups), size=(10_000, len(groups)))
        bounds = np.percentile(gains[draws].sum(axis=1) / len(groups), [2.5, 97.5])
        assert np.allclose(bounds, result['bootstrap95'], rtol=0, atol=1e-10)
        print(f'{len(rows)} transitions in {len(groups)} dives; actual {actual:.6f} m; control {control:.6f} m; '
              f'{len(cross)} rank disagreements; independent check passed.')
    else:
        print('Zero retained transitions; independent check passed.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python -I experiments/echo-turnover/check.py INPUT_DIR')
    verify(Path(sys.argv[1]))
