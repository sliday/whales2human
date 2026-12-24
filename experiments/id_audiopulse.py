"""Leave each detected pulse out of the test profile without refitting."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import sys
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path[:0] = [str(here),str(here/'s07-join-audit')]
import id_blockreject as br
from common import read_pcm


def write(key,rows):
    with (here/f'id-audiopulse-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


features,x = br.inputs(root)
meta = br.read(here/'id-audioindependence-components.csv',
               '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
prior = br.read(here/'id-audioprior-slots.csv',
                'f0097bed6aa1a25066f801e627c5af7d75e261ee0e3e7a4b4960b7e2f5bf535d')
assert all(r['clip']==v['clip'] for r,v in zip(meta,features,strict=True))
day,label,block = (np.array([r[k] for r in meta]) for k in ('day','label','component'))
marks = defaultdict(list)
for r in br.read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[r['clip']].append(int(r['local']))
paths = {str(i):root/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
variants = {}
for i,row in enumerate(meta):
    key = row['clip']
    pcm,rate = read_pcm(str(paths[key]))
    assert rate==44100 and pcm.shape[1]==1
    curves = []
    for t in marks[key]:
        v = pcm[t-88:t+353,0].astype(float)
        assert len(v)==441
        c = np.correlate(v-v.mean(),v-v.mean(),'full')[440:]
        curves.append(abs(c[lags])/c[0] if c[0] else np.zeros(len(lags)))
    profiles = [np.maximum.reduceat(np.mean([v for j,v in enumerate(curves) if j!=cut],axis=0),starts)
                for cut in range(-1,len(curves))]
    np.testing.assert_allclose(profiles[0],x[i,10:],rtol=0,atol=1e-12)
    z = np.tile(x[i],(len(profiles),1))
    z[1:,10:] = profiles[1:]
    variants[key] = z

groups = defaultdict(list)
for r in prior:
    groups[r['arm'],r['method'],r['day'],r['omit']].append(r)
trace,slots = [],[]
for (arm,method,d,omit),rows in groups.items():
    train = (day<d)&(label!=omit)
    if arm=='purge':
        train &= ~np.isin(block,block[(day<d)&(label==omit)])
    start = 0 if method=='full' else 10
    scaler = StandardScaler().fit(x[train,start:])
    model = LogisticRegression(solver='liblinear',multi_class='ovr',class_weight='balanced',
                               C=1,random_state=1,max_iter=500,tol=.0001)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',FutureWarning)
        model.fit(scaler.transform(x[train,start:]),label[train])
    for r in rows:
        key = r['clip']
        p = model.predict_proba(scaler.transform(variants[key][:,start:]))
        w = model.classes_[p.argmax(axis=1)]
        values = np.sort(p,axis=1)
        assert w[0]==r['winner'] and abs(values[0,-1]-float(r['prob']))<1e-10
        assert int(r['known'])==int(r['label'] in model.classes_)
        base = dict(arm=arm,method=method,day=d,omit=omit,clip=key,label=r['label'],winner=w[0])
        same = (w==w[0])&(values[:,-1]>values[:,-2])
        assert same[0]
        for j in range(1,len(w)):
            trace.append(dict(base,position=j,alternate=w[j],prob=values[j,-1],same=int(same[j])))
        slots.append(dict(base,known=int(r['known']),hit=int(r['correct']),available=int(r['forced']),
                          prob=float(r['prob']),gap=values[0,-1]-values[0,-2],cuts=len(w)-1,
                          stable=int(same.all()),fixed=int(values[0,-1]>=.90),
                          safe=int(same.all() and values[:,-1].min()>=.90)))
assert len(slots)==1084
write('trace',trace)
write('slots',slots)
decisions,summary = [],[]
for arm,method,support,gate in product(('raw','purge'),('full','profile'),('common','all'),('forced','fixed')):
    pool = [s for s in slots if s['arm']==arm and s['method']==method and (support=='all' or s['available'])]
    assert len(pool)==(253 if support=='common' else 271)
    bins = defaultdict(list)
    for r in pool:
        bins[r['day'],r['omit']].append(r)
    panel = dict(arm=arm,method=method,support=support,gate=gate)
    records = []
    for g in bins.values():
        keep = 'stable' if gate=='forced' else 'safe'
        yes = [r for r in g if gate=='forced' or r['fixed']]
        k = sum(r[keep] for r in yes)
        for r in g:
            row = dict(r,support=support,gate=gate,quota=k,base=int(r in yes),pulse=r[keep])
            for metric in ('prob','gap'):
                higher = sum(z[metric]>r[metric] for z in yes)
                ties = sum(z[metric]==r[metric] for z in yes)
                row[metric+'_keep'] = max(0,min(1,(k-higher)/ties)) if r in yes else 0
            records.append(row)
        for key in ('pulse','prob_keep','gap_keep'):
            assert abs(sum(r[key] for r in records[-len(g):])-k)<1e-10
    decisions.extend(records)
    cuts = [('all','')]+[(a,v) for a,key in [('day','day'),('drop_day','day'),('drop_mask','omit'),
                                           ('drop_label','label')] for v in sorted({r[key] for r in pool})]
    for cut,v in cuts:
        g = [r for r in records if cut=='all' or (cut=='day' and r['day']==v)
             or (cut=='drop_day' and r['day']!=v) or (cut=='drop_mask' and r['omit']!=v)
             or (cut=='drop_label' and r['label']!=v)]
        for rule in ('base','pulse','prob_keep','gap_keep'):
            hits = sum(r[rule]*r['hit'] for r in g)
            wrong = sum(r[rule]*(r['known']-r['hit']) for r in g)
            hidden = sum(r[rule]*(1-r['known']) for r in g)
            total = hits+wrong+hidden
            summary.append(dict(panel,cut=cut,value=v,rule=rule,n=len(g),accepted=total,hits=hits,
                                wrong=wrong,hidden=hidden,held=len(g)-total))
write('decisions',decisions)
write('summary',summary)
