"""Joint member ranking and name choice on identical trial rows."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from collections import Counter
import csv
import sys
import numpy as np



here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiopeaktrade-{key}.csv').open('w',newline='') as f:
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


rows = read(Path(sys.argv[3]),'7df22d389c1091171eb28b7517bf5237a285ea8ccda84c03dccccf647f8b5421')
metrics = ('rank','name','joint','strict_joint','rank_tie','name_tie','rank_win_name_loss','both_tie')
values = []
for j,(r,s) in enumerate(zip(rows,source,strict=True),2):
    assert int(r['line'])==j and all(r[k]==s[k] for k in ('day','earlier','pair','member','absent','rival','query','outsider','panel'))
    q,u = r['query'],r['outsider']
    a,b = sorted(r['pair'].split(),key=lambda i:meta[i]['label']!=r['member'])
    assert meta[a]['label']==meta[q]['label']==r['member'] and meta[b]['label']==r['rival']
    assert meta[u]['label']==r['absent'] not in (r['member'],r['rival'])
    assert abs(peak[a]-peak[b])==int(r['separation'])
    assert (r['band']=='close')==(abs(peak[a]-peak[b])<=4)
    r['memberday'] = r['day'],r['member']
    r['cell'] = q,u,r['earlier'],r['rival']
    r['daypair'] = r['day'],r['pair']
    scores = []
    for metric,score in [('peak',lambda i,k:-abs(peak[i]-peak[k])),
                         ('profile',lambda i,k:profile[i]@profile[k])]:
        rank = credit(max(score(q,a),score(q,b))-max(score(u,a),score(u,b)))
        name = credit(score(q,a)-score(q,b))
        assert rank==float(r[metric])
        scores.append([rank,name,rank*name,rank==name==1,rank==.5,name==.5,
                       rank==1 and name==0,rank==name==.5])
    values.append(scores)
values = np.array(values)


def weights(ix,fields):
    keys = [tuple(rows[i][k] for k in fields) for i in ix]
    scale = Counter(keys)
    for n in range(len(fields)):
        branches = Counter(k[:n] for k in {v[:n+1] for v in keys})
        for key in scale:
            scale[key] *= branches[key[:n]]
    w = np.array([1/scale[key] for key in keys])
    assert abs(sum(w)-1)<1e-10
    return w


summary = []
for panel in ('duration','unmixed'):
    idx = [j for j,r in enumerate(rows) if r['panel']==panel]
    cuts = [('all','')]
    for field,cols in [('day',['day']),('member',['member']),('drop_day',['day','earlier']),
                       ('drop_label',['member','rival','absent'])]:
        cuts.extend((field,v) for v in sorted({rows[i][k] for i in idx for k in cols}))
    for cut,v in cuts:
        sub = [i for i in idx if not v or rows[i].get(cut)==v
               or (cut=='drop_day' and v not in (rows[i]['earlier'],rows[i]['day']))
               or (cut=='drop_label' and v not in (rows[i]['member'],rows[i]['rival'],rows[i]['absent']))]
        band = {k:[i for i in sub if rows[i]['band']==k] for k in ('close','far')}
        common = {f:{rows[i][f] for i in band['close']}&{rows[i][f] for i in band['far']}
                  for f in ('memberday','cell')}
        for b,ix in band.items():
            present = defaultdict(set)
            for i in ix:
                present[rows[i]['daypair']].add(rows[i]['member'])
            for mode,fields in [('original',('day','pair')),('balanced',('day','member','query','outsider','pair')),
                                ('memberday',('day','member','query','outsider','pair')),
                                ('cell',('day','member','query','cell')),
                                ('two_members',('day','pair','member','query','outsider'))]:
                group = [i for i in ix if (mode not in common or rows[i][mode] in common[mode])
                         and (mode!='two_members' or len(present[rows[i]['daypair']])==2)]
                result = dict(panel=panel,cut=cut,value=v,band=b,mode=mode,n=len(group))
                for k in ('day','member','memberday','query','outsider','pair','daypair','cell'):
                    result[k] = len({rows[i][k] for i in group})
                w = weights(group,fields) if group else None
                for m,method in enumerate(('peak','profile')):
                    item = dict(result,method=method)
                    for h,k in enumerate(metrics):
                        item[k] = w@values[group,m,h] if group else ''
                        item[k+'_total'] = values[group,m,h].sum()
                    summary.append(item)
write('summary',summary)

# Independent check using the midpoint in samples and squared profile distances.
for j,r in enumerate(rows):
    a,b = sorted(r['pair'].split(),key=lambda i:meta[i]['label']!=r['member'])
    q = r['query']
    midpoint = (peak[a]+peak[b])/2
    assert values[j,0,1]==credit((peak[a]-peak[b])*(peak[q]-midpoint))
    d = (np.sum((profile[q]-profile[b])**2)-np.sum((profile[q]-profile[a])**2))/2
    assert values[j,1,1]==credit(d)
