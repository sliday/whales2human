"""Paired ordinary-click forecasts. Run with clall.txt as the only argument."""
from bisect import bisect_left as left, bisect_right as right
from collections import Counter
import csv
import hashlib
from pathlib import Path
from statistics import median, mean
import sys

SEC = 1_000_000
CLOCKS = {
    'sw18_140': {'ab': 2093460000},
    'sw19_241': {'ab': 4230110000},
    'pm13_061': {'ab': 2700000000},
    'sw03_253': {'ab': 582550000, 'ac': 2363910000, 'bc': 1781360000},
    'sw19_255': {'bc': 3092000000},
    'sw19_259': {'ab': 3804000000},
}
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


class Stream:
    def __init__(self, rows):
        rows.sort(key=lambda r: r[0])
        self.t, self.z = zip(*rows)
        self.fast = []
        self.starts = []
        n = 0
        for i in range(1, len(rows)):
            if 0 < self.t[i] - self.t[i-1] < 50000:
                n += 1
                self.fast.append(self.t[i])
                if n == 10:
                    self.starts.append(self.t[i-10])
            else:
                n = 0

    def rapid(self, lo, hi):
        return left(self.fast, lo) < right(self.fast, hi)

    def pace(self, end):
        t = self.t[left(self.t, end - 10*SEC):left(self.t, end)]
        gaps = [b-a for a, b in zip(t, t[1:]) if 250000 <= b-a <= 1500000]
        return median(gaps) if len(gaps) >= 5 else None

    def deep(self, x):
        i = left(self.t, x) - 1
        return i >= 0 and x-self.t[i] <= 2*SEC and self.z[i] >= 300


def load(path):
    tags = {k+c: [] for k in CLOCKS for pair in CLOCKS[k] for c in pair}
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA:
            raise ValueError('Wrong S429C version')
        f.seek(0)
        for line in f:
            if (b'sw18_140' in line or b'sw19_241' in line or b'pm13_061' in line
                    or b'sw03_253' in line or b'sw19_255' in line or b'sw19_259' in line):
                _, s, k, z = line.split()
                tag = k.strip(b'"').decode()
                if tag in tags:
                    tags[tag].append((round(float(s)*SEC), float(z) if z != b'NA' else float('nan')))
    return {k: Stream(v) for k, v in tags.items()}


def history(a, b, x, u):
    # x and u represent the same instant in the respective local clocks.
    if not a.deep(x) or a.pace(x) is None:
        return 'A-history'
    if not b.deep(u) or b.pace(u) is None:
        return 'B-history'
    if b.rapid(u-5*SEC, u+SEC):
        return 'B-rapid'
    return 'ok'


def score(a, b, x, u, sham=False):
    status = history(a, b, x, u)
    if status != 'ok':
        return status, None
    if sham and a.rapid(x-5*SEC, x+13*SEC):
        return 'A-rapid', None
    p, y = b.pace(u), b.pace(u+13*SEC)
    if y is None:
        return 'missing', None
    # In hundredths of microseconds, including half-microsecond medians.
    base = int(abs(100*y - 100*p))
    cue = int(abs(100*y - 98*p))
    return 'ok', (base, cue, base-cue)

def trials(data, date, pair, offset):
    i, j = pair
    for source, target, delta in [(i, j, -offset), (j, i, offset)]:
        a, b = data[date+source], data[date+target]
        last = None
        for seq, x in enumerate(a.starts, 1):
            row = dict(pair=pair, tag=date+source, run=seq, real='thin', sham='')
            if last is None or x-last >= 30*SEC:
                last = x
                u = x+delta
                row['real'], r = score(a, b, x, u)
                if r:
                    row.update(base=r[0], cue=r[1], gain=r[2])
                    row['sham'], sh = score(a, b, x-30*SEC, u-30*SEC, True)
                    if sh:
                        older = b.pace(u-10*SEC)
                        row.update(sham_gain=sh[2],
                                   stable=int(older is not None and older <= b.pace(u)),
                                   clean=int(not b.rapid(u+SEC+1, u+13*SEC)))
            yield row


def summary(date, shift, kind, rows):
    out = dict(date=date, shift=shift, subset=kind, n=len(rows))
    if rows:
        out.update(wins=sum(r['gain'] > 0 for r in rows),
                   ties=sum(r['gain'] == 0 for r in rows))
        for k in ('base', 'cue', 'gain', 'sham_gain'):
            if kind != 'all' or k != 'sham_gain':
                out[k] = round(mean(r[k] for r in rows)/100000, 5)
        if kind != 'all':
            out['contrast'] = round(mean(r['gain']-r['sham_gain'] for r in rows)/100000, 5)
    return out


def write(name, rows):
    with open(name, 'w', newline='', encoding='ascii') as f:
        writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in rows for k in r),
                                lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(path):
    data = load(path)
    ledger, results = [], []
    for date, offsets in CLOCKS.items():
        shifts = range(-60, 61) if date.startswith('pm') else [-5, -2, -1, 0, 1, 2, 5]
        for shift in shifts:
            rows = [r for pair, offset in offsets.items()
                    for r in trials(data, date, pair, offset+shift*SEC)]
            matched = [r for r in rows if r['sham'] == 'ok']
            results.append(summary(date, shift, 'paired', matched))
            if shift == 0:
                ledger.extend(rows)
                for key in ('stable', 'clean'):
                    results.append(summary(date, 0, key, [r for r in matched if r[key]]))
                results.append(summary(date, 0, 'all', [r for r in rows if r['real'] == 'ok']))
                for k in ('real', 'sham'):
                    print(date, k, Counter(r[k] for r in rows if r[k]))
    write('cases.csv', ledger)
    write('scores.csv', results)


if __name__ == '__main__':
    main(sys.argv[1])
