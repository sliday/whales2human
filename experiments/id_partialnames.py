"""Fixed full-roster workload, variable grouping, independent deletion of whole groups."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

here = Path(__file__).resolve().parent
first = '2005-01-23'
names = ('5560','5561','5703','5727')
target = names[:2]


def load(stem,digest):
    p = here/f'id-tailgate-{stem}.csv'
    assert sha256(p.read_bytes()).hexdigest()==digest
    with p.open() as f:
        return list(csv.DictReader(f))


data = [r for r in load('costs','c8a29c123a4579ec20f52b5fad3c0503a126366597c9a07d0c7494ac8397e68b')
        if r['panel']=='all' and r['method']=='profile']
membership = {(r['clip'],r['channel']):r for r in load('member',
    '371e98c7806ef5ea3a8c25b9c0a0f0fe4c2148f59e5b593a1d0d99655da93b90')}
refs = [r for r in data if r['date']==first]
tests = [r for r in data if r['date']!=first]
known = [r for r in tests if r['label'] in names]
assert (len(refs),len(tests),len(known))==(78,179,137)


gate = "adjusted"


def predict(q,omit=()):
    pool = [k for k in names if k not in omit]
    (a,n),(b,_) = sorted((float(q[k]),k) for k in pool)[:2]
    if a==b or float(membership[q['clip'],q['channel']][n])<=.10:
        return ''
    scores = [float(r[n]) for r in refs if r['label'] in pool and r['label']!=n]
    numerator = 1+sum(v<=a for v in scores)
    if gate=='member' or (gate=='minimum' and numerator==1):
        return n
    multiplier = 1 if gate=='unadjusted' else len(pool)
    if numerator*10*multiplier<=1+len(scores):
        return n
    return ''


def summary(rows,pair):
    count = Counter()
    for r in rows:
        y = r['label']
        issue = r['full']
        if issue:
            if issue in pair:
                count['pair_hit' if y in pair else 'pair_miss']+=1
                count['edges']+=2
            else:
                count['single_hit' if y==issue else 'single_miss']+=1
                count['edges']+=1
        if y in names:
            count['masked']+=bool(predict(r,pair if y in pair else (y,)))
    return count


def report(title,rows,pair):
    c = summary(rows,pair)
    print(title,len(rows),*[c[k] for k in
          ('single_hit','single_miss','pair_hit','pair_miss','edges','masked')])


def rate(rows,pair):
    items = []
    for y in names:
        sub = [r for r in rows if r['label']==y]
        c = summary(sub,pair)
        items.append([c['single_hit']/len(sub),(c['pair_hit']+c['single_hit'])/len(sub),
                      c['masked']/len(sub)])
    print('equal exact group masked',*[round(mean(v),6) for v in zip(*items)])


def deletion(rows,pair):
    values = []
    for y in pair:
        sub = [r for r in rows if r['label']==y]
        if not sub:
            return ['NA']
        freq = [mean(bool(predict(q,omit)) for q in sub)
                for omit in [pair,*[(y,k) for k in names if k not in pair]]]
        values.append([freq[0],mean(freq[1:])])
    a,b = map(mean,zip(*values))
    return [round(v,6) for v in (a,b,b-a)]


for r in tests:
    r['full'] = predict(r)
print('group n single_hit single_miss pair_hit pair_miss edges masked')
for pair in [(),*combinations(names,2)]:
    report('/'.join(pair) or 'none',known,pair)
    rate(known,pair)
    if pair:
        print('paired targets control saved',*deletion(known,pair))
for y in names:
    report(y,[r for r in known if r['label']==y],target)
for d in sorted({r['date'] for r in known}):
    report(d,[r for r in known if r['date']==d],target)
    print('omit',d,*deletion([r for r in known if r['date']!=d],target))
for ch in ('0','1','2'):
    report('absent'+ch,[r for r in tests if r['channel']==ch and r['label'] not in names],target)

with (here/'id-partialnames-decisions.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    pairs = list(combinations(names,2))
    out.writerow(['date','clip','channel','label','full','remove_true',*['remove_'+'_'.join(p) for p in pairs]])
    for r in tests:
        y = r['label']
        out.writerow([r['date'],r['clip'],r['channel'],y,r['full'],
                      predict(r,(y,)) if y in names else '',*[predict(r,p) for p in pairs]])

print('post-score checks')
for n in names:
    print('full name',n,'incorrect known and absent 0/1/2',
          sum(r['full']==n and r['label']!=n for r in known),
          *[sum(r['full']==n and r['label'] not in names and r['channel']==ch for r in tests)
            for ch in ('0','1','2')])
for n in names[2:]:
    negatives = sum(r['label'] not in target and r['label']!=n for r in refs)
    print('minimum',n,negatives,round(1/(1+negatives),6))
for gate in ('adjusted','minimum','unadjusted','member'):
    print(gate,'paired targets control saved',*deletion(known,target))
    for n in names[2:]:
        sub = [r for r in known if r['label']==n]
        guesses = [predict(r,target) for r in sub]
        print('retained',n,len(sub),'right wrong',guesses.count(n),
              sum(bool(g) and g!=n for g in guesses))
        print('missing pair issued as',n,sum(predict(r,target)==n for r in known
                                               if r['label'] in target))
