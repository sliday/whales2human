"""Local 1+1+3 after an interruption. Standard library only."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
from typing import NamedTuple

EARLY = '106a 114b 119a 061b 078a 085a 090a'.split()
LATER = '091b 097a 100b 115b 133b 134a'.split()
S = 10**9


class Call(NamedTuple):
    row: int
    tag: str
    rec: str
    role: int
    start: int
    gaps: tuple
    end: int | None
    ident: bool


class Event(NamedTuple):
    b: Call
    p: Call
    a: Call
    long: bool
    busy: bool
    rotated: bool


def load(root, *, compact=False):
    hashes = dict(line.split()[::-1] for line in
                  Path(__file__).with_name('audience-identity.sha256').read_text().splitlines())

    def read(file, source):
        path = root/file
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[source]:
            raise ValueError(file)
        with path.open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f))

    s01 = 'S01/DominicaCodas.csv'
    labels = {r['codaNUM2018']: (r['Date'].replace('/', '-'), r['Clan'])
              for r in read(s01, s01)}
    rows = read('retagged/codas.csv', 'S19A/dswp-2014-2016-retagged-maor-2025.csv')
    tags, meta = defaultdict(list), defaultdict(Counter)
    for i, r in enumerate(rows, 2):
        tag = r['Tag'][2:]
        if r['codaNUM2018'] in labels:
            meta[tag][labels[r['codaNUM2018']]] += 1
        assert r['guy_coda_type'].strip()
        n = int(r['nClicks'])
        gaps = tuple(round(D(r[f'ICI{k}'])*S) for k in range(1,min(n,41)))
        if compact:  # Post-review count sensitivity only.
            stored = (round(D(r[f'ICI{k}'])*S) for k in range(1,41))
            gaps = tuple(g for g in stored if g>0)[:n-1]
        t = round(D(r['TsTo'])*S)
        end = t+sum(gaps) if n<=40 and len(gaps)==n-1 and all(g>0 for g in gaps) else None
        tags[tag].append(Call(i,tag,r['REC'],int(r['Whale']),t,gaps,end,
                              r['guy_coda_type']=='1+1+3'))
    dates = {}
    for tag, calls in sorted(tags.items()):
        (day, clan), support = meta[tag].most_common(1)[0]
        dates[tag] = day
        use = 'early' if tag in EARLY else 'spent' if tag in LATER else 'omit'
        if use!='omit':
            assert clan=='EC1'
        print('view',tag,day,clan,support,len(calls),len({r.rec for r in calls}),
              min(c.start for c in calls)/S,max(c.start for c in calls)/S,use)
    assert len({dates[k] for k in EARLY+LATER})==13
    return tags, dates


def events(tags, selected=EARLY+LATER, shift=0, skip_unknown=False, target=None,
           *, keep_ties=False):
    records = defaultdict(list)
    counts = Counter()
    out = []
    for tag in selected:
        for c in tags[tag]:
            records[tag,c.rec].append(c)
    for seq in records.values():
        seq.sort(key=lambda r:(r.start,r.row))
        for b in seq:
            if target is not None and b.row != target:
                continue
            own = [x for x in seq if x.role==b.role]
            i = own.index(b)
            t = b.start
            if not i or t-own[i-1].start>60*S:
                counts['no recent B']+=1
                continue
            p = own[i-1]
            if p.end is None or p.end>t or p.start==t:
                counts['bad B history']+=1
                continue
            other = [x for x in seq if x.role!=b.role and x.start+shift<t]
            inside = [x for x in other if x.start+shift>p.start]
            if not skip_unknown and any(x.end is None for x in inside):
                counts['bad A history']+=1
                continue
            cues = [x for x in inside if x.end is not None and x.end+shift<=t-S//4]
            if not cues:
                counts['no A']+=1
                continue
            a = max(cues,key=lambda x:x.end)
            if not keep_ties and (sum(x.end==a.end for x in cues)>1 or
                    any(x.start+shift in (t,p.start) for x in seq if x.role!=b.role)):
                counts['tie']+=1
                continue
            busy = any(x.end is None or x.end+shift>=t for x in other)
            out.append(Event(b,p,a,t-p.start>=10*S,busy,own[(i+1)%len(own)].ident))
    return out, counts


def estimate(rows, mode='primary'):
    groups = defaultdict(list)
    for b,p,a,long,busy,rot in rows:
        groups[b.tag,b.rec,b.role,p.ident,a.ident,a.role if mode=='role' else 0].append(
            (long,rot if mode=='rotate' else b.ident,b.row))
    weights, num = Counter(), Counter()
    used = set()
    wins = losses = 0
    for (tag,*_), vals in groups.items():
        l,h = ([y for x,y,i in vals if x==bit] for bit in (True,False))
        if not l or not h:
            continue
        used.update(i for x,y,i in vals)
        wins += sum(l)*(len(h)-sum(h))
        losses += sum(h)*(len(l)-sum(l))
        num[tag] += F(sum(l)*len(h)-sum(h)*len(l),len(vals))
        weights[tag] += F(len(l)*len(h),len(vals))
    contrasts = {k:num[k]/v for k,v in weights.items()}
    return contrasts,used,wins,losses


def show(name,rows,mode='primary'):
    contrasts,used,w,l = estimate(rows,mode)
    mixed = [e for e in rows if e.b.row in used]
    def counts(rs):
        return [(sum(e.rotated if mode=='rotate' else e.b.ident for e in rs if e.long==bit),
                 sum(e.long==bit for e in rs)) for bit in (True,False)]
    def avg(d):
        return round(100*float(mean(d)),4) if d else None
    print(name,'raw',counts(rows),'mixed',counts(mixed),'pair +/-',w,l,
          'dates',len(contrasts),'pp',avg(list(contrasts.values())),
          'early/later',*[avg([v for k,v in contrasts.items() if k in dates])
                          for dates in (EARLY,LATER)])
    if mode=='primary' and name=='main':
        for k in EARLY+LATER:
            print('date',k,counts([e for e in rows if e.b.tag==k]),
                  counts([e for e in mixed if e.b.tag==k]),
                  avg([contrasts[k]]) if k in contrasts else None)
        flips=[0]
        for v in contrasts.values():
            flips=[x+v for x in flips]+[x-v for x in flips]
        loo=[avg([v for j,v in contrasts.items() if j!=k]) for k in contrasts]
        print('tails',sum(x>=sum(contrasts.values()) for x in flips),
              sum(x<=sum(contrasts.values()) for x in flips),len(flips),
              'drop range',min(loo),max(loo))
        print('prior and current rates',[(mean(e.p.ident for e in rows if e.long==b),
               mean(e.b.ident for e in rows if e.long==b)) for b in (True,False)])
    return used


def forecast(rows):
    base = defaultdict(list)
    for e in rows:
        if e.b.tag in EARLY:
            base[e.p.ident,e.a.ident].append(e)
    costs = defaultdict(list)
    for e in rows:
        if not e.long:
            continue
        others=[r.b.ident for r in base[e.p.ident,e.a.ident] if r.b.tag!=e.b.tag]
        p=(1+sum(others))/(2+len(others))
        q=2*p/(1+p)
        costs[e.b.tag].append(((p-e.b.ident)**2,(q-e.b.ident)**2))
    for panel in (EARLY,LATER,EARLY+LATER):
        scores=[tuple(map(mean,zip(*costs[k]))) for k in panel if costs[k]]
        print('Brier',len(scores),'dates',*map(mean,zip(*scores)),
              'improved',sum(b<a for a,b in scores))


def run(root):
    tags,dates=load(root)
    if '--audit' in sys.argv:
        return
    rows,counts=events(tags)
    print('exclusions',counts)
    used=show('main',rows)
    show('rotation',rows,'rotate')
    show('same A role',rows,'role')
    show('not busy',[e for e in rows if not e.busy])
    show('no March 2',[e for e in rows if e.b.tag!='061b'])
    show('role1',[e for e in rows if e.b.role==1])
    for ident in (False,True):
        show('A='+str(ident),[e for e in rows if e.a.ident==ident])
    show('five',[e for e in rows if len(e.b.gaps)==4])
    for dt in (-S//10,S//10):
        altered=events(tags,shift=dt)[0]
        def keys(rr):return {(e.b.row,e.a.row) for e in rr}
        print('lost/new',len(keys(rows)-keys(altered)),len(keys(altered)-keys(rows)))
        show(str(dt),altered)
    def ambiguous(b):
        return any(len(b.gaps)==len(c.gaps) and all(abs(x-y)<=S//500
                   for x,y in zip(b.gaps,c.gaps)) for k in tags
                   if k!=b.tag and dates[k]==dates[b.tag] for c in tags[k])
    show('unique',[e for e in rows if not ambiguous(e.b)])
    forecast(rows)
    if '--rows' in sys.argv:
        for e in rows:
            print('row',e.b.tag,e.b.row,e.p.row,e.a.row,int(e.long),int(e.p.ident),
                  int(e.a.ident),int(e.b.ident),int(e.b.row in used))


if __name__=='__main__':
    run(Path(sys.argv[1]))
