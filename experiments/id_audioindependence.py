"""Role-specific audio dependence in three catalogue rejection experiments."""
from collections import defaultdict, Counter
from itertools import combinations, product
from pathlib import Path
from statistics import median
import csv
import wave
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_rejectpair as rp
import id_blockreject as br

root,edges,marks = map(Path,sys.argv[1:])
def read(file):
    with (here/file).open() as f:
        return list(csv.DictReader(f))

def write(label,rows):
    with (here/f'id-audioindependence-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

features,x = br.inputs(root)
assert features==rp.rows[:231]
mono = list(range(231))
clip = [int(r['clip']) for r in rp.rows]
label = np.array([r['label'] for r in rp.rows])
day = np.array([r.get('day','2007-02-15') for r in rp.rows])
first = '2005-01-23'
enroll = [i for i in mono if day[i]==first]
tests = [i for i in mono if day[i]!=first]
names = rp.names
parent = list(range(363))
def component(a):
    while parent[a]!=a:
        a = parent[a]
    return a

def pcm(a):
    with wave.open(str(root/f'S07/{a}.wav')) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')

runs = br.read(edges,'c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940')
for r in runs:
    a,b,p,q,n = (int(r[k]) for k in ('a','b','start_a','start_b','frames'))
    left,right = pcm(a)[p:p+n],pcm(b)[q:q+n]
    assert len(left)==n and np.array_equal(left,right) and left.min()<left.max() and n>=64 and r['reverse']=='0'
    lo,hi = sorted([component(a),component(b)])
    parent[hi]=lo
block = np.array([component(c) for c in clip[:231]])
members = defaultdict(set)
for i in mono:
    members[block[i]].add(i)
assert all(len({day[i] for i in v})==1 for v in members.values())
mixed = {k for k,v in members.items() if len({label[i] for i in v})>1}
shared = [(clip.index(int(r['clip1'])),clip.index(int(r['clip2']))) for r in
          br.read(marks,'0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4') if r['exact']=='1']
assert len(shared)==19 and all(block[i]==block[j] for i,j in shared)
touched = {i for p in shared for i in p}
for pool in (mono,enroll,tests):
    blocks = {block[i] for i in pool}
    print('clips components mixed mixed_rows shared_marks affected',len(pool),len(blocks),len(blocks&mixed),
          sum(block[i] in mixed for i in pool),sum(i in pool for i,j in shared),len(touched&set(pool)))

with (root/'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    source = list(csv.DictReader(f))
links = {int(r['clip']):int(r['line'])-2 for r in read('s07-join-audit/clip-rows.csv')}
unique = sorted(set(clip))
assert len(unique)==244
gaps = {}
for c in unique:
    r = source[links[c]]
    assert r['IDN']==label[clip.index(c)]
    gaps[c] = [round(float(r[f'ICI{k}'])*10000) for k in range(1,int(r['nClicks']))]
fingerprints = []
for a,b in combinations(unique,2):
    if len(gaps[a])!=len(gaps[b]) or len(gaps[a])<3 or min(gaps[a]+gaps[b])<=0:
        continue
    delta = max(abs(v-w) for v,w in zip(gaps[a],gaps[b]))
    if delta<=20:
        i,j = clip.index(a),clip.index(b)
        fingerprints.append(dict(a=a,b=b,label_a=label[i],label_b=label[j],day_a=day[i],day_b=day[j],
                                 n=len(gaps[a])+1,max_tenth_ms=delta))
print('fingerprints',len(fingerprints),fingerprints[:8])
if fingerprints:
    write('fingerprints',fingerprints)
print('fingerprint coverage',Counter(len(v)+1 for v in gaps.values()),'positive',sum(min(v)>0 for v in gaps.values()))
write('components',[dict(clip=clip[i],day=day[i],label=label[i],component=block[i],
                         mixed=int(block[i] in mixed),shared=int(i in touched),line=links[clip[i]]+2)
                    for i in mono])
def touching(pool,other):
    keys = {block[i] for i in other}
    return [i for i in pool if block[i] in keys]

def crossing(pool,other):
    return sum((i in pool and j in other) or (i in other and j in pool) for i,j in shared)

cost = rp.cost
def rank_gate(best,neg,scale):
    return (1+sum(v<=best for v in neg))*10*scale<=1+len(neg)

splits = []
for pair in combinations(names,2):
    refs = [i for i in enroll if label[i] in pair]
    cal = [i for i in enroll if i not in refs]
    cross = touching(cal,refs)
    def score(i):
        return sorted((median(cost[i,j] for j in refs if label[j]==w),w) for w in pair)
    for strict in (False,True):
        used = [i for i in cal if not strict or i not in cross]
        neg = [score(i)[0][0] for i in used]
        result = Counter()
        for i in range(len(rp.rows)):
            if i in enroll:
                continue
            (best,w),(second,_) = score(i)
            if best<second and rank_gate(best,neg,1):
                key = ('right' if label[i]==w else 'wrong') if label[i] in pair else (
                    'new' if label[i]=='5130' else 'return' if label[i] in names else 'channel'+rp.rows[i]['channel'])
                result[key]+=1
        splits.append(dict(pair=' '.join(pair),strict=int(strict),enroll=len(refs),cal=len(cal),
                           common_blocks=len(set(block[cross])),overlap=len(cross),marks=crossing(refs,cal),
                           retained=len(used),**{k:result[k] for k in ('right','wrong','return','new','channel1','channel2')}))
write('pairs',splits)
assert [v['new'] for v in splits[::2]]==[16,0,0,0,0,15]

slots = []
def record(study,arm,omit,i,issued,stable):
    slots.append(dict(study=study,arm=arm,omit=omit,day=day[i],clip=clip[i],truth=label[i],
                      role='hidden' if label[i]==omit else 'known',block=block[i],
                      mixed=int(block[i] in mixed),shared=int(i in touched),issued=issued,stable=stable))

def member(i,ref):
    idx = ref+[i]
    matrix = cost[np.ix_(idx,idx)].copy()
    np.fill_diagonal(matrix,np.nan)
    scores = np.nanmedian(matrix,axis=1)
    return 10*sum(scores>=scores[-1])>len(idx)

def pairgate(refs,blocked):
    scores = []
    for w,group in refs.items():
        within = [[j for j in group if (block[j]!=block[i] if blocked else i!=j)] for i in group]
        assert all(within)
        radius = np.quantile([median(cost[i,j] for j in v) for i,v in zip(group,within)],.9,method='inverted_cdf')
        scores.append((w,radius,np.median(cost[np.ix_(tests,group)],axis=1)))
    probs = np.array([s[2] for s in scores])
    results = {}
    for j,i in enumerate(tests):
        k = probs[:,j].argmin()
        w,r,_ = scores[k]
        v,s = sorted(probs[:,j])[:2]
        results[i]=w if v<=r and s-v>=.25 else ''
    return results

checks = {(r['omit'],int(r['clip'])):r for r in read('id-rejectpair-decisions.csv')
          if r['panel']=='all' and r['channel']=='0'}
roles = []
for omit in names:
    hidden = [i for i in enroll if label[i]==omit]
    candidates = [i for i in enroll if i not in hidden]
    hit = touching(candidates,hidden)
    for purge,separate in product((False,True),repeat=2):
        arm = ('purge' if purge else 'raw')+('_split' if separate else '')
        used = [i for i in candidates if not purge or i not in hit]
        refs = {w:[i for i in used if label[i]==w] for w in names if w!=omit}
        costs = {w:np.median(cost[:,v],axis=1) for w,v in refs.items()}
        neg = {}
        for w,group in refs.items():
            other = [i for i in used if label[i]!=w]
            crossed = touching(other,group)
            neg[w] = [costs[w][i] for i in other if not separate or i not in crossed]
            within = sum(len(touching([i],[j for j in group if j!=i])) for i in group)
            roles.append(dict(omit=omit,arm=arm,winner=w,hidden=len(hidden),retained=len(group),
                              hidden_links=len(touching(group,hidden)),hidden_marks=crossing(group,hidden),
                              other=len(other),linked_negatives=len(crossed),negative_marks=crossing(group,other),
                              negatives=len(neg[w]),rank_possible=int(len(neg[w])>=29),within=within))
        base = pairgate(refs,separate)
        stable = base.copy()
        for w,group in refs.items():
            remove = set(block[group]) if separate else group
            for excluded in remove:
                keep = [j for j in group if (block[j] if separate else j)!=excluded]
                new = pairgate(refs|{w:keep},separate)
                for i in tests:
                    if new[i]!=base[i]:
                        stable[i]=''
        for i in tests:
            if label[i] not in names:
                continue
            (best,w),(second,_) = sorted((v[i],k) for k,v in costs.items())[:2]
            passed = best<second and rank_gate(best,neg[w],len(refs)) and member(i,refs[w])
            if arm=='raw':
                expected = checks[omit,clip[i]]
                assert base[i]==expected['issued'] and bool(stable[i])==bool(int(expected['kept']))
            record('1802',arm,omit,i,w if passed else '',w if passed else '')
            record('2128',arm,omit,i,base[i],stable[i])
write('roles',roles)

blockchecks = {(r['omit'],int(r['clip'])):r for r in read('id-blockreject-decisions.csv') if r['panel']=='all'}
training = []
y = label[:231]
d = day[:231]
for date in br.dates:
    test = np.flatnonzero(d==date)
    for omit in sorted(set(y[test])):
        hidden = np.flatnonzero((d!=date)&(y==omit))
        orig = np.flatnonzero((d!=date)&(y!=omit))
        assert not touching(orig,test)
        for purge,gap in product((False,True),repeat=2):
            if gap and date!='2005-02-03':
                continue
            arm = ('purge' if purge else 'raw')+('_gap' if gap else '')
            bad = set(block[hidden]) if purge else set()
            if gap:
                bad.add(block[clip.index(189)])
            train = np.array([i for i in orig if block[i] not in bad])
            assert set(y[train])==set(y[orig])
            pred,score = br.classify(x,y,train,test)
            ok = score>=.9
            missing = []
            for t in sorted(set(d[train])):
                subset = train[d[train]!=t]
                if set(y[subset])!=set(y[train]):
                    missing.append(t)
                alt,p = br.classify(x,y,subset,test)
                ok &= (p>=.9)&(alt==pred)
            training.append(dict(day=date,omit=omit,arm=arm,hidden=len(hidden),original=len(orig),
                                 retained=len(train),hidden_links=len(touching(train,hidden)),
                                 hidden_marks=crossing(train,hidden),lost_class_dates=' '.join(missing)))
            for j,i in enumerate(test):
                if arm=='raw':
                    r = blockchecks[omit,clip[i]]
                    assert pred[j]==r['winner'] and (score[j]>=.9)==bool(int(r['issued'])) and ok[j]==bool(int(r['kept']))
                record('2130',arm,omit,i,pred[j] if score[j]>=.9 else '',pred[j] if ok[j] else '')
write('training',training)
write('decisions',slots)
witness = {int(r['clip']):r for r in read('id-sequence.csv') if r['channel']=='0'}
for i in tests:
    if label[i] not in names:
        continue
    for omit in names:
        group = [k for k in names if k!=omit]
        s = witness[clip[i]]
        (best,w),(second,_) = sorted((float(s[k]),k) for k in group)[:2]
        neg = [float(witness[clip[j]][w]) for j in enroll if label[j] in group and label[j]!=w]
        passed = best<second and rank_gate(best,neg,3) and float(s['m'+w])>.10
        row, = [v for v in slots if v['clip']==clip[i] and v['omit']==omit and v['study']=='1802' and v['arm']=='raw']
        assert row['issued']==(w if passed else '')
raw = {(v['study'],v['omit'],v['clip']):v for v in slots if v['arm']=='raw'}
stats = defaultdict(Counter)
for v in slots:
    original = raw[v['study'],v['omit'],v['clip']]
    for stage in ('issued','stable'):
        if stage=='stable' and v['study']=='1802':
            continue
        a,b = original[stage],v[stage]
        for field in ('all','omit','day','mixed','shared'):
            key = v['study'],v['arm'],stage,v['role'],field,v.get(field,'all')
            stats[key].update(n=1,correct=int(b==v['truth']),wrong=int(bool(b) and b!=v['truth']),
                              withheld=int(not b),withdrawn=int(bool(a) and not b),
                              added=int(bool(b) and not a),switched=int(bool(a and b and a!=b)))
output = []
for k,v in sorted(stats.items()):
    output.append(dict(zip(('study','arm','gate','role','split','value'),k))|dict(v))
    if k[4]=='all':
        print(*k[:4],*v.values())
write('summary',output)
assert [stats[s,'raw',g,'hidden','all','all']['wrong'] for s,g in
        [('1802','issued'),('2128','issued'),('2128','stable'),('2130','issued'),('2130','stable')]]==[66,57,31,39,10]
# Post hoc accounting of lost raw offers whose original winner can no longer pass.
for arm in ('raw_split','purge','purge_split'):
    enabled = {(r['omit'],r['winner']) for r in roles if r['arm']==arm and r['rank_possible']}
    print('rank-capable winner slots',arm,len(enabled),'raw offers on impossible slots',
          Counter(v['role'] for v in raw.values() if v['study']=='1802' and v['issued']
                  and (v['omit'],v['issued']) not in enabled))
for study,arm in [('1802','purge_split'),('2128','purge_split'),('2130','purge')]:
    key = 'issued' if study=='1802' else 'stable'
    err = [v for v in slots if v['study']==study and v['arm']==arm and v['role']=='hidden' and v[key]]
    print('surviving errors, blocks, dates',study,len(err),len({v['block'] for v in err}),len({v['day'] for v in err}))
assert not any(v['lost_class_dates'] for v in training)
for v in slots:
    if v['arm']=='purge_split' and v['study']=='1802':
        original = raw[v['study'],v['omit'],v['clip']]['issued']
        assert v['issued']==(original if (v['omit'],original) in enabled else '')
