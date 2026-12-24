"""Chronological counterpart to #2130, with linked hidden-history exclusion."""
from collections import defaultdict, Counter
from pathlib import Path
import sys
import csv
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_blockreject as br

def write(label,rows):
    with (here/f'id-audiopast-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

features,x = br.inputs(Path(sys.argv[1]))
sibling = Path(sys.argv[2])
meta = br.read(sibling/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
old = br.read(sibling/'id-audioindependence-decisions.csv','57260612382a9c2245919d297e0803140a3a13d8dd474b05b7f72e66037b9aa4')
check = {(r['arm'],r['omit'],r['clip']):r for r in old if r['study']=='2130'}
with (here/'id-blockreject-decisions.csv').open() as f:
    published = {(r['omit'],r['clip']):r for r in csv.DictReader(f) if r['panel']=='all'}
assert len(published)==583
assert all((a['clip'],a['label'],a['day'])==(b['clip'],b['label'],b['day']) for a,b in zip(meta,features,strict=True))
day = np.array([r['day'] for r in meta])
label = np.array([r['label'] for r in meta])
block = np.array([r['component'] for r in meta])
assert all(len(set(day[block==v]))==1 for v in set(block))
folds,rows = [],[]
for d in br.dates:
    test = np.flatnonzero(day==d)
    for omit in sorted(set(label[test])):
        masks = []
        for schedule in ('offline','past'):
            pool = day!=d if schedule=='offline' else day<d
            hidden = pool&(label==omit)
            for arm in ('raw','purge'):
                train = pool&(label!=omit)
                if arm=='purge':
                    train &= ~np.isin(block,block[hidden])
                classes = set(label[train])
                dates = sorted(set(day[train]))
                fit = len(classes)>=2
                strict = relaxed = fit
                dropped = []
                if fit:
                    pred,score = br.classify(x,label,train,test)
                    issued = score>=.90
                    kept = issued.copy()
                    for r in dates:
                        subset = train&(day!=r)
                        rest = set(label[subset])
                        if rest!=classes:
                            strict = False
                            dropped.append(r+'/'+'/'.join(sorted(classes-rest)))
                        if len(rest)<2:
                            relaxed = False
                            continue
                        q,p = br.classify(x,label,subset,test)
                        kept &= (q==pred)&(p>=.90)
                    quota = br.equal_count(score,sum(kept)) if strict else None
                fold = dict(day=d,omit=omit,schedule=schedule,arm=arm,history=int(sum(train)),
                            days=len(dates),future=int(sum(train&(day>d))),hidden=int(sum(hidden)),
                            roster=' '.join(sorted(classes)),fit=int(fit),strict=int(strict),
                            relaxed=int(relaxed),lost=' '.join(dropped),test=len(test),
                            masked=int(sum(label[test]==omit)))
                folds.append(fold)
                for j,i in enumerate(test):
                    truth = label[i]
                    clip = meta[i]['clip']
                    r = dict(day=d,omit=omit,clip=clip,truth=truth,schedule=schedule,arm=arm,
                             role='hidden' if truth==omit else 'known' if truth in classes else 'absent',
                             fit=int(fit),strict=int(strict),relaxed=int(relaxed),
                             winner=pred[j] if fit else '',score=score[j] if fit else '',
                             original=int(issued[j]) if fit else '',
                             stable=int(kept[j]) if strict else '',control=quota[j] if strict else '',
                             allow_loss=int(kept[j]) if relaxed else '')
                    if schedule=='offline':
                        previous = check[arm,omit,clip]
                        for gate,field in [('original','issued'),('stable','stable')]:
                            assert previous[field]==(r['winner'] if r[gate] else '')
                        if arm=='raw':
                            v = published[omit,clip]
                            assert r['winner']==v['winner'] and abs(r['score']-float(v['score']))<1e-8
                            assert abs(r['control']-float(v['control']))<1e-8
                    masks.append(r)
        for r in masks:
            peers = [v for v in masks if v['clip']==r['clip']]
            assert len(peers)==4
            r['shared_role'] = len({v['role'] for v in peers})==1
            r['common_fit'] = int(all(v['fit'] for v in peers) and r['shared_role'])
            r['common_strict'] = int(all(v['strict'] for v in peers) and r['shared_role'])
            rows.append(r)
write('folds',folds)
write('queries',rows)
stats = defaultdict(Counter)
for r in rows:
    cuts = [('all','all'),('day',r['day']),('omit',r['omit']),('fold',r['day']+' '+r['omit'])]
    for key in ('common_fit','common_strict'):
        if r[key]:
            cuts.append(('common',key))
    for gate in ('original','stable','allow_loss','control'):
        active = r[gate]!=''
        p = float(r[gate] or 0)
        right = r['winner']==r['truth']
        for field,value in cuts:
            stats[field,value,r['schedule'],r['arm'],gate,r['role']].update(
                slots=1,available=int(active),unavailable=int(not active),right=p*right,
                wrong=p*(not right),withheld=int(active)-p)
write('summary',[dict(scope=a,value=b,schedule=c,arm=d,gate=e,role=f,**v)
                for (a,b,c,d,e,f),v in sorted(stats.items())])
for k,v in sorted(stats.items()):
    if k[0] in ('common','all') and (k[0]=='all' or k[1]=='common_strict' or k[4]=='original'):
        print(*k[1:],*v.values())
