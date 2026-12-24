#!/usr/bin/env python3
"""Frozen within-Unit type-richness vs catalogue-effort analysis."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

EXPECTED = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
MISSING = {'', 'NA', 'N/A', '#N/A'}

def load(path):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED:
        raise SystemExit(f'input SHA-256 mismatch: {digest}')
    rows = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
    kept=[]; excluded=Counter()
    for row in rows:
        try: date=datetime.strptime(row['Date'].replace('-', '/'), '%d/%m/%Y').date()
        except Exception: excluded['bad_date']+=1; continue
        unit=row['Unit'].strip(); typ=row['CodaType'].strip()
        if unit in MISSING: excluded['missing_unit']+=1; continue
        if typ in MISSING or typ in {'i','NOISE'} or typ.endswith('-NOISE'):
            excluded['untyped_or_noise']+=1; continue
        try: nc=int(row['nClicks'])
        except Exception: excluded['bad_count']+=1; continue
        if nc < 3: excluded['short']+=1; continue
        try: gaps=[float(row[f'ICI{i}']) for i in range(1,nc)]
        except Exception: excluded['missing_gaps']+=1; continue
        if not all(math.isfinite(x) and x >= .015 for x in gaps):
            excluded['invalid_gaps']+=1; continue
        kept.append({'date':date,'unit':unit,'type':typ,'nc':nc,'gaps':gaps,
                     'id':row['codaNUM2018']})
    return rows, kept, excluded

def near(a,b):
    return a['date']==b['date'] and a['unit']==b['unit'] and a['nc']==b['nc'] and all(abs(x-y)<=.00101 for x,y in zip(a['gaps'],b['gaps']))

def rank(vals):
    order=sorted(range(len(vals)),key=vals.__getitem__); out=[0.0]*len(vals); i=0
    while i<len(order):
        j=i+1
        while j<len(order) and vals[order[j]]==vals[order[i]]: j+=1
        r=(i+1+j)/2
        for z in order[i:j]: out[z]=r
        i=j
    return out

def rho(x,y):
    if len(x)<3: return 0.0
    a,b=rank(x),rank(y); ma=sum(a)/len(a); mb=sum(b)/len(b)
    aa=sum((q-ma)**2 for q in a); bb=sum((q-mb)**2 for q in b)
    if aa==0 or bb==0: return 0.0
    return sum((q-ma)*(w-mb) for q,w in zip(a,b))/math.sqrt(aa*bb)

def median(values):
    s=sorted(values); n=len(s)
    return s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2

def expected_rich(types,k):
    n=len(types); counts=Counter(types)
    return sum(1-math.comb(n-f,k)/math.comb(n,k) if n-f>=k else 1.0 for f in counts.values())

def analyze(rows, duplicate_sensitivity=False):
    if duplicate_sensitivity:
        bad=set()
        groups=defaultdict(list)
        for i,r in enumerate(rows): groups[(r['date'],r['unit'],r['nc'])].append((i,r))
        for group in groups.values():
            for aidx in range(len(group)):
                for bidx in range(aidx+1,len(group)):
                    i,a=group[aidx]; j,b=group[bidx]
                    if near(a,b): bad.update((i,j))
        rows=[r for i,r in enumerate(rows) if i not in bad]
    cells=defaultdict(list)
    for r in rows: cells[(r['unit'],r['date'])].append(r['type'])
    byunit=defaultdict(dict)
    for (u,d),types in cells.items(): byunit[u][d]=types
    eligible={u:cs for u,cs in byunit.items() if len(cs)>=3 and min(map(len,cs.values()))>=2}
    unit_scores={}
    for u,cs in eligible.items():
        k=min(map(len,cs.values())); ds=sorted(cs)
        n=[len(cs[d]) for d in ds]
        raw=[len(set(cs[d])) for d in ds]
        rare=[expected_rich(cs[d],k) for d in ds]
        unit_scores[u]={'raw':rho(n,raw),'rare':rho(n,rare),'n_dates':len(ds),'k':k}
    rawmed=sorted(x['raw'] for x in unit_scores.values())[len(unit_scores)//2] if len(unit_scores)%2 else sum(sorted(x['raw'] for x in unit_scores.values())[len(unit_scores)//2-1:len(unit_scores)//2+1])/2
    raremed=sorted(x['rare'] for x in unit_scores.values())[len(unit_scores)//2] if len(unit_scores)%2 else sum(sorted(x['rare'] for x in unit_scores.values())[len(unit_scores)//2-1:len(unit_scores)//2+1])/2
    dates=sorted({d for cs in eligible.values() for d in cs})
    loo=[]
    for omit in dates:
        vals=[]
        for u,cs in eligible.items():
            sub={d:v for d,v in cs.items() if d!=omit}
            if len(sub)<3: continue
            k=min(map(len,sub.values())); dd=sorted(sub)
            vals.append((rho([len(sub[d]) for d in dd],[len(set(sub[d])) for d in dd]),
                         rho([len(sub[d]) for d in dd],[expected_rich(sub[d],k) for d in dd])))
        if vals: loo.append((omit,median([x[0] for x in vals]),median([x[1] for x in vals])))
    lou=[]
    for omit in eligible:
        a=[x['raw'] for u,x in unit_scores.items() if u!=omit]; b=[x['rare'] for u,x in unit_scores.items() if u!=omit]
        lou.append((omit,sorted(a)[len(a)//2],sorted(b)[len(b)//2]))
    return {'cells':sum(len(cs) for cs in eligible.values()),'dates':len(dates),'unit_scores':unit_scores,'raw_median':rawmed,'rare_median':raremed,'loo_dates':loo,'loo_units':lou}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True); ap.add_argument('--details',action='store_true'); a=ap.parse_args()
    raw,rows,excluded=load(a.input)
    print('sha256',EXPECTED,'input_rows',len(raw),'eligible_rows',len(rows),'excluded',dict(sorted(excluded.items())))
    for name, rs in [('primary',rows)]:
        z=analyze(rs); print(name,'cells',z['cells'],'dates',z['dates'],'units',len(z['unit_scores']),'median_raw_rho',f"{z['raw_median']:.6f}",'median_rarefied_rho',f"{z['rare_median']:.6f}")
        if a.details:
            for u,v in sorted(z['unit_scores'].items()): print('unit',u,'dates',v['n_dates'],'k',v['k'],'raw',f"{v['raw']:.6f}",'rarefied',f"{v['rare']:.6f}")
            print('leave_one_date',len(z['loo_dates']),'raw_range',min(x[1] for x in z['loo_dates']),max(x[1] for x in z['loo_dates']),'rare_range',min(x[2] for x in z['loo_dates']),max(x[2] for x in z['loo_dates']))
            print('leave_one_unit',z['loo_units'])
    groups=defaultdict(list)
    for i,r in enumerate(rows): groups[(r['date'],r['unit'],r['nc'])].append((i,r))
    pairs=[]; bad=set()
    for group in groups.values():
        for aidx in range(len(group)):
            for bidx in range(aidx+1,len(group)):
                i,a=group[aidx]; j,b=group[bidx]
                if near(a,b): pairs.append((i,j)); bad.update((i,j))
    print('candidate_pairs_101ms',len(pairs),'candidate_rows',len(bad))
    sens=analyze(rows,True); print('drop_candidate_members','rows_removed',len(bad),'units',len(sens['unit_scores']),'median_raw_rho',f"{sens['raw_median']:.6f}",'median_rarefied_rho',f"{sens['rare_median']:.6f}")
if __name__=='__main__': main()
