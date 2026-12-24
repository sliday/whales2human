"""T-2092. Use only the two published California detection tables."""
import argparse
import csv
import hashlib
import json
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
HZ = 100_000


def checked(suffix, digest):
    path = ROOT / ("california-rate-coupling-" + suffix)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected input version: {path.name}")
    return raw.decode().splitlines()


def window(track, start):
    return track[bisect_left(track, start * HZ):bisect_left(track, (start + 6) * HZ)]


def even(times):
    gaps = [b - a for a, b in zip(times, times[1:])]
    for i in range(len(gaps) - 2):
        low, mid, high = sorted(gaps[i:i + 3])
        if low >= 35000 and high <= 130000 and 4 * mid <= 5 * low and 5 * high <= 6 * mid:
            return True
    return False


@dataclass(frozen=True)
class Case:
    date: str
    drift: int
    file: str
    b: int
    t: int
    a: int
    features: tuple
    cue: bool
    target: bool
    later: bool


def history(a, b, noise, t):
    early, late = t - 12, t - 6
    ae, al = window(a, early), window(a, late)
    be, bl = window(b, early), window(b, late)
    if len(be) + len(bl) < 2:
        return 'inactive B'
    if len(al) < 4:
        return 'too few A'
    slope = median(noise[late:t]) - median(noise[early:late])
    x = (len(ae), len(al), len(be), len(bl), 4 * even(ae),
         4 * even(be), 4 * even(bl), slope)
    return x, even(al)


def cases():
    files = csv.DictReader(checked('files.tsv',
        '51cac0dc1eca96630f1591bfdef06734afa3d212b8edb18cfad83a09ea093a9c'), delimiter='\t')
    inventory = {r['file']: r for r in files}
    counts = defaultdict(Counter)
    for row in inventory.values():
        tally = counts[row['survey']]
        tally['files'] += 1
        tally['without pairs'] += int(row['ordered_pairs']) == 0
    pairs = checked('pairs.jsonl',
        '40291ddf2435fb0deb6cd982533eb6c6e04b085472b2b05023b17beb770ad8ad')
    chosen = {}
    for r in map(json.loads, pairs):
        name = r['file']
        assert inventory[name]['date'] == r['date']
        tally = counts[r['survey']]
        tally['ordered pairs'] += 1
        a, b = map(int, r['pair_id'].split('->'))
        ta, tb = ([round(v * HZ) for v in r[k]] for k in ('tA', 'tB'))
        noise = [round(v * 1000) for v in r['noise_db']]
        assert ta == sorted(ta) and tb == sorted(tb)
        for t in range(12, int(r['dur_s'] - 13) + 1, 2):
            tally['candidates'] += 1
            h = history(ta, tb, noise, t)
            if isinstance(h, str):
                tally[h] += 1
                continue
            assert h == history(ta[:bisect_left(ta, t * HZ)],
                                tb[:bisect_left(tb, t * HZ)], noise[:t], t)
            x, cue = h
            key = name, b, t
            if key in chosen:
                tally['extra partners'] += 1
                old = chosen[key]
                if (x[1], -a) <= (old.features[1], -old.a):
                    continue
            chosen[key] = Case(r['date'], r['drift'], name, b, t, a, x, cue,
                               even(window(tb, t + 1)), even(window(tb, t + 3)))
    for survey, tally in counts.items():
        print(survey, dict(tally))
    return [chosen[k] for k in sorted(chosen)]


def forecast(train, row):
    # Half millidecibels are exact. Keep ties in file, B, t order.
    def distance(other):
        diffs = [abs(a - b) for a, b in zip(row.features, other.features)]
        return 1000 * sum(diffs[:-1]) + diffs[-1]

    nearest = sorted(train, key=distance)[:50]
    return mean(c.target for c in nearest)


def losses(rows, predictions, later=False):
    return tuple(mean((predictions[r][i] - (r.later if later else r.target)) ** 2
                      for r in rows) for i in range(3))


def summarize(rows, predictions, later=False, detail=False):
    groups = defaultdict(list)
    for r in rows:
        groups[r.date].append(r)
    scores = []
    for date, group in sorted(groups.items()):
        score = losses(group, predictions, later)
        scores.append(score)
        if detail:
            print(date, group[0].drift, len(group), sum(r.cue for r in group),
                  sum(r.target for r in group), *(f'{v:.7f}' for v in score))
    if scores:
        totals = list(map(mean, zip(*scores)))
        print(len(rows), 'rows', len(scores), 'dates',
              *(f'{v:.7f}' for v in totals),
              'gains', *(f'{v - totals[1]:.7f}' for v in totals[::2]))


def run(output):
    rows = cases()
    train = [r for r in rows if r.date.startswith('2016')]
    test = [r for r in rows if r.date.startswith('2018')]
    assert len(train) + len(test) == len(rows)
    for label, group in [('fit', train), ('test', test)]:
        print(label, len(group), 'files', len({r.file for r in group}),
              'B tracks', len({(r.file, r.b) for r in group}),
              'cue/target', Counter((int(r.cue), int(r.target)) for r in group))
    print('fit dates', Counter(r.date for r in train))
    blocks = defaultdict(list)
    for r in test:
        blocks[r.file, r.b, r.features[1]].append(r)
    shifted = {r: block[i - 1].cue for block in blocks.values() for i, r in enumerate(block)}
    print('changed', sum(r.cue != shifted[r] for r in test))
    def predict(donors):
        predictions = {}
        for r in test:
            p = forecast(donors, r)
            predictions[r] = p, min(1, p + .05 * r.cue), min(1, p + .05 * shifted[r])
        return predictions

    pred = predict(train)
    print('cued mean baseline', mean(pred[r][0] for r in test if r.cue))
    print('cued and B already even', sum(r.cue and bool(r.features[6]) for r in test))
    print('guard changes', sum(r.later != r.target for r in test))
    print('date drift n cue target history even shifted')
    summarize(test, pred, detail=True)
    for drift in sorted({r.drift for r in test}):
        print('without', drift, end=' ')
        summarize([r for r in test if r.drift != drift], pred)
    print('B not already even', end=' ')
    summarize([r for r in test if not r.features[6]], pred)
    print('3 s guard', end=' ')
    summarize(test, pred, later=True)
    # Post hoc test of dependence on the busiest training date.
    day = Counter(r.date for r in train).most_common(1)[0][0]
    smaller = [r for r in train if r.date != day]
    refit = predict(smaller)
    print('without training date', day, end=' ')
    summarize(test, refit)
    if output:
        writer = csv.writer(sys.stdout)
        writer.writerow('date file b t a count prior cue shifted target later history even control'.split())
        for r in test:
            writer.writerow([r.date, r.file, r.b, r.t, r.a, r.features[1], int(bool(r.features[6])),
                             int(r.cue), int(shifted[r]), int(r.target), int(r.later), *pred[r]])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', action='store_true', help='append every test decision as CSV')
    run(parser.parse_args().cases)
