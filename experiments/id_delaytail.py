"""Cross-channel pairing of nearby impulsive peaks with disjoint side cuts."""
from contextlib import redirect_stdout
import csv
from io import StringIO
from pathlib import Path
import runpy
import numpy as np


here = Path(__file__).resolve().parent
captured = StringIO()
with redirect_stdout(captured):
    source = runpy.run_path(str(here/'id_delaytail_support.py'))
assert captured.getvalue()==(here/'id-delaytail-support.txt').read_text()
panels,audio = source['panels'],source['audio']


def correlations(x, t, u, i, j):
    peak = x[t-64:t+64,i]
    side = x[u-80:u+80,j]
    a = peak-peak.mean()
    b = np.lib.stride_tricks.sliding_window_view(side,128)
    b = b-b.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(a)*np.linalg.norm(b,axis=1)
    assert np.min(norm)>0
    return float(np.max(np.abs(b@a)/norm))


def level(x,t,u,i,j):
    def value(v):
        return np.log(np.sqrt(np.mean(v**2)))
    return -float(abs(value(x[t-64:t+64,i])-value(x[u-64:u+64,j])))


def credit(delta):
    return .5 if abs(delta)<=1e-10 else float(delta>0)


def trial(r,i,j):
    x = audio[r['day']]
    centers = (r['t1'],r['t2'])
    out = dict(**r,peak_channel=i+1,side_channel=j+1)
    for k,offset,fn in [('after',160,correlations),('before',-160,correlations),('level',160,level)]:
        votes = []
        for n,u in enumerate(centers):
            own,other = [fn(x,t,u+offset,i,j) for t in (u,centers[1-n])]
            out[k+str(n+1)+'_own'] = own
            out[k+str(n+1)+'_other'] = other
            votes.append(own-other)
        out[k] = credit(sum(votes))
    return out


def mean(data):
    return np.mean([[r[k] for k in ('after','before','level')] for r in data],axis=0)


def report(tag,values):
    after,before,lv = values
    print(tag,*[round(float(x),6) for x in (after,before,lv,after-before,after-lv)])


results = []
print('dates and averages after before level gains over before and level')
for label,pairs in panels.items():
    rows = [dict(panel=label,**trial(r,i,j)) for r in pairs for i,j in [(0,3),(3,0)]]
    dates = sorted(set(r['day'] for r in rows))
    print(label,len(pairs),'pairs',len(dates),'dates')
    results.extend(rows)
    averages = {}
    for d in dates:
        group = [r for r in rows if r['day']==d]
        averages[d] = mean(group)
        report(f'{d} {len(group)//2}',averages[d])
        for i in [1,4]:
            report(f' peak_ch{i}',mean([r for r in group if r['peak_channel']==i]))
    report('pooled',mean(rows))
    report('equal',np.mean(list(averages.values()),axis=0))
    july = [v for k,v in averages.items() if k.startswith('202007')]
    rest = [v for k,v in averages.items() if not k.startswith('202007')]
    report('july_combined',np.mean(rest+[np.mean(july,axis=0)],axis=0))
    for day in dates:
        report('omit '+day,np.mean([v for d,v in averages.items() if d!=day],axis=0))
    for flag in (1,0):
        scores = [credit(row[f'after{n}_own']-row[f'after{n}_other'])
                  for row in rows for n in (1,2) if row[f'after{n}']==flag]
        print('individual qualified',flag,'direction_trials',len(scores),'correct',sum(scores))
with (here/'id-delaytail-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=results[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(results)
