"""Descriptive decomposition of fixed #2238 predictions, no refitting."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import csv
import math

HERE=Path(__file__).resolve().parent
SCHEMES=('donor','equal','host')


def save(name,rows):
    with (HERE/f'id-newdonor-weights-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def plantings():
    groups=defaultdict(list)
    with (HERE/'id-newdonor-predictions.csv').open() as f:
        for r in csv.DictReader(f):
            groups[r['host']].append(r)
    for h,group in groups.items():
        assert len(group)==5
        row={k:group[0][k] for k in ('host','hostday','donor','day')}
        row['cell']=(row['day'],row['hostday'])
        for m in ('baseline','expanded'):
            row[m]=mean((float(t[m])-int(t['multiple']))**2 for t in group)
        row['gain']=row['baseline']-row['expanded']
        yield row


def weighted(p):
    host=Counter(r['hostday'] for r in p)
    files=Counter(r['donor'] for r in p)
    days=Counter({d:len({r['donor'] for r in p if r['day']==d}) for d in {r['day'] for r in p}})
    return [(r,dict(host=1/len(host)/host[r['hostday']],equal=1/len(p),
                    donor=1/len(days)/days[r['day']]/files[r['donor']])) for r in p]


def summary(p,role='all',date='all'):
    rows=weighted(p)
    out=dict(role=role,date=date,plantings=len(rows),donor_dates=len({r['day'] for r in p}),
             host_dates=len({r['hostday'] for r in p}))
    for s in SCHEMES:
        assert math.isclose(sum(w[s] for r,w in rows),1)
        for k in ('baseline','expanded','gain'):
            out[s+'_'+k]=sum(r[k]*w[s] for r,w in rows)
    out['shift']=out['host_gain']-out['donor_gain']
    return out


def breakdown(p):
    grouped=defaultdict(list)
    for r,w in weighted(p):
        grouped[r['cell']].append((r,w))
    for (d,h),rows in sorted(grouped.items()):
        out=dict(donor_date=d,host_date=h,plantings=len(rows),files=len({r['donor'] for r,w in rows}))
        for s in SCHEMES:
            out[s+'_weight']=sum(w[s] for r,w in rows)
            out[s+'_contribution']=sum(w[s]*r['gain'] for r,w in rows)
        out['shift']=out['host_contribution']-out['donor_contribution']
        yield out


def concentration(p):
    rows=weighted(p)
    for key in ('day','donor','hostday','cell','host'):
        out=dict(group=key,observed=len({r[key] for r in p}))
        for s in SCHEMES:
            mass=Counter()
            for r,w in rows:
                mass[r[key]]+=w[s]
            out[s]=1/sum(v*v for v in mass.values())
        yield out


if __name__=='__main__':
    p=list(plantings())
    outputs=[summary(p)]
    for role,keys in [('donor',['day']),('host',['hostday']),('either',['day','hostday'])]:
        for d in sorted({r[k] for r in p for k in keys}):
            outputs.append(summary([r for r in p if all(r[k]!=d for k in keys)],role,d))
    cells=sorted(breakdown(p),key=lambda r:-abs(r['shift']))
    assert math.isclose(sum(r['shift'] for r in cells),outputs[0]['shift'])
    save('cells',cells)
    save('effective',list(concentration(p)))
    save('omissions',outputs)
