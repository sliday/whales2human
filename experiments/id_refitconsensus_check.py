"""Reconstruct T-2217 workload matching from the per-day votes alone."""
import csv
from collections import Counter, defaultdict
from pathlib import Path


def table(part):
    with (Path(__file__).parent/f'id-refitconsensus-{part}.csv').open() as f:
        return list(csv.DictReader(f))


votes,folds = defaultdict(list),defaultdict(list)
support = {}
for v in table('votes'):
    votes[v['date'],v['omit'],v['clip']].append(v)
    support[v['date'],v['omit'],v['removed']] = int(v['positive_names'])
print('Refits by number of positive names',sorted(Counter(support.values()).items()))
print('Winner lost positive pairs among valid trial-refits',
      sum(v['lost_positive']=='1' for vs in votes.values() for v in vs if v['valid']=='1'),
      sum(v['valid']=='1' for vs in votes.values() for v in vs))
for r in table('decisions'):
    d,m,c,p = r['date'],r['omit'],r['clip'],int(r['minimum'])
    vs = [v for v in votes[d,m,c] if int(v['positive_names'])>=p and int(v['names'])>=2]
    a = sum(v['refit']==r['winner']!='' for v in vs)
    assert (len(vs),a)==(int(r['valid']),int(r['agree']))
    assert r['gate']==(r['base'] if len(vs)>=2 and len(vs)==a else '')
    folds[d,m,p].append(r)
for group in folds.values():
    for method in ('gate_score','gate_gap','rank_score','rank_gap','rank_votes'):
        gate = method.startswith('gate_')
        if not gate and int(group[0]['valid'])<2:
            continue
        def order(r):
            return (int(r['agree']) if method=='rank_votes' else 0,
                    float(r['gap'] if method.endswith('gap') else r['top']),-int(r['clip']))
        accepted = [r for r in group if r[method]]
        rejected = [r for r in group if not r[method] and r['base' if gate else 'winner']]
        assert len(accepted)==sum(bool(r['gate' if gate else 'base']) for r in group)
        assert all(r[method]==r['winner'] for r in accepted)
        assert all(order(x)>order(y) for x in accepted for y in rejected)
print(len(votes),'trials verified in',len(folds),'fold and sensitivity combinations')
