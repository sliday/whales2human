"""Offline same-day controls on the identical oracle-eligible targets."""
import io
import sys
from contextlib import redirect_stdout
from itertools import combinations
from pathlib import Path
from statistics import mean

sys.path.insert(0,str(Path(__file__).resolve().parent))
with redirect_stdout(io.StringIO()):
    from id_sequence import names, tests, options, score, fmt, sums


def nearest(q, others, pool):
    def distance(r):
        return sum((float(q[k])-float(r[k]))**2 for k in pool), int(r['clip'])
    a = min(others, key=distance)
    return a, min((r for r in others if r['part']!=a['part']), key=distance)


def evaluate(q, method):
    y = q['label']
    others = [r for r in tests if r['date']==q['date'] and r['channel']==q['channel']
              and r['part']!=q['part']]
    if method=='day':
        choices = [(a,b) for a,b in combinations(others,2) if a['part']!=b['part']]
    elif method=='nearest':
        choices = [nearest(q,others,names)]
    else:
        choices = options(q,'oracle3')
    results = [mean(col) for col in zip(*(score(q,g) for g in choices))]
    if method=='nearest' and y in names:
        reduced = nearest(q,others,[k for k in names if k!=y])
        results[-1] = score(q,reduced)[-1]
    return results+[mean(all(r['label']==y for r in g) for g in choices)]


print('Same columns as id-sequence.txt plus both labels match')
for method in ('day','nearest','oracle'):
    for group in ('known','absent0','absent1','absent2'):
        rows = [(q['date'],evaluate(q,method)) for q in tests
                if ('known' if q['label'] in names else 'absent'+q['channel'])==group
                and options(q,'oracle3')]
        print(method,group,len(rows),fmt(sums([s for _,s in rows])))
        daily = []
        for date in sorted({d for d,_ in rows}):
            values = [s for d,s in rows if d==date]
            daily.append([mean(col) for col in zip(*values)])
            print(date,len(values),fmt(daily[-1]))
        print('date mean',fmt([mean(col) for col in zip(*daily)]))
