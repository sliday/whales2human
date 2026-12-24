"""Support inventory without predictions."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
s = root/'S01/DominicaCodas.csv'
assert sha256(s.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
def write(label,records):
    with (here/f'id-paircoverage-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

from itertools import combinations
old = {date.fromisoformat(d) for d in ('2014-04-16','2014-04-24','2015-03-02','2015-03-19','2015-03-26')}
rows = []
copies = Counter()
with s.open(encoding='utf-8-sig') as file:
    for r in csv.DictReader(file):
        d = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
        n = int(r['nClicks'])
        g = tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,n)) if 3<=n<=10 else ()
        copies[d,g]+=1
        rows.append((d,n,r['CodaType'].upper(),r['Unit'],r['IDN'],round(float(r['Duration']),4),g))
filters = defaultdict(Counter)
catalog = defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)))
for d,n,t,u,w,length,g in rows:
    era = 'early' if 2005<=d.year<=2010 else 'late' if 2014<=d.year<=2016 else 'outside'
    tests = dict(raw=True,valid=bool(g and min(g)>0 and length>0),unique=copies[d,g]==1,
                 named=len(w)==4 and w.isdigit() and int(w)>0,unit=len(u)==1 and u.isalpha(),
                 typed=bool(t and 'NOISE' not in t))
    passed = True
    for stage,condition in tests.items():
        passed &= condition
        for key in [(era,'ALL',0),(era,t,n)]:
            filters[key][stage]+=int(passed)
    if passed and era!='outside':
        catalog[t,n,u][w][era][d]+=1
write('filters',[dict(era=e,kind=t,n=n,**v) for (e,t,n),v in sorted(filters.items())])


def days(dates):
    return ' '.join(map(str,sorted(dates)))


detail,pairs,byunit = [],[],[]
bytype = defaultdict(Counter)
for (t,n,u),ids in sorted(catalog.items()):
    key = dict(kind=t,n=n,unit=u)
    prior = {w for w in ids if ids[w]['early']}
    late = {w for w in ids if ids[w]['late']}
    known = prior & late
    compete = known if len(prior)>=2 else set()
    twice = {w for w in compete if len(ids[w]['late'])>=2}
    paired = twice if len(twice)>=2 else set()
    strict = set()
    for a,b in combinations(sorted(compete),2):
        x,y = set(ids[a]['late']),set(ids[b]['late'])
        passed = min(len(x),len(y))>=2 and len(x|y)>=4
        if passed:
            strict.update([a,b])
        pairs.append(dict(**key,a=a,b=b,dates_a=days(x),dates_b=days(y),
                          shared=days(x&y),distinct=len(x|y),strict=int(passed)))
    for w,v in sorted(ids.items()):
        detail.append(dict(**key,name=w,early=days(v['early']),early_calls=v['early'].total(),
                           late=days(v['late']),late_calls=v['late'].total(),late_dates=len(v['late']),
                           dates_1275=days(old & v['late'].keys()),prior_rivals=len(prior-{w}),
                           known=int(w in known),competitive=int(w in compete),
                           twice=int(w in twice),paired=int(w in paired),strict=int(w in strict)))
    stats = dict(cells=1,early=len(prior),early_calls=sum(ids[w]['early'].total() for w in prior),
                 dates_1275_calls=sum(ids[w]['late'][d] for w in late for d in old))
    for label,group in [('late',late),('known',known),('competitive',compete),('twice',twice),
                        ('paired',paired),('strict',strict)]:
        stats[label] = len(group)
        stats[label+'_calls'] = sum(ids[w]['late'].total() for w in group)
    byunit.append(dict(**key,**stats))
    bytype[t,n].update(stats)
    bytype['ALL',0].update(stats)
write('types',[dict(kind=t,n=n,**v) for (t,n),v in sorted(bytype.items())])
write('units',byunit)
write('names',detail)
write('pairs',pairs)
assert sum(v['early_calls']+v['late_calls'] for v in detail if v['kind']=='5R1' and v['n']==5)==488
