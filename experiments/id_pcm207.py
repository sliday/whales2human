"""Clip 207 stage and feature exchanges in chronological #2221."""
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
    with (here/f'id-pcm207-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import product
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
focus = read(Path(sys.argv[4]),'ecb275c6e195da7c8406a3b837c30eab4a436be8b6b943bffc70811e887471f8')
targets = {int(r['clip']) for r in audit if r['mode']=='tied' and r['status']=='optional_drop'}
q = np.array([pos[213],pos[219]])
assert all(day[q]=='2005-02-03') and all(y[q]=='5561')
past = day<'2005-02-03'
donors = [204,206,208]
assert set(clip[(day=='2005-02-02')&(y=='5130')])==set(donors+[207])
for c in donors+[207]:
    assert sum((block==block[pos[c]])&(y=='5130'))==1
    assert next(r for r in audit if int(r['clip'])==c)['label']=='5130'
with (release/'id-pooledlag-features.csv').open() as f:
    assert all(r['type']=='1+1+3' for r in csv.DictReader(f) if int(r['clip']) in donors+[207])


def classify(model,g,d):
    names,scores = gallery(model,g,x)
    result = []
    for i,s in enumerate(scores):
        a,b = np.argsort(-s,kind='stable')[:2]
        assert s[a]>s[b]
        first,second = names[a],names[b]
        pair = sorted([first,second])
        p = direct(d&np.isin(y,pair),q[i:i+1])[0]
        win = pair[1] if p>.5 else pair[0] if p<.5 else first
        gate = first if s[a]>=.8 and first==win else ''
        result.append(dict(clip=clip[q[i]],first=first,second=second,top=s[a],runner=s[b],
                           score5130=s[names=='5130'].item(),p_prior=p,threshold=int(s[a]>=.8),
                           agree=int(first==win),gate=gate))
    return result


stages,swaps,counts = [],[],[]
for bg,exclude in [(0,set()),(22,targets-{197,200,207,208}),(25,targets-{207})]:
    assert len(exclude)==bg
    base = past & ~np.isin(clip,list(exclude))
    cut = base & (clip!=207)
    for t,n in product(sorted(set(day[past])),sorted(set(y[past]))):
        cell = (day==t)&(y==n)
        counts.append(dict(bg=bg,date=t,name=n,keep=sum(cell&base),drop=sum(cell&cut)))
    masks = [base,cut]
    models = [fit(m,x) for m in masks]
    for v,g,d in product([0,1],repeat=3):
        data = classify(models[v],masks[g],masks[d])
        for r in data:
            stages.append(dict(bg=bg,code=f'{v}{g}{d}',**r))
            if v==g==d:
                subset = ([197,200,208] if bg==25 else [])+([207] if v else [])
                key = ' '.join(map(str,sorted(subset))) or 'none'
                ref, = [a for a in focus if int(a['other'])==min(bg,22) and a['subset']==key and int(a['clip'])==r['clip']]
                assert all(ref[f]==r[f] for f in ('first','second','gate'))
                assert all(abs(float(ref[f])-r[f])<1e-12 for f in ('top','p_prior'))
    for c in donors:
        if c in exclude:
            continue
        donor_mask = base&(clip!=c)
        names,check = predict(donor_mask,q)
        for part,cols in [('gaps',slice(0,9)),('pulse',slice(9,40)),('all',slice(0,40))]:
            z = x.copy()
            z[[pos[c],pos[207]],cols] = x[[pos[207],pos[c]],cols]
            fitted = fit(cut,z)
            if part=='all':
                # Compare independent whole-donor deletion using the same reduced gallery.
                roster,scores = gallery(fitted,donor_mask,x)
                np.testing.assert_array_equal(roster,names)
                np.testing.assert_allclose(scores,check,rtol=0,atol=1e-10)
            for r in classify(fitted,base,base):
                swaps.append(dict(bg=bg,donor=c,part=part,**r))
write('stages',stages)
write('swaps',swaps)
write('counts',counts)

# Recount stage contrasts and feature exchanges using only exported fields.
assert len(stages)==48 and len(swaps)==48
for row in stages+swaps:
    assert (row['first'],row['second'])==('5560','5561')
    assert (row['gate']=='5560')==(row['top']>=.8 and row['p_prior']<=.5)
for bg,c,v in product([0,22,25],[213,219],'01'):
    group = [r for r in stages if r['bg']==bg and r['clip']==c and r['code'][0]==v]
    assert len(group)==4
    for field in ('top','runner','p_prior','gate'):
        assert len({r[field] for r in group})==1
for part in ['gaps','pulse','all']:
    reduced = [r for r in swaps if r['bg'] and r['part']==part]
    print(part,len(reduced),sum(bool(r['gate']) for r in reduced))
