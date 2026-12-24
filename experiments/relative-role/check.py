"""Independent decimal and multiplicative recount of relative pace."""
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
types, raw = {}, {}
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
        n = sum(D(r[f"ICI{j}"])>0 for j in range(1,min(41,int(r["nClicks"]))))
        types[i] = r["guy_coda_type"], n
        raw[i] = rec[2:6], (e-s)/n

from statistics import median
from math import isclose
from itertools import groupby

pace = {}
for key,ids in groupby(sorted(types,key=types.get),types.get):
    group = list(ids)
    for day in {raw[i][0] for i in group}:
        train = [raw[i][1] for i in group if raw[i][0]!=day]
        if len(train)>=10:
            center = median(train)
            for i in group:
                if raw[i][0]==day:
                    pace[i] = raw[i][1]/center


def pair(rows):
    if len(rows)!=2 or {x[2] for x in rows}!={1,2} or not D('.002')<rows[1][0]-rows[0][0]<=8:
        return
    if all(x[3] in pace for x in rows):
        return tuple(x[3] for x in sorted(rows,key=lambda x:x[2]))


def ratio(p):
    return pace[p[1]]/pace[p[0]]


def size(z):
    return max(z,1/z)


expected = {}
extra = Counter()
for rec,rows in blocks.items():
    rows.sort()
    counts = Counter()
    for k in range(len(rows)-3):
        seq = []
        for j in range(k,min(k+10,len(rows)),2):
            if j>k and (max(rows[j-1][1],rows[j-2][1])>=rows[j][0] or rows[j][0]-rows[j-1][0]>8):
                break
            p = pair(rows[j:j+2])
            if not p:
                break
            seq.append(p)
        if len(seq)<2:
            continue
        a,b = seq[:2]
        x,y = ratio(a),ratio(b)
        def save(test,n,*values):
            counts[test]+=1
            if counts[test]<=3:
                expected[test,rec,sum(seq[:n],())] = list(map(float,values))
        changed = any(types[i][0]!=types[j][0] for i,j in zip(a,b))
        for name,eligible in [('changed',changed),('pooled',not changed),
                              ('identical',len({types[i] for i in a+b})==1)]:
            if eligible:
                save('diag-'+name,2,abs((y/x).ln()),abs(y.ln()),int((x-1)*(y-1)>0))
        if k%2:
            continue
        sign = (x-1)*(y-1)
        save('switch' if changed else 'same',2,abs((y/x).ln()),abs(y.ln()),
             abs((y/x.sqrt()).ln()),int(sign>0)+.5*int(not sign))
        if len(seq)<3:
            continue
        if sign<0 and min(size(x),size(y))>D('1.02'):
            z = ratio(seq[2])
            save('swap',3,int((y-1)*(z-1)>0)+.5*int(z==1))
        change = [pace[j]/pace[i] for i,j in zip(a,b)]
        if max(map(size,change))>=D('1.1') and min(map(size,change))<=D('1.05'):
            lead = int(size(change[1])>size(change[0]))
            def shared(c):
                values = [pace[j]/pace[i] for i,j in zip(a,c)]
                if change[lead]>1:
                    return min(values)>=D('1.1')
                return max(values)*D('1.1')<=1
            save('move',3,int(shared(seq[2])),lead+1)
            if len(seq)==5:
                save('delay',5,next((j for j in (1,2,3) if shared(seq[j+1])),0))

for line in out.read_text().splitlines():
    cols = line.split()
    if cols[0]=='case' or (cols[0]=='diag' and cols[1] in ('changed','pooled','identical')):
        name = ('diag-' if cols[0]=='diag' else '')+cols[1]
        key = name,cols[2],tuple(map(int,cols[3].split(',')))
        obs = list(map(float,cols[4+int(cols[0]=='case'):]))
        ref = expected.pop(key)
        assert len(obs)==len(ref) and all(isclose(a,b,abs_tol=1e-10) for a,b in zip(obs,ref)),key
        extra[name]+=1
assert not expected
print(extra)
