"""Audit radius and exact permutation tails independently of Monte Carlo."""
import csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from math import factorial, lcm, prod
from pathlib import Path
import sys


def count_assignments(rewards,width):
    # Polynomial coefficient k counts assignments giving k scaled points.
    # Pack coefficients in digits wide enough to prevent any carry.
    n = len(rewards)
    previous = {0:1}
    full = (1<<n)-1
    for row in rewards:
        states = defaultdict(int)
        for mask,count in previous.items():
            free = full^mask
            while free:
                bit = free&-free
                free ^= bit
                states[mask|bit] += count<<(width*row[bit.bit_length()-1])
        previous = states
    return previous[full]


with (Path(sys.argv[1])/'adeon-wideband-ipi-days.csv').open() as f:
    data = [r for r in csv.DictReader(f) if r['split'].startswith('BLIND') and r['pair_both_qual']=='1']
with (Path(__file__).parent/'id-ipilink-decisions.csv').open() as f:
    decisions = {(r['panel'],r['day']):r for r in csv.DictReader(f)}
for panel in ('nondev','untouched'):
    groups = defaultdict(list)
    for r in data:
        if panel=='nondev' or r['split']=='BLIND_UNTOUCHED':
            groups[r['site'],r['season'],r['amar']].append(r)
    groups = [g for g in groups.values() if len(g)>=3]
    assert sum(map(len,groups))==sum(k[0]==panel for k in decisions)
    total = prod(factorial(len(g)) for g in groups)
    width = total.bit_length()
    matrices = []
    observed = Fraction()
    for g in groups:
        matrix = []
        for i,r in enumerate(g):
            res = decisions[panel,r['station_day']]
            dist = [abs(Decimal(r['bef_ipi_ms'])-Decimal(x['aft_ipi_ms'])) for x in g]
            nearest = min(dist)
            points = [Fraction(int(d==nearest),dist.count(nearest)) for d in dist]
            matrix.append(points)
            observed += points[i]
            assert float(points[i])==float(res['credit'])
            assert float(res['rank'])==1+sum(d<dist[i] for d in dist)+(dist.count(dist[i])-1)/2
            for key,excluded in [('full',[-1]),('mask',[i]),('ctrl',[j for j in range(len(g)) if j!=i])]:
                for rule in ('near','single'):
                    choices = []
                    for skip in excluded:
                        pool = sorted((d,j) for j,d in enumerate(dist) if j!=skip and d<=Decimal('.25'))
                        unambiguous = len(pool)==1 or (rule=='near' and len(pool)>1 and pool[0][0]<pool[1][0])
                        choices.append(pool[0][1] if unambiguous else None)
                    h = choices.count(i)
                    a = choices.count(None)
                    for suffix,n in [('hit',h),('hold',a),('wrong',len(choices)-h-a)]:
                        assert n/len(choices)==float(res[key+'_'+rule+'_'+suffix])
        matrices.append(matrix)
    scale = lcm(*(x.denominator for m in matrices for row in m for x in row))
    poly = 1
    for m in matrices:
        poly *= count_assignments([[int(x*scale) for x in row] for row in m],width)
    counts = []
    while poly:
        counts.append(poly&((1<<width)-1))
        poly >>= width
    assert sum(counts)==total and sum(k*v for k,v in enumerate(counts))==total*scale*len(groups)
    tail = sum(counts[int(observed*scale):])
    print(panel,'credit',observed,'exact tail',tail,'of',total,'p',tail/total)
