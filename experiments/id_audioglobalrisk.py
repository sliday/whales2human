"""Frozen decisions with role-specific weights and exact quota expectations."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioglobalrisk-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


source = read(Path(sys.argv[1]),'152a24eaee7bd126fd65b6615de832b062e9738b568afbbb0164e9a3ae613f28')
meta = {r['clip']:r for r in read(Path(sys.argv[2]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
panels = defaultdict(dict)
rules = ('maximum','gap')
issue = {'hit','wrong','false_accept'}
for r in source:
    if r['mode']!='primary' or int(r['days'])<2:
        continue
    a,b = r['pair'].split()
    q = r['clip']
    mask = sorted([meta[a]['label'],meta[b]['label']])
    name = meta[q]['label']
    assert (name in mask)==(r['role']=='query')
    assert all(r[k]==r['forced'] or r[k] not in issue for k in rules)
    key = r['pair'],q
    assert key not in panels[r['panel']]
    panels[r['panel']][key] = dict(r,name=name,mask=' '.join(mask),earlier=meta[a]['day'])
broad,strict = panels['duration'],panels['unmixed']
assert len(broad)==1753 and len(strict)==34
shared = sorted(broad.keys()&strict.keys())
changes = []
for k in shared:
    x,y = broad[k],strict[k]
    assert x['forced']==y['forced'] and x['role']==y['role']
    for rule in rules:
        changes.append(dict(pair=x['pair'],clip=x['clip'],name=x['name'],mask=x['mask'],day=x['day'],
                            role=x['role'],rule=rule,broad=x[rule],unmixed=y[rule],
                            cut_change=float(y[rule+'_cut'])-float(x[rule+'_cut'])))
write('switches',changes)


def weighted(group,keys):
    if not keys:
        return [(r,1/len(group)) for r in group]
    cells = defaultdict(list)
    for r in group:
        cells[r[keys[0]]].append(r)
    return [(r,w/len(cells)) for g in cells.values() for r,w in weighted(g,keys[1:])]


def summarize(panel,cut,v,group):
    batches = defaultdict(list)
    for r in group:
        batches[r['day'],r['pair']].append(r)
    base = dict(panel=panel,cut=cut,value=v,slots=len(group),
                clips=len({r['clip'] for r in group}),masks=len({r['mask'] for r in group}),
                days=len({r['day'] for r in group}),batches=len(batches))
    for rule in rules:
        sizes = Counter()
        for g in batches.values():
            k = sum(r[rule] in issue for r in g)
            sizes['zero' if k==0 else 'full' if k==len(g) else 'partial']+=1
            for r in g:
                r['chance'] = k/len(g)
        scores = dict(**base,rule=rule,zero=sizes['zero'],full=sizes['full'],partial=sizes['partial'])
        for role,metrics in [('query',('hit','wrong')),('outsider',('false_accept',))]:
            sub = [r for r in group if r['role']==role]
            scores[role+'_slots'] = len(sub)
            scores[role+'_clips'] = len({r['clip'] for r in sub})
            for k in metrics:
                scores[k] = sum(r[rule]==k for r in sub)
                scores['random_'+k] = sum(r['chance'] for r in sub if r['forced']==k)
        assert abs(sum(scores[k]-scores['random_'+k] for k in ('hit','wrong','false_accept')))<1e-8
        totals.append(scores)
        if cut not in ('all','omit_day','omit_name','omit_clip'):
            continue
        for keys in [(),('clip',),('mask',),('name',),('day',),('clip','mask'),('mask','clip')]:
            out = dict(**base,rule=rule,weights='_'.join(keys) or 'slot')
            for role,metrics in [('query',('hit','wrong')),('outsider',('false_accept',))]:
                items = weighted([r for r in group if r['role']==role],keys)
                for k in metrics:
                    out[k] = sum(w for r,w in items if r[rule]==k) if items else ''
                    out['random_'+k] = sum(r['chance']*w for r,w in items if r['forced']==k) if items else ''
            rates.append(out)


totals,rates = [],[]
for panel,group in [('broad',list(broad.values())),('unmixed',list(strict.values())),
                    ('common_broad',[broad[k] for k in shared]),('common_unmixed',[strict[k] for k in shared]),
                    ('broad_only',[r for k,r in broad.items() if k not in strict]),
                    ('unmixed_only',[r for k,r in strict.items() if k not in broad])]:
    summarize(panel,'all','',group)
    if panel not in ('broad','unmixed'):
        continue
    for key in ('clip','name','day','mask'):
        for v in sorted({r[key] for r in group}):
            summarize(panel,key,v,[r for r in group if r[key]==v])
    for key in ('clip','name','day'):
        def fields(r):
            return [r[key]]+({'clip':[],'name':r['mask'].split(),'day':[r['earlier']]}[key])
        for v in sorted({x for r in group for x in fields(r)}):
            summarize(panel,'omit_'+key,v,[r for r in group if v not in fields(r)])
write('counts',totals)
write('rates',rates)
