"""Subtract query similarity to a strictly earlier non-gallery background."""
from collections import defaultdict
from functools import lru_cache
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

here = Path(__file__).resolve().parent
inputs = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiohub-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
data = read(Path(sys.argv[2]),'364a5be522e3604c03deed855a5b71ed32ae0c0e372899bd196788ebff5701f7')
dc = dict(enumerate(read(inputs/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
dur = {i:Decimal(dc[int(r['line'])]['Duration']) for i,r in meta.items()}


def describe(group):
    return dict(n=len(group),queries=len({t[:2] for t in group}),
                days=len({meta[t[0]]['day'] for t in group}),
                earlier=len({meta[t[2]]['day'] for t in group}),
                common=len({t[4] for t in group}),
                clips=len({i for t in group for i in t}),
                components=len({meta[i]['component'] for t in group for i in t}))


def pack(group,unique=False,credit=None):
    if not group:
        return 0,'',''
    options = sorted({(tuple(sorted(meta[i]['component'] for i in t))+
                       ((meta[t[0]]['day'],) if unique else ()),credit[t] if credit else 0)
                      for t in group})
    cells = [s for s,c in options]
    scores = np.array([c for s,c in options])
    m = np.array([[int(k in s) for s in cells] for k in sorted(set().union(*cells))])
    one = np.ones(len(cells))
    constraints = [LinearConstraint(m,0,1)]

    def solve(obj):
        fit = milp(obj,bounds=Bounds(0,1),integrality=1,constraints=constraints,options={'mip_rel_gap':0})
        assert fit.success and fit.mip_gap<1e-10
        x = np.rint(fit.x)
        assert np.all(m@x<=1) and abs(x@obj-fit.fun)<1e-8
        return x

    size = int(sum(solve(-one)))
    if credit is None:
        return size,'',''
    constraints.append(LinearConstraint(one,size,size))
    lo,hi = solve(scores),solve(-scores)
    assert sum(lo)==sum(hi)==size
    return size,int(lo@scores),int(hi@scores)


support,panels = [],{}
for panel in ('duration','unmixed'):
    rows = [r for r in data if r['panel']==panel]
    index = defaultdict(dict)
    for r in rows:
        a,c = sorted(r['pair'].split(),key=lambda i:meta[i]['label']!=r['member'])
        q,u = r['query'],r['outsider']
        assert meta[q]['day']==meta[u]['day']==r['day']>meta[a]['day']==meta[c]['day']==r['earlier']
        assert meta[q]['label']==meta[a]['label']==r['member']
        assert meta[u]['label']==r['absent'] and meta[c]['label']==r['rival']
        assert len({r['member'],r['absent'],r['rival']})==3 and a not in index[q,u,c]
        index[q,u,c][a] = r
    combos = {(q,u,a,b,c):(x,y) for (q,u,c),bank in index.items()
              if meta[q]['label']<meta[u]['label'] for a,x in bank.items()
              for b,y in index.get((u,q,c),{}).items()}
    assert len(combos)==sum(len(bank)*len(index.get((u,q,c),{})) for (q,u,c),bank in index.items())//2
    for stage,test in [('reciprocal',lambda t:True),
                       ('components',lambda t:len({meta[i]['component'] for i in t})==5),
                       ('duration',lambda t:max(dur[i] for i in t)<=Decimal('1.10')*min(dur[i] for i in t))]:
        combos = {t:v for t,v in combos.items() if test(t)}
        support.append(dict(panel=panel,original=len(rows),stage=stage,**describe(combos)))
    unique = pack(combos,True)[0]
    panels[panel] = combos,unique
    print(panel,support[-3:],unique)
write('support',support)


profiles = {}
for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'):
    vec = np.array([float(r[f'x{i}']) for i in range(9,39)])
    profiles[r['clip']] = vec/np.linalg.norm(vec)


mask = read(Path(sys.argv[3]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in mask if r['keep']=='1'}
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
marks = defaultdict(list)
for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[r['clip']].append(int(r['local']))
day,name,block,kind = {},{},{},{}
for i,m in meta.items():
    s = dc[int(m['line'])]
    day[i],name[i],block[i] = m['day'],m['label'],m['component']
    assert name[i]==s['IDN']
    kind[i] = s['CodaType'],s['nClicks'],len(marks[i])
background = tuple(i for i in meta if i in clean and i not in cross and meta[i]['mixed']=='0'
                   and len(marks[i])>=4 and min(np.diff(marks[i]))>=486)


@lru_cache(None)
def bank(date,forbidden,filter_kind,drop_day,drop_label):
    # All clips sharing an earlier reference component are either mixed or
    # carry an excluded reference label. Verify disjointness again per trial.
    groups = defaultdict(list)
    for i in background:
        if day[i]<date and day[i]!=drop_day and name[i] not in forbidden and name[i]!=drop_label:
            if not filter_kind or kind[i]==filter_kind:
                groups[block[i]].append(i)
    clips = [i for g in groups.values() for i in g]
    if not groups:
        return None
    mu = np.mean([np.mean([profiles[i] for i in g],axis=0) for g in groups.values()],axis=0)
    # Independently average the individual cosines for all queries on this date.
    if not drop_day and not drop_label:
        for q in meta:
            if day[q]==date:
                check = mean(mean(float(profiles[q]@profiles[i]) for i in g) for g in groups.values())
                assert abs(float(profiles[q]@mu)-check)<=1e-12
    return mu,set(groups),{name[i] for i in clips}


def sign(x):
    return 0 if abs(x)<=1e-12 else 1 if x>0 else -1


def classification(x,y):
    i,j = sign(x),sign(y)
    return 'tie' if i*j==0 else 'favorite' if i!=j else 'correct' if i==1 else 'reverse'


def fixed(panel):
    cases = {}
    for r in data:
        if r['panel']!=panel:
            continue
        a,b = r['pair'].split()
        q,u = r['query'],r['outsider']
        d = float(r['profile_difference'])
        x,y = profiles[q]@profiles[a],profiles[q]@profiles[b]
        assert abs(d-(max(x,y)-max(profiles[u]@profiles[a],profiles[u]@profiles[b])))<=1e-12
        mode = 'different' if not int(r['same']) else ('correct' if name[a if x>y else b]==name[q] else 'wrong')
        cases[q,u,a,b] = d,None,mode
    return cases


def capacity(group):
    # One component-disjoint test per day. Collapse duplicate resource sets.
    buckets = defaultdict(set)
    for t in group:
        buckets[day[t[0]]].add(frozenset(block[i] for i in t))
    choices = sorted(buckets.values(),key=len)

    def visit(k,used):
        if k==len(choices):
            return 0
        best = 0
        for s in choices[k]:
            if used.isdisjoint(s):
                best = max(best,1+visit(k+1,used|s))
                if best==len(choices)-k:
                    return best
        return max(best,visit(k+1,used))
    return visit(0,set())


def summarize(panel,strict,cut,value,mode,group,records):
    reciprocal = panel=='reciprocal'
    g = [t for t in group if t in records]
    row = dict(panel=panel,bank='type' if strict else 'all',cut=cut,value=value,mode=mode,
               eligible=len(group),supported=len(g),days=len({day[t[0]] for t in g}),
               disjoint_days=capacity(g),min_components=min((records[t][1] for t in g),default=''),
               max_components=max((records[t][1] for t in g),default=''),
               min_names=min((records[t][2] for t in g),default=''),
               max_names=max((records[t][2] for t in g),default=''),
               outsider_seen=sum(records[t][3] for t in g))
    cells = defaultdict(lambda:defaultdict(list))
    for t in g:
        cells[day[t[0]]][t[:2] if reciprocal else t[2:]].append(records[t][0])
    for key in ('raw','adjusted','raw_favorite','adjusted_favorite','raw_reverse','adjusted_reverse','raw_tie','adjusted_tie'):
        row[key] = (mean(mean(mean(v[key] for v in group) for group in pairs.values()) for pairs in cells.values())
                    if cells and key in records[g[0]][0] else '')
    return row


summary = []
for panel in ('duration','unmixed','reciprocal'):
    cases = (fixed(panel) if panel!='reciprocal' else
             {t:(float(x['profile_difference']),float(y['profile_difference']),'all')
              for t,(x,y) in panels['duration'][0].items()})
    assert len(cases)=={'duration':7340,'unmixed':48,'reciprocal':1697}[panel]
    cuts = [('all','')]+[(k,v) for k in ('day','drop_day','drop_label')
                         for v in sorted({(name if k=='drop_label' else day)[i] for i in meta})]
    for strict in (False,True):
        for cut,value in cuts:
            dd = value if cut=='drop_day' else ''
            dl = value if cut=='drop_label' else ''
            records = {}
            groups = defaultdict(list)
            for t,(d,e,mode) in cases.items():
                q,u,*refs = t
                if cut=='day' and day[q]!=value or any(day[i]==dd or name[i]==dl for i in t):
                    continue
                groups['all'].append(t)
                if mode in ('correct','wrong'):
                    groups[mode].append(t)
                forbidden = frozenset(name[i] for i in refs)
                b = bank(day[q],forbidden,kind[refs[0]] if strict else None,dd,dl)
                if b is None:
                    continue
                mu,components,labels = b
                assert components.isdisjoint(block[i] for i in t)
                adjustment = (profiles[q]-profiles[u])@mu
                result = {}
                for key,offset in [('raw',0),('adjusted',adjustment)]:
                    if e is None:
                        result[key] = (1+sign(d-offset))/2
                    else:
                        state = classification(d-offset,e+offset)
                        result[key] = int(state=='correct')
                        for variant in ('favorite','reverse','tie'):
                            result[key+'_'+variant] = int(state==variant)
                records[t] = result,len(components),len(labels),int(name[u] in labels) if e is None else 0
            for mode in (('all',) if panel=='reciprocal' else ('all','correct','wrong')):
                summary.append(summarize(panel,strict,cut,value,mode,groups[mode],records))
write('summary',summary)
