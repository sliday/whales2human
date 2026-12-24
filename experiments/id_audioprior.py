"""Chronological median calibration for fixed masked #2130 forecasts."""
import csv
from itertools import product
from pathlib import Path
from statistics import median
import sys
import numpy as np
from sklearn.preprocessing import StandardScaler

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import id_blockreject as br


def write(label, rows):
    with (here/f'id-audioprior-{label}.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


features, x = br.inputs(Path(sys.argv[1]))
meta = br.read(Path(sys.argv[2]), '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
prior = br.read(Path(sys.argv[3]), '617ba50364b3ef16d556bdc5be8765dad3ebd20bd733a8ae8d179bdd9d8c14c4')
assert all(r['clip']==v['clip'] for r,v in zip(meta, features, strict=True))
day, label, block = (np.array([r[k] for r in meta]) for k in ('day','label','component'))
assert len(set(zip(day,block)))==len(set(block))
dates = sorted(set(day))[1:-1]
assert dates[-1]==br.dates[-1]
ref = {(r['arm'],r['method'],r['omit'],r['clip']): r for r in prior}
slots, forecasts, summary = [], [], []
for arm, method in product(('raw','purge'), ('full','profile')):
    data = x if method=='full' else x[:,10:]
    rows = []
    for omit in sorted({v['omit'] for v in prior}):
        history = []
        for d in dates:
            train = (day<d)&(label!=omit)
            if arm=='purge':
                train &= ~np.isin(block,block[(day<d)&(label==omit)])
            assert len(set(label[train]))>=3
            test = np.flatnonzero(day==d)
            winners, probs = br.classify(data,label,train,test)
            z = StandardScaler().fit(data[train]).transform(data)
            current = []
            for i,w,p in zip(test,winners,probs,strict=True):
                dist = np.linalg.norm(z[train&(label==w)]-z[i],axis=1)
                known = label[i] in label[train]
                clean = arm=='raw' or omit not in label[block==block[i]]
                r = dict(arm=arm,method=method,omit=omit,day=d,clip=meta[i]['clip'],
                         label=label[i],winner=w,prob=float(p),near=-float(dist.min()),
                         known=int(known),correct=int(w==label[i]),calibrate=int(known and clean))
                forecasts.append(r)
                if r['calibrate']:
                    current.append(r)
                key = arm,method,omit,r['clip']
                if key not in ref:
                    continue
                v = ref.pop(key)
                assert all(str(r[k])==v[k] for k in ('winner','known','correct','label','day'))
                assert all(abs(r[k]-float(v[k]))<1e-10 for k in ('prob','near'))
                for drop in ['']+dates[:-1]:
                    cal = [h for h in history if h['day']!=drop]
                    days = len({h['day'] for h in cal})
                    ok = days>=2
                    s = dict(**r,drop=drop,days=days,n=len(cal),forced=int(ok),
                             fixed=int(ok and p>=.90))
                    for metric in ('prob','near'):
                        cut = median(h[metric] for h in cal) if ok else ''
                        s[metric+'_cut'] = cut
                        s[metric+'_pass'] = int(ok and r[metric]>=cut)
                    if not drop:
                        slots.append(s)
                    rows.append(s)
            history.extend(current)
    for cut, val in [('all','')]+[(a,d) for a in ('day','omit_eval') for d in br.dates[1:]]+[
            ('omit_cal',d) for d in dates[:-1]]:
        pool = [s for s in rows if s['drop']==(val if cut=='omit_cal' else '')
                and (cut!='day' or s['day']==val) and (cut!='omit_eval' or s['day']!=val)]
        for rule in ('forced','fixed','prob_pass','near_pass'):
            available = [s for s in pool if s['forced']]
            yes = [s for s in pool if s[rule]]
            hits = sum(s['correct'] for s in yes)
            named = sum(s['known'] for s in yes)
            summary.append(dict(arm=arm,method=method,cut=cut,value=val,rule=rule,
                slots=len(pool),available=len(available),known=sum(s['known'] for s in available),
                hidden=sum(1-s['known'] for s in available),hits=hits,wrong=named-hits,
                false_hidden=len(yes)-named,refused_available=len(available)-len(yes),
                unavailable=len(pool)-len(available),refused_total=len(pool)-len(yes)))
assert not ref and len(slots)==1084
write('forecasts',forecasts)
write('slots',slots)
write('summary',summary)
