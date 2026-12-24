"""Quota matching and chronological coverage imitation on frozen timing offers."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='c4859878e435ef8f389be4e15e67be034dc8e43b22db98334488d73ffdf1ed39'
with path.open() as stream:
    rows = [r for r in csv.DictReader(stream) if int(r['support'])]
assert len(rows)==129
for r in rows:
    d,a = float(r['distance']),float(r['radius'])
    r.update(ratio=d/a,dist=d,negative_margin=d-a,random=0,
             stable=int(r['stable']),hit=int(r['outcome']=='hit'))


def write(label,records):
    with (here/f'id-offermargin-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def totals(items):
    def total(f):
        return round(sum(f(r,p) for r,p in items),10)
    return dict(support=len(items),issued=total(lambda r,p:p),
                hit=total(lambda r,p:p*r['hit']),
                known_wrong=total(lambda r,p:p*(r['outcome']=='known_wrong')),
                open_wrong=total(lambda r,p:p*(r['outcome']=='open_wrong')),
                stable_issued=total(lambda r,p:r['stable']),
                stable_hits=total(lambda r,p:r['stable']*r['hit']),
                common=total(lambda r,p:r['stable']*p),
                stable_only_hits=total(lambda r,p:r['stable']*(1-p)*r['hit']),
                score_only_hits=total(lambda r,p:(1-r['stable'])*p*r['hit']),
                advantage=total(lambda r,p:(r['stable']-p)*r['hit']))


def allocate(group,method):
    k = sum(r['stable'] for r in group)
    if not k or k==len(group):
        return [(r,r['stable']) for r in group],0,0,k and sum(r['hit'] for r in group),k and sum(r['hit'] for r in group)
    threshold = sorted(r[method] for r in group)[k-1]
    core = [r for r in group if r[method]<threshold-1e-12]
    tied = [r for r in group if abs(r[method]-threshold)<=1e-12]
    slots = k-len(core)
    p = slots/len(tied)
    items = [(r,1 if r in core else p if r in tied else 0) for r in group]
    fixed = sum(r['hit'] for r in core)
    hits = sum(r['hit'] for r in tied)
    return (items,int(p<1),slots if p<1 else 0,
            fixed+max(0,slots-len(tied)+hits),fixed+min(slots,hits))


summary,details,exchanges,omitted = [],[],[],[]
for subset,sub in [('all',rows),('without_id',[r for r in rows if r['name']!='5562']),
                   ('without_offer',[r for r in rows if r['winner']!='5562'])]:
    for quota,fields in [('day',['day']),('type',['day','kind','n']),('unit',['day','unit','kind','n'])]:
        groups = defaultdict(list)
        for r in sub:
            groups[tuple(r[f] for f in fields)].append(r)
        for method in ('ratio','dist','negative_margin','random'):
            info = dict(subset=subset,quota=quota,method=method)
            cuts = defaultdict(list)
            low = high = ties = slots = 0
            for key,group in groups.items():
                items,t,s,a,b = allocate(group,method)
                obs = totals(items)
                assert obs['issued']==obs['stable_issued']
                low+=a
                high+=b
                ties+=t
                slots+=s
                for r,p in items:
                    if method=='ratio' and p!=r['stable']:
                        exchanges.append(dict(**info,query=r['query'],day=r['day'],name=r['name'],
                            kind=r['kind'],winner=r['winner'],ratio=r['ratio'],stable=r['stable'],
                            ranked=p,hit=r['hit'],outside=r['outside'],switch=r['switch']))
                    for col in ('day','name','kind','winner'):
                        cuts[col,r[col]].append((r,p))
            all_items = [v for (k,_),part in cuts.items() if k=='day' for v in part]
            summary.append(dict(**info,groups=len(groups),fractional=ties,tied_slots=slots,
                                min_hits=low,max_hits=high,**totals(all_items)))
            for (col,value),items in sorted(cuts.items()):
                if col=='day' and method=='ratio':
                    omitted.append(dict(**info,omit=value,**totals([(r,p) for r,p in all_items if r['day']!=value])))
                details.append(dict(**info,cut=col,value=value,**totals(items)))
write('exchanges',exchanges)
write('omit',omitted)
write('summary',summary)
write('details',details)

past,days,ledger = [],[],[]
for day in sorted({r['day'] for r in rows}):
    k = sum(r['stable'] for r in past)
    rank = sorted(r['ratio'] for r in past)
    threshold = 0 if k==0 else 1 if k==len(rank) else (rank[k-1]+rank[k])/2
    batch = [r for r in rows if r['day']==day]
    items = [(r,int(r['ratio']<threshold)) for r in batch]
    days.append(dict(day=day,prior=len(rank),prior_kept=k,threshold=threshold,**totals(items)))
    ledger.extend(items)
    past.extend(batch)
write('days',days)
panels = dict(all=ledger,post_start=[v for v in ledger if v[0]['day']!=days[0]['day']],
              early=[v for v in ledger if v[0]['day']<'2011'],late=[v for v in ledger if v[0]['day']>'2011'],
              without_id=[v for v in ledger if v[0]['name']!='5562'])
write('prior',[dict(panel=k,**totals(v)) for k,v in panels.items()])
