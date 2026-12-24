"""Independently count held-year assignments directly from the workbook and S01."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean
import sys
import openpyxl

root = Path(sys.argv[1])
with (root/'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    data = list(csv.DictReader(f))
with Path(__file__).with_name('s07-join-audit').joinpath('clip-rows.csv').open() as f:
    mapped = {data[int(r['line'])-2]['Date'] for r in csv.DictReader(f)}
pix = defaultdict(set)
book = openpyxl.load_workbook(root/'independentset/photo.xlsx',read_only=True,data_only=True)
for r in book['Pix'].iter_rows(min_row=2,values_only=True):
    if r[8]!='M' and str(r[20]).isdigit() and int(r[20])>0:
        pix[(r[10],r[11],r[12])].add(str(int(r[20])))
book.close()
train = defaultdict(Counter)
test = defaultdict(list)
for r in data:
    name = r['IDN']
    if not (1<=int(r['codaNUM2018'])<=4930 and r['Unit'] and name.isdigit() and int(name)):
        continue
    year = int(r['Date'][-4:])
    if year<2010:
        train[r['Unit']][name]+=1
    if year==2010:
        test[r['Date'],r['Unit']].append(name)

def score(pool,truth):
    best = [k for k in pool if pool[k]==max(pool.values())]
    return sum(k in best for k in truth)/len(best)/len(truth)

for exclude in (True,False):
    daily = defaultdict(list)
    n = 0
    for (d,u),labels in test.items():
        if (exclude and d in mapped) or len(train[u])<2:
            continue
        roster = pix[datetime.strptime(d,'%d/%m/%Y').timetuple()[:3]]
        visible = {k:v for k,v in train[u].items() if k in roster}
        a,b = score(train[u],labels),score(visible or train[u],labels)
        n+=len(labels)
        daily[d].append((a,b))
        if a!=b:
            print('change',d,u,len(labels),a,b)
    print('outside map',exclude,'dates',len(daily),'rows',n,
          *[round(mean(mean(v[j] for v in group) for group in daily.values()),6) for j in (0,1)])
