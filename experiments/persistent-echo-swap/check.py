"""Independently check the persistent-echo audit from MAT structs and scalar joins."""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

FILES = (
    ('data', 'whale', '8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004'),
    ('dive', 'diving', '64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6'),
    ('echo', 'echo', 'e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf'),
)
LABELS = {1: 'native only', 2: 'swap only', 3: 'both', 0: 'neither'}


def records(folder, stem, name, expected):
    file = folder / f'sw17_196a_{stem}.mat'
    if sha256(file.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Check input {file.name}')
    rows = loadmat(file, struct_as_record=False, variable_names=[name])[name].flatten()
    if len(rows) != 27:
        raise ValueError('Expected 27 records')
    return rows


def covered_marks(blob, clicks):
    marks = defaultdict(list)
    if blob.dtype.kind != 'O':
        return marks
    for identity, track in enumerate(blob.ravel(), 1):
        if track.ndim != 2 or track.shape[1] < 2 or track.dtype.kind not in 'fiu':
            continue
        for position, record in enumerate(track, 1):
            stamp, delay = map(float, record[:2])
            if not isfinite(stamp):
                continue
            lo = bisect_left(clicks, stamp - 0.001)
            hi = bisect_right(clicks, stamp + 0.001)
            if hi == lo + 1:
                marks[lo].append((identity, position, stamp, delay))
    return {index: tuple(sorted(rows)) for index, rows in marks.items() if len(rows) == 2}


def valid_return(row, cue, successor, start, end):
    _, _, stamp, delay = row
    arrival = stamp + delay
    return isfinite(delay) and delay > 0 and start <= arrival <= end and (
        arrival - cue > 0.001 and successor - arrival > 0.001
    )


def opportunities(whale, dive, echo):
    clicks = [value for value in map(float, whale.CLclean.ravel()) if isfinite(value)]
    echo_clicks = [value for value in map(float, echo.CLclean.ravel()) if isfinite(value)]
    if clicks != echo_clicks or any(a >= b for a, b in zip(clicks, clicks[1:])):
        raise ValueError('Clean clock mismatch')
    start, end = dive.dive_start.item(), dive.dive_end.item()
    if (not all(map(isfinite, (start, end))) or start >= end or dive.depth_fs.item() != 25
            or abs(dive.depth_data.size - (end - start) * 25) > 1.00001):
        return
    regular = set(whale.CLreg.ravel().tolist())
    marks = covered_marks(echo.prey, clicks)
    by_identity = defaultdict(list)
    choices = []
    for second in sorted(marks):
        later = marks[second]
        identity = tuple(row[0] for row in later)
        if clicks[second] not in regular or identity[0] == identity[1]:
            continue
        for first in by_identity[identity]:
            gap = clicks[second] - clicks[first]
            if not 0.15 <= gap <= 3:
                continue
            earlier = marks[first]
            if any(a[1] + 1 != b[1] or a[2] >= b[2] for a, b in zip(earlier, later)):
                continue
            if second + 1 >= len(clicks) or not start <= clicks[first] <= clicks[second + 1] <= end:
                continue
            if any(not valid_return(row, clicks[index], clicks[index + 1], start, end)
                   for index in (first, second) for row in marks[index]):
                continue
            if any(abs(rows[0][3] - rows[1][3]) * 750 <= 2 for rows in (earlier, later)):
                continue
            choices.append((first, second, gap, identity, earlier, later))
        by_identity[identity].append(second)
    previous = -1
    for first, second, gap, identity, earlier, later in sorted(choices, key=lambda x: (x[1], x[0])):
        if first <= previous:
            continue
        previous = second
        trace, position, stamp, _ = later[0]
        planted = trace, position, stamp, clicks[second] - 0.002 - stamp
        if valid_return(planted, clicks[second], clicks[second + 1], start, end):
            raise AssertionError('Planted early return was admitted')
        yield first + 1, second + 1, gap, identity, earlier, later


def range_displacements(first, second, sound):
    direct = max(abs(first[i] - second[i]) for i in (0, 1)) * sound / 2
    crossed = max(abs(first[i] - second[1 - i]) for i in (0, 1)) * sound / 2
    return direct, crossed


def enumerate_cases(folder):
    dives = [records(folder, *file) for file in FILES]
    for number, (whale, dive, echo) in enumerate(zip(*dives, strict=True), 1):
        if (whale.dive_no.item(), echo.dive_no.item(), dive.name.item()) != (number, number, 'sw17_196a'):
            raise ValueError('Unexpected dive IDs')
        for left, right, gap, ids, prior, later in opportunities(whale, dive, echo):
            first = [row[3] for row in prior]
            second = [row[3] for row in later]
            choices = {}
            for sound in (1480, 1500, 1520):
                direct, crossed = range_displacements(first, second, sound)
                placed = [max(first) + (16 * gap + 3) * 2 / sound] * 2
                if min(range_displacements(first, placed, sound)) <= 16 * gap + 2:
                    raise AssertionError('Planted excess displacement was admitted')
                for speed in (8, 12, 16):
                    limit = speed * gap + 2
                    choices[f'{sound}_{speed}'] = LABELS[int(direct <= limit) + 2 * int(crossed <= limit)]
            speeds = [distance / gap for distance in range_displacements(first, second, 1500)]
            crossed_rank = (first[0] - first[1]) * (second[0] - second[1]) < 0
            yield {'dive': number, 'emissions': [left, right], 'traces': list(ids), 'classes': choices,
                   'speed_m_s': speeds, 'reverses_order': crossed_rank}


def verify_summary(cases, expected):
    groups = defaultdict(Counter)
    reversals = Counter()
    all_classes = defaultdict(Counter)
    for row in cases:
        fixed = row['classes']['1500_12']
        groups[str(row['dive'])][fixed] += 1
        if row['reverses_order']:
            reversals[fixed] += 1
        for key, decision in row['classes'].items():
            all_classes[key][decision] += 1

    def complete(counts):
        return {label: counts[label] for label in LABELS.values()}

    assert len(cases) == expected['cases']
    assert len(groups) == expected['dives']
    assert {dive: complete(row) for dive, row in groups.items()} == expected['by_dive']
    assert {key: complete(row) for key, row in all_classes.items()} == expected['sensitivity']
    assert complete(reversals) == expected['native_reverses_rank']
    assert expected['screening']['planted early rejected'] == len(cases)
    assert expected['screening']['planted jump rejected'] == len(cases)
    contrasts = [(row['native only'] - row['swap only']) / row.total() for row in groups.values()]
    native = mean((row['native only'] + row['both']) / row.total() for row in groups.values())
    gain = mean(contrasts)
    drop = [mean(contrasts[:i] + contrasts[i + 1:]) for i in range(len(contrasts))]
    rng = np.random.default_rng(624)
    sampled = sorted(mean(contrasts[i] for i in rng.integers(0, len(contrasts), len(contrasts)))
                     for _ in range(10000))
    # Linear quantiles on 10,000 values use zero-based positions 249.975 and 9749.025.
    limits = [0.025 * sampled[249] + 0.975 * sampled[250],
              0.975 * sampled[9749] + 0.025 * sampled[9750]]
    for observed, pinned in zip([native, gain, min(drop), max(drop), *limits],
                                [expected['mean_native_pass'], expected['mean_native_minus_swap'],
                                 *expected['deletion_range'], *expected['bootstrap_95']], strict=True):
        assert isclose(observed, pinned, abs_tol=1e-12), (observed, pinned)
    supported = (len(cases) >= 40 and len(groups) >= 8 and native >= 0.8 and gain >= 0.20
                 and limits[0] > 0 and min(drop) > 0)
    assert expected['decision'] == ('supports discrimination under the envelope' if supported else 'unresolved')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('input_dir', type=Path)
    parser.add_argument('--summary', type=Path, default=Path(__file__).with_name('summary.json'))
    parser.add_argument('--compare-cases', type=Path, help='Optional private scorer case file')
    args = parser.parse_args()
    cases = list(enumerate_cases(args.input_dir))
    verify_summary(cases, json.loads(args.summary.read_text(encoding='utf-8-sig')))
    if args.compare_cases:
        saved = json.loads(args.compare_cases.read_text(encoding='utf-8'))
        for expected, actual in zip(saved, cases, strict=True):
            assert all(isclose(a, b, abs_tol=1e-12) for a, b in zip(
                expected['speed_m_s'], actual['speed_m_s'], strict=True))
            assert all(actual[key] == value for key, value in expected.items() if key != 'speed_m_s')
    print(f'PASS: {len(cases)} scenes, {len({row["dive"] for row in cases})} dives; all decision classes and summaries agree')


if __name__ == '__main__':
    main()
