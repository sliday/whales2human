"""Audit whether the directional penalties act and where matched subsets rank."""
from collections import defaultdict
import csv
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import sosfiltfilt


here = Path(__file__).resolve().parent
code = runpy.run_path(str(here/'id_peakset.py'))
main,read = code['main'],code['read']
anchors = read(Path(sys.argv[3]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
crops = defaultdict(dict)
for a in anchors:
    crops[a['component']][int(a['clip'])] = int(a['offset'])
with (here/'id-peakset-decisions.csv').open() as f:
    picks = {(r['component'],r['method']):r['picked'] for r in csv.DictReader(f)}
audit = []
for r in read(code['folder']/'id-sevensearch-decisions.csv','4d344437a4266fc49615a2490910276c45b1901cd850eef27abc6b83ee388861'):
    key = r['component']
    lo,hi = int(r['first'])-882,int(r['last'])+882
    audio = main['pcm'](crops[key],lo,hi)
    ranked = main['candidates'](audio)
    height = np.maximum(abs(sosfiltfilt(main['sos'],audio.astype(float)))/32768,1e-12)
    raw = np.sort(ranked)
    reversed_choice = -code['optimal'](-raw[::-1],np.log(height[raw[::-1]]))
    forward = np.fromstring(picks[key,'all'],sep=' ',dtype=int)-lo
    assert abs(np.log(height[forward]).sum()-np.log(height[reversed_choice]).sum())<1e-10
    x = np.sort(code['shortlist'](ranked,88)[:14])
    h = height[x]
    row = dict(component=key,rows=int(r['rows']),size=len(x))
    for name,direction in [('past',-1),('future',1)]:
        other = height[x[:,None]+direction*np.arange(89,442)].max(1)
        selected = np.fromstring(picks[key,name],sep=' ',dtype=int)-lo
        row[name] = int(sum(other>h))
        row[name+'_selected'] = int(sum((other>h)&np.isin(x,selected)))
        if name=='past':
            w = np.log(h)+np.log(h/np.maximum(h,other))
    t = np.fromstring(r['reference'],sep=' ',dtype=int)-lo
    choices = [seq for seq in combinations(range(len(x)),7)
               if all(x[b]-x[a]>441 for a,b in zip(seq,seq[1:]))]
    choices.sort(key=lambda seq:(-sum(w[i] for i in seq),seq[::-1]))
    row['rank'] = next((i+1 for i,seq in enumerate(choices) if np.all(abs(x[list(seq)]-t)<=88)),None)
    audit.append(row)
with (here/'id-peakset-control.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(audit[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(audit)
for rows in (audit,[r for r in audit if r['rows']==2]):
    print('trials',len(rows))
    for a,b in combinations(code['rules'],2):
        print('different picks',a,b,sum(picks[r['component'],a]!=picks[r['component'],b] for r in rows))
    for key in ('size','past','past_selected','future','future_selected'):
        print(key,sum(r[key] for r in rows))
    ranks = np.array([r['rank'] for r in rows if r['rank'] is not None])
    print('first 1 3 10 100 all median maximum',*[sum(ranks<=k) for k in (1,3,10,100)],
          len(ranks),np.median(ranks),max(ranks))
