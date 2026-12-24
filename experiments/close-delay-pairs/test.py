"""Relative path ordering in disjoint close pairs. Python 3.10+."""
import csv
import hashlib
import statistics as st
import sys
from pathlib import Path

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == '5096d1f1d64751c4dd18790931bc7a51c66b7ebc4cf42e0e3725a560ed0e6831'
with path.open() as f:
    rows = [r for r in csv.DictReader(f) if r['shift'] == '0']


def sign(x):
    return int(x > 0) - int(x < 0)


def direction(early, feature):
    med = [st.median(float(x[feature]) for x in early if x['group'] == g) for g in '01']
    return sign(med[1] - med[0])


def score(day):
    early = [r for r in rows if r['day'] == day and int(r['early'])]
    late = {int(r['sample']): r for r in rows if r['day'] == day and not int(r['early'])}
    edges = sorted((b-a, a, b) for a in late for b in late
                   if 0 < b-a <= 4000 and late[a]['group'] != late[b]['group'])
    used, hits = set(), []
    for gap, a, b in edges:
        if a in used or b in used:
            continue
        used.update((a, b))
        lo, hi = sorted((late[a], late[b]), key=lambda x: x['group'])
        record = []
        for key in ['lag34', 'log_rms3']:
            sep = float(hi[key]) - float(lo[key])
            d = direction(early, key)
            record.append((1 + sign(sep)*d)/2)
            if key == 'lag34':
                record.extend((1+sign(sep*d + e*abs(d)))/2 for e in (-2, 2))
        hits.append(record)
    print(day, len(early), len(late), len(hits), len(late)-len(used),
          'credits', *[sum(z) for z in zip(*hits)])
    if hits:
        return [st.mean(z) for z in zip(*hits)]


print('day early late pairs unused credits: delay low high level')
data = {d: s for d in sorted(set(r['day'] for r in rows)) if (s := score(d))}
for drop in ['none', *data, '202007']:
    subset = [s for d, s in data.items() if not d.startswith(drop)]
    print('omit', drop, len(subset), *(round(st.mean(z), 5) for z in zip(*subset)))
