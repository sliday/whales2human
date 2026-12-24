from __future__ import annotations
import argparse
import csv, hashlib, json
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_EVEN
from itertools import combinations
from pathlib import Path
import numpy as np

H_ROLES='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
H_DIAL='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
TAGS=set('sw'+x for x in '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'.split())
MODES=('drop_join','barrier','retain_other','whole_block_drop')
PLAN='experiments/intervening-call/third-role-plan.md'


def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def sym(g):
    if not (2<=len(g)<=40) or any(not x.is_finite() or x<=0 for x in g): return None
    ratio=(g[-1]*D(len(g)-1)/sum(g[:-1])).quantize(D('.000000001'),rounding=ROUND_HALF_EVEN)
    return 0 if ratio<D('.8') else 2 if ratio>D('1.25') else 1

def input_rows(rp,dp,roster_only=False):
    assert digest(rp)==H_ROLES,(rp,digest(rp))
    assert digest(dp)==H_DIAL,(dp,digest(dp))
    with rp.open(encoding='utf-8-sig',newline='') as f: raw=list(csv.DictReader(f))
    with dp.open(encoding='utf-8-sig',newline='') as f: dialog=list(csv.DictReader(f))
    # Existing #1853 section crosswalk. Only sw061b00 needs restoration.
    source_parts=[(D(r['TsTo']),r['REC'][6:9]) for r in dialog if r.get('REC','').startswith('sw061b')]
    dates={}
    with (Path(__file__).resolve().parents[2]/'tools/encounters.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            for v in r['views'].split():
                if v.startswith('S19A:'):
                    tag='sw'+v.split(':',1)[1]
                    dates[tag]=r['date']
    all_rows=[]
    for i,r in enumerate(raw,2):
        tag=r['Tag']
        panel='early' if dates[tag]<'2015-04-01' else 'late'
        n=int(r['nClicks'])
        gaps=[D(r[f'ICI{j}']) for j in range(1,n)] if n<=41 else []
        part=''
        if r['REC']=='sw061b00':
            choices={sec for t,sec in source_parts if abs(t-D(r['TsTo']))<=D('.0001')}
            if len(choices)!=1: raise ValueError(f'No unique S01 section at S19A row {i}')
            part=next(iter(choices))
        all_rows.append(dict(panel=panel,date=dates[tag],tag=tag,rec=r['REC'],part=part,
                         t=D(r['TsTo']),row=i,raw=int(r['Whale']),g=gaps,y=sym(gaps)))
    # The final replay screens all same-date tags. The first replay screened the roster only.
    roster_rows=[r for r in all_rows if r['tag'] in TAGS]
    by=defaultdict(list)
    for r in roster_rows if roster_only else all_rows:
        if r['raw'] in (1,2) and r['y'] is not None:
            by[(r['date'],len(r['g']))].append(r)
    bad=set()
    for group in by.values():
        for a,b in combinations(group,2):
            if a['tag']!=b['tag'] and all(abs(x-y)<D('.002') for x,y in zip(a['g'],b['g'])) and a['raw']==b['raw']==1:
                bad.update((a['row'],b['row']))
    return roster_rows,bad,len(bad),sum(r['row'] in bad for r in roster_rows)

def treatment_streams(rows,bad,mode):
    grouped=defaultdict(list)
    for r in rows: grouped[(r['date'],r['tag'],r['rec'],r['part'])].append(r)
    extra={(r['tag'],r['rec']) for r in rows if r['raw']>2}
    out=[]
    for key,block in sorted(grouped.items()):
        date,tag,rec,part=key
        if mode=='whole_block_drop' and (tag,rec) in extra: continue
        block=sorted(block,key=lambda r:(r['t'],r['row']))
        seg=[]
        def flush():
            nonlocal seg
            if seg: out.append((key,seg)); seg=[]
        for r0 in block:
            r=dict(r0)
            if mode in ('drop_join','barrier','whole_block_drop') and r['raw']>2:
                if mode=='barrier': flush()
                continue
            if mode=='retain_other' and r['raw']>2: r['role']=2
            else: r['role']=r['raw']
            if r['y'] is None or r['row'] in bad:
                flush(); continue
            if seg and not D(0)<r['t']-seg[-1]['t']<=D(10): flush()
            seg.append(r)
        flush()
    return out

def collect(streams):
    records=[]; all_n=0
    for key,seg in streams:
        for j in range(2,len(seg)):
            b,c,d=seg[j-2:j+1]
            all_n+=1
            if max(b['t']+sum(b['g']),c['t']+sum(c['g']))>d['t']-D('.1'): continue
            order=b['role']*100+c['role']*10+d['role']
            if order not in (121,211): continue
            records.append(dict(key=key,seg=seg,j=j,order=order,
                                loc=(key[0],key[1],key[2],key[3],b['row'],c['row'],d['row']),
                                vals=(b['y'],c['y'],d['y'])))
    return records,all_n

def conflict_rows(records,ys=None):
    out=[]
    for z in records:
        b,c,d=(z['vals'] if ys is None else (ys[(id(z['seg']),z['j']-2)],ys[(id(z['seg']),z['j']-1)],ys[(id(z['seg']),z['j'])]))
        if b!=c: out.append((z,b,c,d))
    return out

def score(cs):
    by={121:[0,0,0],211:[0,0,0]}
    for z,b,c,d in cs:
        q=by[z['order']]; q[0]+=1
        if z['order']==121:
            if d==b:q[1]+=1
            elif d==c:q[2]+=1
        else:
            if d==c:q[1]+=1
            elif d==b:q[2]+=1
    sc={o:((v[1]-v[2])/v[0] if v[0] else -1.0) for o,v in by.items()}
    return by,sc,min(sc.values())

def phase(streams,records,observed,include_inactive=False):
    rng=np.random.default_rng(1851)
    # Match #1853: keep streams with at least one clock-eligible triple, regardless of role order.
    active=set()
    for key,seg in streams:
        for j in range(2,len(seg)):
            b,c,d=seg[j-2:j+1]
            if max(b['t']+sum(b['g']),c['t']+sum(c['g']))<=d['t']-D('.1'):
                active.add(id(seg)); break
    triples=records
    sims=[]
    for _ in range(999):
        ys={}
        for key,seg in streams:
            if not include_inactive and id(seg) not in active: continue
            for role in sorted({r['role'] for r in seg}):
                ix=[i for i,r in enumerate(seg) if r['role']==role]
                vals=np.array([seg[i]['y'] for i in ix],dtype=np.int8)
                k=int(rng.integers(len(ix)))
                shifted=np.roll(vals,k)
                for i,v in zip(ix,shifted): ys[(id(seg),i)]=int(v)
        cs=conflict_rows(triples,ys)
        sims.append(score(cs)[2])
    arr=np.array(sims)
    return {'below':int(np.sum(arr<observed)),'equal':int(np.sum(arr==observed)),
            'above':int(np.sum(arr>observed)),
            'q025':float(np.quantile(arr,.025)),'median':float(np.quantile(arr,.5)),
            'q975':float(np.quantile(arr,.975))}

def main(rp,dp,outdir,historical=None):
    rows,bad,bad_all,bad_roster=input_rows(rp,dp,roster_only=historical=='roster-only')
    result={'input_hashes':{'roles':H_ROLES,'dialogues':H_DIAL},'plan':PLAN,'bad_wearer_rows_all_tags':bad_all,'bad_wearer_rows_in_roster':bad_roster,'panels':{}}
    if historical:
        result['historical']=historical
    details=[]
    for panel in ('early','late'):
        panelout={}; mode_records={}
        for mode in MODES:
            streams=[x for x in treatment_streams(rows,bad,mode) if x[0][0] in {r['date'] for r in rows if r['panel']==panel}]
            recs,nall=collect(streams); cs=conflict_rows(recs); by,sc,primary=score(cs)
            phaseout=phase(streams,recs,primary,include_inactive=historical is not None)
            dates=defaultdict(lambda:{'121':[0,0,0],'211':[0,0,0]})
            for z,b,c,d in cs:
                x=dates[z['key'][0]][str(z['order'])]; x[0]+=1
                if z['order']==121:
                    if d==b:x[1]+=1
                    elif d==c:x[2]+=1
                else:
                    if d==c:x[1]+=1
                    elif d==b:x[2]+=1
            loo={}
            for day in sorted(dates):
                dc=[x for x in cs if x[0]['key'][0]!=day]
                loo[day]=score(dc)[1]
            panelout[mode]={'streams':len(streams),'eligible_triples':len(recs),'all_consecutive_triples':nall,
                'conflicts':{str(k):v for k,v in by.items()},'scores':{str(k):v for k,v in sc.items()},
                'primary':primary,'phase':phaseout,'by_date':dict(dates),'leave_one_date_out':loo}
            mode_records[mode]=cs
            for z,b,c,d in cs:
                details.append({'panel':panel,'treatment':mode,'date':z['key'][0],'tag':z['key'][1],'REC':z['key'][2],
                    'part':z['key'][3],'rowB':z['loc'][4],'rowC':z['loc'][5],'rowD':z['loc'][6],
                    'role_order':z['order'],'B':b,'C':c,'D':d,'hit':'B' if d==b else 'C' if d==c else 'neither'})
        panelout['changed_vs_drop_join']={}
        base={z[0]['loc']:(z[1],z[2],z[3],z[0]['order']) for z in mode_records['drop_join']}
        for mode in MODES[1:]:
            cur={z[0]['loc']:(z[1],z[2],z[3],z[0]['order']) for z in mode_records[mode]}
            changed=[]
            for loc in sorted(set(base)|set(cur)):
                if base.get(loc)!=cur.get(loc): changed.append({'loc':loc,'baseline':base.get(loc),'treatment':cur.get(loc)})
            panelout['changed_vs_drop_join'][mode]={'n_changed':len(changed),'records':changed}
        result['panels'][panel]=panelout
    outdir.mkdir(parents=True,exist_ok=True)
    (outdir/'third-role-result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (outdir/'third-role-triples.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(details[0]) if details else ['panel','treatment','date','tag','REC','part','rowB','rowC','rowD','role_order','B','C','D','hit'],lineterminator='\n')
        w.writeheader(); w.writerows(details)
    for p,po in result['panels'].items():
        print(p)
        for m in MODES:
            x=po[m]; print(m,'streams',x['streams'],'eligible',x['eligible_triples'],'conflicts',x['conflicts'],'scores',x['scores'],'primary',round(x['primary'],6),'phase',x['phase'])
        print('changed', {k:v['n_changed'] for k,v in po['changed_vs_drop_join'].items()})

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Replay the four third-role stream treatments.')
    parser.add_argument('roles',type=Path)
    parser.add_argument('dialogues',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--historical',choices=('roster-only','all-streams'),help='Reconstruct a superseded replay.')
    args=parser.parse_args()
    main(args.roles,args.dialogues,args.output,args.historical)
