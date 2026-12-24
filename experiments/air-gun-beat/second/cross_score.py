#!/usr/bin/env python3
"""Score the full archive's supplied picks with the frozen independent hourly stages."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

import second

FROZEN = 'f188a0a9b265efa1f5f115c103f321193267b5d812e3bbe0ac8af4d42157fa43'


def convert(row):
    shots = (row['clear'] >= .65 and row['least'] >= .40 and row['rise'] >= 3 and len(row['shots']) >= 4)
    whale = bool(row.get('tc')) and row['deep'] >= 8
    item = dict(file=row['file'], station=int(row['station'].removeprefix('stn')), day=row['day'].replace('-', ''),
                shots=shots, whale=whale, shot_interval=row['period'], shot_times=row['shots'],
                shot_status='present' if shots else 'absent' if row['clear'] < .60 else 'uncertain',
                loudness_db=row['loud'] - row['quiet'], click_times=row.get('tc', []), click_heights=row.get('q', []))
    # Corrected: leakage excludes only recordings with shots; the first run is kept.
    if shots and row['leak'] > .5:
        item['excluded'] = 'click-band leakage'
    return item


def full_input(source):
    with gzip.open(source, 'rt') as f:
        full = [convert(json.loads(line)) for line in f]
    names = {row['file'] for row in full}
    with gzip.open('opened-before.txt.gz', 'rt') as f:
        blocked = set(f.read().splitlines())
    if len(full) != 75537 or len(names) != 75537 or names & blocked or len(blocked) != 4218:
        raise ValueError('Full-sample file list is incomplete, duplicated or contains excluded files')
    counts = second.counts(full)
    whales = [row for row in full if 'excluded' not in row and row['whale']]
    return whales, counts


def hourly_stages():
    expected = {name for name, _, _ in second.manifest('test')}
    stages = []
    with Path('records.jsonl').open() as f:
        for line in f:
            row = json.loads(line)
            expected.remove(row['file'])
            if row['shots'] and 'excluded' not in row and not row['whale'] and 'contrast_db' not in row:
                if not Path(row['stage']).is_file():
                    raise FileNotFoundError(row['stage'])
                stages.append(row)
    if expected:
        raise ValueError('Incomplete independent hourly sample')
    return stages


def report(result):
    counts = result['counts']
    lines = [f"Full-sample cross-count: {counts['recordings']:,} files, {counts['with_shots']:,} eligible with shots, "
             f"{counts['with_whale']:,} whales, {counts['with_both']:,} both on {result['exposed_station_days']} station-days.",
             'Supplied trains and shots; independent hourly stages and click search for deaf controls.']
    controls = result['comparisons']
    lines.append(f"{controls['injections']} injections; {controls['deaf']} deaf recovered; "
                 f"{controls['planted_delay']} delay and {controls['planted_pause']} pause plants; {controls['other']} matched anchors.")
    def fmt(x):
        return 'unavailable' if x is None else f'{x:.6g}'
    for metric, score in result['scores'].items():
        means = ', '.join(f"{k} {fmt(g['mean'])}" for k, g in score['groups'].items())
        lines.append(f"{metric.capitalize()}: {means}.")
        for key in ('heard_minus_deaf', 'heard_minus_other', 'planted_minus_heard', 'added_minus_real'):
            sample = score[key]
            lines.append(f"  {key}: {fmt(sample['difference'])} ± {fmt(sample['error'])}")
        lines.append(f"  {score['positive_stations']}/{len(score['eligible_stations'])} eligible stations positive; rule: {score['rule']}.")
    lines.append(f"Verdict: {result['verdict']}.")
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Full-sample records.jsonl.gz; results go into the same directory')
    args = parser.parse_args()
    root = args.source.parent
    output, summary = root / 'result.json', root / 'output.txt'
    if output.exists() or summary.exists():
        raise FileExistsError('Refusing to overwrite an existing cross-score')
    if hashlib.sha256(Path(second.__file__).read_bytes()).hexdigest() != FROZEN:
        raise ValueError('Independent scorer has changed')
    whales, counts = full_input(args.source)
    stages = hourly_stages()
    second.WORKERS = 4
    result = second.build_scores(whales + stages)
    result.update(counts=counts, sha256=FROZEN, cross_score_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  source_sha256=hashlib.sha256(args.source.read_bytes()).hexdigest(),
                  source='Full-sample shots and trains, independent hourly stages and recovery')
    text = report(result)
    tmp = root / 'result.tmp'
    tmp.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    tmp.replace(output)
    summary.write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
