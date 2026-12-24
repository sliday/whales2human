"""One abstaining decision per query, earlier date and unordered name pair."""
import csv
from collections import defaultdict, Counter
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
inputs = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def study(key,name,digest):
    return read((inputs if key=='audioscreen' else here)/f'id-{key}-{name}.csv',digest)


def write(key,rows):
    with (here/f'id-audioguardvotes-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
data = study('audioguardreject','trials','117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44')
slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
absent = study('audioabsent','comparisons','364a5be522e3604c03deed855a5b71ed32ae0c0e372899bd196788ebff5701f7')
clean = {r['clip'] for r in study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
         if int(r['keep'])}
dc = dict(enumerate(read(inputs/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
marks = defaultdict(list)
for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[r['clip']].append(int(r['local']))
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
unmixed = {i for i in meta if meta[i]['mixed']=='0'}-cross
dur,bank = {},set()
for i,r in meta.items():
    s = dc[int(r['line'])]
    dur[i] = Decimal(s['Duration'])
    t = marks[i]
    if i in clean and s['CodaType']=='1+1+3' and s['nClicks']=='5' and len(t)==5 and min(b-a for a,b in zip(t,t[1:]))>=486:
        bank.add(i)


def key(q,pair):
    a,b = pair.split()
    assert day[a]==day[b]<day[q] and name[a]!=name[b]
    return q,day[a],tuple(sorted((name[a],name[b])))


audit,details,summary = [],[],[]
for panel in ('duration','unmixed'):
    frozen = [r for r in data if r['panel']==panel and r['arm']=='both']
    paired = {(r[k],r['pair']) for r in absent if r['panel']==panel for k in ('query','outsider')}
    assert paired=={(r['clip'],r['pair']) for r in slots if r['panel']==panel}
    assert {(r['clip'],r['pair']) for r in frozen}=={(r['clip'],r['pair']) for r in slots if r['panel']==panel and int(r['available'])}
    queries = {q for q,p in paired}
    pool = bank if panel=='duration' else bank&unmixed
    assert queries<=pool
    universe = set()
    for a,b in combinations(sorted(pool),2):
        if day[a]!=day[b] or name[a]==name[b]:
            continue
        for q in queries:
            ds = [dur[i] for i in (q,a,b)]
            if day[a]<day[q] and len({block[i] for i in (q,a,b)})==3 and max(ds)<=Decimal('1.10')*min(ds):
                universe.add((q,a+' '+b))
    assert paired<=universe
    for stage,items in [('structural',universe),('paired',paired),('excluded',universe-paired),
                        ('all',{(r['clip'],r['pair']) for r in frozen}),
                        ('common',{(r['clip'],r['pair']) for r in frozen if int(r['common'])})]:
        for member in (True,False):
            subset = [(q,p) for q,p in items if (name[q] in key(q,p)[2])==member]
            audit.append(dict(panel=panel,stage=stage,member=int(member),slots=len(subset),
                groups=len({key(q,p) for q,p in subset}),queries=len({q for q,p in subset}),
                dates=len({day[q] for q,p in subset})))
    for support in ('all','common'):
        groups = defaultdict(list)
        for r in frozen:
            if support=='common' and not int(r['common']):
                continue
            groups[key(r['clip'],r['pair'])].append(r)
        for method in ('height','guard','agreement'):
            batch = []
            for (q,d,labels),g in groups.items():
                assert len(g)==len({r['pair'] for r in g})
                refs = {i for r in g for i in r['pair'].split()}
                potential = [len({block[i] for i in refs if name[i]==v}) for v in labels]
                issued = []
                for r in g:
                    w = r[method+'_offer'] if method!='agreement' else (r['guard_offer'] if r['guard_offer']==r['height_offer'] else '')
                    if not w:
                        continue
                    a,b = sorted(r['pair'].split(),key=lambda i:name[i]!=w)
                    assert name[a]==w
                    issued.append((w,a,b))
                votes = Counter(w for w,a,b in issued)
                distinct = len({block[a] for w,a,b in issued})
                base = dict(panel=panel,support=support,method=method,clip=q,day=day[q],earlier=d,
                            pair=' '.join(labels),member=int(name[q] in labels),slots=len(g),
                            both_possible=int(min(potential)>=2),either_possible=int(max(potential)>=2),
                            issues=len(issued),names=len(votes),winning_clips=len({a for w,a,b in issued}),
                            winning_components=distinct,query_pcm=block[q],winning_pcm=" ".join(sorted({block[a] for w,a,b in issued})),
                            other_components=len({block[b] for w,a,b in issued}))
                for rule,ok in [('one',len(issued)>=1),('twice',len(issued)>=2),('components',distinct>=2)]:
                    w = next(iter(votes)) if len(votes)==1 and ok else ''
                    outcome = ('hit' if w==name[q] else 'wrong' if base['member'] else 'false') if w else (
                              'hold_member' if base['member'] else 'hold_outsider')
                    item = dict(base,rule=rule,offer=w,outcome=outcome)
                    details.append(item)
                    batch.append(item)
            cuts = [('all','')]+[(k,v) for k in ('day','earlier') for v in sorted({r[k] for r in frozen})]
            for field,v in cuts:
                for rule in ('one','twice','components'):
                    sub = [r for r in batch if r['rule']==rule and (not v or r[field]==v)]
                    item = dict(panel=panel,support=support,method=method,cut=field,value=v,rule=rule,
                                groups=len(sub),clips=len({r['clip'] for r in sub}),
                                days=len({r['day'] for r in sub}),members=sum(r['member'] for r in sub),
                                both_possible=sum(r['both_possible'] for r in sub),
                                either_possible=sum(r['either_possible'] for r in sub),
                                conflicts=sum(r['names']>1 for r in sub))
                    for outcome in ('hit','wrong','false','hold_member','hold_outsider'):
                        selected = [r for r in sub if r['outcome']==outcome]
                        item[outcome] = len(selected)
                        item[outcome+'_clips'] = len({r['clip'] for r in selected})
                    summary.append(item)
write('selection',audit)
write('decisions',details)
write('summary',summary)
