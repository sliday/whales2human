"""Counterfactual removal of historical nonfinalists."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from id_runoffmask import clip, day, y, block, root, read, score, predict, direct, pos

def write(label,rows):
    with (here/f'id-markdistractor-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

ref = read(root/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
lookup = {(r['date'],r['omit'],int(r['clip'])):r for r in ref}
keys = ('pair','first','rerank','base','gate')
def run(train,indices):
    out = {}
    if len(set(y[train]))<2 or not any(len(set(day[train&(y==k)]))>=2 for k in set(y[train])):
        return {clip[i]:dict.fromkeys(keys,'') for i in indices}
    roster,scores = predict(train,indices)
    groups = defaultdict(list)
    for j,s in enumerate(scores):
        assert len(set(s))==len(s)
        a,b = roster[np.argsort(-s)[:2]]
        groups[tuple(sorted([a,b]))].append(j)
    for pair,jj in groups.items():
        prob = direct(train&np.isin(y,pair),indices[jj])
        for j,p in zip(jj,prob):
            s = scores[j]
            first = roster[s.argmax()]
            ans = pair[1] if p>.5 else pair[0] if p<.5 else first
            base = first if max(s)>=.8 else ''
            out[clip[indices[j]]] = dict(pair='-'.join(pair),first=first,rerank=ans,base=base,
               gate=base if first==ans else '',top=max(s),p_prior=p)
    return out

checked = set()
def verify(d,o,out):
    for i,r in out.items():
        k = d,o,i
        if k in lookup:
            ref = lookup[k]
            assert all(ref[field]==r[field] for field in keys)
            assert all(abs(float(ref[field])-r[field])<1e-10 for field in ('top','p_prior'))
            checked.add(k)

rows = []
for d in sorted({r['date'] for r in ref}):
    train = day<d
    indices = np.flatnonzero(day==d)
    base = run(train,indices)
    verify(d,'none',base)
    for o in sorted(set(y[train])):
        alone = train&(y!=o)
        clean = train&~np.isin(block,block[train&(y==o)])
        extra = alone&~clean
        pure = run(alone,indices)
        full = run(clean,indices)
        verify(d,o,full)
        for j in indices:
            i = clip[j]
            old = base[i]
            pair = old['pair'].split('-')
            if o in pair:
                continue
            lost = [v for v in pair if v not in set(y[clean])]
            lost_dates = sum(len(set(day[train&(y==v)])-set(day[clean&(y==v)])) for v in pair)
            r = dict(date=d,clip=i,actual=y[j],omit=o,in_previous=int((d,o,i) in lookup),
                     group='self' if o==y[j] else 'new' if y[j] not in y[train] else 'other',
                     removed=sum(train&~alone),shared=sum(extra),finalist_shared=sum(extra&np.isin(y,pair)),
                     lost_names='-'.join(lost),lost_days=lost_dates,
                     collateral=int(y[j] in y[alone] and y[j] not in y[clean]))
            for tag,m in [('base',base),('only',pure),('purge',full)]:
                z = m[i]
                if old['pair']==z['pair'] and (tag=='only' or not r['finalist_shared']):
                    assert old['rerank']==z['rerank'] or abs(z['p_prior']-.5)<1e-10
                for field in keys+('top','p_prior'):
                    r[tag+'_'+field] = z.get(field,'')
            rows.append(r)
assert len(checked)==len(lookup)==449
write('edits',rows)
print('edits, cases',len(rows),len({r['clip'] for r in rows}))
for field in ('group','lost_names','lost_days','collateral','in_previous'):
    print(field,Counter(r[field] for r in rows))
print('any shared',sum(bool(r['shared']) for r in rows),'finalist shared',sum(bool(r['finalist_shared']) for r in rows))

from statistics import mean
def summary(tag,sub):
    for a,b in [('base','purge'),('base','only'),('only','purge')]:
        for k in keys:
            x,ykey = a+'_'+k,b+'_'+k
            counts = defaultdict(list)
            for r in sub:
                counts[r['clip']].append(int(r[x]!=r[ykey]))
            stat = dict(subset=tag,contrast=a+'_'+b,rule=k,n=len(sub),queries=len(counts),
                flips=sum(map(sum,counts.values())),affected=sum(any(v) for v in counts.values()),
                rate=mean(mean(v) for v in counts.values()))
            if k!='pair':
                for name,p in [('before',x),('after',ykey)]:
                    stat[name+'_hits'] = sum(r[p]==r['actual'] for r in sub)
                    stat[name+'_errors'] = sum(bool(r[p]) and r[p]!=r['actual'] for r in sub)
                    stat[name+'_refused'] = sum(not r[p] for r in sub)
                stat['lost'] = sum(r[x]==r['actual']!=r[ykey] for r in sub)
                stat['gained'] = sum(r[x]!=r['actual']==r[ykey] for r in sub)
            else:
                stat.update(dict.fromkeys(['before_hits','before_errors','before_refused',
                    'after_hits','after_errors','after_refused','lost','gained'],''))
            yield stat

stats = list(summary('all',rows))
for field in ('group','actual','date','omit','in_previous'):
    for v in sorted({r[field] for r in rows}):
        for drop in (False,True):
            subset = [r for r in rows if (r[field]==v)!=drop]
            if subset:
                stats.extend(summary(('drop_' if drop else 'only_')+field+'_'+str(v),subset))
for tag,subset in [('nonself',[r for r in rows if r['group']!='self']),
                   ('clean',[r for r in rows if not r['shared']]),
                   ('shared',[r for r in rows if r['shared']]),
                   ('nonself_clean',[r for r in rows if r['group']!='self' and not r['shared']])]:
    if subset:
        stats.extend(summary(tag,subset))
write('summary',stats)
