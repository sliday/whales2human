"""Same clip and roster size, different omitted name in #1802."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean
import csv

here = Path(__file__).resolve().parent
path = here/'id-sequence.csv'
assert sha256(path.read_bytes()).hexdigest()=='82c24412b21b703165a3fe1356a1d6406d6875f61bae0a7418b53996556316ce'
with path.open() as f:
    data = list(csv.DictReader(f))
refs = [r for r in data if r['date']=='2005-01-23']
names = sorted({r['label'] for r in refs})
tests = sorted((r for r in data if r['date']>'2005-01-23' and r['label'] in names),key=lambda r:r['date'])
assert len(refs)==78 and len(tests)==137
scores = ('rank','scaled','member','gap','cost')


def write(label,rows):
    with (here/f'id-audioswap-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def decision(q,gallery):
    (best,w),(second,runner) = sorted((float(q[k]),k) for k in gallery)[:2]
    assert best<second
    negatives = [float(r[w]) for r in refs if r['label'] in gallery and r['label']!=w]
    rank = Fraction(1+sum(v<=best for v in negatives),1+len(negatives))
    n = 1+sum(r['label']==w for r in refs)
    member = Fraction(round(float(q['m'+w])*n),n)
    assert float(member)==float(q['m'+w])
    scaled = rank*len(gallery)
    return dict(n=len(negatives),blockers=sum(v<=best for v in negatives),winner=w,runner=runner,cost=best,gap=second-best,rank=rank,scaled=scaled,member=member,
                gate=int(scaled<=Fraction(1,10) and member>Fraction(1,10)))


trials,pairs,by_clip = [],[],[]
history = []
later = sorted((q for q in data if q['date']>'2005-01-23'),key=lambda q:q['date'])
for day,rows in groupby(later,key=lambda q:q['date']):
    threshold = min(history,default=None)
    add = []
    for q in rows:
        y = q['label']
        roster = {}
        kind = 'return' if y in names else '5130' if y=='5130' else '2007_'+q['channel']
        meta = dict(day=day,clip=q['clip'],name=y,kind=kind,past=len(history),limit=threshold)
        for omit in names:
            d = decision(q,[i for i in names if i!=omit])
            assert 29<=d['n']<59
            assert d['gate']==int(d['member']>Fraction(1,10) and d['blockers']==0)
            d['veto'] = int(d['gate'] and threshold is not None and d['rank']<threshold)
            assert d['veto']==int(d['gate'] and threshold is not None and Fraction(1,d['n']+1)<threshold)
            trials.append(dict(meta,omit=omit,**d))
            roster[omit] = d
        if y in names:
            hidden = roster[y]
            add.append(hidden['rank'])
        for rule in ('gate','veto'):
            controls = [r for k,r in roster.items() if k!=y]
            issued = sum(r[rule] for r in controls)
            hits = sum(r[rule] for r in controls if r['winner']==y)
            clips = dict(meta,rule=rule,issued=issued,hits=hits,any_issue=int(issued>0),
                         all_issue=int(issued==len(controls)),hidden='',any_success='',all_success='')
            by_clip.append(clips)
            if y not in names:
                continue
            v = hidden[rule]
            clips.update(hidden=v,any_success=int(hits>0 and not v),all_success=int(hits==3 and not v))
            for omit,d in roster.items():
                if omit==y:
                    continue
                same = d['winner']==hidden['winner']
                correct = d['winner']==y
                change = 'same' if same else 'right' if correct else 'other'
                if same:
                    assert d['cost']==hidden['cost'] and d['member']==hidden['member'] and not correct
                u = d[rule]
                rank_win = d['rank']<hidden['rank']
                pairs.append(dict(meta,rule=rule,omit=omit,change=change,available=d['winner'],
                    hidden_winner=hidden['winner'],n=d['n'],hidden_n=hidden['n'],
                    blockers=d['blockers'],hidden_blockers=hidden['blockers'],
                    rank_win=int(rank_win),rank_tie=int(d['rank']==hidden['rank']),
                    floor_win=int(rank_win and d['blockers']==hidden['blockers']),
                    fewer_win=int(rank_win and d['blockers']<hidden['blockers']),
                    more_win=int(rank_win and d['blockers']>hidden['blockers']),
                    hits=u*correct,wrong=u*(not correct),held=1-u,masked=v,
                    available_only=u*(1-v),both=u*v,hidden_only=(1-u)*v,neither=(1-u)*(1-v),
                    right_only=u*correct*(1-v),right_both=u*correct*v))
    history.extend(add)
assert len(pairs)==822 and len(history)==137
write('trials',trials)
write('pairs',pairs)
write('clips',by_clip)
summary = []
for rule in ('gate','veto'):
    for by in ('all','change','day','name','omit','n','hidden_n','available','hidden_winner'):
        bins = defaultdict(list)
        for r in pairs:
            if r['rule']==rule:
                bins[r.get(by,'all')].append(r)
        for key,g in bins.items():
            total = {k:sum(r[k] for r in g) for k in list(g[0])[list(g[0]).index('rank_win'):]}
            summary.append(dict(rule=rule,by=by,key=key,pairs=len(g),clips=len({r['clip'] for r in g}),**total))
write('summary',summary)
external = []
for rule in ('gate','veto'):
    for kind in ('5130','2007_1','2007_2'):
        g = [r for r in by_clip if r['rule']==rule and r['kind']==kind]
        counts = {k:sum(r[rule] for r in trials if r['kind']==kind and r['omit']==k) for k in names}
        external.append(dict(rule=rule,kind=kind,clips=len(g),any_issue=sum(r['any_issue'] for r in g),
                             all_issue=sum(r['all_issue'] for r in g),**counts))
write('outside',external)
assert sum(r['hits'] for r in pairs if r['rule']=='gate')==256
assert sum(r['hidden'] for r in by_clip if r['kind']=='return' and r['rule']=='gate')==66
