"""Compare exact and matched other-window masking without losing clips."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

import numpy as np

here = Path(__file__).resolve().parent
with TemporaryDirectory() as tmp:
    for name,pin in [('id_pcmfolds.py','8860e3c23cb1c4e27efb2c02c6322a29873b98f4f824c94e94be075aa7ecd552'),
                     ('id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'),
                     ('id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')]:
        src = here if name.startswith('id-pooledlag') else Path(sys.argv[1])
        raw = (src/name).read_bytes()
        assert sha256(raw).hexdigest()==pin
        (Path(tmp)/name).write_bytes(raw)
    with redirect_stdout(io.StringIO()):
        g = runpy.run_path(str(Path(tmp)/'id_pcmfolds.py'))

y,day,block,folds,clip = (g[k] for k in ('y','day','block','folds','clip'))
x = g['x']
original = x.copy()
pos = {c:j for j,c in enumerate(clip)}
shared,other,total = {},{},{}
table = here/'id-markmask-features.csv'
assert sha256(table.read_bytes()).hexdigest()=='c33f7f250edb79ef6577a8b62515ec84301deeddb32350dcbda63d9248546148'
with table.open() as f:
    for r in csv.DictReader(f):
        i = int(r['clip'])
        total[i] = int(r['total'])
        key = tuple(map(int,r['drop'].split('+')))
        v = [float(r[f'x{j}']) for j in range(9,40)]
        if r['kind']=='shared':
            shared[i] = (key,v)
        else:
            other.setdefault(i,{})[key] = v
assert len(shared)==30 and set(shared)-set(other)=={117,147}


def masks():
    yield 'base',{}
    yield 'exact',{i:v for i,(k,v) in shared.items()}
    yield 'two',{i:v for i,(k,v) in shared.items() if i not in other}
    yield 'rest',{i:v for i,(k,v) in shared.items() if i in other}
    rng = np.random.default_rng(2144)
    for j in range(99):
        alt = {}
        for i,(k,v) in sorted(shared.items()):
            if i in other:
                free = [u for u in range(1,total[i]+1) if u not in k]
                key = tuple(sorted(rng.choice(free,size=len(k),replace=False)))
                v = other[i][key]
            alt[i] = v
        yield f'random{j:02}',alt


def layouts():
    for d,q in folds.items():
        for omit in [(a,) for a in sorted(set(y[q]))]+[('5560','5561')]:
            absent = np.isin(y,omit)
            yield ('one' if len(omit)==1 else 'pair'),d,'+'.join(omit),q,(day!=d)&~absent,absent
    for d in sorted(set(day)):
        train = day<d
        if len(set(day[train]))<2:
            continue
        yield 'forward',d,'none',np.flatnonzero(day==d),train,~np.isin(y,y[train])


def evaluate(changes):
    x[:] = original
    for i,v in changes.items():
        x[pos[i],9:] = v
    assert np.array_equal(x[:,:9],original[:,:9])
    records = []
    for kind,d,omit,q,train,absent in layouts():
        if kind=='forward':
            assert max(day[train])<d
        pred = g['predict'](train,q,kind!='forward')
        for i,name in zip(q,pred):
            records.append(dict(kind=kind,date=d,omit=omit,clip=clip[i],block=block[i],
                                label=y[i],missing=int(absent[i]),issued=name))
    return records


def metrics(rows,forward):
    m = [r for r in rows if r['missing']]
    k = [r for r in rows if not r['missing']]
    key = 'clip' if forward else 'block'
    cm,ck = Counter(r[key] for r in m),Counter(r[key] for r in k)
    false = [r for r in m if r['issued']]
    hit = [r for r in k if r['issued']==r['label']]
    wrong = [r for r in k if r['issued'] and r['issued']!=r['label']]
    f = sum(1/cm[r[key]] for r in false)
    h = sum(1/ck[r[key]] for r in hit)
    w = sum(1/ck[r[key]] for r in wrong)
    rate = [a/b if b else np.nan for a,b in ((f,len(cm)),(h,len(ck)),(h,h+w))]
    return np.round([len(m),len(k),len(false),len(hit),len(wrong),*rate],12)


decisions = []
scores = {}
for name,changes in masks():
    rows = evaluate(changes)
    if not name.startswith('random'):
        decisions.extend(dict(mask=name,**r) for r in rows)
    for kind in ('one','pair','forward'):
        sub = [r for r in rows if r['kind']==kind]
        forward = kind=='forward'
        dates = sorted({r['date'] for r in sub})
        for d in ['total',*dates]:
            take = [r for r in sub if d=='total' or ((r['date']==d)==forward)]
            scores.setdefault((kind,d),[]).append(metrics(take,forward))

with (here/'id-markmask-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f,fieldnames=list(decisions[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(decisions)
with (here/'id-markmask-scores.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['design','date_or_omission','mask','missing','known','false','hits','wrong',
                  'false_rate','coverage','precision'])
    for (kind,d),a in scores.items():
        for (name,_),v in zip(masks(),a):
            out.writerow([kind,d,name,*v])
print('design total or omission (forward individual date), raw missing known false hits wrong, rates false coverage precision')
for (kind,d),a in scores.items():
    print(kind,d)
    for label,v in zip(('base','exact','two','rest'),a[:4]):
        print(label,np.round(v,5))
    controls = np.array(a[4:])
    print('median raw',np.median(controls[:,:5],axis=0))
    if d=='total':
        for q in (.025,.5,.975):
            print(q,np.round(np.nanquantile(controls[:,5:],q,axis=0),5))
        print('controls at least as good',sum((controls[:,5]<=a[1][5])&(controls[:,6]>=a[1][6])))
