"""Reoptimize with one edge forbidden, accounting for tied scores."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

HERE=Path(__file__).resolve().parent
DIGEST={
    'input':'1ac30c64ff646d6bec55e20539be0206fd9f7ac1b5761d0434665b518d62cfde',
    'decisions':'225987faf93f6c1db7290583adc9b969ea7893154f5054751e18da39818dbfad'}


def read(source,part):
    path=source/f'id-pulseassign-{part}.csv'
    if sha256(path.read_bytes()).hexdigest()!=DIGEST[part]:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def save(name,rows):
    with (HERE/f'id-edgecost-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def key(r):
    return r['split'],r['stamp'],r['block']


def matrices(source,cache):
    files={}
    for name in ('id-twoarrays','id-lagtag-interior'):
        with (HERE/(name+'.csv')).open() as f:
            for r in csv.DictReader(f):
                files[r['first'].split('.')[1]]=r
    groups=defaultdict(list)
    for r in read(source,'input'):
        groups[key(r)].append(r)
    for label,rows in groups.items():
        data=[]
        for field,which in [('a','first'),('b','second')]:
            path=cache/(files[label[1]][which+'_sha256']+'.npz')
            with np.load(path) as z:
                times=np.array([int(r[field]) for r in rows])/16000
                loc=np.searchsorted(z['t'],times)
                assert np.array_equal(z['t'][loc],times)
                data.append(z['v'][loc,1:13])
        yield label,cdist(*data,metric='sqeuclidean')


def keep(score,k):
    z=np.round(score,8)
    boundary=np.sort(z)[-k]
    tied=z==boundary
    needed=k-int((z>boundary).sum())
    return (z>boundary)+tied*(needed/tied.sum()),int(tied.sum()>needed)


def trial(r,full):
    n,missing=int(r['n']),int(r['missing'])
    ids=np.arange(n)
    present=ids[ids!=missing]
    def parse(name):
        return np.fromstring(r[name],dtype=int,sep=' ')
    joint=parse('joint')
    a=np.flatnonzero(joint>=0)
    b=joint[a]
    assert np.array_equal(np.sort(b),present)
    d=full[:,present].copy()
    i,j=linear_sum_assignment(d)
    dist=full[a,b]
    optimum=dist.sum()
    assert abs(optimum-d[i,j].sum())<1e-8
    costs=[]
    margins=[]
    for ai,bi in zip(a,b):
        col=np.searchsorted(present,bi)
        d[ai,col]=np.inf
        i,j=linear_sum_assignment(d)
        costs.append(d[i,j].sum()-optimum)
        margins.append(d[ai].min()-full[ai,bi])
        d[ai,col]=full[ai,bi]
    assert min(costs)>-1e-8
    mutual=parse('mutual')
    k=int((mutual>=0).sum())
    proposals={'exclude':np.array(costs),'distance':-dist}
    if len(present)>1:
        proposals['margin']=np.array(margins)
    choices={}
    for method,s in proposals.items():
        p,tie=keep(s,k)
        w=np.zeros(n)
        w[a]=p
        choices[method]=(joint,w,tie)
    for method in ('joint_k','mutual'):
        pred=parse(method)
        choices[method]=(pred,(pred>=0).astype(float),0)
    base,basew,_=choices['distance']
    output=dict(split=r['split'],stamp=r['stamp'],block=r['block'],n=n,missing=missing,k=k)
    for method,(pred,w,tie) in choices.items():
        assert abs(w.sum()-k)<1e-9
        hit=w*(pred==ids)
        change=hit-basew*(base==ids)
        output[method+'_correct']=hit.sum()
        output[method+'_missing']=w[missing] if missing>=0 else 0
        output[method+'_tie']=tie
        if method=='exclude':
            output['gained']=np.maximum(change,0).sum()
            output['lost']=np.maximum(-change,0).sum()
    return output


def evaluate(source,cache):
    costs=dict(matrices(source,cache))
    for r in read(source,'decisions'):
        yield trial(r,costs[key(r)])


def summarize(rows):
    for split in ('transfer','interior'):
        for small in (False,True):
            for masked in (False,True):
                part=[r for r in rows if r['split']==split and (int(r['n'])==2)==small
                      and (int(r['missing'])>=0)==masked]
                if not part:
                    continue
                dates=sorted({r['stamp'][:8] for r in part})
                for scope in ['all',*dates,*['-'+day for day in dates]]:
                    selected=[r for r in part if scope in ('all',r['stamp'][:8]) or
                              (scope.startswith('-') and scope[1:]!=r['stamp'][:8])]
                    if not selected:
                        continue
                    for method in ('exclude','distance','margin','joint_k','mutual'):
                        if method=='margin' and small and masked:
                            continue
                        groups=defaultdict(list)
                        for r in selected:
                            correct=float(r[method+'_correct'])
                            missing=float(r[method+'_missing'])
                            groups[r['stamp'][:8],r['stamp'],r['block']].append(
                                [correct/int(r['k']),correct/(int(r['n'])-masked),missing])
                        out=dict(split=split,size='two' if small else 'main',mask=int(masked),
                                 scope=scope,method=method,trials=len(selected),
                                 calls=sum(int(r['k']) for r in selected))
                        for stat in ['correct','missing','tie']:
                            out[stat]=sum(float(r[method+'_'+stat]) for r in selected)
                        for label in ('blocks','files','dates'):
                            out[label]=len(groups)
                            above=defaultdict(list)
                            for key_,values in groups.items():
                                above[key_[:-1]].append(np.mean(values,axis=0))
                            groups=above
                        out.update(zip(['precision','recovery','false_rate'],np.mean(groups[()],axis=0)))
                        yield out


if __name__=='__main__':
    if sys.argv[1:] == ['--replay']:
        with (HERE/'id-edgecost-trials.csv').open() as f:
            rows=list(csv.DictReader(f))
    else:
        rows=list(evaluate(*map(Path,sys.argv[1:])))
        save('trials',rows)
    save('results',list(summarize(rows)))
