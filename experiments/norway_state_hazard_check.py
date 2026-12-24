import csv, sys, json
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from itertools import product

active={"SON 05","MFAS","LFAS","LFAS-DS","Killer whale sound PB"}
controls={"Control approach","Noise control PB"}
rows=defaultdict(dict)
with open(sys.argv[1],newline='',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        tag=r['tagid'].strip(); d=Decimal(r['sfromtot'].strip()); sec=int(d.quantize(Decimal('1'),rounding=ROUND_HALF_EVEN))
        assert abs(d-sec)<=Decimal('.01') and sec%60==0
        k=sec//60
        assert k not in rows[tag]
        rows[tag][k]=(r['state'].strip(),r['experiment'].strip())

def labels_at(table, center):
    result=[]
    for minute in range(center-5,center+11):
        pair=table.get(minute)
        if pair is None or not pair[0]: return None
        result.append(pair[0])
    return result

def changed(a,b): return sum(a[i]!=a[i+1] for i in range(b-1))
def hit(history,last):
    return int(any(history[5]!=history[j] for j in range(6,6+last)))
def category(n): return min(n,2)

events=[]
all_active_starts=0
low_match=0
for tag,table in rows.items():
    for minute,(_,phase) in table.items():
        if phase not in active or minute-1 not in table or table[minute-1][1]==phase: continue
        all_active_starts+=1
        hist=labels_at(table,minute)
        if hist is None: continue
        old_changes=category(changed(hist,5))
        matched=[]
        all_starts=[m for m,(_,p) in table.items() if p in active|controls and m-1 in table and table[m-1][1]!=p]
        for candidate,(state,phase0) in table.items():
            if phase0!='Baseline' or abs(candidate-minute)>120 or any(abs(candidate-m)<11 for m in all_starts): continue
            h=labels_at(table,candidate)
            if h is None or h[5]!=hist[5] or category(changed(h,5))!=old_changes: continue
            matched.append(h)
        if len(matched)<5:
            low_match+=1
            continue
        group='sw05_199_shared' if tag in ('sw05_199a','sw05_199b','sw05_199c') else tag
        y=hit(hist,10); base=sum(hit(h,10) for h in matched)/len(matched)
        base9=sum(hit(h,9) for h in matched)/len(matched)
        events.append((group,tag,minute,y,base,len(matched),hit(hist,9),base9))

groups=defaultdict(list); groups9=defaultdict(list)
for g,t,k,y,b,n,y9,b9 in events:
    groups[g].append(y-b); groups9[g].append(y9-b9)
means={g:sum(v)/len(v) for g,v in groups.items()}
obs=sum(means.values())/len(means) if means else None
pval=(sum(sum(x if bit==0 else -x for x,bit in zip(means.values(),signs))/len(means)>=obs-1e-15 for signs in product((0,1),repeat=len(means)))/(2**len(means))) if means else None
actual_control=[]
for tag,table in rows.items():
    for minute,(_,phase) in table.items():
        if phase not in controls or minute-1 not in table or table[minute-1][1]==phase: continue
        hist=labels_at(table,minute)
        if hist is not None: actual_control.append(hit(hist,10))
with open('experiments/norway-state-hazard-rows.csv',newline='',encoding='utf-8') as f:
    saved=list(csv.DictReader(f))
assert len(saved)==len(events)
for r in saved:
    key=(r['group'],r['tag'],int(r['k']))
    assert any(key==(g,t,k) and int(r['y'])==y and abs(float(r['ref'])-b)<1e-12 and int(r['n'])==n for g,t,k,y,b,n,_,_ in events)
print(json.dumps({'n_starts':all_active_starts,'n_scored':len(events),'abstentions_low_match':low_match,'group_mean_differences':means,'mean_rd':obs,'p':pval,'boundary_mean_rd':sum(sum(v)/len(v) for v in groups9.values())/len(groups9) if groups9 else None,'controls_scored':len(actual_control),'control_y':sum(actual_control)},sort_keys=True))
