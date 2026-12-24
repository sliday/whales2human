"""Recount sparse transition rows against their fold-specific opportunities."""
from collections import Counter, defaultdict
from pathlib import Path
import csv

here = Path(__file__).resolve().parent


def read(key):
    with (here/f'id-blockinfluence-{key}.csv').open() as f:
        return list(csv.DictReader(f))


def trial(r):
    return r['date'],r['omit'],r['clip']


def deletion(r):
    return r['date'],r['omit'],r['removed']


def affected(change):
    return (len(change),len(set(map(trial,change))),len({r['clip'] for r in change}))


def counts(support,change):
    n = Counter(r['transition'] for r in change)
    total = {k:sum(int(r[k]) for r in support) for k in ('trials','missing','false','hits','wrong')}
    return dict(removals=len(support),**total,changes=len(change),
                affected_trials=affected(change)[1],affected_clips=affected(change)[2],
                lost=n['hit_to_none']+n['hit_to_wrong'],gained=n['none_to_hit']+n['wrong_to_hit'],
                withdrawn=n['withdrawn'],new_false=n['new_false'],false_switch=n['false_switch'],
                new_wrong=n['hit_to_wrong']+n['none_to_wrong'],
                resolved_wrong=n['wrong_to_hit']+n['wrong_to_none'],wrong_switch=n['wrong_to_wrong'])


def concentration(scope,support,changes):
    for event in ('lost','withdrawn','new_false'):
        selected = [r for r in changes if (r['transition'].startswith('hit_to_')
                    if event=='lost' else r['transition']==event)]
        mass = Counter(r['removed'] for r in selected)
        days = Counter(r['gallery_day'] for r in selected)
        top = max(mass.values(),default=0)
        leaders = sorted([k for k,v in mass.items() if v==top],key=int)
        opportunity = lambda r: {'lost':int(r['hits']),'withdrawn':int(r['false']),
                                 'new_false':int(r['missing'])-int(r['false'])}[event]
        maximum = max(days.values(),default=0)
        print(scope,event,'opportunities',sum(map(opportunity,support)),'events/trials/clips',
              *affected(selected),'top',top,'/'.join(leaders) or '-',
              'leader_opportunities','/'.join(str(sum(opportunity(r) for r in support if r['removed']==k))
                                              for k in leaders) or '-',
              'top5',sum(v for k,v in mass.most_common(5)),
              'day',maximum,'/'.join(sorted(k for k,v in days.items() if v==maximum)) or '-',
              'query_days',len({r['date'] for r in selected}))


baseline,support,changes = map(read,('baseline','support','changes'))
original = {trial(r):r for r in baseline}
assert len(original)==len(baseline)==583
deletions = {deletion(r):r for r in support}
assert len(deletions)==len(support)
seen = set()
for r in changes:
    assert r['original']==original[trial(r)]['original'] and r['original']!=r['current']
    assert r['status']==deletions[deletion(r)]['status']!='unsupported'
    key = trial(r),r['removed'],r['method']
    assert key not in seen
    seen.add(key)
print('support',Counter(r['status'] for r in support),
      'lost_names',sum(bool(r['lost_names']) for r in support),
      'lost_class',sum(r['pair_classes']=='0' for r in support))
groups = []
for status in ('same_days','lost_day'):
    available = [r for r in support if r['status']==status]
    for method in ('refit','gallery'):
        part = [r for r in changes if r['method']==method and r['status']==status]
        print(status,method,len({r['removed'] for r in available}),'components',counts(available,part))
        print('transitions',sorted(Counter(r['transition'] for r in part).items()))
        concentration('all',available,part)
        for d in sorted({r['date'] for r in available}):
            concentration('drop_'+d,[r for r in available if r['date']!=d],[r for r in part if r['date']!=d])
        for column in ('removed','gallery_day','date'):
            by_support,by_change = defaultdict(list),defaultdict(list)
            for r in available:
                by_support[r[column]].append(r)
            for r in part:
                by_change[r[column]].append(r)
            for key,subset in sorted(by_support.items()):
                groups.append(dict(status=status,method=method,group=column,value=key,
                                   **counts(subset,by_change[key])))
with (here/'id-blockinfluence-breakdown.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=groups[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(groups)
