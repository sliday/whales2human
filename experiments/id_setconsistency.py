"""Measure selection effects when maximizing two frozen confidence functions."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import sosfiltfilt


here = Path(__file__).resolve().parent
folder = Path(sys.argv[5])
peakset = Path(sys.argv[6])
script = folder/'id_sevensearch.py'
if sha256(script.read_bytes()).hexdigest()!='f259755fe108d67ae517f23076d03ca7c5cbfa0ecf72f0ea0287ea140214761a':
    raise ValueError('Unexpected #2175 SHA-256')
main = runpy.run_path(str(script))
read = main['base']['read']
panels = ('S04','Remote')


def candidate_sets(audio):
    ranked = main['candidates'](audio)
    pool = []
    for p in ranked:
        if all(abs(p-q)>88 for q in pool):
            pool.append(p)
            if len(pool)==14:
                break
    x = np.sort(pool)
    z = np.maximum(abs(sosfiltfilt(main['sos'],audio.astype(float)))/32768,1e-12)
    earlier = np.array([z[p-441:p-88].max() for p in x])
    w = np.log(z[x])+np.log(z[x]/np.maximum(z[x],earlier))
    subsets = [s for s in combinations(range(len(x)),7)
               if all(x[b]-x[a]>441 for a,b in zip(s,s[1:]))]
    subsets.sort(key=lambda s:(-sum(w[i] for i in s),s[::-1]))
    return x[np.asarray(subsets,dtype=int).reshape(-1,7)]


def replay():
    anchors = read(Path(sys.argv[3]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    crops = defaultdict(dict)
    for a in anchors:
        crops[a['component']][int(a['clip'])] = int(a['offset'])
    labels = {r['component']:np.fromstring(r['clips'],sep=' ',dtype=int)
              for r in read(Path(sys.argv[4])/'id-riskmono-support.csv',main['pins']['id-riskmono-support.csv'])}
    original = {r['component']:r for r in read(peakset/'id-peakset-decisions.csv',
                '021338d97c62fc1b2bdb0289a492cad86927cde2d38564a66730ebada5291edc') if r['method']=='past'}
    ranks = {r['component']:r['rank'] for r in read(peakset/'id-peakset-control.csv',
             '1a7dde1babc234fa4d8523c12f94f0e6a2531660ee107f90c48dddeac3faf67a')}
    rng = np.random.default_rng(2163)
    records = []
    for r in read(folder/'id-sevensearch-decisions.csv','4d344437a4266fc49615a2490910276c45b1901cd850eef27abc6b83ee388861'):
        k = r['component']
        lo,hi = int(r['first'])-882,int(r['last'])+882
        audio = main['pcm'](crops[k],lo,hi)
        x = candidate_sets(audio)
        t = np.fromstring(r['reference'],sep=' ',dtype=int)-lo
        full = np.all(abs(x-t)<=88,axis=1)
        assert ranks[k]==(str(np.argmax(full)+1) if full.any() else '')
        order = rng.permutation(7)
        candidates = []
        for j,selected in enumerate(x[:10] if len(x) else [np.array([],dtype=int)]):
            matches = int((abs(selected[:,None]-t)<=88).any(0).sum())
            scores = main['classify'](audio,selected,labels[k],order,matches==7)
            candidates.append(dict(component=k,day=r['day'],rows=int(r['rows']),
                                   rank=j+1 if len(x) else 0,picked=main['stringify'](selected+lo),
                                   matches=matches,**scores))
        new,old = candidates[0],original[k]
        for field in ('picked','mask','matches','S04_issue','Remote_issue'):
            assert str(new[field])==old[field]
        for field in ('S04','Remote','credit'):
            assert abs(float(new[field] or 0)-float(old[field] or 0))<1e-12
        records.append(candidates)
    assert len(records)==67
    return records


def choose(records,model):
    rows = []
    for choices in records:
        def best(options):
            return max(options,key=lambda r:r[model])
        a,b = choices[0],best(choices)
        assert a[model+'_issue']<=b[model+'_issue']
        mask = a['rows']==2 and any(r['matches']==7 for r in choices)
        remaining = [r for r in choices if r['matches']<7]
        masked = best(remaining) if mask and remaining else None
        row = dict(component=a['component'],day=a['day'],rows=a['rows'],model=model,
                   options=len(choices) if a['rank'] else 0,winner=b['rank'],mask_test=int(mask),
                   substitute=masked['rank'] if masked else 0,
                   substitute_issue=masked[model+'_issue'] if masked else 0)
        for tag,r in [('first',a),('max',b)]:
            row[tag+'_matches'] = r['matches']
            row[tag+'_mask'] = r['mask']
            row[tag+'_prob'] = r[model]
            row[tag+'_issue'] = r[model+'_issue']
            row[tag+'_credit'] = r['credit']
        rows.append(row)
    return rows


def match(values,n):
    if not n:
        return np.zeros(len(values))
    border = np.sort(values)[-n]
    top = values>border
    return top+(values==border)*((n-top.sum())/(values==border).sum())


def report(label,rows):
    def col(k):
        return np.array([r[k] for r in rows])
    counts = []
    hit = []
    for tag in ('first','max'):
        calls = col(tag+'_issue')
        matched = col(tag+'_matches')
        mask = col(tag+'_credit')
        correct = calls*mask
        hit.append(correct)
        counts.extend([matched.sum(),sum(matched==7),sum((matched==7)&(col('rows')==2)),sum(mask),
                       sum(calls),sum(correct),sum(calls)-sum(correct),sum(calls*(col('rows')==1))])
    kept = np.minimum(*hit)
    counts.extend([kept.sum(),(hit[0]-kept).sum(),(hit[1]-kept).sum(),
                   sum((col('max_issue')-col('first_issue'))*(col('rows')==1)),
                   col('mask_test').sum(),sum(col('substitute')>0),col('substitute_issue').sum()])
    scores = np.array([float(r['max_prob'] or -1) for r in rows])
    global_weight = match(scores,col('first_issue').sum())
    local_weight = np.zeros(len(rows))
    for day in set(col('day')):
        idx = col('day')==day
        local_weight[idx] = match(scores[idx],col('first_issue')[idx].sum())
    for w in (global_weight,local_weight):
        counts.extend([w@col('max_credit'),w@(col('rows')==1)])
    print(label,len(rows),*counts)


def save(name,rows):
    with (here/f'id-setconsistency-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


records = replay()
save('candidates',[r for options in records for r in options])
decisions = []
for model in panels:
    rows = choose(records,model)
    decisions.extend(rows)
    print(model,'subset n [marks full full_double masks issued correct errors single] first then maximum',
          'retained lost gained new_single eligible remaining substitutes [correct single] global then daily')
    report('all',rows)
    for day in sorted({r['day'] for r in rows}):
        report(day,[r for r in rows if r['day']==day])
        report('omit'+day,[r for r in rows if r['day']!=day])
save('decisions',decisions)
