"""Post hoc sensitivity conditional on the original choices of controls."""
from collections import defaultdict
from functools import lru_cache
from fractions import Fraction
from itertools import combinations
import json
import math
from pathlib import Path
from statistics import mean
import sys
from recount_quiet import select


def largest(adj, scores):
    """Cardinality, number, minimum and maximum score SUM at that size."""
    @lru_cache(None)
    def visit(left):
        if not left:
            return 0,1,0,0
        i = max(left, key=lambda x:len(adj[x] & left))
        tail = left - {i}
        n,c,lo,hi = visit(tail - adj[i])
        take = n+1,c,lo+scores[i],hi+scores[i]
        if not adj[i] & left:
            return take
        skip = visit(tail)
        if take[0] != skip[0]:
            return max(take, skip)
        return take[0],take[1]+skip[1],min(take[2],skip[2]),max(take[3],skip[3])
    return visit(frozenset(range(len(adj))))


def graph(rows, anchors):
    centroids = [[tuple(x+10*s for x in anchors[tuple(e['rows'])])
                  for s in e['shifts']] for e in rows]
    adj = [set() for _ in rows]
    for i,j in combinations(range(len(rows)), 2):
        if any(abs(a-b)<80 for u in centroids[i] for v in centroids[j] for a,b in zip(u,v)):
            adj[i].add(j)
            adj[j].add(i)
    return adj


def delta(row):
    y = [f['pitch'] for f in row['flags']]
    return y[0]-Fraction(sum(y[1:]),len(y)-1)


def report(data, anchors):
    bydate = defaultdict(list)
    for e in data['events']:
        bydate[e['date']].append(e)
    summary = {}
    for d,rows in bydate.items():
        adj = graph(rows, anchors)
        scores = list(map(delta, rows))
        n,count,lo,hi = largest(adj,scores)
        keep = set()
        for i in reversed(range(len(rows))):
            if adj[i].isdisjoint(keep):
                keep.add(i)
        summary[d] = dict(n=n, alternatives=count, lo=float(lo/n), hi=float(hi/n),
                          conflicts=sum(map(len,adj))//2,reverse_n=len(keep),
                          reverse_gain=float(mean(scores[i] for i in keep)))
    assert sum(v['conflicts'] for v in summary.values()) == data['overlap']['overlapping_sets']
    ranges = {}
    for omit in ['none', *summary]:
        keep = [v for k,v in summary.items() if k != omit]
        ranges[omit] = dict(n=sum(k['n'] for k in keep),
                            alternatives=math.prod(k['alternatives'] for k in keep),
                            lo=mean(k['lo'] for k in keep),hi=mean(k['hi'] for k in keep),
                            reverse_n=sum(k['reverse_n'] for k in keep),
                            reverse_gain=mean(k['reverse_gain'] for k in keep))
    positive = [e['flags'][0] for e in data['events'] if e['flags'][0]['pitch']]
    return dict(bydate=summary, omit=ranges,
                among_positives={k:sum(rec[k] for rec in positive) for k in positive[0]},
                mean_by_event=float(mean(map(delta,data['events']))),
                drop_small_dates=mean(v['gain'] for v in data['metrics']['pitch']['days'].values()
                                      if v['n']>=3))


if __name__ == '__main__':
    anchors = {(i,j):(math.ceil(t*10),math.ceil(u*10))
               for _,_,_,t,u,i,j in select(Path(sys.argv[1]))}
    result = report(json.loads(Path(sys.argv[2]).read_text()), anchors)
    Path(sys.argv[3]).write_text(json.dumps(result, indent=2)+'\n')
