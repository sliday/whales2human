"""Measure common context with no padding or crop-position features."""
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm

inputs = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


def write(key,rows):
    with (here/f'id-audioguardcontext-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
clock = {r['clip']:(r['component'],int(r['offset'])) for r in anchors}
paths = {str(i):inputs/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
inventory = study('audioguardduplicate','inventory','91099cbd1afcb12cd380d5a5c6fbf3c78f257f27acdd43d469062cad4267334b')
classes = study('audioguardceiling','classes','0bd87c3d25b70bb00c992ce0be05abbaef30ea708c1e1101fa6c0387805d2c2e')
pairs = [r for r in classes if r['method']=='joint' and r['mode']=='ordered' and r['batch']=='common']
assert len(pairs)==13
times = {(r['clip'],r['method']):list(map(int,r['samples'].split())) for r in inventory}


def scan(x,y):
    n = min(len(x),len(y))
    at = np.flatnonzero(x[:n]!=y[:n])
    return (int(at[0])+1 if len(at) else None,n+1,
            'both' if len(x)==len(y) else 'a' if len(x)<len(y) else 'b')


def union_length(t,r):
    return 441+2*r+sum(min(j-i,441+2*r) for i,j in zip(t,t[1:]))


def examine(x,y,a,b,hull):
    stop = hull+353
    assert np.array_equal(x[a-88:a+stop],y[b-88:b+stop])
    lm,le,lc = scan(x[:a-88][::-1],y[:b-88][::-1])
    rm,re,rc = scan(x[a+stop:],y[b+stop:])
    bound = min(le,re)
    first = min((m for m in (lm,rm) if m),default=None)
    return dict(left_mismatch=lm,right_mismatch=rm,left_edge=le,right_edge=re,
                first_left_end=lc,first_right_end=rc,symmetric_edge=bound,
                symmetric_mismatch=first if first and first<bound else None,
                safe_radius=min(bound,first or bound)-1)


rows,windows = [],[]
for r in pairs:
    a,b = r['clips'].split()
    assert r['errors']=='1' and clock[a][0]==clock[b][0]
    x,y = [read_pcm(str(paths[i]))[0][:,0] for i in (a,b)]
    for method in ('height','guard','joint'):
        methods = ['height','guard'] if method=='joint' else [method]
        ca,cb = [[t for m in methods for t in times[i,m]] for i in (a,b)]
        assert len(ca)==len(cb)==5*len(methods)
        assert np.array_equal(np.diff(ca),np.diff(cb))
        u,v = min(ca),min(cb)
        assert u+clock[a][1]==v+clock[b][1]
        ta,tb = sorted(set(ca)),sorted(set(cb))
        assert np.array_equal(np.diff(ta),np.diff(tb))
        span = ta[-1]-u
        assert np.array_equal(x[u:u+span+1],y[v:v+span+1])
        base = dict(a=a,b=b,day=r['dates'],method=method)
        per_cut = []
        for j,(p,q) in enumerate(zip(ca,cb)):
            assert p-u==q-v
            detail = examine(x,y,p,q,0)
            per_cut.append(detail)
            windows.append(dict(**base,order=j+1,relative=p-u,**detail))
        hull = examine(x,y,u,v,span)
        for k in ('safe_radius','left_edge','right_edge','symmetric_edge'):
            assert min(z[k] for z in per_cut)==hull[k]
        radius = hull['safe_radius']
        covered = union_length(ta,0)
        expanded = union_length(ta,radius)
        assert expanded<=span+441+2*radius
        rows.append(dict(**base,centers=len(ta),gaps=' '.join(map(str,np.diff(ta))),
                         safe_ms=round(radius/44.1,3),span=span,hull=span+441,unique_cuts=covered,extra_hull=span+441-covered,
                         expanded=expanded,extra_expanded=expanded-covered,
                         duplicate_samples=len(ca)*(441+2*radius)-expanded,**hull))
write('windows',windows)
write('pairs',rows)
summary = []
for m in ('height','guard','joint'):
    for day in ['all',*sorted({r['day'] for r in rows})]:
        group = [r for r in rows if r['method']==m and day in ('all',r['day'])]
        summary.append(dict(method=m,day=day,pairs=len(group),
                            left_diff=sum(bool(r['left_mismatch']) for r in group),
                            right_diff=sum(bool(r['right_mismatch']) for r in group),
                            sym_diff=sum(bool(r['symmetric_mismatch']) for r in group),
                            min_safe=min(r['safe_radius'] for r in group),
                            max_safe=max(r['safe_radius'] for r in group),
                            min_left=min(r['left_edge'] for r in group),
                            min_right=min(r['right_edge'] for r in group),
                            first_boundary_one_file=sum(all(r['first_'+k+'_end']!='both' for k in ('left','right')
                                if r[k+'_edge']==r['symmetric_edge']) for r in group)))
write('summary',summary)
