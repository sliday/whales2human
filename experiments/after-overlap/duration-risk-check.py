"""Independent source-to-ledger replay of T-1806 duration-aware clocks.

Uses direct scans and plain dictionaries; does not import either scorer.
"""
import argparse, csv, hashlib, math, statistics
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

SHA="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
VIEWS="sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw115b sw134a".split()
BIN=.25; NB=120; MS2=D('.002'); MS10=D('.010')

def num(s):
    try: x=D(s.strip())
    except Exception: return None
    return x if x.is_finite() else None

def read(path):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA: raise SystemExit('retag checksum mismatch')
    out=[]
    for line,r in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines()),2):
        tag=r['Tag'].strip(); start=num(r['TsTo']); n=num(r['nClicks'])
        if start is None or n is None or n<3: continue
        gaps=[num(r.get(f'ICI{i}','')) for i in range(1,min(int(n)-1,40)+1)]
        if any(g is None or g<=0 for g in gaps): continue
        f=num(r.get('Focal','')); w=num(r.get('Whale',''))
        focal=None if f is None else int(f)
        voice='W' if focal==1 else f'{focal}:{w}'
        clicks=[start]
        for g in gaps: clicks.append(clicks[-1]+g)
        out.append(dict(line=line,date=tag[2:5],tag=tag,rec=r['REC'].strip(),f=focal,v=voice,
                        t=start,click=clicks,ipi=None))
    return out

def disputed(cs):
    by=defaultdict(lambda:defaultdict(list))
    for c in cs: by[c['date']][c['tag']].append(c)
    for tags in by.values():
      names=sorted(tags)
      for i,a in enumerate(names):
       for b in names[i+1:]:
        pairs=[]
        for x in tags[a]:
         for y in tags[b]:
          if len(x['click'])!=len(y['click']): continue
          gx=[q-p for p,q in zip(x['click'],x['click'][1:])]; gy=[q-p for p,q in zip(y['click'],y['click'][1:])]
          if all(abs(p-q)<=MS2 for p,q in zip(gx,gy)): pairs.append((x,y,y['t']-x['t']))
        if not pairs: continue
        offsets=[round(float(z[2])) for z in pairs]; mode=max(set(offsets),key=offsets.count); count=offsets.count(mode)
        for x,y,delta in pairs:
         if x['f']==y['f']==1 and (count<5 or abs(delta-D(mode))<=D('1.5')): x['bad']=y['bad']=True

def copy(a,b,now):
    x=[t for t in a['click'] if t<=now]; y=[t for t in b['click'] if t<=now]
    if sum(any(abs(p-q)<=MS2 for q in y) for p in x)>=2:return True
    return len(x)==len(y)>=3 and all(abs((x[i+1]-x[i])-(y[i+1]-y[i]))<=MS2 for i in range(len(x)-1))

def records(cs):
    by=defaultdict(list)
    for c in cs: by[c['date'],c['tag'],c['rec']].append(c)
    recs={}
    for key,rows in by.items():
        rows.sort(key=lambda c:(c['t'],c['line']))
        for i,c in enumerate(rows):
            c['prevs']=None
            own=[q for q in rows[:i] if q['v']==c['v']]
            if own:c['prevs']=float(c['t']-own[-1]['t'])
            # previous-gap for the duration model uses the preceding coda end
            c['prevend']=float(c['t']-own[-1]['click'][-1]) if own else None
            near=[q for q in rows if abs(float(q['t']-c['t']))<=1]
            c['clean']=not c.get('bad') and all(q['v']==c['v'] for q in near)
        recs[key]=rows
    return recs

def outcome(rows,t,deadline):
    q=[c for c in rows if c['t']>t and c['t']<=deadline]
    return min(q,key=lambda c:(c['t'],c['line'])) if q else None

def starts(rows,x,low,high): return [q for q in rows if q is not x and low<=q['t']<=high]

def make_cases(recs):
    pairs=[]; anchors=[]
    for key,rows in recs.items():
      for x in rows:
        if x['f']==1 and not x.get('bad'):
            prior=any(q['f']==0 and x['t']-15<=q['t']<=x['t']-MS10 for q in rows)
            near=any(q['f']!=1 and abs(q['t']-x['t'])<MS10 for q in rows if q is not x)
            win=starts(rows,x,x['t']+MS10,x['t']+1)
            if prior and not near and not any(q['f'] is None for q in win):
                joined=[q for q in win if q['f']==0]
                real=[q for q in joined if not copy(q,x,x['t']+1)]
                if not joined or real:
                    y=outcome(rows,x['t']+1,x['t']+16)
                    newcomer=bool(y and y['f']==0 and (not [q for q in rows if q['v']==y['v'] and q['t']<=x['t']+1] or
                                    x['t']+1-max(q['t'] for q in rows if q['v']==y['v'] and q['t']<=x['t']+1)>30))
                    anchors.append(dict(xdate=x['date'],t=x['t'],line=x['line'],cue=int(bool(real)),y=None if not y or y['f'] is None else 1-y['f'],
                                        wait=float(y['t']-(x['t']+1)) if y else 15,new=newcomer))
        if x['f'] is None or (x['f']==1 and x.get('bad')): continue
        if any(q['t']<=x['t'] and q is not x and x['t']-1<=q['t'] for q in rows): continue
        near=[q for q in rows if q is not x and q['f']!=x['f'] and abs(q['t']-x['t'])<MS10]
        win=[q for q in rows if q is not x and q['f']!=x['f'] and x['t']+MS10<=q['t']<=x['t']+1]
        if near or any(q['f'] is None for q in win): continue
        real=[q for q in win if not copy(q,x,x['t']+1) and not(q['f']==1 and q.get('bad'))]
        if not real: continue
        if not any(q['f']==1-x['f'] and x['t']-15<=q['t']<=x['t']-MS10 for q in rows): continue
        y=outcome(rows,x['t']+1,x['t']+16)
        pairs.append(dict(date=x['date'],tag=x['tag'],rec=x['rec'],line=x['line'],cue=.5 if x['f']==1 else -.5,
                          x=x,join=real[0],y=y,rows=rows))
    return pairs,anchors

def pace(v,med): return 2 if v is None or v>15 else (0 if v<=med else 1)

def model(train, allcs, anchors, positive_only=False):
    info={}
    byown=defaultdict(list); recmax={}
    for c in allcs:
        byown[c['date'],c['tag'],c['rec'],c['v']].append(c)
        rk=(c['date'],c['tag'],c['rec']); recmax[rk]=max(recmax.get(rk,float('-inf')),float(c['t']))
    for own in byown.values():
        own.sort(key=lambda c:(c['t'],c['line']))
        for i,c in enumerate(own):
            end=float(c['click'][-1]); prev=float(c['t']-own[i-1]['click'][-1]) if i else None
            nxt=own[i+1] if i+1<len(own) else None
            if nxt and float(nxt['t'])>end: span=float(nxt['t'])-end; ev=span<30
            elif nxt: span=max(0,float(nxt['t'])-end); ev=False
            else: span=min(30,max(0,recmax[c['date'],c['tag'],c['rec']]-end)); ev=False
            info[id(c)]=(end,prev,span,ev)
    med={}; rates={}
    for cls in (0,1):
        mine=[c for c in train if c['f']==1-cls and c['clean'] and not c.get('bad')]
        if positive_only:
            mine = [c for c in mine if info[id(c)][2] > 0]
        vals=[info[id(c)][1] for c in mine if info[id(c)][1] is not None and info[id(c)][1]<=15]
        med[cls]=statistics.median(vals) if vals else 0
        grouped=[[],[],[]]
        for c in mine: grouped[pace(info[id(c)][1],med[cls])].append(c)
        def table(panel):
            ev=[0]*NB; gone=[0]*(NB+1); censor=[0]*NB
            for c in panel:
                _,_,span,event=info[id(c)]; b=min(int(span/BIN),NB); gone[b]+=1
                if b<NB:(ev if event else censor)[b]+=1
            risk=[]; left=len(panel)
            for b in range(NB):risk.append(left-censor[b]/2);left-=gone[b]
            return ev,risk
        be,br=table(mine); base=[e/r if r else 0 for e,r in zip(be,br)]
        for g,panel in enumerate(grouped):
            ee,rr=table(panel); rates[cls,g]=[-math.log(1-min((e+10*b)/(r+10),.99))/BIN for e,b,r in zip(ee,base,rr)]+[0]
    plain=[k for k in anchors if k['cue']==0]
    newcomer=sum(k['new'] for k in plain)/sum(k['wait'] for k in plain) if plain else 0
    return med,rates,newcomer,info

def prob(case,trained,allcs,anchors):
    med,rates,newcomer,info=trained; now=float(case['x']['t']+1); deadline=now+15; tracks=[]
    rows=case['rows']
    voices=sorted(set(c['v'] for c in rows))
    for v in voices:
        own=[c for c in rows if c['v']==v and c['t']<=case['x']['t']+1]
        if not own:continue
        c=own[-1]; end=float(c['click'][-1]); age=now-end
        if age>30:continue
        prev=float(c['t']-own[-2]['click'][-1]) if len(own)>1 else None
        cls=1-c['f']; tracks.append((cls,age,rates[cls,pace(prev,med[cls])]))
    cuts={0,15}
    for _,age,_ in tracks:
        for b in range(NB+1):
            z=b*BIN-age
            if 0<z<15:cuts.add(z)
    cuts=sorted(cuts); alive=1; won=[0,0]
    for a,b in zip(cuts,cuts[1:]):
        mid=(a+b)/2; rr=[0,newcomer]
        for cl,age,curve in tracks:
            if age+mid>=0:rr[cl]+=curve[min(int((age+mid)/BIN),NB)]
        total=sum(rr)
        if total:
            lost=alive*-math.expm1(-total*(b-a)); won[0]+=lost*rr[0]/total;won[1]+=lost*rr[1]/total;alive-=lost
    return won[1]/sum(won) if sum(won) else .5

def offset(probability):
    # T-1806 bounds only the regression offset. Compare raw clocks above.
    p = max(0.01, min(probability, 0.99))
    return math.log(p) - math.log1p(-p)


def slope(rows):
    a=b=0.0
    for _ in range(100):
        g0=g1=h00=h01=h11=0.0
        for y,x,p0 in rows:
            z=max(-700,min(700,p0+a+b*x)); p=1/(1+math.exp(-z)); v=p*(1-p)
            g0+=y-p;g1+=(y-p)*x;h00+=v;h01+=v*x;h11+=v*x*x
        det=h00*h11-h01*h01
        if det<1e-13:raise ValueError('singular logistic design')
        da=(h11*g0-h01*g1)/det;db=(h00*g1-h01*g0)/det
        da=max(-2,min(2,da));db=max(-2,min(2,db));a+=da;b+=db
        if abs(da)+abs(db)<1e-11:return b
    raise ValueError('independent logistic fit failed')

def main(src, ledger, positive_only=False):
    cs=read(Path(src)/'retag.csv'); disputed(cs)
    chosen=[]; seen=set()
    for c in sorted((q for q in cs if q['tag'] in VIEWS),key=lambda q:q['line']):
        dup=False
        for q in chosen:
            if (q['tag'],q['rec'],q['v'])==(c['tag'],c['rec'],c['v']) and abs(q['t']-c['t'])<=MS2 and len(q['click'])==len(c['click']):
                if all(abs((b-a)-(d-e))<=MS2 for a,b,d,e in zip(q['click'],q['click'][1:],c['click'],c['click'][1:])):dup=True;break
        if not dup:chosen.append(c)
    recs=records(chosen); pairs,anchors=make_cases(recs)
    good=[]
    for k in pairs:
        y=k['y']
        if y is None or y['f'] is None:
            k['status']='censored:no-next' if y is None else 'censored:unlabelled';continue
        own=[c for c in k['rows'] if c['v']==y['v'] and c['t']<=k['x']['t']+1]
        if own and own[-1]['click'][-1]>y['t']:k['status']='censored:own-coda-active';continue
        k['status']='scored:y'+str(1-y['f']);k['yval']=1-y['f'];good.append(k)
    with Path(ledger).open(encoding='utf-8-sig',newline='') as f: led=list(csv.DictReader(f))
    def key(k):return (k['date'],k['tag'],k['rec'],str(k['line']))
    srcmap={key(k):k for k in pairs}; ledmap={(r['date'],r['tag'],r['REC'],r['source_line']):r for r in led}
    missing=sorted(set(srcmap)-set(ledmap)); extra=sorted(set(ledmap)-set(srcmap)); diffs=[]
    dates=sorted({k['date'] for k in good})
    preds={}
    models={}
    def held(excluded):
        ex=frozenset(excluded)
        if ex not in models:
            train=[c for c in chosen if c['date'] not in ex]
            aa=[a for a in anchors if a['xdate'] not in ex]
            models[ex]=model(train,chosen,aa,positive_only)
        return models[ex]
    for k in good:
        pred=prob(k,held((k['date'],)),chosen,anchors)
        preds[key(k)]=pred
    delpreds={}
    for drop in dates:
        for k in good:
            if k['date']==drop:continue
            delpreds[key(k),drop]=prob(k,held((k['date'],drop)),chosen,anchors)
    for k in pairs:
        sk=key(k)
        if sk not in ledmap:continue
        r=ledmap[sk]
        if r['status']!=k['status']:diffs.append((sk,'status',r['status'],k['status']));continue
        if k['status'].startswith('scored:'):
            if int(r['status'][-1])!=k['yval']:diffs.append((sk,'outcome',r['status'],k['status']))
            if abs(float(r['p_nonwearer'])-preds[sk])>1e-7:diffs.append((sk,'p',r['p_nonwearer'],preds[sk]))
            for d in dates:
                if k['date']==d:continue
                col='p_drop_'+d
                if abs(float(r[col])-delpreds[sk,d])>1e-7:diffs.append((sk,col,r[col],delpreds[sk,d]))
    full=slope([(k['yval'],k['cue'],offset(preds[key(k)])) for k in good])
    jack=[]
    for d in dates:
        jack.append(slope([(k['yval'],k['cue'],offset(delpreds[key(k),d])) for k in good if k['date']!=d]))
    avg=sum(jack)/len(jack);se=math.sqrt((len(jack)-1)/len(jack)*sum((x-avg)**2 for x in jack)); t=2.178813
    print(f"independent rho_end={full:+.6f} jack95=[{full-t*se:+.6f},{full+t*se:+.6f}]")
    print(f"source rows={len(cs)} valid canonical={len(chosen)} source_pairs={len(pairs)} scored={len(good)}")
    print(f"ledger_rows={len(led)} missing={len(missing)} extra={len(extra)} disagreements={len(diffs)}")
    if missing:print('MISSING',missing[:10])
    if extra:print('EXTRA',extra[:10])
    if diffs:print('DIFF',diffs[:10])
    if missing or extra or diffs:
        raise SystemExit("source and case ledger disagree")
    if not missing and not extra and not diffs:print('All source case keys, outcomes, full-sample and jackknife held-date probabilities match.')

if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('input_dir')
    ap.add_argument('case_csv')
    ap.add_argument('--positive-only', action='store_true')
    a = ap.parse_args()
    main(a.input_dir, a.case_csv, a.positive_only)
