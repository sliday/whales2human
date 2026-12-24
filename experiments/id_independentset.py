"""Recount date-level visual corroboration of #1802 names without localizing a coda."""
import csv
from collections import defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
cache = here/'id-independentset-rosters.csv'
first = '2005-01-23'
names = ('5560','5561','5703','5727')


def read(suffix, digest):
    path = here/f'id-tailgate-{suffix}.csv'
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


rows = [r for r in read('costs','c8a29c123a4579ec20f52b5fad3c0503a126366597c9a07d0c7494ac8397e68b')
        if r['panel']=='all' and r['method']=='profile']
membership = {(r['clip'],r['channel']):r for r in read('member',
    '371e98c7806ef5ea3a8c25b9c0a0f0fe4c2148f59e5b593a1d0d99655da93b90')}
refs = [r for r in rows if r['date']==first]
tests = [r for r in rows if r['date']!=first]
days = sorted({r['date'] for r in tests if r['channel']=='0'})
assert (len(refs),len(tests),len(days))==(78,179,8)


def extract(path):
    import openpyxl
    assert sha256(path.read_bytes()).hexdigest()=='10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'
    sheet = openpyxl.load_workbook(path,read_only=True,data_only=True)['Pix']
    it = sheet.values
    header = next(it)
    photographed,alternate = defaultdict(set),defaultdict(set)
    total = retained = mismatches = 0
    for row in it:
        total+=1
        r = dict(zip(header,row))
        if not str(r['IDN']).isdigit() or not int(r['IDN']) or r['Class']=='M':
            continue
        retained+=1
        d = date(r['Year'],r['Month'],r['Day']).isoformat()
        alt = r['DateTime'].date().isoformat()
        mismatches+=d!=alt
        photographed[d].add(str(int(r['IDN'])))
        alternate[alt].add(str(int(r['IDN'])))
    print('rows retained date_disagreements',total,retained,mismatches)
    assert {r['label'] for r in rows} <= set.union(*photographed.values())
    with cache.open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['date','count','labels','missing_labels',*names])
        for d in sorted({r['date'] for r in rows}):
            labels = {r['label'] for r in rows if r['date']==d}
            seen = photographed[d]
            assert seen==alternate[d]
            writer.writerow([d,len(seen),len(labels),len(labels-seen),*[int(k in seen) for k in names]])


if len(sys.argv)>1:
    extract(Path(sys.argv[1]))
with cache.open() as f:
    photo = list(csv.DictReader(f))
roster = {p['date']:{k for k in names if int(p[k])} for p in photo}
covered = [d for d in days if any(p['date']==d and int(p['count']) for p in photo)]
assert len(covered)>=3
print('test dates with photos',len(covered),'of',len(days))


def choose(r,pool,adjust):
    (best,k),(other,_) = sorted((float(r[n]),n) for n in pool)[:2]
    if best==other:
        return None
    if adjust:
        if float(membership[r['clip'],r['channel']][k])<=.1:
            return None
        neg = [float(a[k]) for a in refs if a['label'] in pool and a['label']!=k]
        if (1+sum(v<=best for v in neg))*10*len(pool)>1+len(neg):
            return None
    return k


def summarize(events,mapping):
    counts = {k:[0,0] for k in ('correct','wrong','masked','absent')}
    for d,kind,call in events:
        if call and d in mapping:
            counts[kind][0]+=int(call in roster[mapping[d]])
            counts[kind][1]+=1
    (a,b),_,(c,e),_ = counts.values()
    gap = round(a/b-c/e,6) if b and e else 'NA'
    return ' '.join(f'{x}/{y}' for x,y in counts.values())+' '+str(gap)


print('correct wrong masked absent gap (retained/issued)')
for adjust in (True,False):
    print('adjusted' if adjust else 'nearest')
    events = defaultdict(list)
    for r in tests:
        group = events[r['channel']]
        call = choose(r,names,adjust)
        y = r['label']
        kind = ('correct' if y==call else 'wrong') if y in names else 'absent'
        group.append((r['date'],kind,call))
        if y in names:
            masked = choose(r,[n for n in names if n!=y],adjust)
            group.append((r['date'],'masked',masked))
    for d in days:
        print(d,summarize(events['0'],{d:d}))
    for shift in range(len(days)):
        print('shift',shift,summarize(events['0'],dict(zip(days,days[shift:]+days[:shift]))))
    print('covered',summarize(events['0'],{d:d for d in covered}))
    for omit in days:
        print('omit',omit,summarize(events['0'],{d:d for d in days if d!=omit}))
    for ch in ('1','2'):
        print('2007 channel',ch,summarize(events[ch],{'2007-02-15':'2007-02-15'}))
