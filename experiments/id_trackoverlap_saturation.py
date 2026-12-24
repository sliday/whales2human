"""Post hoc T-2239. Exact conditional limits on rotation excess."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import csv

here = Path(__file__).parent


def read(key):
    with (here/f'id-trackoverlap-{key}.csv').open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-trackoverlap-saturation-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:float(v) if isinstance(v,F) else v for k,v in row.items()})


def contrast(n,a,b,c):
    return F(2*(n*c-a*b),n*(n-1))


@lru_cache(None)
def verify(n,a,b):
    # With all rotations included the baseline is invariant to row
    # order. For exhaustive validation enumerate both binary sequences.
    masks = lambda k:[sum(1<<j for j in bits) for bits in combinations(range(n),k)]
    left,right = masks(a),masks(b)
    scores = set()
    for x in left:
        rotations = [((x<<s)|(x>>(n-s)))&((1<<n)-1) for s in range(n)]
        for y in right:
            diff = [(z^y).bit_count() for z in rotations]
            scores.add(sum(diff)-n*diff[0])
    observed = {F(v,n*(n-1)) for v in scores}
    theoretical = {contrast(n,a,b,c) for c in range(max(0,a+b-n),min(a,b)+1)}
    assert observed==theoretical
    return min(observed),max(observed)


def contributions(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['file']].append(r)
    files = Counter(v[0]['day'] for v in groups.values())
    days = Counter(e for e,d in set((r['encounter'],r['day']) for r in rows))
    for f,group in groups.items():
        r = group[0]
        n = len(group)
        a = {x['minute'] for x in group if int(x['base'])>=2}
        b = {x['minute'] for x in group if x['apart']=='1'}
        lo,hi = verify(n,len(a),len(b))
        effect = contrast(n,len(a),len(b),len(a&b))
        assert lo<=effect<=hi and (hi>0)==(0<len(a)<n and 0<len(b)<n)
        weight = F(1,len(days)*days[r['encounter']]*files[r['day']])
        yield dict(panel=r['panel'],encounter=r['encounter'],day=r['day'],file=f,
                   n=n,a=len(a),b=len(b),both=len(a&b),weight=weight,
                   lower=lo,effect=effect,upper=hi,weighted_lower=lo*weight,
                   weighted_effect=effect*weight,weighted_upper=hi*weight)


def aggregate(rows,group):
    abs_sum = sum(abs(r['weighted_effect']) for r in rows)
    top = max(rows,key=lambda r:abs(r['weighted_effect']))
    return dict(panel=rows[0]['panel'],group=group,files=len(rows),
                possible=sum(r['upper']>0 for r in rows),nonzero=sum(r['effect']!=0 for r in rows),
                weight=sum(r['weight'] for r in rows),lower=sum(r['weighted_lower'] for r in rows),
                effect=sum(r['weighted_effect'] for r in rows),upper=sum(r['weighted_upper'] for r in rows),
                absolute_sum=abs_sum,largest=top['file'] if abs_sum else '',
                largest_share=abs(top['weighted_effect'])/abs_sum if abs_sum else '')


minutes = read('minutes')
previous = read('summary')
all_rows,summary = [],[]
for panel in ('first','vertical'):
    rows = list(contributions([r for r in minutes if r['panel']==panel]))
    all_rows.extend(rows)
    total = aggregate(rows,'all')
    assert total['weight']==1
    base, = [r for r in previous if (r['panel'],r['mode'],r['target'],r['control'],
             r['split'],r['weight'])==(panel,'base','apart','shift','total','encounter')]
    assert abs(float(total['effect'])-float(base['excess']))<1e-9
    print(panel,'lower observed upper',*(float(total[k]) for k in ('lower','effect','upper')))
    print('capable, nonzero, largest and share',total['possible'],total['nonzero'],
          total['largest'],float(total['largest_share']))
    summary.append(total)
    for key in sorted(set(r['encounter'] for r in rows)):
        summary.append(aggregate([r for r in rows if r['encounter']==key],key))
write('files',all_rows)
write('encounters',summary)
