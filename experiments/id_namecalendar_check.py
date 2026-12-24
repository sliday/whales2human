"""Recompute costs by clip weights and nested medians with full correlation."""
from collections import defaultdict, Counter
from pathlib import Path
from statistics import median
import csv
import wave
import sys
import numpy as np

here = Path(__file__).parent
root,ap,qp,mp = map(Path,sys.argv[1:])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv')}
audio = {}
for i in meta:
    with wave.open(str(root/'S07'/(i+'.wav'))) as w:
        audio[i] = np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)


def profile(i,times):
    curves = []
    for a in times:
        v = audio[i][a-88:a+353]
        v = v-v.mean()
        ac = np.correlate(v,v,'full')[440:]
        curves.append(abs(ac[89:221])/ac[0])
    x = sum(curves)/len(curves)
    return int(x.argmax())+89,x


anchors = read(ap)
freq = Counter(r['window'] for r in anchors)
excluded = {r['clip'] for r in anchors if freq[r['window']]>1}
component = {r['clip']:r['component'] for r in anchors}
examples = {i:profile(i,[int(r['local']) for r in anchors if r['clip']==i]) for i in meta if i not in excluded}
centers = {(r['clip'],r['anchor']):int(r['center']) for r in read(mp)}
queries = {(r['component'],r['second']):r for r in read(qp)}
rows = read(here/'id-namecalendar-decisions.csv')
for r in rows:
    query = queries[r['component'],r['second']]
    qs,gs = [],[]
    for j in ('0','1'):
        i = query['clip'+j]
        locations = query['anchors'+j].split()
        if r['mode']=='refined':
            locations = [centers[i,a] for a in locations]
        qs.append(profile(i,map(int,locations)))
        name = meta[i]['label']
        other = meta[query['clip'+str(1-int(j))]]['label']
        def group(u):
            return meta[u]['day'] if r['rule']=='dates' else component[u]
        past = [u for u in examples if meta[u]['day']<r['day'] and meta[u]['day']!=r['omit']]
        allowed = {group(u) for u in past if meta[u]['label']==other}
        clips = [u for u in past if meta[u]['label']==name and (r['rule']=='full' or group(u) in allowed)]
        if not clips:
            continue
        members = defaultdict(list)
        for u in clips:
            members[component[u]].append(u)
        assert len(members)==int(r['blocks'+j])
        dates = defaultdict(list)
        for comp,ids in members.items():
            dates[meta[ids[0]]['day']].append(comp)
        lags = {b:median(examples[u][0] for u in ids) for b,ids in members.items()}
        if r['rule']=='dates':
            lag = median(median(lags[b] for b in blocks) for blocks in dates.values())
            weights = [1/len(members[component[u]])/len(dates[meta[u]['day']])/len(dates) for u in clips]
        else:
            lag = median(lags.values())
            weights = [1/len(members[component[u]])/len(members) for u in clips]
        gs.append((lag,np.average([examples[u][1] for u in clips],axis=0,weights=weights)))
    assert int(r['available'])==(len(gs)==2)
    if len(gs)==2:
        lag,curve = zip(*gs)
        a,b = qs
        d = abs(a[0]-lag[1])+abs(b[0]-lag[0])-abs(a[0]-lag[0])-abs(b[0]-lag[1])
        assert d==float(r['lag_margin'])
        assert abs(2*(a[1]-b[1])@(curve[0]-curve[1])/132-float(r['curve_margin']))<1e-13
print('Verified',len(rows),'reference restrictions and omissions')
