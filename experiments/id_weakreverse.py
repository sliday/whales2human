"""Reconstruct every BLE block, confirm forward links and freeze reverse queries."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import itertools
import json
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = Path(sys.argv[1])
FS = 16000


def load():
    tracks = defaultdict(lambda:defaultdict(list))
    with (HERE/'id-twoarrays-main-marks.tsv').open() as f:
        for r in csv.DictReader(f,delimiter='\t'):
            by_id = tracks[r['file']]
            if r['track']!='-':
                by_id[int(r['track'])] = list(itertools.accumulate(map(int,r['sample_deltas'].split(','))))
    if len(tracks)!=40:
        raise ValueError('main support')
    with (HERE/'id-lagtag-interior.csv').open() as f:
        names = {r[k] for r in csv.DictReader(f) for k in ('first','second')}
    if len(names)!=92 or names & tracks.keys():
        raise ValueError('interior support')
    for name in sorted(names):
        by_id = tracks[name]
        with np.load(CACHE/(Path(name).stem+'.npz')) as z:
            for t,k in zip(z['times'],z['labels'],strict=True):
                by_id[int(k)].append(round(float(t)*FS))
    with (HERE/'id-weakreverse-hashes.txt').open('w') as f:
        for name,group in sorted(tracks.items()):
            raw = json.dumps(sorted(group.items()),separators=(',',':')).encode()
            print(name,len(group),sum(map(len,group.values())),hashlib.sha256(raw).hexdigest(),file=f)
    return tracks


def block(tracks,start):
    return {k:[t-start for t in values if start<=t<start+20*FS] for k,values in tracks.items()}


def links(a,b):
    chosen = {}
    for k,series in sorted(a.items()):
        obs = [t for t in series if 2*FS<=t<7*FS]
        if len(obs)<5:
            continue
        options = []
        for j,marks in b.items():
            votes = Counter()
            for t in obs:
                bins = set()
                for u in marks:
                    if u>=10*FS:
                        continue
                    bins.update(range(max(-2000,(u-t-80+15)//16),min(2000,(u-t+80)//16)+1))
                votes.update(bins)
            options.extend((-n,abs(ms),ms,j) for ms,n in votes.items() if n>=4 and 10*n>=7*len(obs))
        if options:
            _,_,ms,j = min(options)
            chosen[k] = (j,ms,len(obs))
    counts = Counter(j for j,_,_ in chosen.values())
    return [[k,j,ms,n] for k,(j,ms,n) in chosen.items() if counts[j]==1]


def queries(x):
    return sorted([t,k] for k,v in x.items() for t in v if 192320<=t<256000)


tracks = load()
reference = {(w['first'],w['block']):w for w in map(json.loads,(HERE/'id-lagtag-windows.jsonl').read_text().splitlines())}
counts = defaultdict(Counter)
output = []
for manifest in ('id-twoarrays.csv','id-lagtag-interior.csv'):
    seen = set()
    with (HERE/manifest).open() as f:
        for r in csv.DictReader(f):
            file = r['first']
            day = file[8:16]
            panel = 'interior' if 'interior' in manifest else 'transfer' if day in seen else 'screen'
            seen.add(day)
            offset = int(r['offset'])-51
            c = counts[panel,day]
            c['files']+=1
            for i in range(9):
                a = block(tracks[file],i*20*FS)
                b = block(tracks[r['second']],(i*20+offset)*FS)
                old = links(a,b)
                if panel!='screen' and len(old)>=2:
                    w = reference.pop((file,i))
                    if (old!=[s[:4] for s in w['seeds']] or
                        queries(a)!=[[round(t*FS),k] for t,k,*_ in w['queries']] or
                        {k:v for k,v in b.items() if v}!={k:[round(t*FS) for t in v] for k,v in w['receiver']}):
                        raise ValueError((file,i))
                new = links(b,a)
                c['forward']+=int(len(old)>=2)
                c[('zero','one','multi')[min(2,len(new))]]+=1
                if len(new)<2:
                    continue
                q = queries(b)
                pool = sorted({t for v in a.values() for t in v})
                c['both']+=int(len(old)>=2)
                c['queries']+=len(q)
                for t,k in q:
                    represented = any(s[0]==k for s in new)
                    c['known' if represented else 'outside']+=1
                    votes = [s[0] for s in new if min(abs(u-t-16*s[2]) for u in pool)<=160]
                    c['calls']+=int(len(votes)==1)
                    c['mask']+=int(represented and len([j for j in votes if j!=k])==1)
                output.append(dict(panel=panel,day=day,first=file,second=r['second'],offset=offset,
                                   block=i,forward=int(len(old)>=2),links=new,pool=pool,queries=q))
if reference or sum(v['files'] for v in counts.values())!=66:
    raise ValueError('incomplete inventory')
with (HERE/'id-weakreverse-windows.jsonl').open('w') as f:
    for row in output:
        print(json.dumps(row,separators=(',',':')),file=f)
fields = 'files zero one multi forward both queries known outside calls mask'.split()
print('panel date',*fields)
for panel in ('screen','transfer','interior'):
    total = Counter()
    for (p,d),c in sorted(counts.items()):
        if p==panel:
            total.update(c)
            print(p,d,*(c[k] for k in fields))
    print(panel,'all',*(total[k] for k in fields))
