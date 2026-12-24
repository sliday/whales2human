"""Score pulse intervals at two receivers. Python 3.14, openpyxl 3.1.5."""
import hashlib
import io
import sys
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict
from statistics import mean

import openpyxl

SHA = {3: '194762033a68f6d60d2cb3bc5b4aced8928456b533dd0363dacc39549821579b',
       4: '977935e0c51423fb4ce4edc5130e2be0fec507826b10128288a7f71e8a12988d'}


def read(z, buoy):
    data = z.read(f'BUOY {buoy} DATA.xlsx')
    if hashlib.sha256(data).hexdigest() != SHA[buoy]:
        raise ValueError('check workbook revision')
    sheet = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=True).active
    first = 8 if buoy == 3 else 11
    by_day, counts = defaultdict(list), Counter()
    for i, row in enumerate(sheet.iter_rows(min_row=first, values_only=True), first):
        fields = row[1:5] + row[9:11] if buoy == 3 else row[8:12] + row[5:7]
        if not all(isinstance(v, (int, float)) for v in fields) or min(fields[-2:]) <= 0:
            counts['missing'] += 1
            continue
        d, h, m, s, samples, ms = fields
        if abs(samples/192 - ms) > .00001:
            counts['scale mismatch'] += 1
            continue
        by_day[int(d)].append((h*3600 + m*60 + s, ms, i))
    for day, rows in by_day.items():
        times = Counter(t for t, _, _ in rows)
        by_day[day] = sorted(r for r in rows if times[r[0]] == 1)
        counts['duplicate'] += len(rows) - len(by_day[day])
        counts['valid'] += len(by_day[day])
    print('buoy', buoy, dict(counts), 'days', sorted(by_day))
    return by_day


def match(a, b, days, delta):
    counts, result = Counter(), {}
    for d in days:
        times = [r[0] for r in b[d]]
        used, trials = set(), []
        for t, x, i in a[d]:
            t += delta
            k = bisect_left(times, t)
            if any(abs(u-t) <= .5 for u in times):
                counts['near'] += 1
            if t < 0 or t >= 86400 or k == 0 or t-times[k-1] > 3600:
                counts['no history'] += 1
            elif k == len(times) or times[k]-t > 120:
                counts['no target'] += 1
            elif times[k]-t <= 2:
                counts['guard'] += 1
            elif k in used:
                counts['reuse'] += 1
            else:
                used.add(k)
                u, y, j = b[d][k]
                _, last, prev = b[d][k-1]
                trials.append((x, y, last))
                if not delta:
                    print('day, A, B history, target, lead s, errors A and B',
                          d, i, prev, j, round(u-t, 3), round(abs(x-y), 6), round(abs(last-y), 6))
        if trials:
            result[d] = trials
    print('offset', delta, 'A exclusions + separate near count', dict(counts))
    return result


def score(records):
    errors = []
    for day, rows in sorted(records.items()):
        a, b, last = zip(*rows)
        observed = mean(abs(x-y) for x, y in zip(a, b))
        own = mean(abs(x-y) for x, y in zip(last, b))
        rotated = mean(abs(x-y) for i, x in enumerate(a)
                       for j, y in enumerate(b) if i != j) if len(a) > 1 else observed
        print(day, len(rows), 'B A rotation', own, observed, rotated)
        errors.append((own, observed, rotated))
    if errors:
        print('targets dates errors', sum(map(len, records.values())), len(errors),
              *map(mean, zip(*errors)))
        if len(errors) > 1:
            for index in (0, 2):
                gains = [r[index] - r[1] for r in errors]
                loo = [mean(gains[:i]+gains[i+1:]) for i in range(len(errors))]
                print('leave day out savings', min(loo), max(loo))


if __name__ == '__main__':
    with zipfile.ZipFile(sys.argv[1]) as archive:
        a, b = read(archive, 3), read(archive, 4)
    for days in (range(178, 185), range(185, 206)):
        for delta in (0, -2, 2):
            score(match(a, b, days, delta))
