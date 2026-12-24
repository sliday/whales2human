"""T-2221 post hoc. Frozen pair agreement for missing names."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_runoff import block, clip, day, direct, pos, read, root, x, y

reference = read(root/'id-frontier-witnesses.csv','e0f51bff49b0dcfda37f3dac7fd61194b697a1499aa5eebca5c662d247d02bf6')

def predict(train,q):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
    i,j = i[keep],j[keep]
    same = a[i]==a[j]
    # One unit per cross-date component pair within its label cell.
    # A component has exactly one date, so every endpoint product is complete.
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] for k in endpoints])
    mass = 1./(size[i]*size[j])
    code = np.unique(a,return_inverse=True)[1]
    cell = np.minimum(code[i],code[j])*len(z)+np.maximum(code[i],code[j])
    w = mass/np.bincount(cell,weights=mass)[cell]
    assert len(set(same))==2
    for s in (True,False):
        w[same==s] *= len(z)/(2*w[same==s].sum())
    d = abs(z[i]-z[j])
    mu = np.average(d,axis=0,weights=w)
    sd = np.sqrt(np.average((d-mu)**2,axis=0,weights=w))
    sd[np.ptp(d,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    delta = abs(x[q,None,:]-z).reshape(-1,z.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),len(z))
    names = np.unique(a)
    scores = []
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
    ranked = np.array(scores).T
    return names,ranked


def write(key,rows):
    with (here/f'id-runoffmask-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def score():
    folds = defaultdict(list)
    for r in reference:
        if r['schedule']!='supported':
            folds[r['date'],r['omit']].append(r)
    with (here/'id-runoff-decisions.csv').open() as f:
        orig = {r['clip']:r for r in csv.DictReader(f) if r['clean']=='0'}
    ties = 0
    for (date,omit),batch in sorted(folds.items()):
        past = day<date
        train = past&~np.isin(block,block[past&(y==omit)])
        q = np.array([pos[int(r['clip'])] for r in batch])
        names,scores = predict(train,q)
        assert omit not in names and len(names)>=2
        groups = defaultdict(list)
        out = []
        for j,(s,r) in enumerate(zip(scores,batch)):
            order = np.argsort(-s,kind='stable')
            assert len(set(s))==len(s)
            first,second = names[order[:2]]
            top = s[order[0]]
            gap = top-s[order[1]]
            pair = tuple(sorted([first,second]))
            groups[pair].append(j)
            assert first==r['winner'] and abs(top-float(r['top']))<1e-12
            assert abs(gap-float(r['gap']))<1e-12 and r['raw']==(first if top>=.8 else '')
            status = 'known' if r['label'] in names else 'hidden' if r['label']==omit else 'natural'
            assert status==r['status'] and y[q[j]]==r['label']
            out.append(dict(date=date,omit=omit,clip=int(r['clip']),actual=r['label'],status=status,
                            pair='-'.join(pair),top=top,gap=gap,first=first,base=r['raw']))
        for (a,b),ids in groups.items():
            probs = direct(train&np.isin(y,[a,b]),q[ids])
            for i,p in zip(ids,probs):
                r = out[i]
                winner = b if p>.5 else a if p<.5 else r['first']
                r.update(p_prior=p,rerank=winner,replace=winner if r['base'] else '',
                         gate=r['base'] if winner==r['first'] else '')
                if omit=='none':
                    old = orig[str(r['clip'])]
                    assert winner==old['unrestricted'] and r['pair']==old['pair']
                    assert abs(p-float(old['p_prior']))<1e-12
        n = sum(bool(r['gate']) for r in out)
        for key in ('top','gap'):
            order = sorted((r for r in out if r['base']),key=lambda r:(-r[key],r['clip']))
            ties += int(0<n<len(order) and order[n-1][key]==order[n][key])
            keep = {r['clip'] for r in order[:n]}
            for r in out:
                r['gate_'+key] = r['base'] if r['clip'] in keep else ''
        yield from out
    print('Cutoff ties',ties)


def summarize(data):
    for mask in (False,True):
        pool = [r for r in data if (r['omit']!='none')==mask]
        splits = [('total',pool),('other',[r for r in pool if r['pair']!='5560-5561'])]
        for field in ('date','pair'):
            for v in sorted(set(r[field] for r in pool)):
                splits.append((field+'='+v,[r for r in pool if r[field]==v]))
                if field=='date':
                    splits.append(('drop='+v,[r for r in pool if r[field]!=v]))
        for split,rows in splits:
            for rule in ('first','rerank','base','replace','gate','gate_top','gate_gap'):
                stats = Counter()
                for r in rows:
                    ans = r[rule]
                    original = r['first' if rule in ('first','rerank') else 'base']
                    was,ok = original==r['actual'],ans==r['actual']
                    k,h,a = [r['status']==s for s in ('known','hidden','natural')]
                    stats.update(dict(known=k,hidden=h,natural=a,hits=ok,gained=ok and not was,
                                      lost=was and not ok,wrong=k and bool(ans) and not ok,
                                      hidden_calls=h and bool(ans),natural_calls=a and bool(ans),
                                      withheld=not ans,wrong_switch=bool(ans) and not was and not ok and ans!=original,
                                      vs_gate=ans!=r['gate']))
                stats = {key:int(v) for key,v in stats.items()}
                if split in ('total','other'):
                    print(int(mask),split,rule,*stats.values())
                yield dict(mask=int(mask),split=split,rule=rule,**stats)


if __name__=='__main__':
    data = list(score())
    assert len(data)==449
    write('decisions',data)
    print('mask split rule known hidden natural hits gained lost wrong hidden_calls natural_calls withheld wrong_switch vs_gate')
    write('summary',list(summarize(data)))
