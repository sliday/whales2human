"""Offline equal-quota comparison for two frozen score tables."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).resolve().parent


def read(file, digest):
    assert sha256(Path(file).read_bytes()).hexdigest()==digest
    with open(file) as f:
        rows = list(csv.DictReader(f))
    keyed = {(r['arm'],r['method'],r['day'],r['omit'],r['clip']): r for r in rows}
    assert len(keyed)==len(rows)==1084
    return keyed


def write(label, rows):
    with (here/f'id-audiocapacity-{label}.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:round(float(v),8) if isinstance(v,F) else v for k,v in row.items()})


def weights(probs, k):
    if not k:
        return [F(0)]*len(probs)
    cut = sorted(probs,reverse=True)[k-1]
    share = F(k-sum(v>cut for v in probs), probs.count(cut))
    return [share if v==cut else F(v>cut) for v in probs]


assert weights([1,.5,.5,0],2)==[1,F(1,2),F(1,2),0]
rolling = read(sys.argv[1],'f0097bed6aa1a25066f801e627c5af7d75e261ee0e3e7a4b4960b7e2f5bf535d')
frozen = read(sys.argv[2],'9a835e299bf2f31d64f27acb48d57a7c09dc479d35d2afc89b39c554e96c6810')
assert rolling.keys()==frozen.keys()
groups = defaultdict(list)
for key,r in rolling.items():
    v = frozen[key]
    assert all(r[j]==v[j] for j in ('label','known','forced'))
    assert r['near_pass']==v['rolling_near_pass']
    groups[key[:2]].append(key)

slots,summary = [],[]
rules = ('distance','probability','uniform')
for bank,data in [('rolling',rolling),('frozen',frozen)]:
    for (arm,method),keys in sorted(groups.items()):
        group = dict(bank=bank,arm=arm,method=method)
        batches = defaultdict(list)
        for key in keys:
            batches[key[2:4]].append(data[key])
        panel = []
        for (day,omit),batch in sorted(batches.items()):
            assert len({r['forced'] for r in batch})==1
            n = len(batch)*int(batch[0]['forced'])
            selected = [int(r['near_pass']) for r in batch]
            k = sum(selected)
            assert k<=n
            prob = weights([float(r['prob']) for r in batch], k)
            uniform = F(k,n) if n else F(0)
            assert sum(prob)==uniform*n==k
            for r,a,b in zip(batch,selected,prob,strict=True):
                target = 'hits' if int(r['correct']) else 'wrong' if int(r['known']) else 'hidden'
                assert (target=='hidden')==(r['label']==omit)
                item = dict(**group,day=day,omit=omit,clip=r['clip'],winner=r['winner'],
                            target=target,n=n,k=k,distance=a,probability=b,uniform=uniform)
                panel.append(item)
                slots.append(item)
        days = sorted({r['day'] for r in panel})
        masks = sorted({r['omit'] for r in panel})
        cuts = [('all','',panel)]
        cuts.extend(('batch',d+'_'+m,[r for r in panel if (r['day'],r['omit'])==(d,m)])
                    for d,m in sorted(batches))
        cuts.extend((kind,v,[r for r in panel if r[field]!=v])
                    for kind,field,values in [('drop_day','day',days),('drop_mask','omit',masks)]
                    for v in values)
        for cut,value,pool in cuts:
            active = [r for r in pool if 0<r['k']<r['n']]
            def count(rows):
                return len({(r['day'],r['omit']) for r in rows})
            out = dict(**group,cut=cut,value=value,slots=len(pool),
                       unavailable=sum(not r['n'] for r in pool),
                       available_batches=count([r for r in pool if r['n']]),
                       active_batches=count(active),active_slots=len(active),
                       active_clips=len({r['clip'] for r in active}),
                       active_days=len({r['day'] for r in active}),
                       active_k=sum(r['distance'] for r in active),
                       k=sum(r['distance'] for r in pool),
                       replaced=sum(1-r['probability'] for r in pool if r['distance']),
                       tied_slots=sum(0<r['probability']<1 for r in pool))
            for rule in rules:
                for target in ('hits','wrong','hidden'):
                    val = sum(r[rule] for r in pool if r['target']==target)
                    out[rule+'_'+target] = val
                    if rule!='distance':
                        out['delta_vs_'+rule+'_'+target] = out['distance_'+target]-val
                daily = []
                for d in days:
                    rows = [r for r in pool if r['day']==d]
                    total = sum(r[rule] for r in rows)
                    if total:
                        daily.append(F(sum(r[rule] for r in rows if r['target']=='hits'),total))
                out[rule+'_daily_precision'] = mean(daily) if daily else ''
            summary.append(out)
write('slots',slots)
write('summary',summary)
