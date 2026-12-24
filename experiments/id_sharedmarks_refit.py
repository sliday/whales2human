"""Refit the frozen #2141 verifier with exact cross-label collisions removed."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

import numpy as np

here = Path(__file__).resolve().parent
with TemporaryDirectory() as tmp:
    for name,pin in [('id_pcmfolds.py','8860e3c23cb1c4e27efb2c02c6322a29873b98f4f824c94e94be075aa7ecd552'),
                     ('id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'),
                     ('id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')]:
        src = here if name.startswith('id-pooledlag') else Path(sys.argv[1])
        raw = (src/name).read_bytes()
        assert sha256(raw).hexdigest()==pin
        (Path(tmp)/name).write_bytes(raw)
    with redirect_stdout(io.StringIO()):
        g = runpy.run_path(str(Path(tmp)/'id_pcmfolds.py'))

y,day,block,folds,clip = (g[k] for k in ('y','day','block','folds','clip'))
with (here/'id-sharedmarks-pairs.csv').open() as f:
    flagged = {int(r[key]) for r in csv.DictReader(f) if r['different']==r['exact']=='1'
               for key in ('clip1','clip2')}
ok = ~np.isin(clip,list(flagged))
target = y=='5130'
first,second = [np.flatnonzero(target&ok&(day==d)) for d in sorted(set(day[target]))]
assert len(first)==10 and len(second)==2


def trials():
    for d,q in folds.items():
        masks = [(a,) for a in sorted(set(y[q]))]+[('5560','5561')]
        for omit in masks:
            absent = np.isin(y,omit)
            train = (day!=d)&~absent
            def refit(use,weighted=True):
                assert set(y[use])==set(y[train])
                return g['predict'](use,q,weighted)
            views = {}
            for suffix,use in [('base',train),('clean',train&ok)]:
                views['clip_'+suffix] = refit(use,False)
                views['block_'+suffix] = refit(use)
                if len(omit)==2:
                    for idx in first:
                        take = use & ~target
                        take[second] = take[idx] = True
                        views[f'{suffix}_{clip[idx]}'] = refit(take)
            for j,i in enumerate(q):
                yield dict(date=d,clip=clip[i],block=block[i],label=y[i],omit='+'.join(omit),
                           missing=int(absent[i]),flagged=int(not ok[i]),
                           **{key:out[j] for key,out in views.items()})


data = list(trials())
with (here/'id-sharedmarks-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f,fieldnames=list(max(data,key=len)),lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)


def rates(group,key):
    missing = [r for r in group if r['missing']]
    known = [r for r in group if not r['missing']]
    cm,ck = Counter(r['block'] for r in missing),Counter(r['block'] for r in known)
    false = [r for r in missing if r[key]]
    hit = [r for r in known if r[key]==r['label']]
    wrong = [r for r in known if r[key] and r[key]!=r['label']]
    f = sum(1/cm[r['block']] for r in false)
    h = sum(1/ck[r['block']] for r in hit)
    w = sum(1/ck[r['block']] for r in wrong)
    a = np.round([f/len(cm),h/len(ck),h/(h+w) if h+w else np.nan],12)
    return (len(missing),len(cm),len(known),len(ck),len(false),len(hit),len(wrong)),a


print('mask queries omit_date model missing blocks known blocks false hits wrong F C P percentages')
for kind in ('one','pair'):
    for selection in ('all','unflagged'):
        for drop in ['none',*folds]:
            group = [r for r in data if ('+' in r['omit'])==(kind=='pair')
                     and (selection=='all' or not r['flagged']) and r['date']!=drop]
            for key in ('clip_base','block_base','clip_clean','block_clean'):
                counts,a = rates(group,key)
                print(kind,selection,drop,key,*counts,*(f'{100*v:.3f}' for v in a))
            if kind=='pair':
                for suffix in ('base','clean'):
                    a = np.array([rates(group,f'{suffix}_{clip[i]}')[1] for i in first])
                    false,cov,prec = a.T
                    passed = (false<=.10)&(cov>=.25)&(prec>=.90)
                    print('grid',selection,drop,suffix,'pass',passed.sum(),
                          'minmax F C P',*(f'{100*v:.3f}' for col in a.T for v in (min(col),max(col))))
