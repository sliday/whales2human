"""Fixed January bank against rolling decisions, with PCM chronology audit."""
from collections import defaultdict
import csv
from itertools import product
from pathlib import Path
from statistics import median
import sys
import numpy as np
from sklearn.preprocessing import StandardScaler

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import id_blockreject as br


def write(label, rows):
    with (here/f'id-audioprovenance-{label}.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


root = Path(sys.argv[1])
features, x = br.inputs(root)
runs = br.read(Path(sys.argv[2]), 'c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940')
prior = br.read(Path(sys.argv[3]), 'f0097bed6aa1a25066f801e627c5af7d75e261ee0e3e7a4b4960b7e2f5bf535d')
meta = br.read(Path(sys.argv[4]), '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
assert all(r['clip']==v['clip'] for r,v in zip(meta, features, strict=True))
day, label, block = (np.array([r[k] for r in meta]) for k in ('day','label','component'))
clips = np.array([int(r['clip']) for r in meta])
with (root/'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    source = list(csv.DictReader(f))
when = {}
with (here/'s07-join-audit/clip-rows.csv').open() as f:
    for r in csv.DictReader(f):
        c = int(r['clip'])
        if c<=362:
            d,m,y = source[int(r['line'])-2]['Date'].replace('-','/').split('/')
            when[c] = f'{y}-{m}-{d}'
assert len(when)==362 and all(when[c]==d for c,d in zip(clips,day))
edges = [(int(r['a']),int(r['b'])) for r in runs]
assert all(when[a]==when[b] for a,b in edges)
print(len(edges),'edges within dates')


def graph(before):
    adj = defaultdict(set)
    for a,b in edges:
        if when[a]<before and when[b]<before:
            adj[a].add(b)
            adj[b].add(a)
    groups = {}
    for c in when:
        if when[c]>=before or c in groups:
            continue
        reached, todo = {c}, [c]
        while todo:
            u = todo.pop()
            todo.extend(adj[u]-reached)
            reached.update(adj[u])
        for v in reached:
            groups[v] = reached
    return groups,adj


whole,_ = graph('9999')
assert all(min(whole[c])==int(k) for c,k in zip(clips,block))
dates = sorted(set(day))[1:-1]
omits = sorted({v['omit'] for v in prior})
audit = []
for d in dates:
    past,links = graph(d)
    assert all(past[c]==whole[c] for c in past)
    for omit in omits:
        masked = set(clips[(day<d)&(label==omit)])
        others = set(clips[(day<d)&(label!=omit)])
        direct = {c for c in others if links[c]&masked}
        touched = {c for c in others if past[c]&masked}
        assert touched=={c for c in others if whole[c]&masked}
        audit.append(dict(day=d,omit=omit,prior_mono=len(past),other_bank=len(others),
                          direct=len(direct),transitive=len(touched-direct),changed=0,
                          indirect_ids=' '.join(map(str,sorted(touched-direct)))))
write('graph',audit)
january,_ = graph(dates[0])
ref = {(r['arm'],r['method'],r['omit'],r['clip']): r for r in prior}
slots, forecasts, summary = [], [], []
for arm, method in product(('raw','purge'), ('full','profile')):
    data = x if method=='full' else x[:,10:]
    rows = []
    for omit in sorted({v['omit'] for v in prior}):
        history = []
        for d in dates:
            train = (day==min(day))&(label!=omit)
            if arm=='purge':
                hidden = clips[(day==min(day))&(label==omit)]
                excluded = set().union(*(january[c] for c in hidden))
                train &= ~np.isin(clips,sorted(excluded))
            assert len(set(label[train]))>=3
            test = np.flatnonzero(day==d)
            winners, probs = br.classify(data,label,train,test)
            z = StandardScaler().fit(data[train]).transform(data)
            current = []
            for i,w,p in zip(test,winners,probs,strict=True):
                dist = np.linalg.norm(z[train&(label==w)]-z[i],axis=1)
                known = label[i] in label[train]
                clean = arm=='raw' or omit not in label[(day==d)&(block==block[i])]
                r = dict(arm=arm,method=method,omit=omit,day=d,clip=meta[i]['clip'],
                         label=label[i],winner=w,prob=float(p),near=-float(dist.min()),
                         known=int(known),correct=int(w==label[i]),calibrate=int(known and clean))
                forecasts.append(r.copy())
                if r['calibrate']:
                    current.append(r.copy())
                key = arm,method,omit,r['clip']
                if key not in ref:
                    continue
                v = ref.pop(key)
                assert all(str(r[k])==v[k] for k in ('known','label','day'))
                r['changed_winner'] = int(w!=v['winner'])
                for drop in ['']+dates[:-1]:
                    cal = [h for h in history if h['day']!=drop]
                    days = len({h['day'] for h in cal})
                    ok = days>=2
                    s = dict(**r,drop=drop,days=days,n=len(cal),forced=int(ok),
                             fixed=int(ok and p>=.90))
                    for metric in ('prob','near'):
                        cut = median(h[metric] for h in cal) if ok else ''
                        s[metric+'_cut'] = cut
                        s[metric+'_pass'] = int(ok and r[metric]>=cut)
                    if not drop:
                        for rule in ('forced','fixed','prob_pass','near_pass'):
                            s['rolling_'+rule] = int(v[rule])
                        s['rolling_correct'] = int(v['correct'])
                        slots.append(s)
                    rows.append(s)
            history.extend(current)
    for cut, val in [('all','')]+[(a,d) for a in ('day','omit_eval') for d in br.dates[1:]]+[
            ('omit_cal',d) for d in dates[:-1]]:
        pool = [s for s in rows if s['drop']==(val if cut=='omit_cal' else '')
                and (cut!='day' or s['day']==val) and (cut!='omit_eval' or s['day']!=val)]
        for rule in ('forced','fixed','prob_pass','near_pass'):
            available = [s for s in pool if s['forced']]
            yes = [s for s in pool if s[rule]]
            hits = sum(s['correct'] for s in yes)
            named = sum(s['known'] for s in yes)
            summary.append(dict(arm=arm,method=method,cut=cut,value=val,rule=rule,
                slots=len(pool),available=len(available),known=sum(s['known'] for s in available),
                hidden=sum(1-s['known'] for s in available),hits=hits,wrong=named-hits,
                false_hidden=len(yes)-named,refused_available=len(available)-len(yes),
                unavailable=len(pool)-len(available),refused_total=len(pool)-len(yes)))
assert not ref and len(slots)==1084
write('forecasts',forecasts)
write('slots',slots)
write('summary',summary)
common = []
for arm,method,rule in product(('raw','purge'),('full','profile'),('forced','fixed','prob_pass','near_pass')):
    pool = [s for s in slots if s['arm']==arm and s['method']==method and s['forced'] and s['rolling_forced']]
    for key in ('','rolling_'):
        yes = [s for s in pool if s[key+rule]]
        hits = sum(s[key+'correct'] for s in yes)
        hidden = sum(1-s['known'] for s in yes)
        common.append(dict(arm=arm,method=method,rule=rule,bank=key.rstrip('_') or 'january',
                           common=len(pool),winner_changes=sum(s['changed_winner'] for s in pool),
                           hits=hits,wrong=len(yes)-hits-hidden,false_hidden=hidden,
                           withheld=len(pool)-len(yes)))
write('common',common)
