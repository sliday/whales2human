"""Compare click-gap rules using a conditional shallow-excursion bound."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from math import isfinite
from pathlib import Path
import random
from statistics import mean, median


CLICKS_SHA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
TAGS_SHA = '4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6'


@dataclass(frozen=True)
class Boundary:
    tag: str
    left_row: int
    right_row: int
    duration: float
    left_depth: float
    right_depth: float
    exclusion: str

    @property
    def band(self):
        return 'short' if self.duration < 480.0 else 'long'

    def travel(self, layer, depth_adjustment=0.0):
        return sum(max(0.0, depth - depth_adjustment - layer)
                   for depth in (self.left_depth, self.right_depth))

    def outcome(self, layer, speed, duration_adjustment=0.0, depth_adjustment=0.0):
        envelope = speed * (self.duration + duration_adjustment)
        left = self.left_depth - depth_adjustment
        right = self.right_depth - depth_adjustment
        if abs(left - right) > envelope:
            return 'inconsistent endpoints'
        if self.travel(layer, depth_adjustment) > envelope:
            return 'contradicted excursion'
        return 'possible excursion'


def read_inputs(clicks_path, tags_path):
    tag_bytes = tags_path.read_bytes()
    if hashlib.sha256(tag_bytes).hexdigest() != TAGS_SHA:
        raise ValueError('Tag list SHA-256 mismatch')
    tag_rows = csv.reader(tag_bytes.decode('utf-8').splitlines(), delimiter=' ',
                          skipinitialspace=True)
    header = next(tag_rows)
    tags = {}
    for row in tag_rows:
        fields = dict(zip(header, row[1:]))
        tags[fields['tag']] = (fields['location'], int(fields['year']))

    digest = hashlib.sha256()
    columns = {}
    counts = Counter()
    with clicks_path.open('rb') as source:
        digest.update(source.readline())
        for row_number, line in enumerate(source, 2):
            digest.update(line)
            row = line.split()
            if len(row) < 4:
                counts['malformed'] += 1
                continue
            tag = row[2].strip(b'"').decode('ascii', errors='replace')
            if tag not in tags:
                counts['unlisted'] += 1
                continue
            try:
                elapsed, depth = float(row[1]), float(row[3])
            except ValueError:
                counts['unparseable'] += 1
                continue
            if not (isfinite(elapsed) and isfinite(depth)):
                counts['nonfinite'] += 1
                continue
            if tag not in columns:
                columns[tag] = (array('d'), array('d'), array('I'))
            times, depths, row_numbers = columns[tag]
            times.append(elapsed)
            depths.append(depth)
            row_numbers.append(row_number)
            counts['finite listed'] += 1
    if digest.hexdigest() != CLICKS_SHA:
        raise ValueError('Click table SHA-256 mismatch')
    counts['listed tags without finite rows'] = len(tags.keys() - columns.keys())
    return tags, columns, counts


def boundaries(tag, columns, counts):
    times, depths, row_numbers = columns
    points = []
    for i in sorted(range(len(times)), key=times.__getitem__):
        if points and points[-1][0] == times[i]:
            counts['duplicate timestamp'] += 1
            continue
        points.append((times[i], depths[i], row_numbers[i]))

    cuts = [0]
    cuts.extend(i for i in range(1, len(points)) if points[i][0] - points[i - 1][0] > 120.0)
    cuts.append(len(points))
    segment_depths = [max((point[1] for point in points[start:end]), default=float('-inf'))
                      for start, end in zip(cuts, cuts[1:])]
    for i in range(1, len(cuts) - 1):
        start, cut, end = cuts[i - 1:i + 2]
        left_t, left_z, left_row = points[cut - 1]
        right_t, right_z, right_row = points[cut]
        exclusion = ''
        if i == 1 and points[0][0] < 120.0 and points[0][1] > 100.0:
            exclusion = 'attachment'
        elif min(cut - start, end - cut) < 40:
            exclusion = 'short flank'
        elif min(segment_depths[i - 1:i + 1]) < 250.0:
            exclusion = 'shallow flank'
        elif (tag == 'sw15_091a' and right_t >= 6420.0
              or tag == 'sw15_078c' and left_t <= 16600.0 and right_t >= 16100.0):
            exclusion = 'clock'
        yield Boundary(tag, left_row, right_row, right_t - left_t, left_z, right_z, exclusion)


def tabulate(cases, layer=20.0, speed=4.0, duration_adjustment=0.0, depth_adjustment=0.0):
    outcomes = ('contradicted excursion', 'possible excursion', 'inconsistent endpoints')
    counts = {band: dict.fromkeys(outcomes, 0) for band in ('short', 'long')}
    for case in cases:
        outcome = case.outcome(layer, speed, duration_adjustment, depth_adjustment)
        counts[case.band][outcome] += 1
    return counts


def readout(cases, tags, layer=20.0, speed=4.0, duration_adjustment=0.0, depth_adjustment=0.0):
    bound = (layer, speed, duration_adjustment, depth_adjustment)
    counts = tabulate(cases, *bound)
    by_tag = defaultdict(list)
    for case in cases:
        by_tag[case.tag].append(case)
    by_date = defaultdict(list)
    short_dates = set()
    contradiction_dates = set()
    for tag, tag_cases in by_tag.items():
        date = (tags[tag][0], tag[:8])
        tally = tabulate(tag_cases, *bound)
        short = tally['short']['contradicted excursion']
        long = tally['long']['contradicted excursion']
        by_date[date].append((short / len(tag_cases), long / len(tag_cases)))
        if any(case.band == 'short' for case in tag_cases):
            short_dates.add(date)
        if short:
            contradiction_dates.add(date)

    dates = sorted(by_date)
    date_rates = {date: tuple(map(mean, zip(*by_date[date]))) for date in dates}
    short, long = (mean(column) for column in zip(*date_rates.values()))
    date_diff = {date: row[0] for date, row in date_rates.items()}
    largest = min(dates, key=lambda date: (-date_diff[date], date))
    leave_one_date = [mean(date_diff[d] for d in dates if d != date) for date in dates] if len(dates) > 1 else []
    regions = sorted({key[0] for key in dates})
    leave_one_region = {region: mean(date_diff[d] for d in dates if d[0] != region)
                        for region in regions if len(regions) > 1}
    rng = random.Random(20261223)
    draws = sorted(mean(date_diff[dates[rng.randrange(len(dates))]] for _ in dates)
                   for _ in range(2000))
    short_gaps = sum(counts['short'].values())
    long_gaps = sum(counts['long'].values())
    short_bad = counts['short']['contradicted excursion']
    long_bad = counts['long']['contradicted excursion']
    if short_gaps < 30 or len(short_dates) < 6:
        verdict = 'inconclusive below support'
    elif not short_bad:
        verdict = 'no excess found'
    elif (len(contradiction_dates) >= 3 and leave_one_date[dates.index(largest)] > 0
          and all(value > 0 for value in leave_one_region.values())):
        verdict = 'distributed conditional counterexamples'
    else:
        verdict = 'inconclusive concentration'
    return {
        'bands': counts, 'dates': len(dates), 'tags': len(by_tag),
        'short dates': len(short_dates), 'contradiction dates': len(contradiction_dates),
        'rates equal date': {'120': short + long, '480': long, 'difference': short},
        'rates pooled same denominator': {'120': (short_bad + long_bad) / len(cases),
                                          '480': long_bad / len(cases)},
        'share contradicted among calls': {'120': (short_bad + long_bad) / len(cases),
                                            '480': long_bad / long_gaps if long_gaps else None},
        'bootstrap interval': [draws[49], draws[1949]],
        'leave-one-date range': [min(leave_one_date), max(leave_one_date)] if leave_one_date else None,
        'largest date contribution': date_diff[largest],
        'without largest date': leave_one_date[dates.index(largest)] if leave_one_date else None,
        'leave-one-region': leave_one_region, 'verdict': verdict,
    }


def region_counts(cases, tags):
    by_region = defaultdict(list)
    for case in cases:
        by_region[tags[case.tag][0]].append(case)
    return {region: {'tags': len({c.tag for c in subset}),
                     'dates': len({c.tag[:8] for c in subset}), 'bands': tabulate(subset)}
            for region, subset in sorted(by_region.items())}


def write_private(path, candidates):
    with path.open('w', encoding='utf-8', newline='') as output:
        writer = csv.writer(output, delimiter='\t', lineterminator='\n')
        writer.writerow(('tag', 'left source line', 'right source line', 'band', 'exclusion', 'outcome'))
        for case in candidates:
            outcome = '' if case.exclusion else case.outcome(20.0, 4.0)
            writer.writerow((case.tag, case.left_row, case.right_row, case.band, case.exclusion, outcome))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clicks', type=Path)
    parser.add_argument('tags', type=Path)
    parser.add_argument('--private-cases', type=Path, help='Optional private source-line inventory outside the checkout')
    args = parser.parse_args()
    tags, columns, rows = read_inputs(args.clicks, args.tags)
    candidates = [case for tag in sorted(columns) for case in boundaries(tag, columns[tag], rows)]
    cases = [case for case in candidates if not case.exclusion]
    if not cases:
        raise ValueError('No eligible boundaries in checked inputs')
    other_regions = [case for case in cases if tags[case.tag][0] != 'GoM'
                     or not 2001 <= tags[case.tag][1] <= 2003]
    shallow_tables = {}
    for layer in (10, 30):
        panel = readout(cases, tags, layer=layer)
        shallow_tables[f'{layer} m, 4 m/s'] = {
            'bands': panel['bands'], 'rates equal date': panel['rates equal date'],
        }
    report = {
        'input rows': dict(rows),
        'candidate gaps': len(candidates),
        'exclusions': dict(Counter(case.exclusion for case in candidates if case.exclusion)),
        'all regions': readout(cases, tags),
        'without GoM 2001-2003': readout(other_regions, tags),
        'regions': region_counts(cases, tags),
        'median required m/s': {band: median(case.travel(20.0) / case.duration
                                             for case in cases if case.band == band)
                                for band in ('short', 'long')},
        'sensitivities': {
            '20 m, 2 m/s': tabulate(cases, 20.0, 2.0),
            '20 m, 3 m/s': tabulate(cases, 20.0, 3.0),
            **shallow_tables,
            '20 m, 4 m/s, endpoint and time stress': tabulate(cases, 20.0, 4.0, 1.0, 5.0),
        },
    }
    if args.private_cases:
        write_private(args.private_cases, candidates)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
