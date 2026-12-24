"""Conditional next-prefix choice on the pinned Kogia annotations."""
import argparse
import ast
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import io
from itertools import groupby
import json
from math import asinh, log1p
import os
from pathlib import Path
import random
from statistics import mean

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[variable] = '1'

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp


RAW = 'all_bursts_revised.csv'
META = 'encounters_social_timing.csv'
PINS = {
    RAW: '1b7170fd862d064c76580b9f64d7bc001ba83ccaa1635c6b576aef34bda90b1e',
    META: '3a8e89a12d141b1c86225a67d35a7e8e7d827e91fffd21288ac7b54e1f8dc542',
}
SECOND = 1_000_000
LOOKBACK = 30 * SECOND
HORIZON = 3 * SECOND


def rows(directory, name):
    data = (directory / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        raise ValueError(f'Unexpected SHA-256 for {name}')
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))


def microseconds(value, multiplier=SECOND):
    return round(Decimal(str(value)) * multiplier)


def load(directory):
    metadata = defaultdict(list)
    raw = defaultdict(list)
    for row in rows(directory, META):
        metadata[row['recording_key']].append(row)
    for index, row in enumerate(rows(directory, RAW)):
        raw[row['recording_key']].append((index, row))
    recordings = {}
    gates = Counter(files=len(raw), bursts=sum(map(len, raw.values())))
    for key, bursts in sorted(raw.items()):
        meta = metadata[key]
        if len(meta) != 1 or any(row['encounter_id'] != meta[0]['encounter_id'] for _, row in bursts):
            gates['metadata_files'] += 1
            continue
        if meta[0]['time_warning'] != 'used_wav_duration':
            gates['warning_files'] += 1
            continue
        duration = microseconds(meta[0]['wav_duration_s'])
        prefixes = []
        exclusions = Counter()
        try:
            for index, row in bursts:
                start = microseconds(row['t_start_s'])
                gaps = [microseconds(gap, 1000) for gap in ast.literal_eval(row['ici_ms'])]
                if len(gaps) + 1 != int(row['n_clicks']) or any(not 0 <= gap <= 2_000_001 for gap in gaps):
                    raise ValueError('click count or gap')
                end = start + sum(gaps)
                if abs(end - microseconds(row['t_end_s'])) > 1000 or start < -1000 or end > duration + 1000:
                    raise ValueError('clock check')
                times = [start]
                for gap in gaps:
                    times.append(times[-1] + gap)
                distinct = list(dict.fromkeys(times))
                exclusions['repeated_time_bursts'] += len(distinct) < len(times)
                if len(distinct) < 3 or not 0 <= distinct[0] <= distinct[2] <= duration:
                    exclusions['no_prefix_bursts'] += 1
                    continue
                prefixes.append((distinct[2], int(row['source_track']), start, index))
        except (ValueError, SyntaxError, TypeError, ArithmeticError):
            gates['malformed_files'] += 1
            continue
        gates.update(exclusions)
        recordings[key] = (duration, sorted(prefixes))
        gates['accepted_files'] += 1
        gates['prefixes'] += len(prefixes)
    return recordings, gates


def features(track, t, histories, transitions):
    candidates = []
    for label, history in sorted(histories.items()):
        if label == track or history[-1] < t - LOOKBACK:
            continue
        count = len(history) - bisect_left(history, t - LOOKBACK)
        missing = len(history) < 2
        gap = 0 if missing else (history[-1] - history[-2]) / SECOND
        forward = transitions[track, label]
        reverse = transitions[label, track]
        vector = [log1p((t - history[-1]) / SECOND), log1p(count), log1p(len(history)),
                  log1p(gap), int(missing), log1p(forward + reverse), asinh(forward - reverse)]
        candidates.append((label, vector))
    return candidates


def choices(recordings, gates):
    scored = []
    for key, (duration, prefixes) in recordings.items():
        histories = defaultdict(list)
        transitions = Counter()
        previous = None
        groups = [list(group) for _, group in groupby(prefixes, key=lambda item: item[0])]
        for position, group in enumerate(groups):
            t, track, _, index = group[0]
            current = track if len(group) == 1 else None
            if current is None:
                gates['tied_issue_groups'] += 1
            elif t < LOOKBACK or t + HORIZON > duration:
                gates['edge_prefixes'] += 1
            else:
                candidates = features(track, t, histories, transitions)
                if len(candidates) < 2:
                    gates['few_candidates'] += 1
                else:
                    gates['issues'] += 1
                    labels, vectors = map(list, zip(*candidates))
                    contrast = len({row[-1] for row in vectors}) > 1
                    gates['contrasts' if contrast else 'noncontrasts'] += 1
                    following = groups[position+1] if position + 1 < len(groups) else []
                    if not following or following[0][0] > t + HORIZON:
                        gates['no_prefix_in_horizon'] += 1
                    elif len(following) > 1:
                        gates['first_group_tied'] += 1
                    else:
                        _, winner, start, target = following[0]
                        if winner == track:
                            gates['focal_next'] += 1
                        elif winner not in labels:
                            gates['outside_candidates'] += 1
                        elif not contrast:
                            gates['candidate_winner_without_contrast'] += 1
                        else:
                            gates['scored'] += 1
                            scored.append(dict(key=key, block=int(key[1:]) // 10, index=index,
                                               target=target, t=t, labels=labels, x=vectors,
                                               y=labels.index(winner), lead=start-t))
            if previous is not None and current is not None and previous != current:
                transitions[previous, current] += 1
            for _, label, _, _ in group:
                histories[label].append(t)
            previous = current
    return scored


def fit(cases, columns):
    counts = Counter(case['key'] for case in cases)
    design = [np.array(case['x'])[:, :columns] for case in cases]
    target = [case['y'] for case in cases]
    weights = [len(cases) / (len(counts) * counts[case['key']]) for case in cases]

    def objective(beta):
        loss = .5 * (beta @ beta)
        gradient = beta.copy()
        for matrix, winner, weight in zip(design, target, weights):
            utility = matrix @ beta
            normalizer = logsumexp(utility)
            loss += weight * (normalizer - utility[winner])
            gradient += weight * (np.exp(utility-normalizer) @ matrix - matrix[winner])
        return loss, gradient

    result = minimize(objective, np.zeros(columns), method='BFGS', jac=True,
                      options={'gtol': 1e-9})
    if np.max(np.abs(result.jac)) > 1e-6:
        raise RuntimeError(f'Optimizer did not converge: {result.message}')
    return result.x


def losses(scores, target):
    maximum = max(scores)
    winners = np.flatnonzero(scores == maximum)
    return float(logsumexp(scores) - scores[target]), None if len(winners) != 1 else bool(winners[0] == target)


def evaluate(cases):
    blocks = sorted({case['block'] for case in cases})
    result = []
    coefficients = {}
    if len(blocks) < 2:
        return result, coefficients
    for block in blocks:
        training = [case for case in cases if case['block'] != block]
        baseline = fit(training, 6)
        extended = fit(training, 7)
        coefficients[block] = float(extended[-1])
        for case in cases:
            if case['block'] != block:
                continue
            matrix = np.array(case['x'])
            actual = matrix @ extended
            computed = [losses(scores, case['y']) for scores in
                        (matrix[:, :6] @ baseline, actual,
                         actual - 2 * matrix[:, -1] * extended[-1])]
            result.append({**case, 'loss': [row[0] for row in computed],
                           'correct': [row[1] for row in computed]})
    return result, coefficients


def mean_losses(cases):
    per_file = defaultdict(list)
    for case in cases:
        per_file[case['key']].append(case['loss'])
    return [mean(mean(row[column] for row in rows) for rows in per_file.values())
            for column in range(3)]


def summarize(cases, coefficients):
    files = defaultdict(list)
    for case in cases:
        files[case['key']].append(case)
    file_means = {key: mean_losses(rows) for key, rows in files.items()}
    block_keys = {block: [key for key in files if int(key[1:])//10 == block] for block in sorted(coefficients)}
    file_gains = {key: loss[0]-loss[1] for key, loss in file_means.items()}
    largest = min(files, key=lambda key: (-len(files[key]), key))
    gains = list(file_gains.values())
    generator = random.Random(131371)
    interval = np.quantile([mean(file_gains[key] for block in generator.choices(list(block_keys), k=len(block_keys))
                                 for key in block_keys[block]) for _ in range(10_000)], [.025, .975])
    baseline, extended, reversed_loss = mean_losses(cases)
    without_largest = mean(gain for key, gain in file_gains.items() if key != largest)
    positive = sum(gain > 0 for gain in gains)
    positive_slopes = sum(value > 0 for value in coefficients.values())
    adequate = len(cases) >= 60 and len(files) >= 10 and len(coefficients) >= 5
    passed = (baseline-extended >= .02 and extended < reversed_loss and positive * 2 > len(files)
              and positive_slopes * 3 >= 2*len(coefficients) and without_largest > 0)
    margin = [case for case in cases if case['lead'] > 100_000]
    return dict(cases=len(cases), files=len(files), blocks=len(coefficients),
                file_loss=[baseline, extended, reversed_loss], gain=baseline-extended,
                positive_files=positive, slopes=coefficients, interval=interval.tolist(),
                largest_n=len(files[largest]), omit_largest_gain=without_largest,
                omit_block_gain={block: mean(file_gains[key] for key in files if key not in keys)
                                 for block, keys in block_keys.items()},
                margin_cases=len(margin), margin_loss=mean_losses(margin) if margin else None,
                outcomes=[{label: sum(case['correct'][column] is expected for case in cases)
                           for label, expected in [('correct', True), ('wrong', False), ('tie', None)]}
                          for column in range(3)],
                block_summary={block: {'files': len(keys), 'cases': sum(len(files[key]) for key in keys),
                                       'gain': mean(file_gains[key] for key in keys)}
                               for block, keys in block_keys.items()},
                verdict='inconclusive' if not adequate else 'passes' if passed else 'fails')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_dir', type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--details', type=Path, help='Save private per-choice values outside the checkout.')
    output.add_argument('--audit-json', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    recordings, gates = load(args.input_dir)
    cases, coefficients = evaluate(choices(recordings, gates))
    summary = summarize(cases, coefficients) if cases else {'verdict': 'inconclusive'}
    result = {'gates': dict(gates), **summary}
    if args.audit_json:
        result['details'] = cases
    if args.details:
        file_errors = defaultdict(lambda: [[0, 0] for _ in range(3)])
        for case in cases:
            for counts, correct in zip(file_errors[case['key']], case['correct']):
                counts[0] += correct is False
                counts[1] += correct is None
        details = {'file_wrong_and_tied': dict(file_errors), 'cases': cases}
        args.details.write_bytes((json.dumps(details, indent=2) + '\n').encode('utf-8'))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
