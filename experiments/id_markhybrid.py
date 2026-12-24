"""Cross #2221 selection and reranking histories."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from id_runoffmask import clip, day, y, block, root, read, score, predict, direct, pos

def write(label,rows):
    with (here/f'id-markhybrid-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

marks = read(Path(sys.argv[3]),'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
sets = defaultdict(set)
for m in marks:
    sets[int(m['clip'])].add(m['samples'])
assert set(sets)==set(clip)
unique = np.array([len(sets[c])==1 for c in clip])
assert unique.sum()==167
ref = read(Path(sys.argv[4]),'c4b8b0823bcb92008f5a4d774923873cc111911ac9cef873094564bed55bc6c8')
batch = defaultdict(list)
for r in ref:
    batch[r['date'],r['omit']].append(r)
rows = []
for (d,o),queries in sorted(batch.items()):
    past = day<d
    prior = past & ~np.isin(block,block[past & (y==o)])
    fits = {'O':prior,'U':prior & unique}
    q = np.array([pos[int(r['clip'])] for r in queries])
    out = [dict(date=d,omit=o,clip=r['clip'],actual=r['actual'],status=r['status']) for r in queries]
    for a,train in fits.items():
        roster,scores = predict(train,q)
        pairs = defaultdict(list)
        for j,s in enumerate(scores):
            i,k = np.argsort(-s,kind='stable')[:2]
            assert s[i]>s[k]
            pair = tuple(sorted([roster[i],roster[k]]))
            pairs[pair].append(j)
            z = out[j]
            z[a+'_pair'] = '-'.join(pair)
            z[a+'_in'] = int(z['actual'] in pair)
            z[a+'_first'] = roster[i]
            z[a+'_base'] = roster[i] if s[i]>=.8 else ''
        for b,fit in fits.items():
            tag = a+b
            for pair,indices in pairs.items():
                mask = fit & np.isin(y,pair)
                supported = set(y[mask])==set(pair)
                probs = direct(mask,q[indices]) if supported else [None]*len(indices)
                for j,p in zip(indices,probs):
                    z = out[j]
                    first = z[a+'_first']
                    ans = '' if p is None else pair[1] if p>.5 else pair[0] if p<.5 else first
                    z[tag] = ans
                    z[tag+'_gate'] = z[a+'_base'] if first==ans else ''
                    if a==b:
                        refkey = 'old_' if a=='O' else ''
                        assert ans==queries[j][refkey+'rerank'] and z[tag+'_gate']==queries[j][refkey+'gate']
                        assert first==queries[j][refkey+'first'] and z[a+'_base']==queries[j][refkey+'base']
    for z in out:
        z['changed'] = int(z['O_pair']!=z['U_pair'])
        if not z['changed']:
            assert z['OO']==z['UO'] and z['OU']==z['UU']
    rows.extend(out)
assert len(rows)==449
write('decisions',rows)
stats = []
for masked in (False,True):
    a = [r for r in rows if (r['omit']!='none')==masked]
    subsets = {'all':a}
    for field in ('date','actual','omit','changed'):
        for k in sorted({r[field] for r in a}):
            for drop in (False,True):
                subsets[('omit_' if drop else 'only_')+field+'_'+str(k)] = [r for r in a if (r[field]==k)!=drop]
    for tag,sub in subsets.items():
        known = [r for r in sub if r['status']=='known']
        for k in ('OO','OU','UO','UU'):
            g = k+'_gate'
            z = dict(mask=int(masked),scope=tag,rule=k,n=len(sub),known=len(known),
                     outside=sum(not r[k[0]+'_in'] for r in known),
                     within=sum(r[k[0]+'_in'] and r[k]!=r['actual'] for r in known),
                     hits=sum(r[k]==r['actual'] for r in sub),
                     lost=sum(r['OO']==r['actual']!=r[k] for r in sub),
                     gained=sum(r['OO']!=r['actual']==r[k] for r in sub),
                     refused=sum(not r[k] for r in sub),
                     gate_hits=sum(r[g]==r['actual'] for r in sub),
                     gate_refused=sum(not r[g] for r in sub))
            for status in ('known','natural','hidden'):
                z['gate_wrong_'+status] = sum(r['status']==status and bool(r[g]) and r[g]!=r['actual'] for r in sub)
            assert z['known']==z['outside']+z['within']+z['hits']
            assert len(sub)==z['gate_hits']+z['gate_refused']+sum(v for field,v in z.items() if field.startswith('gate_wrong'))
            stats.append(z)
write('summary',stats)
