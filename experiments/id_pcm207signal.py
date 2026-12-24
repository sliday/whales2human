"""Clip 207 lag and autocorrelation exchanges in chronological #2221."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path

import sys
import numpy as np

here = Path(__file__).resolve().parent
release = Path(sys.argv[2]).resolve()
for name,sha in [('id_runoff','57b047c2389781c91b70cc13b838c18d3f871c9bf36bfcaa35963f5e7fcd9ee3'),
                 ('id_runoffmask','6106bf4ad2cc01156ae62bb31c7d47dbe335613ef1eb0ef1a7d036c6047acaa2')]:
    if sha256((release/(name+'.py')).read_bytes()).hexdigest()!=sha:
        raise ValueError(name)
sys.path.insert(0,str(release))
from id_runoffmask import clip,day,y,block,read,predict,direct,pos


def write(key,rows):
    with (here/f'id-pcm207signal-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from collections import defaultdict
from id_runoff import x
from sklearn.linear_model import LogisticRegression

def size(ix):
    pairs = list(zip(y[ix],block[ix]))
    counts = Counter(pairs)
    return np.array([counts[r] for r in pairs])


def fit(ix,features):
    ids = np.flatnonzero(ix)
    sz = size(ix)
    i,j = np.triu_indices(len(ids),1)
    i,j = i[day[ids[i]]!=day[ids[j]]],j[day[ids[i]]!=day[ids[j]]]
    a = y[ix]
    same = a[i]==a[j]
    code = np.unique(a,return_inverse=True)[1]
    cell = np.minimum(code[i],code[j])*len(ids)+np.maximum(code[i],code[j])
    mass = 1./(sz[i]*sz[j])
    w = mass/np.bincount(cell,weights=mass)[cell]
    assert set(same)=={True,False}
    for s in (True,False):
        w[same==s] *= len(ids)/(2*w[same==s].sum())
    d = abs(features[ids[i]]-features[ids[j]])
    mu = np.average(d,axis=0,weights=w)
    sd = np.sqrt(np.average((d-mu)**2,axis=0,weights=w))
    sd[np.ptp(d,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    return model,mu,sd


def gallery(fitted,ix,features):
    model,mu,sd = fitted
    delta = abs(x[q,None,:]-features[ix]).reshape(-1,x.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),-1)
    sz = size(ix)
    out = []
    for name in sorted(set(y[ix])):
        scores = []
        for date in sorted(set(day[ix&(y==name)])):
            match = (y[ix]==name)&(day[ix]==date)
            scores.append(np.average(prob[:,match],weights=1./sz[match],axis=1))
        out.append(np.mean(scores,axis=0))
    return np.unique(y[ix]),np.array(out).T


audit = read(Path(sys.argv[3]),'100207dd8d47a009dc08f90d6cf31a5f609c89acf20f3b4ced44ad2e184c1295')
previous = Path(sys.argv[4])
stages = read(previous/'id-pcm207-stages.csv','9483856e0ca4d91cd4b1efe722881b1c66e65a860367e6411d51e9d1fc51c2d9')
swaps = read(previous/'id-pcm207-swaps.csv','2c1efd2367ce63e47556e73634b3f312ee9cf95db9026a79ad68d32f297d8f7e')
marks = read(Path(sys.argv[5]),'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
published = read(release/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
targets = {int(r['clip']) for r in audit if r['mode']=='tied' and r['status']=='optional_drop'}
assert set(clip[block==200])=={200,207}
for c in [204,206,207,208]:
    m, = [r for r in marks if int(r['clip'])==c]
    assert int(m['lag'])==x[pos[c],39]
    print(c,m['lag'],m['samples'])
batches = defaultdict(list)
for r in published:
    if r['omit']=='none' and r['date']>'2005-02-02':
        batches[r['date']].append(pos[int(r['clip'])])


def classify(train,base,z):
    names,scores = gallery(fit(train,z),base,x)
    groups = defaultdict(list)
    rows = []
    for i,(j,s) in enumerate(zip(q,scores)):
        a,b = np.argsort(-s,kind='stable')[:2]
        assert s[a]>s[b] and y[j] in names
        groups[tuple(sorted([names[a],names[b]]))].append(i)
        rows.append(dict(date=day[j],clip=clip[j],component=block[j],actual=y[j],
                         first=names[a],second=names[b],top=s[a],gap=s[a]-s[b]))
    for (a,b),ids in groups.items():
        prob = direct(base&np.isin(y,[a,b]),q[ids])
        for i,p in zip(ids,prob):
            r = rows[i]
            win = b if p>.5 else a if p<.5 else r['first']
            r.update(p_prior=p,gate=win if r['top']>=.8 and r['first']==win else '')
    return rows


decisions,summary = [],[]
for bg,partner in [(22,True),(25,False),(22,False)]:
    excluded = targets-({197,200,207,208} if bg==22 else {207})
    for donor in ([204,206,208] if bg==22 else [204,206]):
        arms = defaultdict(list)
        for date,indices in sorted(batches.items()):
            q = np.array(indices)
            base = (day<date)&~np.isin(clip,list(excluded))
            full = base if partner else base&(clip!=200)
            cut = full&(clip!=207)
            assert cut[pos[donor]] and full[pos[207]]
            assert set(y[cut])==set(y[base])
            for group,cols in [('keep',None),('drop',None),('lag',slice(39,40)),
                               ('bins',slice(9,39)),('both',slice(9,40))]:
                z = x.copy()
                if cols:
                    z[pos[donor],cols] = x[pos[207],cols]
                rows = classify(full if group=='keep' else cut,base,z)
                for r in rows:
                    if r['clip'] in [213,219] and (bg==25 or partner) and group in ['keep','drop','both']:
                        ref = ([a for a in swaps if a['part']=='pulse' and int(a['donor'])==donor]
                               if cols else [a for a in stages if a['code']==('000' if group=='keep' else '100')])
                        old, = [a for a in ref if int(a['clip'])==r['clip'] and int(a['bg'])==bg]
                        assert all(abs(float(old[f])-r[f])<1e-12 for f in ('top','p_prior'))
                        assert old['gate']==r['gate']
                    arms[group].append(r)
        key = dict(bg=bg,keep200=int(partner),donor=donor,lag=int(x[pos[donor],39]))
        for group,rows in arms.items():
            for r,old in zip(rows,arms['drop']):
                assert r['clip']==old['clip']
                r.update(drop_gate=old['gate'])
                decisions.append(dict(**key,group=group,**r))
            subsets = {t:[r for r in rows if r['date']==t] for t in batches}
            subsets['focus'] = [r for r in rows if r['clip'] in (213,219)]
            subsets['rest'] = [r for r in subsets['2005-02-03'] if r['clip'] not in (213,219)]
            subsets['later'] = [r for r in rows if r['date']>'2005-02-03']
            for name,pool in subsets.items():
                a = np.array([r['actual'] for r in pool])
                pred = np.array([r['gate'] for r in pool])
                old = np.array([r['drop_gate'] for r in pool])
                wrong = (pred!='')&(pred!=a)
                before = (old!='')&(old!=a)
                summary.append(dict(**key,group=group,scope=name,n=len(pool),blocks=len({r['component'] for r in pool}),
                                    hits=sum(pred==a),errors=sum(wrong),abstain=sum(pred==''),
                                    lost=sum((old==a)&(pred!=a)),gained=sum((old!=a)&(pred==a)),
                                    resolved=sum(before&~wrong),introduced=sum(~before&wrong)))
write('decisions',decisions)
write('summary',summary)
