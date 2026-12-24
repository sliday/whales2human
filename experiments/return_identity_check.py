"""Separate decimal CSV reconstruction and explicit pair enumeration."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
import sys

path = Path(sys.argv[1])/'retagged/codas.csv'
assert sha256(path.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
groups = defaultdict(list)
early = '106a 114b 119a 061b 078a 085a 090a'.split()
late = '091b 097a 100b 115b 133b 134a'.split()
start,end,role,kind,book,day = {},{},{},{},{},{}
with path.open() as f:
    for i,r in enumerate(csv.DictReader(f),2):
        day[i] = r['Tag'][2:]
        if day[i] not in early+late+['103a']:
            continue
        groups[day[i],r['REC']].append(i)
        book[i], role[i], kind[i] = r['REC'],r['Whale'],r['guy_coda_type']
        start[i] = D(r['TsTo'])
        gaps = [D(r[f'ICI{j}']) for j in range(1,min(41,int(r['nClicks'])))]
        if int(r['nClicks'])<=40 and all(g>0 for g in gaps):
            end[i] = start[i]+sum(gaps)

ident = {i:int(k=='1+1+3') for i,k in kind.items()}
cases, streak, previous = {},set(),{}
for ids in groups.values():
    for b in sorted(ids,key=start.get):
        older = [i for i in ids if start[i]<start[b]]
        own = [i for i in older if role[i]==role[b]]
        if not own:
            continue
        p = max(own,key=start.get)
        previous[b] = p
        delta = start[b]-start[p]
        if delta>60 or p not in end or end[p]>start[b]:
            continue
        if any(start[i] in (start[b],start[p]) and role[i]!=role[b] for i in ids):
            continue
        others = [i for i in older if start[i]>start[p] and role[i]!=role[b]]
        if any(i not in end for i in others):
            continue
        eligible = sorted([i for i in others if end[i]<=start[b]-D('.25')],key=end.get)
        if not eligible or (len(eligible)>1 and end[eligible[-2]]==end[eligible[-1]]):
            continue
        a = eligible[-1]
        cases[b] = (p,a,int(delta>=10),ident[p],ident[a],ident[b])
        if p in previous and start[p]-start[previous[p]]<=60 and kind[p]==kind[previous[p]]:
            streak.add(b)

ec2 = {b: cases.pop(b) for b in list(cases) if day[b]=='103a'}


def compare(label, ids, repeat=False, exact=False, timing=False):
    bins = defaultdict(list)
    for b in sorted(ids):
        p,a,long,x,y,z = cases[b]
        age = start[b]-end[a]
        band = sum(age>=v for v in (1,3,10)) if timing else 0
        bins[day[b],book[b],role[b],kind[p] if exact else x,y,band].append(b)
    numer,denom = Counter(),Counter()
    used=set()
    seen=set()
    def outcome(i):
        return int(kind[i]==kind[cases[i][0]]) if repeat else ident[i]
    signs = Counter()
    for k, rows in bins.items():
        left = [b for b in rows if cases[b][2]]
        right = [b for b in rows if not cases[b][2]]
        for l,r in product(left,right):
            used.update((l,r))
            num = outcome(l)-outcome(r)
            signs[num]+=1
            numer[k[0]]+=F(num,len(rows))
            denom[k[0]]+=F(1,len(rows))
            if label=='all' and num and (k[0],num) not in seen:
                print('example',k[0],num,l,r,kind[l],kind[r],cases[l][:2],cases[r][:2])
                seen.add((k[0],num))
    rates = {k:numer[k]/denom[k] for k in denom}
    nums = [(sum(outcome(i) for i in used if cases[i][2]==v),
             sum(cases[i][2]==v for i in used)) for v in (1,0)]
    def pp(vals):return round(100*float(mean(vals)),5) if vals else None
    print(label,nums,'n dates',len(rates),'nonzero',sum(v!=0 for v in rates.values()),
          'pp',pp(list(rates.values())),'panels',
          *[pp([v for k,v in rates.items() if k in panel]) for panel in (early,late)],
          'discordance',signs[1],signs[-1])
    if label=='all':
        expected = {}
        for line in Path(sys.argv[2]).read_text().splitlines():
            if line.startswith('row '):
                parts = line.split()
                expected[int(parts[2])] = tuple(map(int,parts[3:]))
        assert expected=={i:cases[i]+(int(i in used),) for i in cases}
        print('verified',len(expected),'timing decisions, matched membership and labels')
        print('by B role',Counter(role[b] for b in used))
        print('by day', {k:float(v) for k,v in rates.items()})

compare('all',cases)
for x in (0,1):
    compare('prior '+str(x),[i for i,v in cases.items() if v[3]==x])
compare('repeat',cases,repeat=True)
compare('repeat fixed',cases,repeat=True,exact=True)
compare('full REC',[i for i in cases if book[i]!='sw061b00'])
compare('streak',streak.intersection(cases))
compare('A age',cases,timing=True)

# Optional post hoc proxy recount on the original inputs.
if '--may' not in sys.argv:
    sys.exit(0)
import xlrd
counts = {}
gaps_by_id = {}
with path.open() as f:
    for i,r in enumerate(csv.DictReader(f),2):
        counts[i] = int(r['nClicks'])
        gaps_by_id[i] = [D(r['ICI'+str(j)]) for j in range(1,min(41,counts[i]))]

books=defaultdict(list)
for line in Path(__file__).with_name('inputs.sha256').read_text().splitlines():
    digest,name=line.split()
    if not name.startswith('S04/'):
        continue
    f=Path(sys.argv[1])/name
    assert sha256(f.read_bytes()).hexdigest()==digest
    sh=xlrd.open_workbook(str(f)).sheet_by_index(0)
    data=[sh.row_values(j) for j in range(1,sh.nrows)]
    if {v[1] for v in data}!={0,1}:
        continue
    for row,v in enumerate(data,2):
        i=(f.stem,row)
        ts=[D(str(x)) for x in v[4:] if x!='']
        if len(ts)<2:
            continue
        start[i],end[i]=ts[0],ts[-1]
        day[i]=name.split('sw')[1][:3]
        book[i],role[i]=f.stem,v[1]
        counts[i]=len(ts)
        gaps_by_id[i]=[v-u for u,v in zip(ts,ts[1:])]
        books[f.stem].append(i)
for ids in books.values():
    for b in ids:
        own=[i for i in ids if role[i]==role[b] and start[i]<start[b]]
        if not own:
            continue
        p=max(own,key=start.get)
        previous[b]=p
        if end[p]>start[b] or start[b]-start[p]>60:
            continue
        others=[i for i in ids if role[i]!=role[b]]
        if any(start[i] in (start[p],start[b]) for i in others):
            continue
        cues=[i for i in others if start[i]>start[p] and end[i]<=start[b]-D('.25')]
        if not cues:
            continue
        a=max(cues,key=end.get)
        if sum(end[i]==end[a] for i in cues)>1:
            continue
        cases[b]=(p,a,int(start[b]-start[p]>=10),0,0,0)


def regional(i):
    g=gaps_by_id[i]
    return len(g)==4 and min(g[:2])>max(g[2:]) and sum(g[:2])>=D('1.4')*sum(g[2:])


def repetition(i):
    return int(counts[i]==counts[cases[i][0]])


for panel in (early+late,['140'],['143']):
    for level in range(3):
        strata=defaultdict(list)
        for b,(p,a,long,*_) in cases.items():
            if day[b] in panel:
                strata[day[b],book[b],role[b],regional(p),regional(a),
                       counts[p] if level>=1 else 0,counts[a] if level>=2 else 0].append(b)
        links=[]
        weights,repeat,shapes=Counter(),Counter(),Counter()
        for key,g in strata.items():
            for b,c in product(g,g):
                if cases[b][2] and not cases[c][2]:
                    links.append((abs(start[b]-start[c]),b,c))
                    d=key[0]
                    weights[d]+=F(1,len(g))
                    repeat[d]+=F(repetition(b)-repetition(c),len(g))
                    shapes[d]+=F(regional(b)-regional(c),len(g))
        used=set()
        diffs=[]
        for _,b,c in sorted(links):
            marks={b,c,*cases[b][:2],*cases[c][:2]}
            if len(marks)==6 and not marks&used:
                used.update(marks)
                diffs.append(repetition(b)-repetition(c))
        print('proxy',panel[0],level,len({b for _,b,c in links}),len({c for _,b,c in links}),
              'pp',*[float(100*mean(v[d]/weights[d] for d in weights)) if weights else None
                     for v in [repeat,shapes]],'disjoint',dict(Counter(diffs)))

# Independent forecast audit, also covers EC2 and both May days.
if len(sys.argv) < 5:
    sys.exit(0)
cases.update(ec2)
expected = {}
for line in Path(sys.argv[4]).read_text().splitlines():
    if line.startswith('case '):
        _, d, rec, b, p, a, gap, hit, prob, update = line.split()
        expected[d, rec, int(b)] = int(p), int(a), int(gap), int(hit), F(prob), F(update)


def cell(i):
    p, a = cases[i][:2]
    q = previous.get(p)
    run = (q in end and end[q]<=start[p] and 0<start[p]-start[q]<=60
           and counts[q]==counts[p])
    return counts[p]==5, run, counts[a]==counts[p]


def number(i):
    return i[-1] if isinstance(i,tuple) else i


bins = defaultdict(Counter)
for b in cases:
    if day[b] in early:
        bins[day[b],cell(b)][repetition(b)] += 1
actual = {}
gains = defaultdict(list)
for b,(p,a,gap,*_) in cases.items():
    table = sum((bins[d,cell(b)] for d in early if day[b]!=d), Counter())
    odds = F(table[1]+1,table[0]+1)
    prob = odds/(1+odds)
    adjusted = odds/((2 if gap else 1)+odds)
    y = repetition(b)
    actual[day[b],book[b],number(b)] = number(p),number(a),gap,y,prob,adjusted
    if gap:
        gains[day[b]].append((y-prob)**2-(y-adjusted)**2)
assert len(actual)==len(cases) and actual==expected
print('verified forecasts', len(actual), 'long', sum(map(len,gains.values())))
for panel in (early,late,['140','143'],['103a']):
    print('gain',panel[0],float(mean(mean(gains[d]) for d in panel if gains[d])))
