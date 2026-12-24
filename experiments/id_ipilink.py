"""T-2225. ADEON within-deployment retrieval from #2222 scalar data."""
import csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import math
import random
import sys

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])/'adeon-wideband-ipi-days.csv'
if sha256(path.read_bytes()).hexdigest()!='75c667f90c3c72f8a68d13a6bec133b0756dcc0d15e2c3202ddf202943671a76':
    raise ValueError('Expected #2222 table')
with path.open() as f:
    rows = list(csv.DictReader(f))
assert len(rows)==len(set(r['station_day'] for r in rows))==249
assert len(set(r[k] for r in rows for k in ('bef_obj','aft_obj')))==498
for r in rows:
    assert r['bef_raw_sr']==r['aft_raw_sr']
    assert float(r['bef_dt_s'])<0<float(r['aft_dt_s'])
    dev = r['site']=='ble' and r['season']=='2018-2019' and '2018-11-01'<=r['date']<='2019-01-31'
    assert dev==(r['split']=='DEV')
    qualified = all(float(r[k+'_z_joint_h'] or 0)>=4.5 for k in ('bef','aft'))
    assert qualified==bool(int(r['pair_both_qual']))


def ipi(r,key):
    v = Decimal(r[key+'_ipi_ms'])*10000
    assert v==int(v)
    return int(v)


def rule(dist,i,drop):
    pool = [j for j,d in enumerate(dist) if j!=drop and d<=2500]
    best = [j for j in pool if dist[j]==min(dist[k] for k in pool)]
    result = dict(ambiguous=int(len(pool)>1),empty=int(not pool),tie=int(len(best)>1))
    for label,options in [('near',best),('single',pool)]:
        result[label+'_hit'] = int(options==[i])
        result[label+'_wrong'] = int(len(options)==1 and options!=[i])
        result[label+'_hold'] = int(len(options)!=1)
    return result


def write(key,rows):
    with (here/f'id-ipilink-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def run(panel):
    rng = random.Random(2222)
    groups = defaultdict(list)
    for r in rows:
        if r['split']=='DEV' or (panel=='untouched' and r['split']!='BLIND_UNTOUCHED'):
            continue
        if r['pair_both_qual']=='1':
            groups[r['site'],r['season'],r['amar']].append(r)
    decisions,perms = [],{}
    for (site,season,amar),group in sorted(groups.items()):
        group.sort(key=lambda r:r['date'])
        n = len(group)
        assert len(set(r['date'] for r in group))==n
        assert len(set(r['aft_raw_sr'] for r in group))==1
        if n<3:
            print(panel,'excluded',site,season,amar,n)
            continue
        matrix = []
        for i,r in enumerate(group):
            d = [abs(ipi(r,'bef')-ipi(s,'aft')) for s in group]
            winners = [j for j,v in enumerate(d) if v==min(d)]
            matrix.append([Fraction(int(j in winners),len(winners)) for j in range(n)])
            rank = 1+sum(x<d[i] for x in d)+(d.count(d[i])-1)/2
            rivals = [j for j in range(n) if j!=i]
            collisions = sum(d[j]<=2500 for j in rivals)
            out = dict(panel=panel,site=site,season=season,amar=amar,day=r['station_day'],n=n,
                       before=ipi(r,'bef'),after=ipi(r,'aft'),difference=d[i],
                       rank=rank,chance_rank=(n+1)/2,credit=matrix[i][i],chance=Fraction(1,n),
                       nearest_tie=int(len(winners)>1),inside=int(d[i]<=2500),
                       collisions=collisions,any_collision=int(collisions>0),rivals=n-1)
            present,missing = rule(d,i,None),rule(d,i,i)
            controls = [rule(d,i,j) for j in rivals]
            for k in present:
                out['full_'+k] = present[k]
                out['mask_'+k] = missing[k]
                out['ctrl_'+k] = Fraction(sum(c[k] for c in controls),n-1)
            for key in ('near','single'):
                out['new_'+key] = int(missing[key+'_wrong'] and not present[key+'_wrong'])
            decisions.append(out)
        assert amar not in perms
        index = list(range(n))
        unit = math.lcm(*range(1,n+1))
        scaled = [[int(v*unit) for v in row] for row in matrix]
        draws = []
        for _ in range(9999):
            rng.shuffle(index)
            draws.append(Fraction(sum(row[j] for row,j in zip(scaled,index)),unit))
        perms[amar] = draws
    return decisions,perms


def summarize(rows,perms):
    splits = [('all',rows),('equal_group',rows)]
    for key in ('site','season','amar'):
        for val in sorted(set(r[key] for r in rows)):
            splits.append((key+'='+val,[r for r in rows if r[key]==val]))
            if key!='amar':
                splits.append(('drop='+val,[r for r in rows if r[key]!=val]))
    for label,batch in splits:
        equal = label=='equal_group'
        sizes = {r['amar']:r['n'] for r in batch}
        scale = {a:Fraction(1,n*len(sizes)) if equal else 1 for a,n in sizes.items()}
        totals = {k:sum(scale[r['amar']]*r[k] for r in batch) for k in list(rows[0])[9:]}
        den = 1 if equal else len(batch)
        obs = totals['credit']
        draws = zip(*(perms[a] for a in sizes))
        exceed = sum(sum(x*w for x,w in zip(draw,scale.values()))>=obs for draw in draws)
        s = dict(panel=batch[0]['panel'],split=label,queries=len(batch),groups=len(sizes),
                 mean_rank=float(totals['rank']/den),random_rank=float(totals['chance_rank']/den),
                 top=float(obs/den),random_top=float(totals['chance']/den),p=(1+exceed)/10000)
        s.update({k:float(v) for k,v in totals.items() if k not in ('rank','chance_rank')})
        for mode in ('full','ctrl'):
            for rule in ('near','single'):
                key = mode+'_'+rule
                h = totals[key+'_hit']
                issued = h+totals[key+'_wrong']
                s[key+'_precision'] = float(h/issued) if issued else ''
        if label in ('all','equal_group'):
            print(s)
        yield s


if __name__=='__main__':
    details,summary = [],[]
    for panel in ('nondev','untouched'):
        data,perms = run(panel)
        details.extend(data)
        summary.extend(summarize(data,perms))
    write('decisions',[{k:float(v) if isinstance(v,Fraction) else v for k,v in r.items()} for r in details])
    write('summary',summary)
