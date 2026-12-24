"""Reorder #2211 probes by within-fit advantage. Standard library only."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
methods = ['shared','separate','shared_gap','separate_gap']


def read(name,pin):
    path = root/f'id-targetblind-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name,data):
    with (here/f'id-cohortnorm-{name}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
        out.writeheader()
        out.writerows(data)


def trial(r):
    return r['purge'],r['date'],r['omit'],r['clip']


def scores(probes):
    assert len(probes)==4
    a = {k:float(v['shared']) for k,v in probes.items()}
    b = {k:float(v['own']) for k,v in probes.items()}
    assert all(b[k]==float(v['fit_'+k]) for k,v in probes.items())
    ag = {k:a[k]-max(a[h] for h in a if h!=k) for k in a}
    bg = {k:b[k]-max(float(probes[h]['fit_'+k]) for h in b if h!=k) for k in b}
    return dict(zip(methods,(a,b,ag,bg)))


def choose(arm,values):
    top = max(values.values())
    winners = [k for k,v in values.items() if v==top]
    winner = winners[0] if len(winners)==1 else ''
    supported = bool(winner) and (not arm.endswith('_gap') or top>0)
    return dict(arm=arm,winner=winner,score=top,positive=sum(v>0 for v in values.values()),
                supported=int(supported))


def run():
    source = read('decisions','e4e4874af689321922b2435143eb8fc980636da0ab459133ab17d3dbe6483126')
    tables = defaultdict(dict)
    for r in read('probes','222cf65148b79e4c21fd83e97e23560598bd09fef4bf4507177b6017190d12aa'):
        tables[trial(r)][r['candidate']] = r
    groups = defaultdict(list)
    for r in source:
        groups[trial(r)[:3]].append(r)
    decisions = []
    quota_rows = []
    for (purge,date,omit),rows in sorted(groups.items()):
        quota = sum(bool(r['base']) for r in rows)
        records = {a:[] for a in methods}
        ranked = {}
        for r in rows:
            meta = {k:r[k] for k in ('purge','date','omit','clip','block','label')}
            for a,v in scores(tables[trial(r)]).items():
                records[a].append(dict(**meta,**choose(a,v)))
        for a,panel in records.items():
            ordered = sorted((i for i,r in enumerate(panel) if r['supported']),
                             key=lambda i:(-panel[i]['score'],int(panel[i]['clip'])))
            ranked[a] = ordered
        common = min([quota]+[len(v) for v in ranked.values()])
        for a,panel in records.items():
            order = ranked[a]
            ties = [k for k in sorted({quota,common}) if 0<k<len(order)
                    and panel[order[k-1]]['score']==panel[order[k]]['score']]
            quota_rows.append(dict(purge=purge,date=date,omit=omit,arm=a,trials=len(panel),
                                   supported=len(order),quota=quota,shortfall=max(0,quota-len(order)),
                                   common=common,boundary_ties=' '.join(map(str,ties))))
            for i,r in enumerate(panel):
                r['quota_call'] = r['winner'] if i in order[:quota] else ''
                r['common_call'] = r['winner'] if i in order[:common] else ''
                if a in ('shared','separate'):
                    assert r['quota_call']==rows[i]['base' if a=='shared' else 'matched']
                decisions.append(r)
    write('quotas',quota_rows)
    write('decisions',decisions)
    return decisions,quota_rows


def stats(scope,method,key,rows):
    known = [r for r in rows if r['label']!=r['omit']]
    missing = [r for r in rows if r['label']==r['omit']]
    hits = sum(r[key]==r['label'] for r in known)
    errors = sum(bool(r[key]) and r[key]!=r['label'] for r in known)
    false = sum(bool(r[key]) for r in missing)
    print(scope,method,key,len(known),hits,errors,len(known)-hits-errors,
          len(missing),false,len(missing)-false)


def report(scope,rows):
    for method in methods:
        subset = [r for r in rows if r['arm']==method]
        for key in ('winner','supported_call','quota_call','common_call'):
            stats(scope,method,key,subset)


def diagnostics(rows,quotas):
    profiles = {a:{trial(r):r for r in rows if r['arm']==a} for a in methods}
    for a,panel in profiles.items():
        qs = [r for r in quotas if r['arm']==a]
        print('quota',a,sum(r['quota'] for r in qs),'shortfall',sum(r['shortfall'] for r in qs),
              'common',sum(r['common'] for r in qs),'boundary_ties',sum(bool(r['boundary_ties']) for r in qs),
              'choice_ties',sum(not r['winner'] for r in panel.values()))
        if a.endswith('_gap'):
            for status in ('known','missing'):
                pos = Counter(r['positive'] for r in panel.values()
                              if (r['label']==r['omit'])==(status=='missing'))
                print('positive',a,status,*(pos[i] for i in range(5)))
        for dest in sorted({r['winner'] for r in panel.values()}):
            for key in ('winner','quota_call','common_call'):
                called = [r for r in panel.values() if r[key]==dest]
                print('destination',a,dest,key,'hits_wrong_false',
                      sum(r['label']==dest for r in called),
                      sum(r['label']!=r['omit'] and r['label']!=dest for r in called),
                      sum(r['label']==r['omit'] for r in called))
    focal = profiles['separate_gap']
    for a,other in profiles.items():
        if a=='separate_gap':
            continue
        enrolled = [k for k,r in focal.items() if r['label']!=r['omit']]
        own = {k for k in enrolled if focal[k]['winner']==focal[k]['label']}
        their = {k for k in enrolled if other[k]['winner']==other[k]['label']}
        print('forced_gains_losses_vs',a,len(own-their),len(their-own))
        for rank,decision in [('separate_gap',a),(a,'separate_gap')]:
            chosen = [profiles[decision][k] for k,r in profiles[rank].items() if r['common_call']]
            stats('ranking_'+rank,'choice_'+decision,'winner',chosen)
            print('unsupported_forced',sum(not r['supported'] for r in chosen))


all_rows,all_quotas = run()
for purge in ['0','1']:
    rows = [r for r in all_rows if r['purge']==purge]
    for r in rows:
        r['supported_call'] = r['winner'] if r['supported'] else ''
    print('purge',purge,'scope method policy known hits wrong withheld missing false withheld')
    report('all',rows)
    for date in sorted({r['date'] for r in rows}):
        report('date_'+date,[r for r in rows if r['date']==date])
        report('drop_'+date,[r for r in rows if r['date']!=date])
    diagnostics(rows,[r for r in all_quotas if r['purge']==purge])
