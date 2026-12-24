import csv, sys, json, itertools
from collections import defaultdict, Counter
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

EXPOSURE={"SON 05","MFAS","LFAS","LFAS-DS","Killer whale sound PB"}
CONTROL={"Control approach","Noise control PB"}
ALL=EXPOSURE|CONTROL

def load(path):
    tags=defaultdict(dict); bad=[]
    with open(path, newline='', encoding='utf-8-sig') as f:
        for n,r in enumerate(csv.DictReader(f),2):
            tag=r['tagid'].strip(); raw=r['sfromtot'].strip()
            x=Decimal(raw); sec=int(x.quantize(Decimal('1'),rounding=ROUND_HALF_EVEN))
            if abs(x-sec)>Decimal('.01') or sec%60:
                bad.append((n,tag,raw)); continue
            k=sec//60
            if k in tags[tag]: raise ValueError(f'duplicate minute key: {tag} {k}')
            tags[tag][k]=(r['state'].strip(),r['experiment'].strip())
    if bad: raise ValueError(f'unkeyable rows: {bad[:3]}')
    return tags

def starts_for(tags):
    out=defaultdict(list)
    for tag,rows in tags.items():
        for k,(state,lab) in rows.items():
            if lab in ALL and k-1 in rows and rows[k-1][1]!=lab:
                out[tag].append((k,lab))
    return out

def window(rows,k):
    ks=range(k-5,k+11)
    if any(j not in rows or not rows[j][0] for j in ks): return None
    return [rows[j][0] for j in ks]

def transitions(hist): return sum(a!=b for a,b in zip(hist,hist[1:]))
def band(n): return 0 if n==0 else (1 if n==1 else 2)
def outcome(hist,end=10): return int(any(hist[5+i]!=hist[5] for i in range(1,end+1)))

def process(tags):
    starts=starts_for(tags); out=[]; actual_controls=[]; reasons=Counter()
    for tag,rows in tags.items():
        events=starts[tag]; eventkeys=[k for k,_ in events]
        group='sw05_199_shared' if tag in {'sw05_199a','sw05_199b','sw05_199c'} else tag
        for k,lab in events:
            hist=window(rows,k)
            if hist is None:
                reasons['event incomplete/missing state']+=1; continue
            y=outcome(hist,10)
            if lab in CONTROL:
                actual_controls.append((group,tag,k,lab,y)); continue
            stratum=(hist[5],band(transitions(hist[:5])))
            pseudo=[]
            for q,(qlab) in rows.items():
                if q==k or qlab[1]!='Baseline' or abs(q-k)>120 or any(abs(q-e)<11 for e in eventkeys): continue
                ph=window(rows,q)
                if ph is None: continue
                if (ph[5],band(transitions(ph[:5])))!=stratum: continue
                pseudo.append((q,outcome(ph,10),outcome(ph,9)))
            if len(pseudo)<5:
                reasons['fewer than five matched pseudo-starts']+=1; continue
            out.append(dict(group=group,tag=tag,k=k,label=lab,y=y,ref=sum(p[1] for p in pseudo)/len(pseudo),n=len(pseudo),d=y-sum(p[1] for p in pseudo)/len(pseudo),y9=outcome(hist,9),ref9=sum(p[2] for p in pseudo)/len(pseudo),d9=outcome(hist,9)-sum(p[2] for p in pseudo)/len(pseudo),state=hist[5],changes=transitions(hist[:5])))
    groups=defaultdict(list)
    for r in out: groups[r['group']].append(r['d'])
    gd={g:sum(v)/len(v) for g,v in groups.items()}
    obs=sum(gd.values())/len(gd) if gd else None
    null=[sum(((-x if bit else x) for x,bit in zip(gd.values(),bits)))/len(gd) for bits in itertools.product((0,1),repeat=len(gd))] if gd else []
    p=sum(z>=obs-1e-15 for z in null)/len(null) if null else None
    loo={g:sum(v for h,v in gd.items() if h!=g)/(len(gd)-1) for g in gd if len(gd)>1}
    gd9=defaultdict(list)
    for r in out: gd9[r['group']].append(r['d9'])
    sens=sum(sum(v)/len(v) for v in gd9.values())/len(gd9) if gd9 else None
    result={'n_exposure_starts':sum(1 for evs in starts.values() for _,lab in evs if lab in EXPOSURE),'n_scored':len(out),'n_abstained':sum(reasons.values()),'groups':gd,'mean_rd':obs,'exact_one_sided_signflip_p':p,'leave_one_group_out':loo,'boundary_sensitivity_mean_rd':sens,'actual_controls':len(actual_controls),'control_y':sum(x[4] for x in actual_controls),'control_rate':sum(x[4] for x in actual_controls)/len(actual_controls) if actual_controls else None,'abstentions':dict(reasons)}
    return out,actual_controls,result

def main():
    tags=load(sys.argv[1]); rows,controls,res=process(tags)
    out=Path('experiments/norway-state-hazard-rows.csv')
    cols=['group','tag','k','label','state','changes','y','ref','n','d','y9','ref9','d9']
    with out.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=cols,lineterminator=chr(10));w.writeheader();w.writerows(rows)
    print(json.dumps(res,sort_keys=True))
    print('rows_file',out,'controls',controls)
if __name__=='__main__': main()
