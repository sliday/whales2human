"""Leave one date out, with a shared gallery for the one- and five-click queries."""
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
from statistics import median, mean
import hashlib
import sys
import openpyxl

photos, book = map(Path, sys.argv[1:])
assert hashlib.sha256(photos.read_bytes()).hexdigest() == 'edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774'
assert hashlib.sha256(book.read_bytes()).hexdigest() == '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'
index = {}
for line in photos.read_text().splitlines()[2:41]:
    sheet, name, day, key = [s.strip() for s in line.split('|')[1:5]]
    index[sheet,key] = name,day
assert len(index)==39
pulses = defaultdict(list)
wb = openpyxl.load_workbook(book,read_only=True,data_only=True)
for ws in wb:
    for year, kind, date, file, t, *features in ws.iter_rows(min_row=2,max_col=8,values_only=True):
        key = (ws.title,str(file).strip())
        if year in (2015,2016) and str(kind).startswith('1') and key in index:
            pulses[key].append((float(t),features))
wb.close()
data = {}
for key in index:
    first = [r for t,r in sorted(pulses[key],key=lambda x:x[0])[:5]]
    if len(first)!=5 or not all(isinstance(y,(float,int)) and y>0 for r in first for y in r):
        continue
    feat = [[Decimal(str(y)) for y in z] for z in zip(*first)]
    data[key] = [(z[0],median(z)) for z in feat]
print('keys / matched / usable',len(index),sum(bool(x) for x in pulses.values()),len(data))


def score(x, name, refs):
    dist = {k:abs(x-v) for k,v in refs.items()}
    return (1/list(dist.values()).count(dist[name]) if dist[name]==min(dist.values()) else 0)


results = defaultdict(list)
for key, feats in data.items():
    name,day = index[key]
    scores = []
    for j, queries in enumerate(feats):
        train = defaultdict(list)
        for other, f in data.items():
            who, when = index[other]
            if other[0] == key[0] and when != day:
                train[who,when].append(f[j][1])
        by_name = defaultdict(list)
        for (who,when), values in train.items():
            by_name[who].append(median(values))
        refs = {w:median(vals) for w,vals in by_name.items()}
        if name not in refs or len(refs)<2:
            break
        scores.extend(score(x,name,refs) for x in queries)
    if scores:
        results[day].append([1/len(refs)]+scores)

print('date, files, chance, phase1 phase5 cepstrum1 cepstrum5 autocorrelation1 autocorrelation5')
daily = {d:list(map(mean,zip(*r))) for d,r in results.items()}
for d in sorted(daily):
    print(d,len(results[d]),*map(lambda x:round(x,5),daily[d]))
print('files, dates',sum(map(len,results.values())),len(daily))
print('average',*[round(mean(c),6) for c in zip(*daily.values())])
for j in (1,3,5):
    diff = [r[j]-r[0] for r in daily.values()]
    loo = [(sum(diff)-x)/(len(diff)-1) for x in diff]
    print('column',j,'omit day gain range',round(min(loo),6),round(max(loo),6))
