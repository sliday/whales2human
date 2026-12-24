"""Exploratory time and adverse-level controls after the primary comparison."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from id_crosspulse import links, aggregate, save

SHIFTS = (0,-50,50,-100,100)
MODES = ('nearest','level_first','nearest_first')


def compare(root,interior=None):
    for meta,a,b,x,y in links(root,SHIFTS,interior):
        if len(a)<2:
            continue
        for i in range(len(a)):
            level = abs(x[i,0]-y[:,0])
            d = np.linalg.norm(x[i,1:]-y[:,1:],axis=1)
            order = np.argsort(abs(b-b[i]),kind='stable')[1:]
            better = order[level[order]<level[i]]
            for mode in MODES:
                if mode=='level_first':
                    if not len(better):
                        continue
                    j = better[0]
                else:
                    j = order[0]
                    if mode=='nearest_first' and level[j]>=level[i]:
                        continue
                yield dict(**meta,mode=mode,a=a[i],b=b[i],alternative=b[j],
                           dt_ms=abs(b[j]-b[i])/16,paired_level=level[i],
                           other_level=level[j],
                           win=float(d[i]<d[j])+.5*(d[i]==d[j]))


def summaries(rows):
    for split in (('interior',) if rows[0]['split']=='interior' else ('transfer','screen')):
        for mode in MODES:
            groups = {s:defaultdict(list) for s in SHIFTS}
            for r in rows:
                if r['split']==split and r['mode']==mode:
                    groups[r['shift_ms']][r['day'],r['stamp'],r['block']].append(r)
            common = set.intersection(*(set(g) for g in groups.values()))
            dates = sorted({r['day'] for r in rows if r['split']==split})
            for scope in ('all','common'):
                labels = ['overall',*dates]
                if scope=='common':
                    labels += ['-'+date for date in dates]
                for label in labels:
                    for shift,parts in groups.items():
                        use = {k:v for k,v in parts.items()
                               if (scope=='all' or k in common) and
                               (label=='overall' or label==k[0] or
                                (label.startswith('-') and label[1:]!=k[0]))}
                        means = {k:np.mean([z['win'] for z in v]) for k,v in use.items()}
                        dt = [z['dt_ms'] for v in use.values() for z in v]
                        yield dict(split=split,mode=mode,scope=scope,date=label,shift_ms=shift,
                                   dates=len({k[0] for k in use}),blocks=len(use),pairs=len(dt),
                                   median_ms=np.median(dt) if dt else '',
                                   win=aggregate(means)[0] if means else '')


if __name__=='__main__':
    rows=list(compare(Path(sys.argv[1])))
    save('local-pairs',rows)
    save('local-results',list(summaries(rows)))
