"""Non-circular profile alignment with exact matched-width random shifts."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiospecific-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


source = read(Path(sys.argv[1]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = read(Path(sys.argv[2]),'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
meta = {r['clip']:r for r in read(Path(sys.argv[3]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
clean = {r['clip'] for r in screen if r['keep']=='1'}
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}
unmixed = {i for i in meta if meta[i]['mixed']=='0'}-cross
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
x,lag,p = {},{},{}
for r in features:
    i = r['clip']
    x[i] = np.array([float(r[f'x{j}']) for j in range(9,39)])
    lag[i] = int(float(r['x39']))
    p[i] = int(x[i].argmax())
    assert p[i]==lag[i]*10000//44100-20


def credit(delta):
    return .5 if abs(delta)<=1e-12 else int(delta>0)


def unit(v):
    norms = np.linalg.norm(v,axis=-1,keepdims=True)
    assert np.all(norms>0)
    return v/norms


def windows(i,length,remove):
    arr = np.lib.stride_tricks.sliding_window_view(x[i],length)
    return unit(arr if remove is None else np.delete(arr,remove,axis=1))


rows = []
for line,r in enumerate(source,2):
    q,a,b = ids = (r['query'],r['same'],r['rival'])
    full = credit(unit(x[q])@(unit(x[a])-unit(x[b])))
    assert full==float(r['profile'])
    if not set(ids)<=clean:
        continue
    peaks = [p[i] for i in ids]
    m = min(peaks)
    length = 30-max(peaks)+m
    out = dict(line=line,query=q,same=a,rival=b,day=r['day'],earlier=r['earlier'],
               name=r['name'],other=r['other'],unmixed=int(set(ids)<=unmixed),length=length,
               full=full,native=credit(abs(lag[q]-lag[b])-abs(lag[q]-lag[a])),
               bin_peak=credit(abs(p[q]-p[b])-abs(p[q]-p[a])))
    for suffix,drop in [('',None),('_deleted',m)]:
        keys = ['aligned'+suffix,'fixed'+suffix,'random'+suffix]
        if length<3:
            out.update(dict.fromkeys(keys,''))
            continue
        j = p[q]-m
        query = windows(q,length,drop)[j]
        ca,cb = (windows(i,length,drop)@query for i in (a,b))
        delta = ca[:,None]-cb[None,:]
        out[keys[0]] = credit(delta[p[a]-m,p[b]-m])
        out[keys[1]] = credit(delta[j,j])
        out[keys[2]] = (np.sum(delta>1e-12)+.5*np.sum(abs(delta)<=1e-12))/delta.size
    rows.append(out)
assert len(rows)==2656 and sum(r['unmixed'] for r in rows)==109
write('triples',rows)
metrics = list(rows[0])[10:]


def avg(group,keys=('day','name','query',('earlier','other'))):
    if not keys:
        return np.mean([[r[k] for k in metrics] for r in group],axis=0)
    cells = defaultdict(list)
    for r in group:
        v = keys[0]
        cells[r[v] if isinstance(v,str) else tuple(r[k] for k in v)].append(r)
    return np.mean([avg(g,keys[1:]) for g in cells.values()],axis=0)


summary,widths = [],[]
for panel in ('all','unmixed'):
    candidates = [r for r in rows if panel=='all' or r['unmixed']]
    for length,n in sorted(Counter(r['length'] for r in candidates).items()):
        widths.append(dict(panel=panel,length=length,triples=n,starts=31-length))
    eligible = [r for r in candidates if r['length']>=3]
    cuts = [('all',''),('native_tie',''),('bin_tie','')]
    for fields,tag in [(('day','earlier'),'date'),(('name','other'),'label')]:
        cuts.extend((tag,v) for v in sorted({r[k] for r in eligible for k in fields}))
    for cut,v in cuts:
        sub = [r for r in eligible if cut=='all' or (cut=='native_tie' and r['native']==.5)
               or (cut=='bin_tie' and r['bin_peak']==.5)
               or (cut=='date' and v not in (r['day'],r['earlier']))
               or (cut=='label' and v not in (r['name'],r['other']))]
        rec = dict(panel=panel,cut=cut,value=v,n=len(sub),queries=len({r['query'] for r in sub}),
                   days=len({r['day'] for r in sub}),names=len({r['name'] for r in sub}))
        rec.update(dict(zip(metrics,avg(sub))) if sub else dict.fromkeys(metrics,''))
        summary.append(rec)
write('widths',widths)
write('summary',summary)

# Independent scalar enumeration at each observed width, including endpoint cases.
for width in sorted({r['length'] for r in rows}):
    r = next(v for v in rows if v['length']==width)
    q,a,b = (r[k] for k in ('query','same','rival'))
    j = min(p[i] for i in (q,a,b))
    for suffix in ('','_deleted'):
        offsets = [k for k in range(width) if not suffix or k!=j]
        def vec(i,start):
            return unit(x[i][[start+k for k in offsets]])
        ref = vec(q,p[q]-j)
        scores = [credit(ref@vec(a,u)-ref@vec(b,v)) for u in range(31-width) for v in range(31-width)]
        assert abs(sum(scores)/len(scores)-r['random'+suffix])<1e-12
