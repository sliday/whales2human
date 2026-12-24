"""Recount the adjusted comparison directly from #1802 tables and Pix."""
import csv
from collections import defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import sys
import openpyxl

source = Path(sys.argv[1])
assert sha256(source.read_bytes()).hexdigest()=='10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'
book = openpyxl.load_workbook(source,read_only=True,data_only=True)
photos = defaultdict(set)
for rec in book['Pix'].iter_rows(min_row=2,values_only=True):
    if rec[8]!='M' and str(rec[20]).isdigit() and int(rec[20])>0:
        photos[date(*map(int,rec[10:13])).isoformat()].add(str(int(rec[20])))
book.close()

def read(stem):
    with Path(__file__).with_name('id-tailgate-'+stem+'.csv').open() as f:
        return list(csv.DictReader(f))

data = [r for r in read('costs') if r['panel']=='all' and r['method']=='profile']
refs = [r for r in data if r['date']=='2005-01-23']
names = {r['label'] for r in refs}
members = {(r['clip'],r['channel']):r for r in read('member')}
trials = [r for r in data if r not in refs and r['label'] in names]
days = sorted({r['date'] for r in trials})
assert len(days)==8 and len(trials)==137
calls = defaultdict(list)
for r in trials:
    for mask in (False,True):
        roster = names-{r['label']} if mask else names
        (v,k),(second,_) = sorted((float(r[n]),n) for n in roster)[:2]
        if v==second or float(members[r['clip'],r['channel']][k])<=.1:
            continue
        neg = [float(t[k]) for t in refs if t['label'] in roster-{k}]
        if 10*len(roster)*(1+sum(u<=v for u in neg))<=len(neg)+1:
            group = 'masked' if mask else 'right' if k==r['label'] else 'wrong'
            calls[group].append((days.index(r['date']),k))
for group in ('right','wrong','masked'):
    print(group,len(calls[group]),*[sum(k in photos[days[(i+s)%8]] for i,k in calls[group])
                                    for s in range(8)])
