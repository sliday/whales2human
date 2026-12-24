"""Recover original #2199 and #2201 alert positions on the 96 kHz clocks."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
w = runpy.run_path(str(here/'id_window.py'))
s = w['pinned'](here/'id_transfer_suppression.py','d56a5d68b21ca335137f5231ec23531ade3b2532f62b65f8bb4ab4774770cc2b')
a,m = s['a'],s['m']
h = w['pinned'](here/'id_bootstrap.py','7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9')
d = w['pinned'](here/'id_detector.py','a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59')
c = w['pinned'](here/'id_clutter.py','1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7')
m['verify'](root)
rows = m['load_rows'](root/m['S19A_NAME'])
m['clusters'](rows)
parts = a['segments'](root,rows)
allmarks = sorted((t,r['line'],k) for r in rows for k,t in enumerate(r['t']))
files,groups,data,_,_,train,protected = w['prepare'](root,h,d,c)
assert len(train)==2062



def export(panel,query,times,links,group):
    def unit(r):
        return r.get('file') or int(r['segment'])
    def load(suffix):
        with (root/f'id-{panel}-{suffix}.csv').open() as f:
            return [r for r in csv.DictReader(f) if r.get('arm','forward')=='forward']
    targets = {(unit(r),int(r['start'])):r for r in load('targets')}
    prob = w['softmax'](np.stack([r['x'][:15] for r in train]),
                        np.array([r['y'] for r in train]),np.stack([r['x'][:15] for r in query]))
    pred = w['decisions'](prob,True)
    arr = sorted(map(int,np.flatnonzero(pred)),
                 key=lambda i:(-prob[i].max(),query[i]['name'],query[i]['k']))
    errors = []
    for i,r in zip(arr,load('alerts'),strict=True):
        f,k = query[i]['name'],int(query[i]['k'])
        assert (f,k,str(group[f]))==(unit(r),int(r['start']),r['group'])
        assert ('','ABAB','ABBA')[pred[i]]==r['pattern']
        errors.append(abs(prob[i].max()-float(r['score'])))
        seq = [links[f].get(k+j,-1) for j in range(4)]
        target = targets.get((f,seq[0])) if seq==list(range(seq[0],seq[0]+4)) else None
        match = target and h['label'](list(map(int,target['rows'].split('+'))))==pred[i]
        assert r['target']==(target['index'] if match else '')
        t = [int(n) for n in times[f][k:k+4]]
        assert t[0]>=288 and len(t)==4
        output.append(dict(panel=panel,unit=f,start=k,p1=t[0],p2=t[1],p3=t[2],p4=t[3],
                           left=t[0]-288,right=t[3]+289))
    print(panel,len(arr),'max score difference',max(errors))
    assert max(errors)<1e-8


output = []
times,links = {},{}
for g in sorted(set(groups.values())):
    score,cutoff = w['event_fit'](data,sorted(n for n in groups if groups[n]!=g))
    for n in sorted(n for n in groups if groups[n]==g):
        raw,z = data[n][:2]
        times[n] = raw[score(z)>=cutoff]
        _,links[n],_ = d['align'](files[n]['.xls'],times[n])
query = c['assemble'](files,times,h,protected)
export('alertruns',query,times,links,groups)

score,cutoff = w['event_fit'](data,sorted(data))
times,links,groups,seen,query = {},{},{},{},[]
for n,seg in enumerate(parts):
    marks = np.array([round((t-seg['s']/120000)*96000) for t,i,j in allmarks
                      if seg['s']<=t*120000<seg['end']],dtype=int)
    x = seg['x']
    raw = d['detect'](x)
    z = score(c['describe'](x,raw,d['SOS'])[0]) if len(raw) else np.array([])
    times[n] = s['thin'](raw[z>=cutoff])[1]
    links[n] = s['align'](times[n],marks)
    groups[n] = seg['cluster']
    query.extend(a['windows'](x,times[n],n,h,protected,seen))
export('runtransfer',query,times,links,groups)
with (here/'id-audiocost-intervals.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(output[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(output)
