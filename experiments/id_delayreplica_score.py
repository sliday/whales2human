"""Score frozen matches. Report panels separately."""
import csv
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import median, mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from id_delayreplica import HERE, INPUTS, load


def scores(rows, pairs, feature, saved):
    m = [median(float(r[feature]) for r in rows if r['early'] == '1' and
                int(r['group']) == g) for g in (0, 1)]
    late = {int(r['sample']): r for r in rows if r['early'] == '0'}
    seen = set()
    for p in pairs:
        distance = []
        individual = []
        for g in (0, 1):
            t = int(p['sample' + str(g)])
            r = late[t]
            if t in seen or int(r['group']) != g:
                raise ValueError(t)
            seen.add(t)
            v = float(r[feature])
            d = abs(v - m[1-g]) - abs(v - m[g])
            distance.append(d)
            credit = .5 if d == 0 else float(d > 0)
            if credit != float(r[saved]):
                raise ValueError('individual replay')
            individual.append(credit)
        delta = sum(distance)
        yield .5 if abs(delta) <= 1e-12 else float(delta > 0), mean(individual)


def tail(by_date, advantage):
    scale = math.lcm(*map(len, by_date.values()))
    steps = [int(2 * (r[0] - (r[1] if advantage else .5))) * (scale // len(rows))
             for rows in by_date.values() for r in rows]
    dist = Counter({0: 1})
    for s in steps:
        new = Counter()
        for x, n in dist.items():
            new[x+s] += n
            new[x-s] += n
        dist = new
    return sum(n for x, n in dist.items() if x >= sum(steps)) / 2**len(steps)


def summary(rows):
    return ' '.join(f'{mean(col):.5f}' for col in zip(*rows))


with (HERE / 'id-delayreplica-pairs.csv').open() as f:
    locked = list(csv.DictReader(f))

with (HERE / 'id-delayreplica-scores.csv').open('w') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow([*locked[0], 'delay', 'level', 'individual_delay', 'individual_level'])
    for panel, path in zip(INPUTS, sys.argv[1:], strict=True):
        raw = load(panel, Path(path))
        by_date = {}
        print(panel, 'pairs delay_WLT level_WLT delay level individual_delay individual_level')
        for name in sorted({p['file'] for p in locked if p['panel'] == panel}):
            pairs = [p for p in locked if p['panel'] == panel and p['file'] == name]
            rows = [r for r in raw if r['file'] == name]
            daily = []
            for p, (d, di), (v, vi) in zip(pairs, scores(rows, pairs, 'lag34', 'delay_credit'),
                                           scores(rows, pairs, 'log_rms3', 'level_credit'), strict=True):
                daily.append((d, v, di, vi))
                out.writerow([*p.values(), *daily[-1]])
            date = name.split('.')[1][:8]
            by_date[date] = daily
            print(date, len(daily), *('/'.join(str(col.count(s)) for s in (1, 0, .5))
                                     for col in list(zip(*daily))[:2]), summary(daily))
        print('exact reference delay advantage', tail(by_date, False), tail(by_date, True))
        for omit in ('none', *by_date, '202007'):
            print('omit', omit, summary([list(map(mean, zip(*daily))) for date, daily in by_date.items()
                                         if not date.startswith(omit)]))
