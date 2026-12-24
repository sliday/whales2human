"""Independent decimal CSV enumeration. No scorer imports."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal as D
from itertools import combinations, permutations
from math import isclose
from pathlib import Path
from statistics import median
import sys

root,output = map(Path,sys.argv[1:])
expected = {}
raw = []
with (root/'DominicaCodas.csv').open(encoding='utf-8-sig') as stream:
    for r in csv.DictReader(stream):
        day = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
        if day[:4]>'2010':
            continue
        n = int(r['nClicks'])
        gaps = tuple(D(r[f'ICI{i}']) for i in range(1,n))
        raw.append((day,gaps,r))
freq = Counter((d,g) for d,g,r in raw)
panels = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for day,g,r in raw:
    unit,name,kind = r['Unit'],r['IDN'],r['CodaType']
    if (len(name)==4 and name.isdigit() and 0<int(name)<9999 and len(unit)==1
            and unit.isalpha() and kind and 'NOISE' not in kind and 2<=len(g)<=9
            and min(g)>0 and D(r['Duration'])>0 and freq[day,g]==1):
        panels[unit,kind,str(len(g)+1)][day][name].append(round(sum(g)*10**7/len(g)))


def hit(x,y):
    return 1 if x<y else 0 if x>y else .5


full = Counter()
for key,calendar in panels.items():
    prior = {}
    for day in sorted(calendar):
        dayrows = calendar[day]
        current = {i:median(q) for i,q in dayrows.items()}
        for x,y in combinations(sorted(dayrows),2):
            possibilities = []
            for s,t in combinations(sorted(prior),2):
                for a,c in [(x,y),(y,x)]:
                    for first,last in [(prior[s],prior[t]),(prior[t],prior[s])]:
                        for b in first.keys() & last.keys() - {x,y}:
                            if a in first and c in last and first[a]<first[b] and last[b]<last[c]:
                                possibilities.append((t,s,-int(b),-int(a),a,b,c,first[a],last[c]))
            if possibilities:
                t,s,_,_,a,b,c,u,v = max(possibilities)
                z = hit(current[a],current[c])
                expected['edge',*key,day,s,t,a,b,c] = [z,.5 if u==v else z if u<v else 1-z]
        prior[day] = current
        ids = [i for i in dayrows if len(dayrows[i])>=2]
        for a,b,c in permutations(ids,3):
            if median(dayrows[a][::2])<median(dayrows[b][::2])<median(dayrows[c][::2]):
                x,y,z = [median(dayrows[i][1::2]) for i in (a,b,c)]
                expected['within',*key,day,a,b,c] = [hit(x,z)]
                full[x<y<z]+=1
        for i,j in combinations(sorted(ids),2):
            previous = [d for d in prior if d<day and min(len(calendar[d].get(w,[])) for w in (i,j))>=2]
            if previous:
                h = prior[max(previous)]
                def credit(x,y):
                    u,v = median(dayrows[i][1::2]),median(dayrows[j][1::2])
                    return .5 if x==y else hit(u,v) if x<y else hit(v,u)
                expected['pair',*key,i,j,day] = [credit(median(dayrows[i][::2]),median(dayrows[j][::2])),
                                                 credit(h[i],h[j])]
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
        n = sum(D(r[f"ICI{j}"])>0 for j in range(1,min(41,int(r["nClicks"]))))
        blocks[rec].append((s,i,int(r["Whale"]),r["guy_coda_type"],n,(e-s)/n))
for rec,rows in blocks.items():
    rows.sort()
    used = Counter()
    for j,last in enumerate(rows):
        if last[2]!=1:
            continue
        for width in (3,4):
            if j+1<width:
                continue
            win = rows[j+1-width:j+1]
            if any(not D('.002')<t[0]-s[0]<=8 for s,t in zip(win,win[1:])):
                continue
            focal = [v for v in win if v[2]==1]
            if not last[3] or any(v[3:5]!=last[3:5] for v in focal):
                continue
            pattern = ''.join('F' if v[2]==1 else 'X' for v in win)
            if pattern=='XFXF':
                test = 'repeat' if win[0][2]==win[2][2] else 'change'
                score = abs((last[-1]/focal[0][-1]).ln())
            elif pattern in ('FXFF','FFF'):
                a,b,c = [v[-1] for v in focal]
                if max(a/b,b/a)<D('1.05'):
                    continue
                test = 'alone' if width==3 else 'after'
                score = hit(max(a/c,c/a),max(b/c,c/b))
            else:
                continue
            used[test]+=1
            if used[test]<=3:
                expected['window',test,rec,','.join(str(v[1]) for v in win)] = [float(score)]

counts = Counter()
for line in output.read_text().splitlines():
    fields = line.split()
    if fields[0] in ('edge','within','pair','window'):
        n = 2 if fields[0] in ('edge','pair') else 1
        key = tuple(fields[:-n])
        assert all(isclose(x,float(y),abs_tol=1e-9) for x,y in zip(expected.pop(key),fields[-n:])),key
        counts[fields[1] if fields[0]=='window' else fields[0]]+=1
assert not expected
print('Verified',counts,'full order',full)
