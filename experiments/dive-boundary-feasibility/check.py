"""Independent recount of the dive-boundary audit from the two S429C tables."""

import argparse
from array import array
from collections import Counter, defaultdict
from fractions import Fraction
from functools import reduce
import hashlib
import json
from math import isclose, isfinite
from pathlib import Path
import shlex


EXPECTED = (
    '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2',
    '4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6',
)


def verify(path, expected):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1 << 20), b''):
            digest.update(block)
    if digest.hexdigest() != expected:
        raise ValueError(f'SHA-256 mismatch for {path.name}')


def collect(path, tags):
    records = {tag: array('d') for tag in tags}
    with path.open(encoding='ascii', errors='replace') as source:
        next(source)
        for line in source:
            parts = line.split()
            if len(parts) < 4 or parts[2] not in records:
                continue
            try:
                time, depth = float(parts[1]), float(parts[3])
            except ValueError:
                continue
            if isfinite(time) and isfinite(depth):
                records[parts[2]].extend((time, depth))
    return records


def runs(raw):
    by_time = {}
    for time, depth in zip(raw[::2], raw[1::2]):
        by_time.setdefault(time, depth)
    group = []
    for point in sorted(by_time.items()):
        if group and point[0] > group[-1][0] and point[0] - group[-1][0] > 120:
            yield group
            group = []
        group.append(point)
    if group:
        yield group


def count_tag(tag, raw, exclusions):
    segments = runs(raw)
    previous = next(segments, None)
    counts = Counter()
    for index, current in enumerate(segments):
        stop, z_stop = previous[-1]
        start, z_start = current[0]
        if index == 0 and previous[0][0] < 120 and previous[0][1] > 100:
            exclusions['attachment'] += 1
        elif len(previous) < 40 or len(current) < 40:
            exclusions['short flank'] += 1
        elif not all(any(z >= 250 for _, z in segment) for segment in (previous, current)):
            exclusions['shallow flank'] += 1
        elif (tag == '"sw15_091a"' and start >= 6420
              or tag == '"sw15_078c"' and max(stop, 16100) <= min(start, 16600)):
            exclusions['clock'] += 1
        else:
            dt = start - stop
            band = 'long' if dt >= 480 else 'short'
            # The smallest reachable depth is given by the meeting of the upper
            # reach of each endpoint at speed 4 m/s, with arbitrary turn time.
            if abs(z_stop - z_start) / 4 > dt:
                verdict = 'inconsistent endpoints'
            elif min(z_stop, z_start) > 20 and (z_stop + z_start - 4 * dt) / 2 > 20:
                verdict = 'contradicted excursion'
            else:
                verdict = 'possible excursion'
            counts[band, verdict] += 1
        previous = current
    return counts


def average(items):
    values = list(items)
    return sum(values) / len(values)


def summarize(tag_counts, metadata):
    by_date = defaultdict(list)
    short_dates, contradiction_dates = set(), set()
    total = reduce(Counter.__add__, tag_counts.values(), Counter())
    for tag, counts in tag_counts.items():
        date = metadata[tag][0], tag.strip('"')[:8]
        n = sum(counts.values())
        short_bad = counts['short', 'contradicted excursion']
        long_bad = counts['long', 'contradicted excursion']
        by_date[date].append((Fraction(short_bad, n), Fraction(long_bad, n)))
        if any(band == 'short' for band, _ in counts):
            short_dates.add(date)
        if short_bad:
            contradiction_dates.add(date)
    short = average(average(pair[0] for pair in tags) for tags in by_date.values())
    long = average(average(pair[1] for pair in tags) for tags in by_date.values())
    return {
        'tags': len(tag_counts), 'dates': len(by_date),
        'short dates': len(short_dates), 'contradiction dates': len(contradiction_dates),
        'bands': {band: {outcome: total[band, outcome]
                         for outcome in ('contradicted excursion', 'inconsistent endpoints', 'possible excursion')}
                  for band in ('short', 'long')},
        'rates equal date': {'120': float(short + long), '480': float(long), 'difference': float(short)},
    }


def compare(observed, expected, key=''):
    if isinstance(observed, dict):
        for name, value in observed.items():
            compare(value, expected[name], f'{key}/{name}')
        return
    agreed = isclose(observed, expected, rel_tol=0, abs_tol=1e-12) if isinstance(observed, float) else observed == expected
    if not agreed:
        raise ValueError(f'Recount disagrees at {key}: {observed} != {expected}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clicks', type=Path)
    parser.add_argument('tags', type=Path)
    parser.add_argument('--compare', type=Path, help='Optional JSON output from the scorer')
    args = parser.parse_args()
    for path, expected in zip((args.clicks, args.tags), EXPECTED):
        verify(path, expected)
    tag_rows = args.tags.read_text(encoding='utf-8').splitlines()[1:]
    metadata = {}
    for row in tag_rows:
        _, tag, location, year, *_ = shlex.split(row)
        metadata[f'"{tag}"'] = location, int(year)
    exclusions = Counter()
    tag_counts = {}
    for tag, raw in collect(args.clicks, metadata).items():
        counts = count_tag(tag, raw, exclusions)
        if counts:
            tag_counts[tag] = counts
    without_gom = {tag: counts for tag, counts in tag_counts.items()
                   if metadata[tag][0] != 'GoM' or not 2001 <= metadata[tag][1] <= 2003}
    result = {'all regions': summarize(tag_counts, metadata),
              'without GoM 2001-2003': summarize(without_gom, metadata),
              'exclusions': dict(exclusions),
              'candidate gaps': sum(exclusions.values()) + sum(sum(counts.values()) for counts in tag_counts.values())}
    if args.compare:
        compare(result, json.loads(args.compare.read_text(encoding='utf-8-sig')))
        print('Recount agrees with the supplied scorer output.')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
