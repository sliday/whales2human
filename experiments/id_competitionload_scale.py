"""Sequential post hoc restoration of pre-deletion scales and mass in #2242."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_competitionload import block, clip, day, here, pos, predict, write, y


def replay():
    grouped = defaultdict(list)
    with (here/'id-competitionload-decisions.csv').open() as f:
        for r in csv.DictReader(f):
            grouped[r['date'],r['omit'],r['deleted']].append(r)
    for (date,omit,k),rows in sorted(grouped.items()):
        past = day<date
        base = past&~np.isin(block,block[past&(y==omit)])
        clean = base&~np.isin(block,block[base&(y==k)])
        q = np.array([pos[int(r['clip'])] for r in rows])
        moments = predict(base,q,base,moments_only=True)
        predictions = {}
        for stage,params in [('refit',{}),('scale',dict(moments=moments)),
                             ('mass',dict(moments=moments,total=int(base.sum())))]:
            names,scores = predict(clean,q,clean,**params)
            assert np.all(np.diff(np.sort(scores)[:,-2:],axis=1)>0)
            predictions[stage] = (names[scores.argmax(axis=1)],scores.max(axis=1))
        for i,r in enumerate(rows):
            assert r['gallery']==' '.join(map(str,clip[clean])) and r['actual']==y[q[i]]
            out = {j:r[j] for j in ('date','omit','deleted','clip','status','actual','role',
                                    'base_w','base_call','purged_w','purged_call')}
            out.update(original_mass=int(base.sum()),retained_mass=int(clean.sum()))
            for stage,(w,s) in predictions.items():
                out[stage+'_w'] = w[i]
                out[stage+'_top'] = s[i]
                out[stage+'_call'] = w[i] if s[i]>=.8 else ''
            assert all(r[j]==out[j] for j in ('refit_w','refit_call'))
            assert abs(float(r['refit_top'])-out['refit_top'])<1e-12
            yield out


def event(r,src,dst):
    c = r[dst+'_call']
    return not r[src+'_call'] and bool(c) and c!=r['actual']


def same(r,src,dst):
    return event(r,src,dst) and r[src+'_w']==r[dst+'_w']


def counts(rows,src,dst):
    fixed = [r for r in rows if same(r,src,'refit')]
    now = [r for r in rows if same(r,src,dst)]
    return dict(n=len(rows),clips=len(set(r['clip'] for r in rows)),
                holds=sum(not r[src+'_call'] for r in rows),
                hits=sum(r[dst+'_call']==r['actual'] for r in rows),
                wrong=sum(bool(r[dst+'_call']) and r[dst+'_call']!=r['actual'] for r in rows),
                new_errors=sum(event(r,src,dst) for r in rows),
                same=len(now),same_clips=len(set(r['clip'] for r in now)),
                original=len(fixed),persist=sum(same(r,src,dst) for r in fixed),
                switched_wrong=sum(event(r,src,dst) and not same(r,src,dst) for r in fixed),
                corrected=sum(r[dst+'_call']==r['actual'] for r in fixed),
                held=sum(not r[dst+'_call'] for r in fixed),
                introduced=sum(not same(r,src,'refit') for r in now))


def summarize(data):
    for masked in (False,True):
        for role in ('survives','winner'):
            rows = [r for r in data if (r['omit']!='none')==masked and
                    (r['role']=='winner')==(role=='winner')]
            subsets = {'all':rows}
            for day0 in sorted(set(r['date'] for r in rows)):
                for flag in ('only','drop'):
                    subsets[flag+day0] = [r for r in rows if (r['date']==day0)==(flag=='only')]
            for label,subset in subsets.items():
                for kind in ('all','known','hidden','natural'):
                    part = [r for r in subset if kind=='all' or r['status']==kind]
                    if not part:
                        continue
                    for src in ('base','purged'):
                        for dst in ('refit','scale','mass'):
                            t = counts(part,src,dst)
                            assert t['original']==sum(t[j] for j in ('persist','held','corrected','switched_wrong'))
                            assert t['same']==t['persist']+t['introduced']
                            if role=='survives' and label==kind=='all':
                                print(int(masked),src,dst,*t.values())
                            yield dict(masked=int(masked),role=role,dates=label,status=kind,
                                       src=src,dst=dst,**t)


data = list(replay())
assert len(data)==1589
write('scale-decisions',data)
print('masked src dst',*counts([],'base','refit'))
write('scale-summary',list(summarize(data)))
