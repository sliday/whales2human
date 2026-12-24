"""Independent enumeration of phase and tempo cases from CSV clocks."""
from decimal import Decimal as D
from collections import defaultdict,Counter
from pathlib import Path
import sys
import csv

root,out = map(Path,sys.argv[1:])
sections = defaultdict(set)
with (root/'dialogues.csv').open(encoding='utf-8-sig') as stream:
    for r in csv.DictReader(stream):
        if r['REC'].startswith('sw061b'):
            sections[D(r['TsTo'])].add(r['REC'][6:9])
blocks = defaultdict(list)
with (root/'roles.csv').open(encoding='utf-8-sig') as stream:
    for i,r in enumerate(csv.DictReader(stream),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or rec in (
                'sw061b002_14375','sw085a001_1109','sw085a002_9376'):
            continue
        s = D(r['TsTo']).quantize(D('.0000001'))
        if rec=='sw061b00':
            key, = sections[s]
            rec += '_'+key
        e = s+sum(D(r[f'ICI{j}']).quantize(D('.0000001')) for j in range(1,min(41,int(r['nClicks']))))
        blocks[rec].append((s,e,int(r['Whale']),i))

from itertools import product

expected = {}
histories = {}
for rec,rows in blocks.items():
    streams = {r:sorted((s,i) for s,_,a,i in rows if a==r) for r in (1,2)}
    def windows(seq):
        for k in range(len(seq)-2):
            x,y,z = [v[0] for v in seq[k:k+3]]
            if 1<=y-x<=8 and 1<=z-y<=8:
                yield seq[k:k+5]
    for x,y in product(windows(streams[1]),windows(streams[2])):
        a,b,c = [v[0]-u[0] for u,v in zip(x[:3],y[:3])]
        p = (x[1][0]+y[1][0]-x[0][0]-y[0][0])/2
        old = (a+b)/2
        if max(map(abs,(a,b,c))) > p/2:
            continue
        if any(len(z)>3 and z[3][0]<=max(x[2][0],y[2][0]) for z in (x,y)):
            continue
        scores = []
        for k in (3,4):
            if any(len(z)<=k or not 1<=z[k][0]-z[k-1][0]<=8 for z in (x,y)):
                break
            d = y[k][0]-x[k][0]
            u,v = abs(old-d),abs(c-d)
            scores.extend([1 if u<v else 0 if u>v else .5,int(u<=p/10)])
            if k==3:
                scores.extend([float(u),float(v)])
        if len(scores)==4:
            scores.extend([-1,-1])
        for name,tol,step in [('P',10,15),('W',15,10)]:
            if 100*abs(a-b)<=tol*p and 100*abs(old-c)>=step*p:
                expected[name,rec,x[2][1],y[2][1]] = scores or [-1]
    for r in (1,2):
        for t,i in streams[r]:
            own = [s for s,k in streams[r] if (s,k)<=(t,i)][-3:]
            partner = [(s,k) for s,k in streams[3-r] if s<=t][-3:]
            if len(own)<3 or len(partner)<3:
                continue
            other = [s for s,k in partner]
            if any(not 1<=v-u<=8 for seq in [own,other] for u,v in zip(seq,seq[1:])):
                continue
            age = (t-other[2])*2/(other[2]-other[0])
            if not D('.75')<=age<=3:
                continue
            label = 'silent' if age>=D('1.75') else 'late' if age>=D('1.25') else 'ordinary'
            limit = (t-own[0])/2
            if max(rows)[0]<t+D('1.1')*limit:
                expected['excluded',rec,i] = [label]
                continue
            future = [s-t for s,k in streams[r] if (s,k)>(t,i)]
            slow = not any(g<=D('1.1')*limit for g in future)
            fast = any(g<D('.9')*limit for g in future)
            extra = [s for s,_,a,_ in rows if a>2 and s<=t]
            histories[rec,i] = (r,own[1]-own[0],own[2]-own[1],label,int(slow),int(fast))
            expected['T',rec,i,partner[-1][1]] = [label,int(slow),int(fast),
                int(not any(s>other[-1] for s in extra)),int(any(s>=t-8 for s in extra))]

counts = Counter()
for line in out.read_text().splitlines():
    key,*parts = line.split()
    if key not in ('P','W','T','excluded'):
        continue
    n = 2 if key=='excluded' else 3
    k = (key,parts[0],*map(int,parts[1:n]))
    vals = parts[n:]
    if key in ('T','excluded'):
        vals = [vals[0],*map(int,vals[1:])]
    else:
        vals = list(map(float,vals))
    assert expected.pop(k)==vals,k
    counts[key]+=1
assert not expected
print(counts)

# Verify compatibility, outcome and non-reuse of reported matches.
used = set()
matched = Counter()
for line in out.read_text().splitlines():
    if line.startswith('match '):
        _,label,rec,i,j,a,b = line.split()
        x,y = [histories[rec,int(k)] for k in (i,j)]
        assert x[0]==y[0] and x[3]==label and y[3]=='ordinary'
        assert all(D(1)/D('1.2')<=x[k]/y[k]<=D('1.2') for k in [1,2])
        idx = 4 if label=='late' else 5
        assert (x[idx],y[idx])==(int(a),int(b))
        for row in (i,j):
            assert (label,row) not in used
            used.add((label,row))
        matched[label,a,b]+=1
print(matched)
