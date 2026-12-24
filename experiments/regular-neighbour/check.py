"""Independent file-first reconstruction of T-2092. Compare all printed test cases."""
import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

SOURCE = Path(__file__).resolve().parents[1] / 'california-rate-coupling-pairs.jsonl'


def run(marks):
    for a, b, c, d in zip(marks, marks[1:], marks[2:], marks[3:]):
        gaps = b - a, c - b, d - c
        center = sorted(gaps)[1]
        if all(35000 <= g <= 130000 and 5 * abs(g - center) <= center for g in gaps):
            return 1
    return 0


def reconstruct():
    partners = defaultdict(set)
    tracks, meta = {}, {}
    for line in SOURCE.read_text().splitlines():
        r = json.loads(line, parse_float=Decimal)
        f = r['file']
        a, b = map(int, r['pair_id'].split('->'))
        partners[f, b].add(a)
        for i, field in [(a, 'tA'), (b, 'tB')]:
            values = [int(x * 100000) for x in r[field]]
            assert tracks.setdefault((f, i), values) == values
        meta[f] = r
    for f, b in sorted(partners):
        r = meta[f]
        for t in range(12, int(r['dur_s']) - 12, 2):
            def marks(i, offset):
                lo = (t + offset) * 100000
                return [x for x in tracks[f, i] if lo <= x < lo + 600000]

            be, bl = marks(b, -12), marks(b, -6)
            by_count = defaultdict(list)
            for i in partners[f, b]:
                by_count[len(marks(i, -6))].append(i)
            n = max(by_count)
            if len(be + bl) < 2 or n < 4:
                continue
            a = min(by_count[n])
            ae = marks(a, -12)
            noise = r['noise_db']
            slope = sum(sorted(noise[t-6:t])[2:4]) - sum(sorted(noise[t-12:t-6])[2:4])
            x = [len(ae), n, len(be), len(bl), 4*run(ae), 4*run(be), 4*run(bl)]
            features = [v * 2000 for v in x] + [int(slope * 1000)]
            yield (f, b, t), (r['date'], a, features, run(marks(a, -6)),
                               run(marks(b, 1)), run(marks(b, 3)), len(by_count[n]) > 1)


def recount(data, omit_ties, printed):
    train, test, blocks = [], {}, defaultdict(list)
    for key, row in data.items():
        date, a, x, cue, target, later, tied = row
        if omit_ties and tied:
            continue
        if date[:4] == '2016':
            train.append((key, x, target))
        else:
            test[key] = row
            blocks[key[:2], x[1]].append(key)
    scores = defaultdict(list)
    for key, (date, a, x, cue, target, later, _) in test.items():
        donors = sorted((sum(abs(u-v) for u, v in zip(x, y)), k, z) for k, y, z in train)
        assert len(donors) >= 50
        base = 2 * sum(z for _, _, z in donors[:50])
        block = blocks[key[:2], x[1]]
        shifted = test[block[block.index(key) - 1]][3]
        probs = base, min(100, base + 5*cue), min(100, base + 5*shifted)
        scores[date].append([(p - 100*target)**2 for p in probs])
        if not omit_ties:
            r = printed.pop(key)
            assert date == r['date']
            fields = 'a count prior cue shifted target later'.split()
            assert [int(r[k]) for k in fields] == [a, x[1]//2000, x[6]//8000, cue, shifted, target, later]
            assert all(abs(float(r[k])*100 - p) < 1e-9 for k, p in zip(('history', 'even', 'control'), probs))
    assert not printed
    print('omit ties', omit_ties, 'fit', len(train), 'test', len(test), 'dates', len(scores))
    print(*(round(mean(mean(r[i] for r in group) for group in scores.values()) / 10000, 7)
            for i in range(3)))


if __name__ == '__main__':
    lines = sys.stdin.read().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith('date,file,'))
    cases = {(r['file'], int(r['b']), int(r['t'])): r for r in csv.DictReader(lines[start:])}
    rows = dict(reconstruct())
    recount(rows, False, cases)
    recount(rows, True, {})
