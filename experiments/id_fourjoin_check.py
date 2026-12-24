"""Audit already frozen blind decisions against the locator hypothesis."""
from collections import Counter, defaultdict
from datetime import datetime
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_fourjoin import HERE, inputs, write, choose
from common import load_dc,load_map

root = Path(sys.argv[1])
_,rows = inputs(root)
table = root/'S01/DominicaCodas.csv'
assert set(rows)=={i for i,r in load_dc(table).items() if r['ok']}
with table.open(encoding='utf-8-sig') as f:
    labels = dict(enumerate(csv.DictReader(f),2))
def date(j):
    return datetime.strptime(labels[j]['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
locator = load_map()
with (HERE/'id-pooledlag-features.csv').open() as f:
    prior = {int(r['clip']):r for r in csv.DictReader(f)}
with (HERE/'id-fourjoin-blind.csv').open() as f:
    blind = {int(r['clip']):{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)}
hits = defaultdict(dict)
near = {}
with (HERE/'id-fourjoin-candidates.csv').open() as f:
    for r in csv.DictReader(f):
        i,j = int(r['clip']),int(r['line'])
        hits[i][j] = int(r['hits'])
        near[i,j] = r['near']
masked = {}
days, members = defaultdict(set),defaultdict(set)
for i,r in blind.items():
    c = r['component']
    members[c].add(i)
    if i in prior:
        days[c].add(prior[i]['day'])
    if r['proposal_final']==locator[i]:
        days[c].add(date(locator[i]))
    if 4*r['full']<=r['outside']:
        j = choose({k:v for k,v in hits[i].items() if k!=locator[i]},rows)
        if j:
            masked[i]=j
counts = Counter(masked.values())
out = []
for i,r in blind.items():
    j = locator[i]
    n = int(labels[j]['nClicks'])
    if n!=4 and not (r['four'] or i in masked):
        continue
    c = r['component']
    h = hits[i].get(j,-1)
    alt = max((v for k,v in hits[i].items() if k!=j),default=0)
    status = ('other' if n!=4 else 'duration' if h<0 else 'weak' if h<4 else
              'margin' if alt>2 else 'screen' if r['proposal_final']!=j else
              'cross_date' if len(days[c])!=1 else 'unknown' if labels[j]['IDN'] in ('','0') else 'link')
    out.append(dict(clip=i,component=c,size=len(members[c]),prior=len(members[c]&prior.keys()),
                    locator=j,n=n,day=date(j),idn=labels[j]['IDN'],kind=labels[j]['CodaType'],
                    eligible=r['eligible'],hits=h,other_hits=alt,status=status,
                    blind=r['proposal_final'],placebo=r['placebo_final'],
                    similar=near.get((i,r['placebo_final']),''),masked=masked.get(i,0) if counts[masked.get(i)]==1 else 0))
write('audit',out)
print('locator counts',Counter(r['status'] for r in out))
print('four-click candidates on files, full, off-locator full',
      sum(bool(r['four']) for r in blind.values()),sum(v==4 and len(rows[k][1])==4 for d in hits.values() for k,v in d.items()),
      sum(v==4 and len(rows[k][1])==4 and k!=locator[i] for i,d in hits.items() for k,v in d.items()))
print('blind discordant, masked raw unique', sum(bool(r['blind']) and r['blind']!=r['locator'] for r in out),
      len(masked),sum(bool(r['masked']) for r in out))
print('placebos clip line similar',[(r['clip'],r['placebo'],r['similar']) for r in out if r['placebo']])
print('all proposal dates, id, type, status, count')
for k,v in sorted(Counter((r['day'],r['idn'],r['kind'],r['status']) for r in out if r['n']==4).items()):
    print(*k,v)
links = [r for r in out if r['status']=='link']
print('linked files, components, touch prior, lone, no other eligible',
      len(links),len({r['component'] for r in links}),sum(r['prior']>0 for r in links),
      sum(r['size']==1 for r in links),sum(r['eligible']==1 for r in links))
for r in links:
    print(*[r[k] for k in ('clip','component','size','prior','day','idn','eligible')])
