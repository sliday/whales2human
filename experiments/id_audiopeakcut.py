"""One native lag versus cosine with frozen prior dates and offline matching."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from fractions import Fraction as F
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiopeakcut-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:round(float(v),9) if isinstance(v,F) else v for k,v in row.items()})


slots = read(Path(sys.argv[1]),'152a24eaee7bd126fd65b6615de832b062e9738b568afbbb0164e9a3ae613f28')
meta = {r['clip']:r for r in read(Path(sys.argv[2]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
source = read(Path(sys.argv[3]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = read(Path(sys.argv[4]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in screen if r['keep']=='1'}
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
profile,lag = {},{}
for r in features:
    v = np.array([float(r[f'x{j}']) for j in range(9,39)])
    profile[r['clip']] = v/np.linalg.norm(v)
    lag[r['clip']] = int(float(r['x39']))
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(day.values(),block.values())))==len(set(block.values()))
metrics = ('profile','peak')


def score(a,b,q):
    rec = {}
    for k,x,y,eps in [('profile',profile[q]@profile[a],profile[q]@profile[b],1e-12),
                      ('peak',-abs(lag[q]-lag[a]),-abs(lag[q]-lag[b]),0)]:
        rec[k] = max(x,y)
        rec[k+'_winner'] = '' if abs(x-y)<=eps else name[a if x>y else b]
    return rec


hist = defaultdict(list)
for r in source:
    q,a,b = r['query'],r['same'],r['rival']
    if not {q,a,b}<=clean:
        continue
    assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
    item = (day[q],{block[i] for i in (q,a,b)},score(a,b,q))
    hist['duration'].append(item)
    if r['mixed']=='0':
        hist['unmixed'].append(item)
assert len(hist['duration'])==2656 and len(hist['unmixed'])==109
cache,rows = {},[]
for r in slots:
    if r['mode']!='primary':
        continue
    panel,pair,d,q = r['panel'],r['pair'],r['day'],r['clip']
    a,b = pair.split()
    assert d==day[q]>day[a]==day[b]
    key = panel,pair,d
    if key not in cache:
        dates = defaultdict(list)
        for date,parts,values in hist[panel]:
            if date<d and not parts.intersection((block[a],block[b])):
                assert block[q] not in parts
                dates[date].append(values)
        cut = {k:median(median(v[k] for v in group) for group in dates.values())
               for k in metrics} if len(dates)>=2 else {}
        cache[key] = (cut,' '.join(sorted(dates)),sum(map(len,dates.values())))
    cut,cal,n = cache[key]
    assert cal==r['dates'] and n==int(r['trials']) and bool(cut)==bool(r['maximum_cut'])
    out = dict(panel=panel,day=d,earlier=day[a],pair=pair,clip=q,label=name[q],role=r['role'],
               history=cal,trials=n,available=int(bool(cut)),**score(a,b,q))
    for k in metrics:
        w = out[k+'_winner']
        out[k+'_cut'] = cut.get(k,'')
        out[k+'_accept'] = int(bool(w) and out[k]>=cut[k]) if cut else ''
    if cut:
        assert abs(cut['profile']-float(r['maximum_cut']))<=1e-12
        assert out['profile_winner']
        status = ('hit' if out['profile_winner']==name[q] else 'wrong') if r['role']=='query' else 'false_accept'
        if not out['profile_accept']:
            status = 'member_hold' if r['role']=='query' else 'outsider_hold'
        assert status==r['maximum']
    rows.append(out)
write('slots',rows)


def top(batch,k,n,ambiguous=False):
    if n==0:
        return [F(0)]*len(batch)
    values = [r[k] for r in batch if ambiguous or r[k+'_winner']]
    cut = sorted(values,reverse=True)[n-1]
    weight = F(n-sum(int(v>cut) for v in values),values.count(cut))
    return [F(0) if not ambiguous and not r[k+'_winner'] else weight if r[k]==cut else F(int(r[k]>cut))
            for r in batch]


summary,ties = [],[]
for panel in hist:
    sample = [r for r in rows if r['panel']==panel]
    cuts = [('all','')]+[('day',d) for d in sorted({r['day'] for r in sample})]
    for key,table in [('omit_day',day),('omit_name',name)]:
        cuts.extend((key,v) for v in sorted({table[i] for r in sample for i in [*r['pair'].split(),r['clip']]}))
    for cut,v in cuts:
        table = day if cut=='omit_day' else name
        pool = [r for r in sample if cut=='all' or (cut=='day' and v==r['day']) or
                (cut.startswith('omit') and all(table[i]!=v for i in [*r['pair'].split(),r['clip']]))]
        supported = [r for r in pool if r['available']]
        base = dict(panel=panel,cut=cut,value=v,eligible=len(supported),unavailable=len(pool)-len(supported),
                    clips=len({r['clip'] for r in supported}),days=len({r['day'] for r in supported}))
        for role in ('query','outsider'):
            sub = [r for r in supported if r['role']==role]
            ties.append(dict(**base,role=role,n=len(sub),winner_tie=sum(not r['peak_winner'] for r in sub),
                             tied_pass=sum(not r['peak_winner'] and r['peak']>=r['peak_cut'] for r in sub),
                             at_cut=sum(r['peak']==r['peak_cut'] for r in sub),
                             at_cut_issue=sum(r['peak']==r['peak_cut'] and r['peak_accept'] for r in sub)))
        batches = defaultdict(list)
        for r in supported:
            batches[r['day'],r['pair']].append(r)
        for mode,k in [('historical','profile'),('historical','peak'),('profile_quota','peak'),
                       ('capped','profile'),('capped','peak'),('peak_quota','profile')]:
            counts = Counter()
            for batch in batches.values():
                quota = sum(r['profile_accept'] for r in batch)
                if mode=='historical':
                    weights = [F(r[k+'_accept']) for r in batch]
                elif mode=='capped':
                    cap = min(quota,sum(bool(r['peak_winner']) for r in batch))
                    counts['shortfall'] += quota-cap
                    weights = top(batch,k,cap)
                elif mode=='profile_quota':
                    weights = top(batch,k,quota,True)
                else:
                    weights = top(batch,k,sum(r['peak_accept'] for r in batch))
                counts['zero' if not sum(weights) else 'full' if sum(weights)==len(batch) else 'partial']+=1
                for r,w in zip(batch,weights):
                    if r['role']=='outsider':
                        counts['false_accept']+=w
                        counts['outsider_hold']+=1-w
                    else:
                        winner = r[k+'_winner']
                        hits = w*(int(winner==r['label']) if winner else F(1,2))
                        counts['hit']+=hits
                        counts['wrong']+=w-hits
                        counts['member_hold']+=1-w
                    counts['ambiguous_issued']+=w*int(not r[k+'_winner'])
            fields = ('hit','wrong','member_hold','false_accept','outsider_hold','zero','full','partial','shortfall','ambiguous_issued')
            assert sum(counts[field] for field in fields[:5])==len(supported)
            summary.append(dict(**base,mode=mode,score=k,**{field:counts[field] for field in fields}))
write('summary',summary)
write('ties',ties)
