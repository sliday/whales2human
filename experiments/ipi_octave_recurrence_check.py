from __future__ import annotations
import csv, hashlib, sys
from datetime import date
from fractions import Fraction
from collections import Counter, defaultdict
from pathlib import Path
EXPECTED='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'

def fval(s):
    try:
        if not s.strip() or s.strip()=='65535': return None
        x=Fraction(s.strip())
        return x if 1 <= x <= 10 else None
    except Exception: return None

MONTHS={'january':1,'jan':1,'ינואר':1,'february':2,'feb':2,'פברואר':2,'march':3,'mar':3,'מרץ':3,'april':4,'apr':4,'אפריל':4,'may':5,'מאי':5,'june':6,'jun':6,'יוני':6,'july':7,'jul':7,'יולי':7,'august':8,'aug':8,'אוגוסט':8,'september':9,'sep':9,'ספטמבר':9,'october':10,'oct':10,'אוקטובר':10,'november':11,'nov':11,'נובמבר':11,'december':12,'dec':12,'דצמבר':12}
def normdate(s):
    x=s.strip().replace('/','-').split('-')
    if len(x)!=3: raise ValueError(s)
    if len(x[0])==4: y,m,d=x; m=int(m)
    else:
        d,ms,y=x; m=int(ms) if ms.isdigit() else MONTHS[ms.lower()]
    return date(int(y),int(m),int(d)).isoformat()
def near(x,y): return max(x,y)*20 <= min(x,y)*21
def octave(x,y,z):
    q=x*x/(y*z)
    return Fraction(361,100) <= q <= Fraction(441,100) or Fraction(100,441) <= q <= Fraction(100,361)

def classify(a,b,c):
    candidates=[]
    if near(a,c) and octave(b,a,c) and not near(a,b) and not near(b,c): candidates.append('return')
    if near(a,b) and octave(c,a,b) and not near(a,c) and not near(b,c): candidates.append('persistent')
    if near(b,c) and octave(a,b,c) and not near(a,b) and not near(a,c): candidates.append('persistent')
    return candidates[0] if len(candidates)==1 else 'other'

def main(path):
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    p=Path(path)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED
    by=defaultdict(lambda: defaultdict(Counter)); allc=Counter(); nrow=0; adjacent=Counter(); date_windows=Counter()
    with p.open(newline='',encoding='utf-8-sig') as f:
        for rowno,row in enumerate(csv.DictReader(f),2):
            nrow+=1; n=int(row['nClicks']); vals=[]
            for i in range(1,min(n,40)+1): vals.append(fval(row[f'IPI{i}']))
            cc=Counter(); states={}
            for j in range(len(vals)-2):
                tri=vals[j:j+3]
                if None in tri: allc['invalid']+=1; continue
                label=classify(*tri); cc[label]+=1; allc[label]+=1; states[j+1]=label
            for j,label in states.items():
                if label=='return': adjacent[('return',sum(states.get(k)=='persistent' for k in (j-1,j+1)))]+=1
                elif label=='persistent': adjacent[('persistent',sum(states.get(k)=='return' for k in (j-1,j+1)))]+=1
            d=cc['return']+cc['persistent']
            if d:
                datekey=normdate(row['Date']); q=by[datekey][(row['Tag'],row['REC'])]; date_windows[datekey]+=d
                q['return']+=Fraction(cc['return'],d); q['persistent']+=Fraction(cc['persistent'],d); q['codas']+=1; q['windows']+=d
    dates=[]
    for date, strata in by.items():
        nr=len(strata)
        rr=sum((x['return']/x['codas'] for x in strata.values()),Fraction())/nr
        pp=sum((x['persistent']/x['codas'] for x in strata.values()),Fraction())/nr
        dates.append((date,rr,pp))
    r=sum((x[1] for x in dates),Fraction())/len(dates)
    pp=sum((x[2] for x in dates),Fraction())/len(dates)
    print(f'CHECK rows={nrow} dates={len(dates)} windows={allc["return"]+allc["persistent"]} return={allc["return"]} persistent={allc["persistent"]} other={allc["other"]} invalid={allc["invalid"]}')
    print(f'CHECK equal_date_return={float(r):.9f} persistent={float(pp):.9f} difference={float(r-pp):.9f}')
    print(f'CHECK return_neighbours_0_1_2={adjacent[("return",0)]}/{adjacent[("return",1)]}/{adjacent[("return",2)]}; persistent_neighbours_0_1_2={adjacent[("persistent",0)]}/{adjacent[("persistent",1)]}/{adjacent[("persistent",2)]}; collapse_return_vs_persistent_without_return_neighbour={allc["return"]}:{adjacent[("persistent",0)]}')
    print('CHECK dates_with_1_or_2_qualifying_windows='+','.join(f'{d}:{n}' for d,n in sorted(date_windows.items()) if n<=2))
    for d,rr,ps in dates: print(f'CHECK {d} return={float(rr):.9f} persistent={float(ps):.9f} diff={float(rr-ps):.9f}')
    if len(dates)>1:
        loo=[(sum((x[1] for j,x in enumerate(dates) if j!=i),Fraction())/(len(dates)-1),sum((x[2] for j,x in enumerate(dates) if j!=i),Fraction())/(len(dates)-1)) for i in range(len(dates))]
        print(f'CHECK leave_one_date_return={float(min(x[0] for x in loo)):.9f}..{float(max(x[0] for x in loo)):.9f} persistent={float(min(x[1] for x in loo)):.9f}..{float(max(x[1] for x in loo)):.9f}')
if __name__=='__main__': main(sys.argv[1])
