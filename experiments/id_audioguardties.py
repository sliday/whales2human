"""Clip-consistent oracle bounds for tied anchor sets."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np


here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioguardties-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from collections import Counter
from itertools import product
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'

lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def measure(x,times):
    if not times:
        return None
    curves = []
    for t in times:
        if t<88 or t+353>len(x):
            return None
        v = x[t-88:t+353]
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        if not ac[0]:
            return None
        curves.append(abs(ac[lags])/ac[0])
    curve = np.mean(curves,axis=0)
    profile = np.maximum.reduceat(curve,bins)
    if not np.linalg.norm(profile):
        return None
    return lags[curve.argmax()],profile/np.linalg.norm(profile),profile




def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','markambiguity','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(Path(sys.argv[1])/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
old = {(r['panel'],r['clip'],r['pair']):r for r in study('audioguardreject','trials',
       '117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44')
       if r['arm']=='both'}
ref = {r['clip']:int(float(r['x39'])) for r in read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
sets = study('markambiguity','sets','b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
base = {}
options = defaultdict(list)
for i in sorted(meta):
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    for s in sets:
        if s['clip']!=i:
            continue
        times = list(map(int,s['samples'].split('|')))
        value = int(measure(x,times)[0])
        assert value==int(s['lag'])
        options[i].append(value)
        if int(s['chosen']):
            assert value==ref[i] and i not in base
            assert times==[int(t['local']) for t in anchors if t['clip']==i]
            base[i] = value
assert len(base)==231 and len(sets)==sum(map(len,options.values()))
domain = {i:sorted(set(v)) for i,v in options.items()}
targets = set('237 238 239 240 256 257'.split())
name = {i:r['label'] for i,r in meta.items()}
available = [r for r in slots if int(r['available'])]
roles = defaultdict(Counter)
items,details = [],[]
outcomes = ['hit','wrong','false','error','hold','issue']
for r in available:
    q = r['clip']
    a,b = r['pair'].split()
    ids = q,a,b
    assert len(set(ids))==3 and name[a]!=name[b]
    align = r['panel']=='duration' and q in targets and r['earlier']=='2005-02-01' and {name[a],name[b]}=={'5130','5560'}
    cut = float(r['peak_cut'])
    def offer(x,y,z):
        l,h = abs(x-y),abs(x-z)
        return '-' if l==h or -min(l,h)<cut else name[a if l<h else b]

    def outcome(w):
        return 'hold' if w=='-' else 'hit' if w==name[q] else 'wrong' if name[q] in (name[a],name[b]) else 'false'

    selected = offer(*(base[i] for i in ids))
    assert selected==(old[r['panel'],q,r['pair']]['marked_offer'] or '-')
    all_votes = [offer(*v) for v in product(*(options[i] for i in ids))]
    votes = set(all_votes)
    variables = tuple(sorted(i for i in ids if len(domain[i])>1))
    lut = np.empty(tuple(len(domain[i]) for i in variables),dtype='<U4')
    for idx in np.ndindex(lut.shape):
        choice = {i:domain[i][k] for i,k in zip(variables,idx)}
        lut[idx] = offer(*(choice.get(i,base[i]) for i in ids))
    assert set(lut.flat)==votes
    for axis in reversed(range(len(variables))):
        if (lut==np.take(lut,[0],axis=axis)).all():
            lut = np.asarray(np.take(lut,0,axis=axis))
            variables = variables[:axis]+variables[axis+1:]
    labels = set(map(outcome,votes))
    masks = {k:np.isin(lut,[w for w in votes if outcome(w)==k]) for k in ('hit','wrong','false','hold')}
    masks.update(error=masks['wrong']|masks['false'],issue=~masks['hold'])
    info = dict(panel=r['panel'],align=int(align),day=r['day'],earlier=r['earlier'],query=q,pair=r['pair'],
                role=r['role'],selected=selected,offers=' '.join(sorted(votes)),outcomes=' '.join(sorted(labels)),
                products=len(all_votes),sensitive=' '.join(variables),stable=int(len(votes)==1))
    details.append(info)
    items.append((info,variables,masks,outcome(selected)))
    for i in ids:
        c = roles[r['panel'],i,'query' if i==q else 'reference']
        c['slots']+=1
        c['sensitive']+=int(i in variables)
write('slots',details)
write('clips',[dict(panel=p,clip=i,day=meta[i]['day'],role=t,sets=len(options[i]),baseline=base[i],
                     lags=' '.join(map(str,domain[i])),**c) for (p,i,t),c in sorted(roles.items())])


def bounds(group):
    # Sum per-slot indicators and eliminate one shared clip at a time.
    # Last axes are objectives and independent min/max directions.
    factors = []
    for _,variables,masks,_ in group:
        values = np.stack([masks[k] for k in outcomes],axis=-1).astype(int)
        factors.append((variables,np.stack([values,values],axis=-1)))
    remaining = set(i for vs,_ in factors for i in vs)
    while remaining:
        neighbors = {i:sorted({j for vs,_ in factors if i in vs for j in vs}) for i in remaining}
        i = min(remaining,key=lambda k:(len(neighbors[k]),k))
        joined = neighbors[i]
        total = sum(v.reshape(tuple(len(domain[j]) if j in vs else 1 for j in joined)+(len(outcomes),2))
                    for vs,v in factors if i in vs)
        axis = joined.index(i)
        joined.remove(i)
        reduced = np.stack([total[...,0].min(axis),total[...,1].max(axis)],axis=-1)
        factors = [(vs,v) for vs,v in factors if i not in vs]+[(tuple(joined),reduced)]
        remaining.remove(i)
    return sum(v for _,v in factors)


summary = []
for panel in ('duration','unmixed','align'):
    sub = [v for v in items if v[0]['align']] if panel=='align' else [v for v in items if v[0]['panel']==panel]
    assert len(sub)==dict(duration=1753,unmixed=34,align=348)[panel]
    groups = [('all','all',sub)]
    for k in ('day','earlier','query'):
        groups.extend((k,j,[v for v in sub if v[0][k]==j]) for j in sorted({v[0][k] for v in sub}))
    for key,j,group in groups:
        limits = bounds(group)
        row = dict(panel=panel,split=key,value=j,slots=len(group),queries=len({v[0]['query'] for v in group}),
                   sensitive_clips=len({i for _,vs,_,_ in group for i in vs}),
                   stable_issues=sum(r['stable'] and r['selected']!='-' for r,_,_,_ in group),
                   stable_holds=sum(r['stable'] and r['selected']=='-' for r,_,_,_ in group))
        for k,(lo,hi) in zip(outcomes,limits):
            baseline = sum(z in ('wrong','false') if k=='error' else z!='hold' if k=='issue' else z==k
                           for _,_,_,z in group)
            mandatory = sum(bool(m[k].all()) for _,_,m,_ in group)
            possible = sum(bool(m[k].any()) for _,_,m,_ in group)
            assert mandatory<=lo<=baseline<=hi<=possible
            row.update({k+'_'+col:v for col,v in zip(('base','mandatory','possible','min','max'),
                                                      (baseline,mandatory,possible,lo,hi))})
        summary.append(row)
write('summary',summary)

# Independent check of pooled extrema by direct replay with shared choices.
checks = []
for panel in ('duration','unmixed','align'):
    sub = [v for v in items if v[0]['align']] if panel=='align' else [v for v in items if v[0]['panel']==panel]
    indices = sorted({i for _,vs,_,_ in sub for i in vs})
    cuts = {(r['clip'],r['pair']):float(r['peak_cut']) for r in available
            if r['panel']==('duration' if panel=='align' else panel)}
    totals = []
    for assignment in product(*(domain[i] for i in indices)):
        z = dict(base,**dict(zip(indices,assignment)))
        count = Counter()
        for r,_,_,_ in sub:
            q = r['query']
            a,b = r['pair'].split()
            x,y = abs(z[q]-z[a]),abs(z[q]-z[b])
            if x==y or min(x,y)>-cuts[q,r['pair']]:
                count['hold']+=1
                continue
            count['issue']+=1
            if name[a if x<y else b]==name[q]:
                count['hit']+=1
            else:
                count['error']+=1
                count['wrong' if name[q] in (name[a],name[b]) else 'false']+=1
        totals.append([count[k] for k in outcomes])
        checks.append(dict(panel=panel,assignment=' '.join(f'{i}={z[i]}' for i in indices),
                           **{k:count[k] for k in outcomes}))
    assert np.array_equal(bounds(sub),np.array([np.min(totals,axis=0),np.max(totals,axis=0)]).T)
write('checks',checks)
