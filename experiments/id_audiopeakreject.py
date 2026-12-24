"""Fixed peak-only member ranking and disjoint disagreement capacity."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csc_matrix

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiopeakreject-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


source = read(Path(sys.argv[1]),'364a5be522e3604c03deed855a5b71ed32ae0c0e372899bd196788ebff5701f7')
meta = {r['clip']:r for r in read(Path(sys.argv[2]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
peak,profile = {},{}
for r in features:
    i = r['clip']
    x = np.array([float(r[f'x{j}']) for j in range(9,39)])
    profile[i] = x/np.linalg.norm(x)
    peak[i] = int(float(r['x39']))
    assert peak[i]*10000//44100-20==x.argmax()


def credit(d):
    return .5 if abs(d)<=1e-12 else int(d>0)


def scores(i,a,b):
    ca,cb = profile[i]@profile[a],profile[i]@profile[b]
    return -min(abs(peak[i]-peak[a]),abs(peak[i]-peak[b])),max(ca,cb),abs(ca-cb)


rows,components = [],{}
for line,r in enumerate(source,2):
    a,b = r['pair'].split()
    q,u = r['query'],r['outsider']
    components[line] = frozenset(meta[i]['component'] for i in (a,b,q,u))
    assert len(components[line])==4
    x,y = scores(q,a,b),scores(u,a,b)
    diff = abs(peak[a]-peak[b])
    rec = dict(line=line,panel=r['panel'],day=r['day'],earlier=r['earlier'],pair=r['pair'],
               member=r['member'],absent=r['absent'],rival=r['rival'],query=q,outsider=u,
               separation=diff,band='close' if diff<=4 else 'far')
    for j,k in enumerate(('peak','profile','gap')):
        rec[k] = credit(x[j]-y[j])
        if j:
            assert rec[k]==float(r[k]) and abs(x[j]-y[j]-float(r[k+'_difference']))<=1e-12
    rows.append(rec)
write('trials',rows)


def capacity(pool):
    choices = {components[r['line']]:r['line'] for r in pool}
    if not choices:
        return []
    ids = {v:i for i,v in enumerate(sorted(set.union(set(),*choices)))}
    coords = [(ids[v],j) for j,t in enumerate(choices) for v in t]
    mat = csc_matrix((np.ones(len(coords)),tuple(zip(*coords))),shape=(len(ids),len(choices)))
    fit = milp(-np.ones(len(choices)),integrality=1,bounds=Bounds(0,1),
               constraints=LinearConstraint(mat,0,1),options={'mip_rel_gap':0})
    assert fit.success and fit.mip_gap<1e-10
    selected = [k for k,z in zip(choices.values(),fit.x) if z>.5]
    assert len(set.union(set(),*(components[i] for i in selected)))==4*len(selected)==4*round(-fit.fun)
    return selected


def balanced(group,k):
    cells = defaultdict(lambda:defaultdict(list))
    for r in group:
        cells[r['day']][r['pair']].append(r[k])
    return mean(mean(mean(v) for v in m.values()) for m in cells.values()) if group else ''


summary,pack = [],[]
for panel in ('duration','unmixed'):
    candidates = [r for r in rows if r['panel']==panel]
    assert len(candidates)==(7340 if panel=='duration' else 48)
    cuts = [('all','')]+[('day',d) for d in sorted({r['day'] for r in candidates})]
    for cut,keys in [('drop_date',('day','earlier')),('drop_name',('member','absent','rival'))]:
        cuts.extend((cut,v) for v in sorted({r[k] for r in candidates for k in keys}))
    for band in ('all','close','far'):
        pool = [r for r in candidates if band=='all' or r['band']==band]
        for cut,value in cuts:
            sub = [r for r in pool if cut=='all' or (cut=='day' and r['day']==value)
                   or (cut=='drop_date' and value not in (r['day'],r['earlier']))
                   or (cut=='drop_name' and value not in (r['member'],r['absent'],r['rival']))]
            rec = dict(panel=panel,band=band,cut=cut,value=value,n=len(sub),
                       pairs=len({r['pair'] for r in sub}),days=len({r['day'] for r in sub}),
                       members=len({r['query'] for r in sub}),outsiders=len({r['outsider'] for r in sub}))
            for k in ('peak','profile','gap'):
                rec[k] = balanced(sub,k)
                rec[k+'_ties'] = sum(r[k]==.5 for r in sub)
            summary.append(rec)
        for k in ('profile','gap'):
            for status,fn in [('all',lambda x,y:True),('unequal',lambda x,y:x!=y),
                              ('opposed',lambda x,y:abs(x-y)==1),('peak_only',lambda x,y:x-y==1),
                              ('control_only',lambda x,y:y-x==1)]:
                if status=='all' and k=='gap':
                    continue
                sub = [r for r in pool if fn(r['peak'],r[k])]
                selected = capacity(sub)
                pack.append(dict(panel=panel,band=band,against=k if status!='all' else '',
                                 status=status,n=len(sub),maximum=len(selected),
                                 lines=' '.join(map(str,selected))))
write('summary',summary)
write('capacity',pack)
