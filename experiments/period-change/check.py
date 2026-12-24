"""Reconstruct main and reciprocal samples from decimal times, refit by normal equations."""
import csv
from collections import defaultdict, Counter
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from math import log
import sys
import numpy as np
import xlrd

root,out = map(Path,sys.argv[1:])
base = Path(__file__).resolve().parents[1]


def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


dates = {'sw'+v[5:]:date.fromisoformat(r['date']) for r in table(base.parent/'tools/encounters.csv')
         for v in r['views'].split() if v.startswith('S19A:')}
parts = defaultdict(set)
for r in table(root/'dialogues.csv'):
    if r['REC'].startswith('sw061b'):
        parts[D(r['TsTo'])].add(r['REC'][6:9])
data = defaultdict(list)
for i,r in enumerate(table(root/'roles.csv'),2):
    rec,tag,t = r['REC'],r['Tag'],D(r['TsTo'])
    part = ''
    if rec=='sw061b00':
        part, = parts[t]
    data[dates[tag],tag+'_'+rec+'_'+part].append((t,i,int(r['Whale'])))
for f in (root/'S04').glob('*.xls'):
    if f.stem in ['sw140b_Coda_19','sw140b_Coda_21','sw140b_Coda_26']:
        continue
    sh = xlrd.open_workbook(str(f)).sheet_by_index(0)
    if not set(sh.col_values(1)[1:])<={0,1}:
        continue
    dt = date(2018,5,23 if f.stem.startswith('sw143') else 20)
    for j in range(1,sh.nrows):
        vals = [D(str(t)) for t in sh.row_values(j)[4:] if t!='']
        if vals:
            data[dt,f.stem].append((min(vals),j+1,2-int(sh.cell_value(j,1))))

records = [l.split() for l in out.read_text().splitlines()]
observed = {(r[1],r[2],r[3],int(r[4])):np.array(r[5:],float) for r in records
            if r[0]=='row' and r[1] in ('main','wearer','other')}


def intervals(seq):
    return [b-a for a,b in zip(seq,seq[1:])]


allrows = defaultdict(list)
for (d,k),events in sorted(data.items()):
    seq = sorted(events)
    groups = {}
    for role in [1,2]:
        target = [(s,n) for s,n,r in seq if r==role]
        group = []
        for six in zip(*(target[a:] for a in range(6))):
            t,i = six[2]
            cue = [s for s,n,r in seq if r==3-role and s<t][-3:]
            if len(cue)<3 or cue[-1]<t-10:
                continue
            durations = intervals([s for s,n in six])+intervals(cue)
            if any(v<1 or v>15 for v in durations):
                continue
            a,b,y1,y2,y3,u,v = map(log,durations)
            group.append((i,[1,a,b,v,float(t-cue[-1]),v-u],[y1-b,y2-b,y3-b]))
        if len(group)>1:
            groups[role] = group
    for role,g in groups.items():
        labels = ['main'] if role==1 else []
        if len(groups)==2:
            labels.append('wearer' if role==1 else 'other')
        for label in labels:
            for j,(i,x,y) in enumerate(g):
                allrows[label].append((d,k,i,x+[g[j-1][1][-1]],y))

for label,rows in allrows.items():
    for dt in sorted(set(r[0] for r in rows)):
        train = [r for r in rows if r[0].year!=2018 and abs((r[0]-dt).days)>1]
        test = [r for r in rows if r[0]==dt]
        freq = Counter(r[0] for r in train)
        wt = np.array([1/freq[r[0]] for r in train])
        y = np.array([r[-1] for r in train])
        matrices = []
        for end in [[],[5],[6]]:
            cols = [0,1,2,3,4]+end
            X = np.array([r[3] for r in train])[:,cols]
            H = X.T*wt
            matrices.append((cols,np.linalg.solve(H@X,H@y)))
        for d,k,i,x,y in test:
            preds = [np.array(x)[cols]@b for cols,b in matrices]+[[0]*3]
            result = observed.pop((label,str(d),k,i))
            np.testing.assert_allclose(result,np.r_[x,y,np.array(preds).T.flatten()],atol=1e-8,rtol=0)
    print('verified',label,len(rows),sum(r[0].year==2018 for r in rows))
assert not observed

for may in [False,True]:
    groups = defaultdict(list)
    for d,k,i,x,y in allrows['main']:
        if (d.year==2018)==may:
            groups[d,k].append((np.sign(x[5]),np.sign(y[0])))
    hits = expected = total = 0
    for v in groups.values():
        a,b = np.array(v).T
        hits += sum(a==b)
        expected += sum(np.mean(b==s)*sum(a==s) for s in [-1,1])
        total += len(v)
    print('all-shifts',may,hits,total,expected)
    errors = defaultdict(list)
    for r in records:
        if r[0]=='row' and r[1] in ('wearer','other') and r[2].startswith('2018')==may:
            errors[r[1],r[2],r[3]].append((float(r[12])-np.array(r[15:17],float))**2)
    bydate = defaultdict(list)
    for role,day,k in errors:
        if role=='wearer':
            bydate[day].append([np.mean(errors[t,day,k],0) for t in ('wearer','other')])
    avg = np.mean([np.mean(v,0) for v in bydate.values()],0)
    pooled = np.mean([r for v in bydate.values() for r in v],0)
    print('ratio-of-means',may,1-avg[:,1]/avg[:,0],'block-gain',pooled[:,0]-pooled[:,1])
