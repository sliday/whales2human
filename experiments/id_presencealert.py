"""Presence in labelled daily samples using #1538 and PCM components."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.sparse.csgraph import connected_components

here = Path(__file__).resolve().parent


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected input digest for {path.name}')
    with path.open() as f:
        return list(csv.DictReader(f))


rows = read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
edges = read(Path(sys.argv[1]), '2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
reference = read(Path(sys.argv[2]), '5ec59b7efa47234ece81aeee3d86e879549812cbe4fa4b7c7878afcb4300a7f7')
expected = {(r['date'], r['hidden'], r['clip']): r['new'] for r in reference if r['latest']=='1'}
clip, day, y = [np.array([r[k] for r in rows]) for k in ('clip', 'day', 'label')]
x = np.array([[float(r[f'x{i}']) for i in range(40)] for r in rows])
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(rows), len(rows)), dtype=int)
for r in edges:
    adj[pos[r['a']], pos[r['b']]] = 1
n, block = connected_components(adj, directed=False)
# Use #2141 component IDs (minimum integer clip) instead of SciPy indices.
block = np.array([clip[block==c].astype(int).min() for c in block])
mapping = dict(zip(clip, block))
fold_rows = read(Path(sys.argv[3]), 'db162823e4387f21def9e6559e96cdea5a21fdc83fff36a302f25fcb02134a9c')
assert all(mapping[r['clip']]==int(r['block']) for r in fold_rows)
print('2141 matched clips rows',len(set(r['clip'] for r in fold_rows)),len(fold_rows))
assert all(len(set(day[block==c]))==1 for c in set(block))
assert n==172 and Counter(Counter(block).values())=={1:126,2:38,3:4,4:3,5:1}
assert sum(k for k in Counter(block).values() if k>1)==105
anchors = read(Path(sys.argv[4]), '5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
clock = {r['clip']:int(r['component']) for r in anchors}
assert len(anchors)==1275 and set(clock)==set(clip)
assert all(clock[r['clip']]==int(r['component']) for r in anchors)
early = block
block = np.array([clock[c] for c in clip])
n = len(set(block))
assert n==173 and all(len(set(day[block==c]))==1 for c in set(block))
i,j = np.triu_indices(len(clip),1)
diff = (early[i]==early[j]) != (block[i]==block[j])
print('2141 vs 2144 ID changes',int((early!=block).sum()),'membership changes',
      [(str(day[a]),str(clip[a]),str(clip[b])) for a,b in zip(i[diff],j[diff])])
assert all(day[a]<sorted(set(day))[2] for a in i[diff])
print('2144 clips components mixed', len(rows), n, sum(len(set(y[block==c]))>1 for c in set(block)))
dates = sorted(set(day))
v = runpy.run_path(str(here/'id_verifier.py'))


def rank(values, count):
    if not count:
        return np.zeros(len(values))
    cut = sorted(values)[-count]
    above = np.array(values)>cut
    tied = np.array(values)==cut
    return above + tied*((count-above.sum())/tied.sum())


def votes(t, hidden):
    train = (day<t) & (y!=hidden)
    q = np.flatnonzero(day==t)
    a, d, z = y[train], day[train], x[train]
    names = sorted(set(a))
    model, mu, sd, _ = v['pair_fit'](z,a,d)
    diff = abs(x[q,None,:]-z).reshape(-1,z.shape[1])
    prob = model.predict_proba((diff-mu)/sd)[:,1].reshape(len(q),len(z))
    score = np.array([np.mean([prob[:, (d==s)&(a==name)].mean(axis=1)
                               for s in sorted(set(d[a==name]))], axis=0) for name in names])
    wins = (score == score.max(axis=0)) & ((score == score.max(axis=0)).sum(axis=0)==1)
    cast = wins & (score>=.80)
    for i,k in enumerate(q):
        chosen = names[np.argmax(cast[:,i])] if cast[:,i].any() else ''
        if hidden:
            assert chosen == expected.pop((t,hidden,clip[k]))
        clips.append(dict(day=t, hidden=hidden, clip=clip[k], component=int(block[k]), label=y[k],
                          winner=chosen, top=score[:,i].max()))
    records = []
    for j,name in enumerate(names):
        voters = q[cast[j]]
        got = len(set(block[voters]))
        correct = len(set(block[voters[y[voters]==name]]))
        missing = voters[y[voters]==hidden]
        records.append(dict(day=t,hidden=hidden,name=name,truth=int(name in y[q]),
                            past_days=len(set(d[a==name])),history=len(set(d)),
                            maximum=float(score[j,wins[j]].max(initial=0)),
                            votes=len(voters), components=got, correct_blocks=correct,
                            any_vote=int(len(voters)>0), two_clips=int(len(voters)>=2),
                            alert=int(got>=2), hidden_votes=len(missing),
                            hidden_components=len(set(block[missing]))))
    count = sum(r['alert'] for r in records)
    for key,source in [('prior','past_days'), ('single','maximum')]:
        for r,w in zip(records,rank([r[source] for r in records], count)):
            r[key] = float(w)
    return records


def report(group):
    pos = sum(r['truth'] for r in group)
    scores = [pos,len(group)-pos]
    for key in ('any_vote','two_clips','alert','single','prior'):
        tp = sum(r[key]*r['truth'] for r in group)
        fp = sum(r[key]*(1-r['truth']) for r in group)
        scores.extend((round(tp,4),round(fp,4)))
    scores.append(sum(r['truth'] and r['alert'] and r['correct_blocks']<2 for r in group))
    return scores


clips, daily, masked = [], [], []
for t in dates[2:]:
    daily.extend(votes(t,''))
    if t in dates[3:]:
        for label in sorted(set(y[day==t])):
            masked.extend(votes(t,label))
assert not expected
assert len(daily)==34 and sum(r['truth'] for r in daily)==13
print('positive negative then TP FP for any two_clips alert single prior then TP with <2 correct blocks')
print('natural',*report(daily))
for field in ('day','name'):
    for val in sorted(set(r[field] for r in daily)):
        group = [r for r in daily if r[field]==val]
        print(field,val,*report(group))
        if field=='day':
            print('drop',val,*report([r for r in daily if r[field]!=val]))
for key in ('single','prior'):
    print(key,'different days',
          sorted(set(str(r['day']) for r in daily if r[key]!=r['alert'])))
print('masked',*report(masked))
print('masked details day hidden positive negative TP FP pairs + weak then hidden clips hidden issues and repeated wrong names')
for d,h in sorted(set((r['day'],r['hidden']) for r in masked)):
    group = [r for r in masked if (r['day'],r['hidden'])==(d,h)]
    print(d,h,*report(group),int(((day==d)&(y==h)).sum()),sum(r['hidden_votes'] for r in group),
          [(str(r['name']),r['hidden_components'],r['truth']) for r in group if r['hidden_components']>=2])
hidden_rows = [r for r in clips if r['hidden']==r['label']]
assert len(hidden_rows)==115
print('hidden clips issued, repeated wrong winners, absent repeated',
      len(hidden_rows),sum(bool(r['winner']) for r in hidden_rows),
      sum(r['hidden_components']>=2 for r in masked),
      sum(r['hidden_components']>=2 and not r['truth'] for r in masked))
for name, data in [('decisions',daily+masked),('votes',clips)]:
    with (here/f'id-presencealert-{name}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
