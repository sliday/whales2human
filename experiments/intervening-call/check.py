"""Independent stream cuts and exact support. Reveal outcomes only with --score."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_EVEN
from itertools import combinations
from pathlib import Path
import xlrd
from math import comb

if len(sys.argv) not in (2,3) or sys.argv[2:] not in ([],['--score']):
    raise SystemExit('check.py DATA [--score]')

score = len(sys.argv)==3
root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
pins = {'roles.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'dialogues.csv':'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'}
for file,prefix,n in [('inputs.sha256','S04/',27),('paired-opening.sha256','Remote/',33)]:
    rows = [s.split() for s in (exp/file).read_text().splitlines() if s.strip()]
    sheets = {path:h for h,path in rows if path.startswith(prefix) and path.endswith('.xls')}
    if len(sheets)!=n:
        raise ValueError(file)
    pins.update(sheets)
for name,h in pins.items():
    if hashlib.sha256((root/name).read_bytes()).hexdigest()!=h:
        raise ValueError(name)


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def label(gaps):
    if not 2<=len(gaps)<=40 or any(not x.is_finite() or x<=0 for x in gaps):
        return None
    ratio = (gaps[-1]*(len(gaps)-1)/sum(gaps[:-1])).quantize(D('1e-9'),rounding=ROUND_HALF_EVEN)
    return 0 if ratio<D('.8') else 2 if ratio>D('1.25') else 1


roster = ['sw'+v for v in '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'.split()]
days = {'sw'+v[5:]: r['date'] for r in read(exp.parent/'tools/encounters.csv')
        for v in r['views'].split() if v.startswith('S19A:')}
parts = [(D(r['TsTo']),r['REC'][6:9]) for r in read(root/'dialogues.csv')
         if r['REC'].startswith('sw061b')]
blocks = defaultdict(list)
valid = defaultdict(list)
for i,r in enumerate(read(root/'roles.csv'),2):
    tag,rec,t = r['Tag'],r['REC'],D(r['TsTo'])
    role,n = int(r['Whale']),int(r['nClicks'])
    if role not in (1,2):
        continue
    gaps = [D(r[f'ICI{j}']) for j in range(1,n)] if 3<=n<=41 else []
    value = label(gaps)
    if role==1 and value is not None:
        valid[days[tag],n].append((tag,i,gaps))
    if tag not in roster:
        continue
    if rec=='sw061b00':
        part, = {p for s,p in parts if abs(t-s)<=D('.0001')}
        rec += '_'+part
    panel = 'early' if tag in roster[:7] else 'later'
    blocks[panel,days[tag],tag,rec].append((t,i,t+sum(gaps),str(role),value))

disputed = set()
for group in valid.values():
    for (a,i,x),(b,j,y) in combinations(group,2):
        if a!=b and all(abs(l-r)<D('.002') for l,r in zip(x,y)):
            disputed.update([i,j])

remote = {'CETI22-027':'2022-07-09'}
for n,d in zip([70,86,104,109,116,157,184,192,205,221,225,232],[1,2,3,4,4,7,10,10,13,13,13,15]):
    remote[f'CETI23-{n:03d}'] = f'2023-03-{d:02d}'
for name in pins:
    stem = Path(name).stem
    if not name.endswith('.xls') or stem in ('sw140b_Coda_27','sw143a_Coda_8'):
        continue
    sh = xlrd.open_workbook(str(root/name)).sheet_by_index(0)
    may = name.startswith('S04/')
    if may:
        if not set(sh.col_values(1)[1:])<={0,1}:
            continue
        panel = 'May-alt' if stem.startswith('sw140a') else 'May'
        day = '2018-05-23' if stem.startswith('sw143a') else '2018-05-20'
    else:
        panel = 'Remote' if stem in remote else 'undated'
        day = remote.get(stem,'unknown')
    for j in range(int(may),sh.nrows):
        x = [D(str(v)) for v in sh.row_values(j)[4 if may else 0:] if v!='']
        if not x or not may and len(x)<2:
            continue
        if may:
            x.sort()
            if len(x)!=sh.cell_value(j,0):
                raise ValueError((stem,j+1))
        role = str(2-int(sh.cell_value(j,1))) if may else '-'
        gaps = [b-a for a,b in zip(x,x[1:])]
        blocks[panel,day,stem,''].append((x[0],j+1,x[-1],role,label(gaps)))

totals = defaultdict(Counter)
for (panel,day,tag,rec),raw in sorted(blocks.items()):
    events = sorted(raw)
    available = Counter()
    tally = Counter()
    for j in range(2,len(events)):
        b,c,d = events[j-2:j+1]
        def allowed(row):
            return row[4] is not None and (panel not in ('early','later') or row[1] not in disputed)
        if not all(map(allowed,(b,c,d))) or not (0<c[0]-b[0]<=10 and 0<d[0]-c[0]<=10):
            continue
        if max(b[2],c[2])+D('.100')>d[0]:
            continue
        order = b[3]+c[3]+d[3]
        if order in ('121','211','122','212') and b[4]!=c[4]:
            tally[order,'cases'] += 1
            if j-2>=available[order]:
                tally[order,'disjoint'] += 1
                available[order] = j+1
            if score:
                result = 'B' if d[4]==b[4] else 'C' if d[4]==c[4] else 'other'
                tally[order,result] += 1
        if j>=3:
            a = events[j-3]
            if allowed(a) and 0<b[0]-a[0]<=10 and a[2]+D('.100')<=d[0] and a[4]!=c[4]:
                tally['1851','cases'] += 1
                if score:
                    tally['1851','B'] += int(d[4]==b[4])
                    tally['1851','C'] += int(d[4]==c[4])
    totals[panel,day].update(tally)
    totals[panel,'all'].update(tally)
    if panel.startswith('May'):
        totals['combined','all'].update(tally)
        if day=='2018-05-23':
            totals['May-alt',day].update(tally)
            totals['May-alt','all'].update(tally)

print('disputed rows',len(disputed))
print('order=conflicts/disjoint' + ('/B/C/neither' if score else ''),
      'append /critical wins/power for totals. Critical wins > disjoint means impossible.')
print('1851=quartets' + ('/copy B/copy C' if score else ''))
for (panel,day),tally in sorted(totals.items()):
    parts = []
    if panel not in ('Remote','undated','combined'):
        for order in ('121','211','122','212'):
            n = tally[order,'disjoint']
            fields = [str(tally[order,'cases']),str(n)]
            if score:
                fields.extend(str(tally[order,k]) for k in ('B','C','other'))
            if day=='all':
                need = n+1
                tail = 0
                for k in range(n,-1,-1):
                    tail += comb(n,k)
                    if 20*tail>2**n:
                        break
                    need = k
                power = sum(comb(n,k)*13**k*7**(n-k) for k in range(need,n+1))/20**n
                fields.extend([str(need),f'{power:.5f}'])
            parts.append(order+'='+'/'.join(fields))
    q = ['cases','B','C'] if score else ['cases']
    print(panel,day,*parts,'1851='+'/'.join(str(tally['1851',k]) for k in q))
