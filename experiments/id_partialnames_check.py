"""Recompute rank tests directly for the intact, single and double removals."""
from pathlib import Path
import csv
from collections import Counter
from itertools import combinations

def table(name):
    with Path(__file__).with_name('id-'+name+'.csv').open() as f:
        return list(csv.DictReader(f))

def index(rows):
    return {(r['clip'],r['channel']):r for r in rows}

data = [r for r in table('tailgate-costs') if r['panel']=='all' and r['method']=='profile']
refs = [r for r in data if r['date']=='2005-01-23']
test = index([r for r in data if r['date']!='2005-01-23'])
names = {r['label'] for r in refs}
members = index(table('tailgate-member'))
log = index(table('partialnames-decisions'))
assert len(test)==len(log)==179

def decision(i,delete):
    roster = names-set(delete)
    r = test[i]
    (a,n),(b,_) = sorted((float(r[k]),k) for k in roster)[:2]
    neg = [float(t[n]) for t in refs if t['label'] in roster-{n}]
    rank = 1+sum(v<=a for v in neg)
    if a<b and float(members[i][n])>.1 and 10*len(roster)*rank<=1+len(neg):
        return n
    return ''

pair = {'5560','5561'}
counts = Counter()
for i,r in log.items():
    label = r['label']
    assert label==test[i]['label']
    assert r['full']==decision(i,[])
    if label in names:
        assert r['remove_true']==decision(i,[label])
        for a,b in combinations(sorted(names),2):
            assert r[f'remove_{a}_{b}']==decision(i,[a,b])
        masked = decision(i,pair if label in pair else [label])
        counts['masked']+=bool(masked)
        if r['full'] in pair:
            counts['pair',label in pair]+=1
        elif r['full']:
            counts['single',r['full']==label]+=1
        else:
            counts['abstain']+=1
    elif r['full']:
        counts['absent',r['channel'],'pair' if r['full'] in pair else 'single']+=1
for key,v in counts.items():
    print(key,v)
