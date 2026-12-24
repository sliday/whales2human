"""Compare range continuity for native and swapped prey-return associations."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TAG = 'sw17_196a'
SOURCES = {
    'data': ('whale', '8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004'),
    'dive': ('diving', '64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6'),
    'echo': ('echo', 'e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf'),
}
ENVELOPES = [(sound, speed) for sound in (1480, 1500, 1520) for speed in (8, 12, 16)]
CLASSES = ('native only', 'swap only', 'both', 'neither')
PRIMARY = '1500_12'
CLOCK_MARGIN = 0.001


def read_sources(folder):
    structs = []
    for suffix, (field, digest) in SOURCES.items():
        path = folder / f'{TAG}_{suffix}.mat'
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected SHA-256 for {path.name}')
        records = loadmat(path, variable_names=[field])[field].ravel()
        if len(records) != 27:
            raise ValueError(f'Unexpected record count in {path.name}')
        structs.append(records)
    return zip(*structs, strict=True)


def click_clock(whale, echo):
    first = whale['CLclean'].ravel()
    second = echo['CLclean'].ravel()
    times = first[np.isfinite(first)]
    if not np.array_equal(times, second[np.isfinite(second)]) or np.any(np.diff(times) <= 0):
        raise ValueError('Inconsistent cleaned clocks')
    return times


def native_knots(cells, times, counts):
    marks = defaultdict(list)
    links = defaultdict(list)
    if cells.dtype.kind != 'O':
        if cells.size and (cells.size != 1 or not np.isnan(cells.item())):
            counts['malformed field'] += 1
        return marks, links
    for trace, cell in enumerate(cells.ravel(), 1):
        if not cell.size or (cell.size == 1 and np.isnan(cell.item())):
            continue
        if cell.ndim != 2 or cell.shape[1] < 2 or cell.dtype.kind not in 'fiu':
            counts['malformed cell'] += 1
            continue
        previous = None
        for row, (emission, delay) in enumerate(cell[:, :2], 1):
            counts['native knot rows'] += 1
            index = None
            if np.isfinite(emission):
                first = np.searchsorted(times, emission - CLOCK_MARGIN, side='left')
                last = np.searchsorted(times, emission + CLOCK_MARGIN, side='right')
                if last - first == 1:
                    index = int(first)
            if index is None:
                counts['nonfinite or unmatched knots'] += 1
            else:
                marks[index].append((trace, row, float(emission), float(delay)))
                if previous is not None and previous < index:
                    links[previous, index].append(trace)
            previous = index
    return marks, links


def covered_arrival(emission, delay, t, following, start, end):
    arrival = emission + delay
    return (
        np.isfinite(delay) and delay > 0 and start <= arrival <= end
        and t + CLOCK_MARGIN < arrival < following - CLOCK_MARGIN
    )


def find_cases(number, times, regular, start, end, marks, links, counts):
    last_accepted = -1
    regular = set(regular)
    for left, right in sorted(links, key=lambda pair: (pair[1], pair[0])):
        counts['linked windows'] += 1
        gap = float(times[right] - times[left])
        if not 0.15 <= gap <= 3 or times[left] not in regular or times[right] not in regular:
            counts['gap or regular screen'] += 1
            continue
        earlier = sorted(marks[left])
        later = sorted(marks[right])
        trace_pair = [mark[0] for mark in earlier]
        if (len(earlier) != 2 or len(set(trace_pair)) != 2
                or trace_pair != [mark[0] for mark in later]
                or trace_pair != sorted(links[left, right])):
            counts['two persistent traces screen'] += 1
            continue
        counts['structural pairs'] += 1
        if any(new[2] <= old[2] for old, new in zip(earlier, later, strict=True)):
            counts['native order screen'] += 1
            continue
        if right + 1 == len(times) or not start <= times[left] <= times[right + 1] <= end:
            counts['dive window screen'] += 1
            continue
        if not all(covered_arrival(mark[2], mark[3], times[index], times[index + 1], start, end)
                   for index, pair in ((left, earlier), (right, later)) for mark in pair):
            counts['arrival screen'] += 1
            continue
        delays = np.array([[mark[3] for mark in earlier], [mark[3] for mark in later]])
        if np.min(np.abs(np.diff(delays * 750, axis=1))) <= 2:
            counts['range separation screen'] += 1
            continue
        if left <= last_accepted:
            counts['overlap screen'] += 1
            continue
        last_accepted = right
        emitted = later[0][2]
        if covered_arrival(emitted, times[right] - 0.002 - emitted,
                           times[right], times[right + 1], start, end):
            raise AssertionError('Pre-emission return passed the arrival gate')
        counts['planted early rejected'] += 1
        yield number, left + 1, right + 1, trace_pair, gap, delays


def classify(left, right, gap, speed):
    native = float(np.max(np.abs(right - left)))
    swap = float(np.max(np.abs(right[::-1] - left)))
    limit = speed * gap + 2
    return (('both' if swap <= limit else 'native only') if native <= limit
            else ('swap only' if swap <= limit else 'neither')), native / gap, swap / gap


def score(folder):
    counts = Counter()
    cases = []
    by_dive = defaultdict(Counter)
    sensitivity = defaultdict(Counter)
    crossing = Counter()
    for number, (whale, dive, echo) in enumerate(read_sources(folder), 1):
        if (whale['dive_no'].item() != number or echo['dive_no'].item() != number
                or dive['name'].item() != TAG):
            raise ValueError('Inconsistent dive identities')
        times = click_clock(whale, echo)
        start = dive['dive_start'].item()
        end = dive['dive_end'].item()
        if (not np.isfinite([start, end]).all() or end <= start or dive['depth_fs'].item() != 25
                or abs(dive['depth_data'].size - 25 * (end - start)) > 1.00001):
            counts['dive coverage rejected'] += 1
            continue
        counts['dive coverage accepted'] += 1
        marks, links = native_knots(echo['prey'], times, counts)
        for dive_num, left, right, traces, gap, delays in find_cases(
                number, times, whale['CLreg'].ravel(), start, end, marks, links, counts):
            classes = {}
            for sound, speed in ENVELOPES:
                key = f'{sound}_{speed}'
                first, second = delays * (sound / 2)
                decision, native_speed, swap_speed = classify(first, second, gap, speed)
                classes[key] = decision
                sensitivity[key][decision] += 1
                forced = np.full(2, max(first) + 16 * gap + 3)
                if classify(first, forced, gap, speed)[0] != 'neither':
                    raise AssertionError('Forced range jump passed the envelope')
                if key == PRIMARY:
                    primary_speeds = [native_speed, swap_speed]
            counts['planted jump rejected'] += 1
            by_dive[dive_num][classes[PRIMARY]] += 1
            first, second = delays
            reverses_order = bool((first[0] < first[1]) != (second[0] < second[1]))
            if reverses_order:
                crossing[classes[PRIMARY]] += 1
            cases.append({'dive': dive_num, 'emissions': [left, right], 'traces': traces,
                          'classes': classes, 'speed_m_s': primary_speeds,
                          'reverses_order': reverses_order})
    report = summarize(by_dive, sensitivity, crossing, counts)
    return report, cases


def ordered(counter):
    return {key: counter[key] for key in CLASSES}


def summarize(dives, sensitivity, crossing, exclusions):
    contrasts = []
    native = []
    for row in dives.values():
        total = row.total()
        contrasts.append((row['native only'] - row['swap only']) / total)
        native.append((row['native only'] + row['both']) / total)
    n = len(contrasts)
    gain = float(np.mean(contrasts)) if n else None
    native_fraction = float(np.mean(native)) if n else None
    if n:
        choices = np.random.default_rng(624).integers(0, n, size=(10000, n))
        boot = np.asarray(contrasts)[choices].mean(axis=1)
        interval = np.quantile(boot, [0.025, 0.975], method='linear').tolist()
    else:
        interval = []
    deletions = [(sum(contrasts) - value) / (n - 1) for value in contrasts] if n > 1 else []
    deletion_range = [min(deletions), max(deletions)] if deletions else []
    support = (sensitivity[PRIMARY].total() >= 40 and n >= 8 and native_fraction >= 0.80
               and gain >= 0.20 and interval[0] > 0 and deletion_range[0] > 0)
    return {'cases': sensitivity[PRIMARY].total(), 'dives': n,
            'by_dive': {str(dive): ordered(counts) for dive, counts in dives.items()},
            'sensitivity': {key: ordered(sensitivity[key]) for key in
                            (f'{sound}_{speed}' for sound, speed in ENVELOPES)},
            'native_reverses_rank': ordered(crossing), 'screening': dict(exclusions),
            'mean_native_pass': native_fraction, 'mean_native_minus_swap': gain,
            'bootstrap_95': interval, 'deletion_range': deletion_range,
            'decision': 'supports discrimination under the envelope' if support else 'unresolved'}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('input_dir', type=Path)
    parser.add_argument('--cases', type=Path, help='Optional private case output')
    args = parser.parse_args()
    summary, cases = score(args.input_dir)
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
