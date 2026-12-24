"""Reconstruct #1802 adjusted offers and their S01 timing coverage."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiosingle-{key}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


seq = read(here/'id-sequence.csv','82c24412b21b703165a3fe1356a1d6406d6875f61bae0a7418b53996556316ce')
loc = {r['clip']:int(r['line']) for r in read(here/'s07-join-audit/clip-rows.csv',
       '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
       '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
blocks = {r['clip']:r['clip'] for r in seq if r['channel']=='0'}
for edge in read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b = (blocks[edge[k]] for k in ('a','b'))
    blocks = {k:a if v==b else v for k,v in blocks.items()}
labels = defaultdict(set)
for r in seq:
    i = r['clip']
    s = dc[loc[i]]
    assert (r['label'],r['date'])==(s['IDN'],datetime.strptime(s['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat())
    r['block'] = blocks.get(i,r['part'])
    labels[r['date'],r['block']].add(r['label'])
    n = int(s['nClicks'])
    gaps = [float(s[f'ICI{j}']) for j in range(1,n)]
    assert min(gaps)>0 and float(s['Duration'])>0
    r.update(n=n,kind=s['CodaType'],duration=float(s['Duration']),shape=tuple(x/sum(gaps) for x in gaps))
for r in seq:
    r['mixed'] = int(len(labels[r['date'],r['block']])>1)
refs = [r for r in seq if r['date']=='2005-01-23']
tests = [r for r in seq if r['date']>'2005-01-23']
names = sorted({r['label'] for r in refs})
assert len(refs)==78 and len(tests)==179 and len(names)==4
from math import comb, dist, prod
from statistics import median


def proposal(q,gallery):
    (best,w),(second,_) = sorted((float(q[k]),k) for k in gallery)[:2]
    neg = [float(r[w]) for r in refs if r['label'] in gallery and r['label']!=w]
    rank = (1+sum(x<=best for x in neg))/(1+len(neg))
    if best<second and rank<=.10/len(gallery) and float(q['m'+w])>.10:
        return w


def law(values,k):
    if not k:
        return [(median(values),1.)]
    n = len(values)
    h = k//2
    masses = [(x,comb(i,h)*comb(n-1-i,h)/comb(n,k)) for i,x in enumerate(sorted(values))
              if h<=i<n-h]
    assert abs(sum(p for x,p in masses)-1)<1e-10
    return masses


def probability(q,pool,w,field,k):
    if w not in pool or len(pool)<2 or min(map(len,pool.values()))<max(1,k):
        return None
    def distance(r):
        return dist(q[field],r[field]) if field=='shape' else abs(q[field]-r[field])
    laws = {name:law([distance(r) for r in group],k) for name,group in pool.items()}
    win = laws.pop(w)
    return sum(p*prod(sum(v for y,v in other if y-x>1e-12) for other in laws.values()) for x,p in win)


audit,details = [],[]
for roster in ('four','three'):
    base = [i for i in names if roster=='four' or i!='5703']
    for q in tests:
        y = q['label']
        for masked in ([False,True] if y in base else [False]):
            gallery = [i for i in base if not masked or i!=y]
            w = proposal(q,gallery)
            status = 'masked' if masked else 'known' if y in base else 'removed' if y=='5703' else 'outside'+q['channel']
            row = dict(roster=roster,status=status,clip=q['clip'],day=q['date'],channel=q['channel'],
                       label=y,kind=q['kind'],clicks=q['n'],mixed=q['mixed'],names=' '.join(gallery),
                       winner=w or '',issued=int(bool(w)),hit=int(w==y))
            for clean in (0,1):
                group = [r for r in refs if r['n']==q['n'] and (not clean or not r['mixed'])]
                gallery_pool = {i:[r for r in group if r['label']==i] for i in gallery}
                key = 'clean' if clean else 'all'
                row[key+'_complete'] = int(all(gallery_pool.values()))
                row[key+'_type'] = int(all(any(r['kind']==q['kind'] for r in g) for g in gallery_pool.values()))
                row[key+'_sizes'] = ' '.join(str(len(v)) for v in gallery_pool.values())
                if not w or q['n']!=5:
                    continue
                for drop in ([False,True] if roster=='four' else [False]):
                    pool = {i:g for i,g in gallery_pool.items() if not drop or i!='5703'}
                    assert not masked or y not in pool
                    for field in ('shape','duration'):
                        for k in (0,1,7):
                            p = probability(q,pool,w,field,k)
                            details.append(dict(roster=roster,status=status,day=q['date'],clip=q['clip'],
                                                mixed=q['mixed'],label=y,winner=w,hit=int(w==y),
                                                refs=key,drop=int(drop),field=field,k=k,support=int(p is not None),
                                                keep=p if p is not None else ''))
            audit.append(row)
assert sum(r['issued'] for r in audit if r['roster']=='four' and r['status']=='masked')==66
write('audit',audit)
write('votes',details)
out = []
for panel in ('all','unmixed'):
    for by in ('all','label','day','winner'):
        groups = defaultdict(list)
        for r in details:
            if panel=='unmixed' and r['mixed']:
                continue
            keys = ('roster','status','refs','drop','field','k')
            groups[tuple(r[k] for k in keys)+(r.get(by,'all'),)].append(r)
        for values,g in groups.items():
            supported = [r for r in g if r['support']]
            hits = sum(r['hit'] for r in g)
            right = sum(r['hit'] for r in supported)
            keep = sum(r['hit']*r['keep'] for r in supported)
            wrong = sum((1-r['hit'])*r['keep'] for r in supported)
            out.append(dict(panel=panel,by=by,group=values[-1],**dict(zip(keys,values[:-1])),
                            offered=len(g),hits=hits,support=len(supported),supported_hits=right,
                            kept_hits=keep,kept_errors=wrong,lost_hits=hits-keep,blocked=len(g)-hits-wrong,
                            lost_by_vote=right-keep,blocked_by_vote=len(supported)-right-wrong))
write('summary',out)

# Reconcile original votes before interpreting the balanced variants.
baseline = {(r['field'],r['status']):(r['kept_hits'],r['kept_errors']) for r in out
            if r['panel']=='all' and r['by']=='all' and r['roster']=='four'
            and r['refs']=='all' and not r['drop'] and not r['k']}
assert baseline['shape','known']==baseline['duration','known']==(18,1)
assert baseline['shape','masked']==(0,17) and baseline['duration','masked']==(0,10)
assert all(not r['clean_complete'] for r in audit if r['roster']=='four' and r['issued'])
assert all(0<=r['keep']<=1+1e-12 for r in details if r['support'])
