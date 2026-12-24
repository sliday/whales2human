"""Independently reconstruct the choices and fit softmax by Newton updates."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
import sys

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[variable] = '1'

import numpy as np


def read(directory, name, digest):
    path = directory / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Wrong release of {name}')
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def usecs(value):
    return int(Decimal(value).scaleb(6).to_integral_value())


def reconstruct(directory):
    durations = read(directory, 'encounters_social_timing.csv',
                     '3a8e89a12d141b1c86225a67d35a7e8e7d827e91fffd21288ac7b54e1f8dc542')
    raw = read(directory, 'all_bursts_revised.csv',
               '1b7170fd862d064c76580b9f64d7bc001ba83ccaa1635c6b576aef34bda90b1e')
    keys = sorted({row['recording_key'] for row in raw})
    gates = Counter(files=len(keys), bursts=len(raw))
    files = {}
    for key in keys:
        selected = [row for row in durations if row['recording_key'] == key]
        marked = [(index, row) for index, row in enumerate(raw) if row['recording_key'] == key]
        if len(selected) != 1 or {row['encounter_id'] for _, row in marked} != {selected[0]['encounter_id']}:
            gates['metadata_files'] += 1
            continue
        if selected[0]['time_warning'] != 'used_wav_duration':
            gates['warning_files'] += 1
            continue
        clock = usecs(selected[0]['wav_duration_s'])
        local_gates = Counter()
        grouped = defaultdict(list)
        try:
            for index, row in marked:
                elapsed = usecs(row['t_start_s'])
                start = elapsed
                times = {start}
                interval = json.loads(row['ici_ms'], parse_float=Decimal, parse_int=Decimal)
                if len(interval) != int(row['n_clicks'])-1:
                    raise ValueError('interval length')
                for gap in interval:
                    step = int(gap.scaleb(3).to_integral_value())
                    if step < 0 or step > 2_000_001:
                        raise ValueError('interval range')
                    elapsed += step
                    times.add(elapsed)
                if not (-1000 <= start and elapsed <= clock+1000
                        and elapsed-1000 <= usecs(row['t_end_s']) <= elapsed+1000):
                    raise ValueError('interval clock')
                local_gates['repeated_time_bursts'] += len(times) != len(interval)+1
                ordered = sorted(times)
                if len(ordered) < 3 or ordered[0] < 0 or ordered[2] > clock:
                    local_gates['no_prefix_bursts'] += 1
                else:
                    grouped[ordered[2]].append((int(row['source_track']), start, index))
        except (ValueError, TypeError, ArithmeticError):
            gates['malformed_files'] += 1
            continue
        gates.update(local_gates)
        gates['accepted_files'] += 1
        gates['prefixes'] += sum(map(len, grouped.values()))
        files[key] = clock, grouped
    return files, gates


def frozen(grouped, t, focal):
    past = sorted((time, group) for time, group in grouped.items() if time < t)
    observed = defaultdict(list)
    for time, group in past:
        for label, _, _ in group:
            observed[label].append(time)
    arrows = Counter((earlier[0][0], later[0][0]) for (_, earlier), (_, later) in zip(past, past[1:])
                     if len(earlier) == len(later) == 1 and earlier[0][0] != later[0][0])
    labels, design = [], []
    for label, times in sorted(observed.items()):
        recent = [time for time in times if t-time <= 30_000_000]
        if label == focal or not recent:
            continue
        n = len(times)
        gap = times[-1] - times[-2] if n > 1 else 0
        out_count, in_count = arrows[focal, label], arrows[label, focal]
        labels.append(label)
        design.append([math.log1p((t-times[-1])*1e-6), math.log1p(len(recent)), math.log1p(n),
                       math.log1p(gap*1e-6), int(n == 1), math.log1p(out_count+in_count),
                       math.asinh(out_count-in_count)])
    return labels, design


def build(files, gates):
    cases = {}
    for key, (clock, grouped) in files.items():
        for t, mark in sorted(grouped.items()):
            if len(mark) != 1:
                gates['tied_issue_groups'] += 1
                continue
            if not 30_000_000 <= t <= clock-3_000_000:
                gates['edge_prefixes'] += 1
                continue
            focal, _, index = mark[0]
            labels, x = frozen(grouped, t, focal)
            altered = {time: (group if time <= t else [(label+10_000, start, i) for label, start, i in group])
                       for time, group in grouped.items()}
            assert (labels, x) == frozen(altered, t, focal), (key, index, 'future mutation')
            if len(labels) < 2:
                gates['few_candidates'] += 1
                continue
            gates['issues'] += 1
            contrast = max(vector[-1] for vector in x) > min(vector[-1] for vector in x)
            gates['contrasts' if contrast else 'noncontrasts'] += 1
            deadline = [time for time in grouped if 0 < time-t <= 3_000_000]
            if not deadline:
                gates['no_prefix_in_horizon'] += 1
                continue
            next_group = grouped[min(deadline)]
            if len(next_group) != 1:
                gates['first_group_tied'] += 1
                continue
            winner, start, target = next_group[0]
            if winner == focal:
                gates['focal_next'] += 1
            elif winner not in labels:
                gates['outside_candidates'] += 1
            elif not contrast:
                gates['candidate_winner_without_contrast'] += 1
            else:
                gates['scored'] += 1
                cases[index] = dict(key=key, block=int(key[1:])//10, index=index, t=t, labels=labels,
                                    x=x, y=labels.index(winner), lead=start-t, target=target)
    return cases


def probability(x, beta):
    utility = x.dot(beta)
    numerators = np.exp(utility-utility.max())
    return numerators / sum(numerators)


def newton(cases, p):
    """Use the likelihood Hessian, rather than the scorer's quasi-Newton fit."""
    counts = Counter(case['key'] for case in cases)
    design = [(np.array(case['x'])[:, :p], case['y'],
               (len(cases)/len(counts))/counts[case['key']]) for case in cases]
    coefficients = np.zeros(p)

    def value(beta):
        return beta.dot(beta) / 2 - sum(weight * math.log(probability(x, beta)[y]) for x, y, weight in design)

    for _ in range(50):
        matrix = np.eye(p)
        gradient = coefficients.copy()
        for x, y, weight in design:
            q = probability(x, coefficients)
            expected = q @ x
            gradient += weight * (expected-x[y])
            matrix += weight * (x.T @ (x*q[:, None])-np.outer(expected, expected))
        if np.max(abs(gradient)) < 1e-7:
            return coefficients
        change = np.linalg.solve(matrix, gradient)
        prior = value(coefficients)
        scale = 1.0
        while value(coefficients-scale*change) > prior + 1e-12:
            scale /= 2
            if scale < 2**-30:
                raise RuntimeError('Newton line search failed')
        coefficients -= scale*change
    raise RuntimeError('Newton fit failed')


def check(directory):
    files, gates = reconstruct(directory)
    cases = build(files, gates)
    reference = json.loads(subprocess.check_output([sys.executable, '-I', '-X', 'utf8',
                           str(Path(__file__).with_name('score.py')), str(directory), '--audit-json']))
    assert gates == reference['gates'], (gates, reference['gates'])
    detail = {case['index']: case for case in reference['details']}
    assert len(detail) == len(cases)
    for index, case in cases.items():
        expected = detail[index]
        for field, value in case.items():
            if field == 'x':
                np.testing.assert_allclose(value, expected[field], atol=1e-14, rtol=0)
            else:
                assert value == expected[field], (index, field)
    blocks = sorted({case['block'] for case in cases.values()})
    by_file = defaultdict(list)
    max_loss_error = 0.0
    positive_slopes = 0
    for block in blocks:
        training = [case for case in cases.values() if case['block'] != block]
        baseline = newton(training, 6)
        extension = newton(training, 7)
        flipped = extension.copy()
        flipped[-1] *= -1
        positive_slopes += extension[-1] > 0
        np.testing.assert_allclose(extension[-1], reference['slopes'][str(block)], atol=1e-6, rtol=0)
        for index, case in cases.items():
            if case['block'] != block:
                continue
            x, y = np.array(case['x']), case['y']
            losses = -np.log([probability(x[:, :6], baseline)[y], probability(x, extension)[y],
                              probability(x, flipped)[y]])
            max_loss_error = max(max_loss_error, float(np.max(abs(losses-detail[index]['loss']))))
            by_file[case['key']].append(losses)
    assert max_loss_error < 1e-6, max_loss_error
    gains = {key: np.mean(rows, axis=0) for key, rows in by_file.items()}
    means = np.mean(list(gains.values()), axis=0)
    np.testing.assert_allclose(means, reference['file_loss'], atol=1e-6, rtol=0)
    np.testing.assert_allclose(means[0]-means[1], reference['gain'], atol=1e-6, rtol=0)
    largest = sorted(by_file, key=lambda key: (-len(by_file[key]), key))[0]
    omitted = np.mean([loss[0]-loss[1] for key, loss in gains.items() if key != largest])
    np.testing.assert_allclose(omitted, reference['omit_largest_gain'], atol=1e-6, rtol=0)
    assert sum(loss[0] > loss[1] for loss in gains.values()) == reference['positive_files']
    adequate = len(cases) >= 60 and len(by_file) >= 10 and len(blocks) >= 5
    passes = (means[0]-means[1] >= .02 and means[1] < means[2] and positive_slopes*3 >= 2*len(blocks)
              and sum(loss[0] > loss[1] for loss in gains.values())*2 > len(by_file) and omitted > 0)
    assert reference['verdict'] == ('inconclusive' if not adequate else 'passes' if passes else 'fails')
    print(f"Verified {len(cases)} choices, {len(by_file)} files, {len(blocks)} blocks. "
          f"Losses {means[0]:.8f}, {means[1]:.8f}, {means[2]:.8f}; "
          f"max choice loss difference {max_loss_error:.2g}. {reference['verdict']}.")


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: check.py INPUT_DIR')
    check(Path(sys.argv[1]))
