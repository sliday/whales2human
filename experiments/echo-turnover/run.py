"""Replay the frozen native prey-echo turnover comparison."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import mean, median

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[variable] = '1'

import numpy as np
from scipy.io import loadmat


@dataclass(frozen=True)
class Knot:
    click: int
    delay: float

    @property
    def metres(self):
        return 750 * self.delay


@dataclass
class Dive:
    number: int
    times: np.ndarray
    regular: set
    traces: list

    def usable(self, knot):
        return (
            np.isfinite(knot.delay)
            and knot.delay > 0
            and knot.click + 1 < len(self.times)
            and self.times[knot.click] + knot.delay < self.times[knot.click + 1]
        )


def recordings(directory):
    manifest_dir = Path(__file__).resolve().parents[1]
    manifest = {}
    for name in ('echo-clock.sha256', 'echo-audit.sha256'):
        for row in (manifest_dir / name).read_text(encoding='utf-8').splitlines():
            digest, filename = row.split()
            manifest[filename] = digest
    for stem in ('echo', 'dive', 'data'):
        path = directory / f'sw17_196a_{stem}.mat'
        if sha256(path.read_bytes()).hexdigest() != manifest[path.name]:
            raise ValueError(f'Unrecognized input version: {path.name}')
    echo = loadmat(directory / 'sw17_196a_echo.mat', simplify_cells=True)['echo']
    whale = loadmat(directory / 'sw17_196a_data.mat', simplify_cells=True)['whale']
    if len(echo) != 27 or len(whale) != 27:
        raise ValueError('Expected 27 aligned dives')
    for d, (e, w) in enumerate(zip(echo, whale), 1):
        times = e['CLclean']
        if not (e['dive_no'] == w['dive_no'] == d
                and np.isfinite(times).all() and np.all(np.diff(times) > 0)
                and np.array_equal(times, w['CLclean'])):
            raise ValueError(f'CLclean mismatch in dive {d}')
        raw = e['prey']
        traces = []
        if np.isscalar(raw):
            if not np.isnan(raw):
                raise ValueError(f'Unexpected prey field in dive {d}')
        else:
            for track in raw:
                clicks = times.searchsorted(track[:, 0])
                if (np.any(clicks >= len(times)) or np.any(np.diff(clicks) <= 0)
                        or not np.array_equal(times[clicks], track[:, 0])):
                    raise ValueError(f'Non-native knot in dive {d}')
                traces.append([Knot(int(i), float(v)) for i, v in zip(clicks, track[:, 1])])
        yield Dive(d, times, set(np.atleast_1d(w['CLreg'])), traces)


def score_dive(dive):
    counts = Counter()
    notes = []
    times = dive.times
    marks = defaultdict(dict)
    for track_id, track in enumerate(dive.traces):
        for k, knot in enumerate(track):
            marks[knot.click][track_id] = k
    doublets = sorted(i for i, labels in marks.items() if len(labels) == 2)
    counts['dives'] = 1
    counts['dives_without_traces'] = int(not dive.traces)
    counts['doublets'] = len(doublets)
    counts['previous_doublet'] = max(0, len(doublets) - 1)
    donors = []
    for i in doublets:
        for track_id, position in marks[i].items():
            track = dive.traces[track_id]
            if position == 0 and len(track) >= 2:
                start, follow = track[:2]
                dt = times[follow.click] - times[i]
                if (0.15 <= dt <= 3 and times[i] in dive.regular
                        and times[follow.click] in dive.regular
                        and dive.usable(start) and dive.usable(follow)):
                    donors.append((float(times[i]), track_id, (follow.metres - start.metres) / dt))
    candidates = []
    for i, j in zip(doublets, doublets[1:]):
        first, second = marks[i], marks[j]
        shared = first.keys() & second.keys()
        if len(shared) != 1:
            counts['shared_id'] += 1
            continue
        b, = shared
        a, = first.keys() - shared
        c, = second.keys() - shared
        old, survivor, new = (dive.traces[key] for key in (a, b, c))
        locator = (dive.number, i, j, a, b, c)
        if (first[a] != len(old) - 1 or second[c] != 0
                or len(old) < 2 or len(new) < 2):
            reason = 'end_start_or_flank'
        else:
            left, old_at_start = old[-2:]
            new_at_end, right = new[:2]
            b_start, b_end = survivor[first[b]], survivor[second[b]]
            before, middle, after = np.diff(times[[left.click, i, j, right.click]])
            reason = None
            if not (0.15 <= before <= 3 and 0.15 <= middle <= 1.5 and 0.15 <= after <= 3):
                reason = 'gaps'
            elif not all(times[k] in dive.regular for k in (left.click, i, j, right.click)):
                reason = 'nonregular'
            elif not all(dive.usable(k) for k in (left, old_at_start, b_start, b_end, new_at_end, right)):
                reason = 'arrival'
            elif min(abs(old_at_start.metres - b_start.metres), abs(new_at_end.metres - b_end.metres)) < 1:
                reason = 'separation'
            else:
                decoys = sorted(
                    (abs(t - times[j]), t, key, slope) for t, key, slope in donors
                    if key not in (a, b, c) and 5 <= abs(t - times[j]) <= 120
                )[:8]
                if len(decoys) < 4:
                    reason = 'donors'
        if reason:
            counts[reason] += 1
            notes.append((locator, reason))
            continue
        a0, b0, b1, c1 = (p.metres for p in (old_at_start, b_start, b_end, new_at_end))
        forward = a0 + middle * (a0 - left.metres) / before
        backward = c1 - middle * (right.metres - c1) / after
        real = (abs(forward - c1) + abs(backward - a0)) / 2
        swap = (abs(forward - b1) + abs(backward - b0)) / 2
        null = median((abs(forward - c1) + abs(c1 - middle * row[3] - a0)) / 2 for row in decoys)
        rank_cross = (a0 < b0) != (c1 < b1)
        speed = max(abs(c1 - a0), abs(b1 - b0)) / middle
        record = dict(locator=locator, flanks=(left.click, right.click),
                      donors=[row[2] for row in decoys],
                      real=float(real), swap=float(swap), decoy=float(null),
                      rank_cross=rank_cross, nearer_changed=rank_cross or a0 < b0,
                      speed=float(speed))
        candidates.append(((right.click, left.click, i, j, a), record))
    retained = []
    last_end = -1
    for (end, start, *_), record in sorted(candidates):
        if start <= last_end:
            counts['overlap'] += 1
            notes.append((record['locator'], 'overlap'))
        else:
            retained.append(record)
            last_end = end
    counts['retained'] = len(retained)
    return counts, retained, notes


def summary(rows):
    by_dive = defaultdict(list)
    for row in rows:
        by_dive[row['locator'][0]].append(row)
    dive_rows = []
    for dive, group in sorted(by_dive.items()):
        real = mean(x['real'] for x in group)
        decoy = mean(x['decoy'] for x in group)
        dive_rows.append((dive, len(group), real, decoy, decoy - real))
    gains = np.array([row[-1] for row in dive_rows])
    ci = None
    omissions = []
    if len(gains):
        rng = np.random.default_rng(624)
        samples = rng.choice(gains, size=(10_000, len(gains))).mean(axis=1)
        ci = np.quantile(samples, [0.025, 0.975]).tolist()
        if len(gains) > 1:
            omissions = [(row[0], float(np.delete(gains, i).mean())) for i, row in enumerate(dive_rows)]
    primary_ok = len(rows) >= 20 and len(gains) >= 6
    cross = [x for x in rows if x['rank_cross']]
    cross_dives = {x['locator'][0] for x in cross}
    return dict(
        dives=dive_rows, count=len(rows),
        equal_real=mean(x[2] for x in dive_rows) if dive_rows else None,
        equal_decoy=mean(x[3] for x in dive_rows) if dive_rows else None,
        equal_gain=float(gains.mean()) if len(gains) else None,
        pooled_real=mean(x['real'] for x in rows) if rows else None,
        pooled_decoy=mean(x['decoy'] for x in rows) if rows else None,
        bootstrap95=ci, omit=omissions, primary_support=primary_ok,
        primary_pass=bool(primary_ok and gains.mean() >= .5 and ci[0] > 0
                          and min(v for _, v in omissions) > 0),
        nearer_changed=sum(x['nearer_changed'] for x in rows),
        rank_cross=len(cross), rank_cross_dives=len(cross_dives),
        rank_support=len(cross) >= 8 and len(cross_dives) >= 4,
        rank_real=mean(x['real'] for x in cross) if cross else None,
        rank_swap=mean(x['swap'] for x in cross) if cross else None,
        rank_equal_real=mean(mean(x['real'] for x in cross if x['locator'][0] == d)
                             for d in sorted(cross_dives)) if cross else None,
        rank_equal_swap=mean(mean(x['swap'] for x in cross if x['locator'][0] == d)
                             for d in sorted(cross_dives)) if cross else None,
        rank_witnesses={v: sum(x['real'] <= 3 and x['swap'] - x['real'] > 1 and x['speed'] <= v
                              for x in cross) for v in (8, 12, 16)},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_dir', type=Path)
    parser.add_argument('--rows', action='store_true', help='print local-use knot locators and scores')
    args = parser.parse_args()
    counts = Counter()
    rows = []
    notes = []
    for dive in recordings(args.input_dir):
        covered, retained, excluded = score_dive(dive)
        counts.update(covered)
        rows.extend(retained)
        notes.extend(excluded)
    result = dict(counts=dict(counts), **summary(rows))
    if args.rows:
        result.update(rows=rows, excluded=notes)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
