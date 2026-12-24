"""Factorial refits of February 2 historical deletions."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from itertools import combinations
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
    with (here/f'id-pcmfour-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


audit = read(Path(sys.argv[3]),'100207dd8d47a009dc08f90d6cf31a5f609c89acf20f3b4ced44ad2e184c1295')
reference = read(Path(sys.argv[4]),'fbd89d8e947c25d5c426452838b8895784727fe7256fd6e9569881e9578cee84')
ref = {int(r['clip']):r for r in reference if r['omit']=='none' and r['arm']=='refit' and r['k']=='26'}
targets = {int(r['clip']) for r in audit if r['mode']=='tied' and r['status']=='optional_drop'}
keep = ~np.isin(clip,list(targets))
assert len(ref)==144 and keep.sum()==205
four = sorted(c for c in targets if day[pos[c]]=='2005-02-02')
assert four==[197,200,207,208]
other = targets.difference(four)
dates = sorted({r['date'] for r in ref.values()})
decisions, summary, focus, minima = [], [], [], []
for background in (0,22):
    sufficient = defaultdict(list)
    for count in range(5):
        for subset in combinations(four,count):
            removed = set(subset) | (other if background else set())
            key = dict(other=background, subset=' '.join(map(str,subset)) or 'none', n=count)
            batch = []
            for date in dates:
                q = np.array([pos[c] for c in sorted(ref) if ref[c]['date']==date])
                past = day<date
                train = past & ~np.isin(clip,list(removed))
                assert set(y[train])==set(y[past])
                names,scores = predict(train,q)
                pairs = defaultdict(list)
                out = []
                for i,(j,s) in enumerate(zip(q,scores)):
                    a,b = np.argsort(-s,kind='stable')[:2]
                    assert s[a]>s[b]
                    first,second = names[a],names[b]
                    pairs[tuple(sorted([first,second]))].append(i)
                    out.append(dict(**key,date=date,prior=int(train.sum()),dropped=int(sum(past)-sum(train)),
                                    clip=clip[j],actual=y[j],known=int(y[j] in names),first=first,second=second,
                                    top=s[a],gap=s[a]-s[b],threshold=int(s[a]>=.8)))
                for (a,b),ix in pairs.items():
                    prob = direct(train & np.isin(y,[a,b]),q[ix])
                    for i,p in zip(ix,prob):
                        row = out[i]
                        win = b if p>.5 else a if p<.5 else row['first']
                        agree = row['first']==win
                        row.update(p_prior=p,rerank=win,agree=int(agree),gate=win if agree and row['threshold'] else '')
                        if len(removed) in (0,26):
                            r = ref[row['clip']]
                            prefix = '' if removed else 'old_'
                            assert all(r[prefix+f]==row[f] for f in ('first','rerank','gate'))
                            if removed:
                                assert all(abs(float(r[f])-row[f])<1e-12 for f in ('top','gap','p_prior'))
                batch.extend(out)
            assert len(batch)==144
            decisions.extend(batch)
            cases = [r for r in batch if r['clip'] in (213,219)]
            assert len(cases)==2
            focus.extend(cases)
            for k in ('213','219','both'):
                selected = [r for r in cases if k=='both' or str(r['clip'])==k]
                if all(r['gate']=='5560' for r in selected):
                    if not any(t.issubset(subset) for t in sufficient[k]):
                        sufficient[k].append(set(subset))
            for date in ['all']+dates:
                rows = [r for r in batch if date=='all' or r['date']==date]
                errors = [r for r in rows if r['gate'] and r['gate']!=r['actual']]
                summary.append(dict(**key,date=date,queries=len(rows),
                                    first=sum(r['first']==r['actual'] for r in rows),
                                    rerank=sum(r['rerank']==r['actual'] for r in rows),
                                    hits=sum(r['gate']==r['actual'] for r in rows),
                                    enrolled=sum(r['known'] for r in errors),
                                    newcomer=sum(1-r['known'] for r in errors),
                                    abstain=sum(not r['gate'] for r in rows)))
    for k in ('213','219','both'):
        for choice in sufficient[k]:
            minima.append(dict(other=background,case=k,minimal=' '.join(map(str,sorted(choice))) or 'none'))
for key,data in [('decisions',decisions),('summary',summary),('focus',focus),('minima',minima)]:
    write(key,data)
