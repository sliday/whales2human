"""Exploratory post-result correction for S01 entry exposure; see plan."""
import argparse, csv, hashlib, random
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from fractions import Fraction
from pathlib import Path

PIN='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
TAGS={k:'2014-04-16' for k in ('sw106a','sw106b')}|{k:'2014-04-24' for k in ('sw114a','sw114b')}|{k:'2014-04-29' for k in ('sw119a','sw119b')}|{'sw061b':'2015-03-02'}|{k:'2015-03-19' for k in ('sw078a','sw078b','sw078c')}|{'sw085a':'2015-03-26'}|{k:'2015-03-31' for k in ('sw090a','sw090b')}|{k:'2015-04-01' for k in ('sw091a','sw091b')}|{'sw097a':'2015-04-07'}|{k:'2015-04-10' for k in ('sw100a','sw100b')}|{'sw115b':'2016-04-24'}|{k:'2016-05-12' for k in ('sw133a','sw133b')}|{'sw134a':'2016-05-13'}
PREFERRED=set('sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw115b sw133a sw134a'.split())
DEV='2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31'.split()
LATE='2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13'.split()
def ns(s): return int((Decimal(s)*Decimal(10**9)).to_integral_value(rounding=ROUND_HALF_EVEN))
def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN: raise ValueError('pinned input mismatch')
    out=[]; bad=defaultdict(set); rawrows=[]
    with path.open(encoding='utf-8-sig',newline='') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            tag=r['REC'][:6]
            if tag not in TAGS: continue
            try:
                role=int(r['Whale']); n=int(r['nClicks']); start=ns(r['TsTo']); gaps=[ns(r[f'ICI{i}']) for i in range(1,n)]
                if role not in range(1,6) or n<1 or any(x<=0 for x in gaps): raise ValueError()
                times=[start]
                for x in gaps: times.append(times[-1]+x)
            except Exception: bad[r['REC']].add('role/time'); continue
            row={'rec':r['REC'],'tag':tag,'date':TAGS[tag],'role':role,'line':line,'times':times,'icis':gaps}
            out.append(row); rawrows.append(row)
    recbad={x for x,v in bad.items() if v}
    return [r for r in out if r['rec'] not in recbad],recbad
def dedup(rows):
    bydate=defaultdict(list)
    for i,r in enumerate(rows): bydate[r['date']].append(i)
    adj=[set() for _ in rows]; edges=0
    for inds in bydate.values():
        for ai,i in enumerate(inds):
            a=rows[i]
            for j in inds[ai+1:]:
                b=rows[j]
                if a['tag']==b['tag'] or len(a['icis'])!=len(b['icis']): continue
                if all(abs(x-y)<=2_000_000 for x,y in zip(a['icis'],b['icis'])):
                    adj[i].add(j); adj[j].add(i); edges+=1
    seen=set(); drop=set(); safe=amb=0; later=0
    for i in range(len(rows)):
        if i in seen or not adj[i]: continue
        stack=[i]; comp=[]; seen.add(i)
        while stack:
            q=stack.pop(); comp.append(q)
            for z in adj[q]:
                if z not in seen: seen.add(z); stack.append(z)
        tags=[rows[z]['tag'] for z in comp]
        if len(tags)!=len(set(tags)):
            amb+=1; drop.update(comp); continue
        safe+=1
        keep=min(comp,key=lambda z:(0 if rows[z]['tag'] in PREFERRED else 1,rows[z]['tag'],rows[z]['line']))
        for z in comp:
            if z!=keep: drop.add(z); later+=1
    return [r for i,r in enumerate(rows) if i not in drop],edges,safe,amb,later,drop
def cases_for(rows):
    recs=defaultdict(list)
    for r in rows: recs[r['rec']].append(r)
    cases=[]; trains={}; windows={}
    for rec,g in recs.items():
        ts=[t for r in g for t in r['times']]; t0=min(ts); span=max(ts)-t0; windows[rec]=(t0,span)
        roles={r['role'] for r in g}
        for role in roles: trains[rec,role]=[t for r in g if r['role']!=role for t in r['times']]
        for r in g:
            for k in range(len(r['times'])-2):
                a,b,c=r['times'][k:k+3]; cases.append(dict(date=r['date'],rec=rec,role=r['role'],line=r['line'],gap=k+1,left=a,right=b,x=b-a,y=c-b,res=c-2*b+a))
    return cases,trains,windows
def entry(cases,trains,windows,offsets=None):
    flags={}
    shifted={}
    for key,seq in trains.items():
        t0,span=windows[key[0]]; d=0 if offsets is None else offsets.get(key,0)
        shifted[key]=sorted(t0+((t-t0+d)%span) if span else t for t in seq)
    for c in cases:
        seq=shifted[(c['rec'],c['role'])]; i=bisect_right(seq,c['left'])
        hit=i<len(seq) and seq[i]<c['right']
        flags[c['line'],c['gap']]=hit
    return flags
def match(cases,flags):
    entries=[c for c in cases if flags[c['line'],c['gap']]]; controls=[c for c in cases if not flags[c['line'],c['gap']]]
    es=[]; used=set(); pairs=[]
    for a in entries:
        for b in controls:
            if (a['rec'],a['role'],a['gap'])!=(b['rec'],b['role'],b['gap']): continue
            if abs(a['x']-b['x'])*10>max(a['x'],b['x']): continue
            es.append((abs(a['left']-b['left']),abs(a['x']-b['x']),a['line'],b['line'],a,b))
    ue=set(); uc=set()
    for *_,a,b in sorted(es,key=lambda z:z[:4]):
        ka=(a['line'],a['gap']); kb=(b['line'],b['gap'])
        if ka not in ue and kb not in uc: pairs.append((a,b)); ue.add(ka); uc.add(kb)
    pairs.sort(key=lambda z:(z[0]['date'],z[0]['rec'],z[0]['role'],z[0]['line'],z[0]['gap'],z[1]['line'],z[1]['gap']))
    return pairs,len(entries)-len(ue),len(controls)-len(uc)
def stats(cases,flags,dates):
    per=defaultdict(lambda:[[],[]])
    for c in cases: per[c['date']][int(flags[c['line'],c['gap']])].append(c['res'])
    ds={d:Fraction(sum(v[1]),len(v[1]))-Fraction(sum(v[0]),len(v[0])) for d,v in per.items() if v[0] and v[1]}
    return sum((ds.get(d,Fraction(0)) for d in dates),Fraction())/len(dates),ds,per
def panel(label,dates,cases,flags,trains,windows,n,seed):
    obs,ds,per=stats(cases,flags,dates); rng=random.Random(seed); null=[]; attempts=0; cap=n*1000
    keys=sorted(trains)
    while len(null)<n and attempts<cap:
        attempts+=1; off={k:(rng.randrange(1,windows[k[0]][1]) if windows[k[0]][1]>=2 else 0) for k in keys}
        f=entry(cases,trains,windows,off); _,_,pp=stats(cases,f,dates)
        if all(pp[d][0] and pp[d][1] for d in dates): null.append(stats(cases,f,dates)[0])
    if len(null)!=n: print('WHOLE_REC',label,'CAP_REACHED',len(null),attempts); return
    q=sorted(null); med=q[(n-1)//2]; ge=sum(v>=obs for v in null); p=Fraction(ge+1,n+1)
    print('WHOLE_REC',label,'O_ms',float(obs/1e6),'M_ms',float(med/1e6),'E_ms',float((obs-med)/1e6),'p',float(p),'valid',n,'attempts',attempts,'rejected',attempts-n,'cap',cap)
    for d in dates: print('WHOLE_DATE',label,d,'entry',len(per[d][1]),'none',len(per[d][0]),'diff_ms',float(ds.get(d,Fraction())/1e6))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--s01',type=Path,required=True); ap.add_argument('--shifts',type=int,default=9999); ap.add_argument('--seed',type=int,default=26122304); ap.add_argument('--details',action='store_true'); a=ap.parse_args()
    rows,bad=read(a.s01); kept,edges,safe,amb,later,dropped=dedup(rows); cases,trains,windows=cases_for(kept); flags=entry(cases,trains,windows)
    all_cases,all_trains,all_windows=cases_for(rows); all_flags=entry(all_cases,all_trains,all_windows)
    print('input_sha256',PIN,'rows_valid',len(rows),'candidate_edges',edges,'safe_components',safe,'ambiguous_components',amb,'later_copies_removed',later,'rows_primary',len(kept),'ambiguous_rows_excluded',sum(i in dropped for i in range(len(rows))),'gap_pairs_before',len(all_cases),'gap_pairs_primary',len(cases))
    for label,dates in [('development',DEV),('later',LATE)]:
        full_o,_,_=stats([c for c in all_cases if c['date'] in dates],all_flags,dates)
        dedup_o,_,_=stats([c for c in cases if c['date'] in dates],flags,dates)
        print('DUPLICATE_SCORE',label,'all_rows_O_ms',float(full_o/1e6),'dedup_primary_O_ms',float(dedup_o/1e6),'difference_ms',float((dedup_o-full_o)/1e6))
        allp,_,_=match([c for c in all_cases if c['date'] in dates],all_flags)
        alld=defaultdict(list)
        for e,c in allp: alld[e['date']].append(e['res']-c['res'])
        allpair=sum((Fraction(sum(alld[d]),len(alld[d])) if alld[d] else Fraction() for d in dates),Fraction())/len(dates)
        allrng=random.Random(a.seed+(0 if label=='development' else 1)); allnull=[]
        for _ in range(a.shifts):
            value=Fraction()
            for d in dates:
                vals=alld[d]; value+=Fraction(sum(x if allrng.getrandbits(1) else -x for x in vals),len(vals)) if vals else 0
            allnull.append(value/len(dates))
        allmedian=sorted(allnull)[(a.shifts-1)//2]; allpval=Fraction(1+sum(v>=allpair for v in allnull),1+a.shifts)
        print('ALL_ROWS_PAIR_SENSITIVITY',label,'matched',len(allp),'O_ms',float(allpair/1e6),'M_ms',float(allmedian/1e6),'E_ms',float((allpair-allmedian)/1e6),'p',float(allpval))
        ps,unmatched_e,unmatched_c=match([c for c in cases if c['date'] in dates],flags)
        per=defaultdict(list)
        for e,c in ps: per[e['date']].append(e['res']-c['res'])
        obs=sum((Fraction(sum(per[d]),len(per[d])) if per[d] else Fraction() for d in dates),Fraction())/len(dates)
        rng=random.Random(a.seed+(0 if label=='development' else 1)); null=[]
        for _ in range(a.shifts):
            v=Fraction()
            for d in dates:
                vals=per[d]; signs=[rng.getrandbits(1) for _ in vals]
                if vals: v+=Fraction(sum(x if s else -x for x,s in zip(vals,signs)),len(vals))
            null.append(v/len(dates))
        q=sorted(null); med=q[(a.shifts-1)//2]; p=Fraction(1+sum(x>=obs for x in null),1+a.shifts)
        print('PAIR_PANEL',label,'dates',len(dates),'matched',sum(map(len,per.values())),'unmatched_entry',unmatched_e,'unmatched_control',unmatched_c,'O_ms',float(obs/1e6),'M_ms',float(med/1e6),'E_ms',float((obs-med)/1e6),'p',float(p),'useful_E_ge_1ms',obs-med>=1_000_000,'support',obs-med>=1_000_000 and p<Fraction(1,20))
        for d in dates: print('PAIR_DATE',label,d,'n',len(per[d]),'diff_ms',float(Fraction(sum(per[d]),len(per[d]))/1e6) if per[d] else 'NA')
        if a.details:
            for e,c in ps: print('PAIR',label,e['date'],e['rec'],e['role'],e['line'],e['gap'],c['line'],c['gap'],e['x'],c['x'],e['res'],c['res'])
        panel(label,dates,[c for c in cases if c['date'] in dates],flags,trains,windows,a.shifts,a.seed+(0 if label=='development' else 1))
    if a.details:
        print('ALL_CASES',len(cases)); print('ALL_ROW_IDS',','.join(str(r['line']) for r in kept))
if __name__=='__main__': main()
