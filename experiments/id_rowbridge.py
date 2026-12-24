"""Post hoc worksheet-stratum decomposition of fixed #2277 losses."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from math import fsum
from pathlib import Path
import sys

import xlrd


root, table = map(Path,sys.argv[1:])
here = Path(__file__).resolve().parent
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def sheet(panel,name):
    remote = panel=='Remote'
    fs = 96000 if remote else 60000
    rel = f'{panel}/{name}.xls'
    records = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    seen = set()
    rows = defaultdict(set)
    counts = Counter()
    for i in range(0 if remote else 1,records.nrows):
        marks = tuple(round(v*fs) for v in records.row_values(i)[0 if remote else 4:]
                      if isinstance(v,(int,float)))
        if marks in seen:
            continue
        seen.add(marks)
        for t in marks:
            rows[t//fs].add(i+1)
            counts[t//fs] += 1
    return rows,counts


def classify(a,b):
    if a and b:
        return 'shared' if a & b else 'disjoint'
    if a:
        return 'earlier_only'
    if b:
        return 'current_only'
    return 'neither'


def collect():
    path = checked(table,'5d3eb4c469c5056be52e41d84405846af58b4458f43e0de91f947f0851492347')
    sheets = {}
    with path.open() as f:
        for record in csv.DictReader(f):
            key = record['panel'],record['file']
            if key not in sheets:
                sheets[key] = sheet(*key)
            rows,counts = sheets[key]
            t = int(record['second'])
            assert counts[t]==int(record['count'])
            assert bool(rows[t-1])==bool(int(record['previous']))
            a,b = rows[t-2],rows[t]
            y = int(bool(b))
            current = (float(record['current'])-y)**2
            lagged = (float(record['lagged'])-y)**2
            permuted = float(record['permuted_loss'])
            yield dict(panel=key[0],file=key[1],day=record['day'],second=t,
                       earlier=' '.join(map(str,sorted(a))),current=' '.join(map(str,sorted(b))),
                       stratum=classify(a,b),current_loss=current,lagged_loss=lagged,
                       permuted_loss=permuted,gain=current-lagged,perm_gain=permuted-lagged)


def summary(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        terms = ['current_loss','lagged_loss','permuted_loss','gain','perm_gain']
        totals = {k:fsum(r[k] for r in data) for k in terms}
        subsets = [('all','',data)]
        for label in ('shared','disjoint','earlier_only','current_only','neither'):
            subsets.append(('stratum',label,[r for r in data if r['stratum']==label]))
        other = [r for r in data if r['stratum']!='shared']
        subsets.append(('no_shared','',other))
        for d in sorted({r['day'] for r in data}):
            subsets.append(('no_shared_drop_day',d,[r for r in other if r['day']!=d]))
        for scope,label,sub in subsets:
            n = len(sub)
            result = dict(panel=panel,scope=scope,key=label,n=n,share=n/len(data),
                          files=len({r['file'] for r in sub}),days=len({r['day'] for r in sub}))
            for k in terms:
                v = fsum(r[k] for r in sub)
                result[k] = v/n if n else ''
                if k in ('gain','perm_gain'):
                    result[k+'_sum'] = v
                    result[k+'_share'] = v/totals[k]
            yield result


def save(kind,rows):
    with (here/f'id-rowbridge-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(collect())
assert len(rows)==len({(r['panel'],r['file'],r['second']) for r in rows})==7294
save('seconds',rows)
save('summary',list(summary(rows)))
