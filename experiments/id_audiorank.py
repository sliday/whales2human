"""Fixed-winner rank control for masked #1802 history and negative roles."""
from collections import defaultdict, Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_rejectpair as rp

def read(stem,digest):
    p = Path(sys.argv[1])/f'id-audioindependence-{stem}.csv'
    assert sha256(p.read_bytes()).hexdigest()==digest
    with p.open() as f:
        return list(csv.DictReader(f))

def write(stem,rows):
    with (here/f'id-audiorank-{stem}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def chance(n,b,k):
    total = sum(comb(b,j)*comb(n-b,k-j) for j in range(max(0,k-n+b),min(b,k)+1)
                if 30*(1+j)<=1+k)
    assert n<59 and total==(comb(n-b,k) if k>=29 else 0)
    return Fraction(total,comb(n,k))

def inside(i,group):
    ix = group+[i]
    sub = rp.cost[np.ix_(ix,ix)].copy()
    np.fill_diagonal(sub,np.nan)
    scores = np.nanmedian(sub,axis=1)
    return 10*sum(scores>=scores[-1])>len(ix)

meta = read('components','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
prior = read('decisions','57260612382a9c2245919d297e0803140a3a13d8dd474b05b7f72e66037b9aa4')
check = {(r['arm'],r['omit'],r['clip']):r['issued'] for r in prior if r['study']=='1802'}
assert len(check)==4*548
assert all(r['clip']==rp.rows[i]['clip'] for i,r in enumerate(meta))
first = '2005-01-23'
refs = [i for i,r in enumerate(meta) if r['day']==first]
tests = [i for i,r in enumerate(meta) if r['day']!=first and r['label'] in rp.names]
assert (len(refs),len(tests))==(78,137)
blocks = [r['component'] for r in meta]
labels = [r['label'] for r in meta]
records,roles = [],[]
for omit in rp.names:
    hidden = {blocks[i] for i in refs if labels[i]==omit}
    remaining = [i for i in refs if labels[i]!=omit]
    clean = [i for i in remaining if blocks[i] not in hidden]
    for template,negative in product(('full','purged'),repeat=2):
        bank = remaining if template=='full' else clean
        pool = remaining if negative=='full' else clean
        models = {w:[j for j in bank if labels[j]==w] for w in rp.names if w!=omit}
        costs = {w:np.median(rp.cost[:,v],axis=1) for w,v in models.items()}
        sets = {}
        for w,group in models.items():
            family = {blocks[j] for j in group}
            original = [j for j in remaining if labels[j]!=w]
            neg = [j for j in pool if labels[j]!=w]
            retained = [j for j in neg if blocks[j] not in family]
            sets[w] = original,neg,retained
            roles.append(dict(omit=omit,template=template,negative=negative,winner=w,refs=len(group),
                              full=len(original),N=len(neg),k=len(retained),possible=int(len(retained)>=29)))
        for i in tests:
            (best,w),(second,_) = sorted((v[i],w) for w,v in costs.items())[:2]
            accept = int(best<second and inside(i,models[w]))
            original,neg,retained = sets[w]
            total,n,k = map(len,sets[w])
            b0,b,bk = [sum(int(costs[w][j]<=best) for j in v) for v in sets[w]]
            unsplit = int(accept and 30*(1+b)<=n+1)
            split = int(accept and 30*(1+bk)<=k+1)
            random = accept*chance(n,b,k)
            if template==negative:
                arm = 'raw' if template=='full' else 'purge'
                for key,issued in ((arm,unsplit),(arm+'_split',split)):
                    assert check[key,omit,meta[i]['clip']]==(w if issued else '')
            row = dict(day=meta[i]['day'],clip=meta[i]['clip'],truth=labels[i],omit=omit,
                       role='hidden' if labels[i]==omit else 'known',template=template,negative=negative,
                       winner=w,member=accept,full=total,N=n,k=k,b0=b0,b=b,bk=bk,possible=int(k>=29),
                       unsplit=unsplit,split=split,size_only=unsplit*int(k>=29),
                       random=random,random_full_n=accept*chance(total,b0,n),
                       random_full_k=accept*chance(total,b0,k))
            records.append(row)
write('trials',records)
write('cells',roles)
groups = defaultdict(list)
for r in records:
    for cut in ('all','omit','day','possible','role'):
        groups[r['template'],r['negative'],cut,r.get(cut,'all')].append(r)
summary = []
for (template,negative,cut,value),sub in sorted(groups.items()):
    for rule in ('unsplit','size_only','split','random','random_full_n','random_full_k'):
        c = Counter()
        for r in sub:
            p = r[rule]
            a = r['unsplit']
            hide = r['role']=='hidden'
            right = r['winner']==r['truth']
            c.update(false=p*hide,removed=a*(1-p)*hide,added=(1-a)*p*hide,
                     hits=p*right,kept_hits=a*p*right,lost_hits=a*(1-p)*right,new_hits=(1-a)*p*right,
                     known_wrong=p*(not hide and not right),known_withheld=(1-p)*(not hide))
        summary.append(dict(template=template,negative=negative,cut=cut,value=value,rule=rule,n=len(sub),
                            **{k:round(float(v),10) for k,v in c.items()}))
write('summary',summary)
for r in records:
    if r['unsplit']:
        assert r['split']==r['size_only']==r['random']
    assert not r['possible'] or (r['split']>=r['unsplit'])
for mode in ('full','purged'):
    a = [(r['clip'],r['omit'],r['winner']) for r in records
         if r['template']==mode and r['negative']=='purged' and r['split']]
    if mode=='full':
        before = a
    else:
        assert before==a
