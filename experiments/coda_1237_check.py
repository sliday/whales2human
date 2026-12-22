"""T-1237. Rebuild the archive and reclassify every signed endpoint."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

DIGESTS = ('96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
           '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71')


def read(path,med):
    if sha256(path.read_bytes()).hexdigest()!=DIGESTS[med]:
        raise ValueError('Wrong table')
    seen = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            try:
                if med:
                    d = date(*(int(row[k]) for k in ('year','month','day')))
                    m,j,y = map(int,row['date'].split('/'))
                    assert d==date(y,m,j)
                else:
                    d = date.fromisoformat(row['date'])
            except ValueError:
                continue
            if str(d.year)!=row['year']:
                continue
            n = int(row['nclicks'])
            t = row['codatype' if med else 'coda_type']
            if n not in [4,5,6] or 'NOISE' in t or any(
                    k in ['','NA','#N/A'] for k in [row['loc'],row.get('clan_name','ok'),t]):
                continue
            v = [Decimal(row['ICI'+str(j)]) for j in range(1,n)]
            if not all(x>0 for x in v):
                continue
            dup = any(max(abs(x-y) for x,y in zip(v,w))<Decimal('.002') for w in seen[d,n])
            if not dup:
                seen[d,n].append(v)
            yield d,t,[int(x*10**9) for x in v],dup


def evaluate(vector,target,library):
    def distance(z):
        return sorted((F(sum((x*n-y)**2 for x,y in zip(z,sums)),n*n),t)
                      for t,n,sums in library)
    costs = distance(vector)
    best,runner = costs[:2]
    gap = runner[0]-best[0]
    if not gap:
        return None
    trials = []
    for j in range(len(vector)-1):
        for change in (-5_000_000,5_000_000):
            z = list(vector)
            z[j] += change
            z[j+1] -= change
            a,b = distance(z)[:2]
            trials.append(a[1]==best[1] and a[0]<b[0])
    centres = {t:[F(y,n) for y in sums] for t,n,sums in library}
    def bisector(cost,t):
        separation = sum((a-b)**2 for a,b in zip(centres[t],centres[best[1]]))
        return (cost-best[0])**2/(4*separation)
    radius = min(bisector(c,t) for c,t in costs[1:])
    return all(trials),best[1]==target,gap,F(sum(trials),len(trials)),radius


def scores(data,by_type,boundary=False):
    groups = defaultdict(list)
    for n,t,safe,hit,gap,passed,radius in data:
        groups[(n,t if by_type else '')].append((safe,hit,radius if boundary else gap))
    chosen = expected = displaced = F(0)
    for group in groups.values():
        k = sum(row[0] for row in group)
        expected += F(k*sum(row[1] for row in group),len(group))
        ties = defaultdict(list)
        for safe,hit,margin in group:
            ties[margin].append((safe,hit))
        for margin in sorted(ties,reverse=True):
            block = ties[margin]
            use = min(k,len(block))
            rate = F(use,len(block))
            chosen += rate*sum(hit for _,hit in block)
            displaced += (1-rate)*sum(safe for safe,_ in block)
            k -= use
    return chosen,expected,displaced


def fmt(v):
    return ' '.join(f'{float(x):.9f}' for x in v)


def verify(rows,s,year,screen):
    active = [(d,t,v) for d,t,v,copy in rows if not screen or not copy]
    train = [(d,t,v) for d,t,v in active if d.year<year]
    scored = defaultdict(list)
    for n in (4,5,6):
        dates = defaultdict(set)
        refs = defaultdict(list)
        for d,t,v in train:
            if len(v)==n-1:
                refs[t].append(v)
                dates[t].add(d)
        refs = {t:v for t,v in refs.items() if len(v)>=5 and len(dates[t])>=2}
        if len(refs)<3:
            continue
        centres = [(t,len(v),list(map(sum,zip(*v)))) for t,v in refs.items()]
        for d,t,v in active:
            if d.year>=year and len(v)==n-1 and t in refs and min(v)>5_000_000:
                result = evaluate(v,t,centres)
                if result:
                    scored[d].append((n,t,*result))
    n_total = stable = hits = valid_days = 0
    displaced = one = F(0)
    total = [F(0)]*5
    extra = [F(0)]*5
    for day,group in sorted(scored.items()):
        k = sum(r[2] for r in group)
        h = sum(r[2] and r[3] for r in group)
        one_day = sum(r[5] for r in group)
        a,b,w = scores(group,False)
        c,e,_ = scores(group,True)
        f,_,delta = scores(group,False,True)
        m,_,_ = scores(group,True,True)
        print('day',s,screen,day,len(group),k,h,fmt((a,b,c,e,w,one_day)))
        print('boundary',s,screen,day,fmt((f,m,delta)))
        n_total += len(group)
        stable += k
        hits += h
        one += one_day
        displaced += w
        if k:
            valid_days += 1
            for j,val in enumerate([f/k,m/k,delta,w/k,delta/k]):
                extra[j] += val
            for j,val in enumerate([h,a,b,c,e]):
                total[j] += F(val)/k
    print('counts',s,screen,len(train),len(active)-len(train),n_total,stable,len(scored),
          valid_days,hits,fmt((displaced,one,(one-stable)/one)))
    print('summary',s,screen,fmt(v/valid_days for v in total))
    print('limit',s,screen,fmt(v if j==2 else v/valid_days for j,v in enumerate(extra)))


if __name__=='__main__':
    for med,(source,year) in enumerate((('S02',2000),('S782M',2010))):
        raw = list(read(Path(sys.argv[med+1]),med))
        for drop in (True,False):
            verify(raw,source,year,drop)
