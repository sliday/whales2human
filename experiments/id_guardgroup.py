"""Full-grid quartet replay with unmasked earlier references."""
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,anchor_path,folder,guard = map(Path,sys.argv[1:])


def read(name,digest):
    path = folder/f'id-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-guardgroup-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def key(r):
    return r['component'],r['second']


def feature(x):
    v = x-x.mean()
    c = np.correlate(v,v,'full')[440:]
    assert len(v)==441 and c[0]>0
    return abs(c[89:221])/c[0],np.sqrt(np.mean(v*v))


def lag(x,y):
    return int(np.argmax(x[0]+y[0]))+89


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def solve(cuts,refs,group):
    if group=='level':
        order = sorted(range(4),key=lambda j:-cuts[j][1])
        if cuts[order[1]][1]==cuts[order[2]][1]:
            return {}
        pairs = [order[:2]]
    elif group=='given':
        pairs = [(0,1)]
    else:
        pairs = [(0,i) for i in range(1,4)]
    costs = {}
    for pair in pairs:
        comp = sorted(set(range(4))-set(pair))
        p,q = lag(*(cuts[i] for i in pair)),lag(*(cuts[i] for i in comp))
        for a,b in permutations(sorted(refs),2):
            assignment = tuple(a if i in pair else b for i in range(4))
            costs[assignment] = abs(p-refs[a])+abs(q-refs[b])
    return costs



meta = {r['clip']:r for r in checked(here/'id-pooledlag-features.csv',
         '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = checked(anchor_path,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
audio = {}
digest = sha256()
for i in range(1,363):
    path = root/'S07'/f'{i}.wav'
    digest.update(sha256(path.read_bytes()).digest())
    if str(i) in meta:
        with wave.open(str(path)) as f:
            audio[str(i)] = np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07 release mismatch')

freq = Counter(r['window'] for r in anchors)
affected = {r['clip'] for r in anchors if freq[r['window']]>1}
offsets,clip_marks = defaultdict(dict),defaultdict(list)
component = {}
for r in anchors:
    i,c = r['clip'],r['component']
    assert component.setdefault(i,c)==c
    assert offsets[c].setdefault(i,int(r['offset']))==int(r['offset'])
    clip_marks[i].append(int(r['local']))


def gallery(day):
    cells = defaultdict(lambda:defaultdict(list))
    for i,r in meta.items():
        if i not in affected and r['day']<day:
            curves = [feature(audio[i][t-88:t+353])[0] for t in clip_marks[i]]
            cells[r['label']][component[i]].append(int(np.mean(curves,axis=0).argmax())+89)
    return {n:np.median([np.median(v) for v in group.values()]) for n,group in cells.items()}


def union(c):
    origin = min(offsets[c].values())
    stop = max(len(audio[i])+t for i,t in offsets[c].items())
    x = np.zeros(stop-origin)
    valid = np.zeros(len(x),bool)
    for i,t in offsets[c].items():
        a = t-origin
        sl = slice(a,a+len(audio[i]))
        assert np.array_equal(audio[i][valid[sl]],x[sl][valid[sl]])
        x[sl] = audio[i]
        valid[sl] = True
    assert valid.all()
    return x,origin


grid = {key(r):r for r in checked(guard/'id-nameguard-seconds.csv',
        'f3470b3680742c173a83f620d4ea64d58436e294df35c264b9d694a6c3280fd6')}
marks = defaultdict(list)
for r in checked(guard/'id-nameguard-marks.csv',
                 'd15b3d847e73221dd9ca444ae42030dc258f02ad4d0d4171eb03c8c523c33815'):
    marks[key(r)].append(r)
blind = {key(r):r for r in read('nameblind-decisions',
         '1bb95bc8f5856691c3fe8ee0a6621b3d9c204f58bbff03611fcb24f083acd8d5') if r['mode']=='intact'}
chain = defaultdict(list)
for r in read('namechain-marks','d96d9af99bf617154809636403115addf5c22988efcc9ec13e5b03c745ea8964'):
    chain[key(r)].append(r)
galleries = {d:gallery(d) for d in sorted({r['day'] for r in meta.values()})}
assert len(grid)==257 and len(blind)==20


def samples(k,rule):
    c,j = k
    origin = min(offsets[c].values())
    return [int(v)+44100*int(j) for v in grid[k][rule+'_picks'].split()],origin


def supplied(k,rule):
    c,j = k
    p,origin = samples(k,rule)
    hit = {(r['clip'],r['anchor']):int(r[rule]) for r in marks[k] if r['supplied']=='1'}
    assert len(hit)==4 and all(hit.values())==bool(int(grid[k][rule+'_complete']))
    cuts = []
    pos = []
    for r in chain[k]:
        i = r['clip']
        rank = hit[i,r['anchor']]
        if not rank:
            return [],'missing',''
        center = p[rank-1]+origin-offsets[c][i]
        assert abs(center-int(r['anchor']))<=88
        if rule=='wide':
            assert center==int(r['center'])
        if center<88 or center+353>len(audio[i]):
            return [],'cuts',''
        pos.append(center)
        cuts.append(feature(audio[i][center-88:center+353]))
    return cuts,'',' '.join(map(str,pos))


def predict(k,rule,task):
    c,j = k
    day = grid[k]['day']
    assert {meta[i]['day'] for i in offsets[c]}=={day}
    refs = galleries[day]
    if task=='grid':
        p,origin = samples(k,rule)
        p = p[:4]
        x,start = union(c)
        assert start==origin
        missing = 'cuts' if min(p)<88 or max(p)+353>len(x) else ''
        cuts = [] if missing else [feature(x[t-88:t+353]) for t in p]
        positions = ' '.join(map(str,p))
    else:
        cuts,missing,positions = supplied(k,rule)
        b = blind[k]
        assert {n:float(v) for n,v in (s.split('/') for s in b['medians'].split())}==refs
        if task=='given':
            refs = {n:refs[n] for n in b['names'].split()}
    for method in ('joint','level'):
        costs = solve(cuts,refs,method) if not missing and len(refs)>=2 else {}
        best = [a for a,v in costs.items() if v==min(costs.values())]
        reason = missing or ('gallery' if len(refs)<2 else 'rms_tie' if not costs else
                             'cost_tie' if len(best)>1 else 'issued')
        yield dict(component=c,second=j,day=day,task=task,method=method,guard=rule,
                   positions=positions,gallery=len(refs),options=len(costs),minima=len(best),
                   cost=min(costs.values(),default=''),reason=reason,
                   guess=' '.join(best[0]) if reason=='issued' else '')


def evaluate(r):
    k = key(r)
    c,j = k
    rule = r['guard']
    refs = galleries[r['day']]
    if r['task']=='grid':
        p,origin = samples(k,rule)
        names = {meta[i]['label'] for i,offset in offsets[c].items()
                 if any((v+offset-origin)//44100==int(j) for v in clip_marks[i])}
        truth = ['-']*4
        for m in marks[k]:
            rank = int(m[rule])
            if 1<=rank<=4:
                assert truth[rank-1]=='-'
                truth[rank-1] = meta[m['clip']]['label']
        eligible = len(names)==2 and all(truth.count(n)==2 for n in names)
        assert int(eligible)==int(grid[k][rule+'_4_supported'])
        history = eligible and names<=set(refs)
    else:
        truth = [meta[m['clip']]['label'] for m in chain[k]]
        assert truth[0]==truth[1] and truth[2]==truth[3] and truth[0]!=truth[2]
        eligible = r['reason'] not in ('missing','cuts')
        history = eligible and set(truth)<=set(refs)
    guess = r['guess'].split()
    if not guess:
        outcome = 'refused' if r['reason'] in ('cost_tie','rms_tie') else 'unavailable'
    elif not history:
        outcome = 'unsupported'
    elif guess==truth:
        outcome = 'exact'
    elif all((a==truth[0])==(b==guess[0]) for a,b in zip(truth,guess)):
        outcome = 'wrong_names'
    else:
        outcome = 'wrong_split'
    return dict(**r,truth=' '.join(truth),eligible=int(eligible),history=int(history),outcome=outcome)


frozen = [r for task in ('given','all','grid') for k in (grid if task=='grid' else blind)
          for rule in ('wide','narrow') for r in predict(k,rule,task)]
write('predictions',frozen)
rows = list(map(evaluate,frozen))
write('decisions',rows)


def verify():
    pipeline = {(key(r),r['method']):r for r in read('namepipeline-decisions',
                '28d9226fa15916333e9cae661d18fc35d5455768fa971f945e6875a23999cd10')}
    free = {(key(r),r['group'],r['labels']):r for r in read('namefree-decisions',
            'e1e3ed70ca8929ff960e9f1c562bf0c1437da87c855db5f5775660df9448d660')
            if r['mode']=='intact' and r['position']=='center'}
    for r in rows:
        if r['guard']!='wide':
            continue
        if r['task']=='grid':
            old = pipeline[key(r),r['method']]
            for field in ('guess','reason','gallery','options','minima','history','eligible'):
                assert str(r[field])==old[field],(r,old)
            assert old['outcome']==('refused' if r['outcome']=='unavailable' else r['outcome'])
        elif r['eligible']:
            old = free[key(r),r['method'],r['task']]
            assert old['assignment']==r['guess'] and int(old['ties'])==r['minima']
            assert int(old['exact'])==int(r['outcome']=='exact') and float(old['cost'])==r['cost']


def summary():
    for task in ('given','all','grid'):
        for method in ('joint','level'):
            paired = defaultdict(dict)
            for r in rows:
                if r['task']==task and r['method']==method:
                    paired[key(r)][r['guard']] = r
            pairs = [(v['wide'],v['narrow']) for v in paired.values()]
            subsets = [('total','',pairs)]
            for d in sorted({a['day'] for a,b in pairs}):
                subsets += [('date',d,[(a,b) for a,b in pairs if a['day']==d]),
                            ('omit',d,[(a,b) for a,b in pairs if a['day']!=d])]
            for state in ('shared','gained','lost','neither'):
                subsets.append(('eligible',state,[(a,b) for a,b in pairs if
                                ('shared' if a['eligible'] and b['eligible'] else 'gained' if b['eligible']
                                 else 'lost' if a['eligible'] else 'neither')==state]))
            for scope,v,sub in subsets:
                for i,rule in enumerate(('wide','narrow')):
                    rr = [p[i] for p in sub]
                    changes = Counter(r['outcome'] for r in rr)
                    yield dict(task=task,method=method,scope=scope,value=v,guard=rule,n=len(sub),
                               history=sum(r['history'] for r in rr),issued=sum(bool(r['guess']) for r in rr),
                               **{o:changes[o] for o in ('exact','wrong_names','wrong_split','unsupported','refused','unavailable')},
                               changed=sum(a['guess']!=b['guess'] for a,b in sub),
                               new_issues=sum(not a['guess'] and bool(b['guess']) for a,b in sub),
                               lost_issues=sum(not b['guess'] and bool(a['guess']) for a,b in sub),
                               new_exact=sum(a['outcome']!='exact' and b['outcome']=='exact' for a,b in sub),
                               lost_exact=sum(a['outcome']=='exact' and b['outcome']!='exact' for a,b in sub))


verify()
write('summary',list(summary()))
