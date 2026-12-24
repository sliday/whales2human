"""Frozen seven-mark proposals, tested against two separate spectral partitions."""
import csv
from collections import defaultdict
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent
root, tables = map(Path, sys.argv[1:])
manifest = {}
for key in ['inputs', 'paired-opening', 'may-audio', 'wearer-physics-archives']:
    for line in (here / (key+'.sha256')).read_text().splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path, expected):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(path)
    return path


def read(name, digest):
    with checked(tables / name, digest).open() as f:
        return list(csv.DictReader(f))


def corpora():
    rows = read('2173-id-partitionrisk-decisions.csv', 'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    groups = defaultdict(list)
    for r in rows:
        groups[r['panel'],r['stem']].append(r)
    for (panel,stem), group in groups.items():
        remote = panel == 'Remote'
        def find(ext):
            rel, = [k for k in manifest if k.lower() == f'{panel}/{stem}.{ext}'.lower()]
            return checked(root / rel, manifest[rel])
        x, fs = sf.read(find('wav' if remote else 'flac'), always_2d=True)
        assert fs == (96000 if remote else 60000)
        sheet = xlrd.open_workbook(str(find('xls'))).sheet_by_index(0)
        labels = {}
        for i in range(0 if remote else 1,sheet.nrows):
            mark = tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:]
                         if isinstance(v,(int,float)))
            labels.setdefault(mark,i)
        allmarks = sorted((t,i) for mark,i in labels.items() for t in mark)
        isolated = [(t,i) for j,(t,i) in enumerate(allmarks)
                    if (not j or t-allmarks[j-1][0]>fs//100)
                    and (j+1==len(allmarks) or allmarks[j+1][0]-t>fs//100)]
        for r in group:
            j = int(r['start'])
            t,y = map(np.array,zip(*isolated[j:j+7]))
            assert t[-1]-t[0]==int(r['span_samples']) and len(set(y))==int(r['tracks'])
            yield panel,stem,r['block'],j,r,x[t[:,None]+np.arange(-fs//500,fs//125),0],y


def mono():
    off = {r['clip']:int(r['offset']) for r in read('2171-id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')}
    support = {r['component']:r for r in read('2173-id-riskmono-support.csv','af0f5a75687033bbe81b794e35ab164e4caa845094f31188aced256eb4e00863')}
    for r in read('2173-id-riskmono-decisions.csv','63906f6fda8dba25186f5ffede66919f9240d930907f525323495d9e66074c51'):
        s = support[r['component']]
        y = np.array(s['clips'].split())
        cuts = []
        for clip,t in zip(y,s['times'].split()):
            name = 'S07/'+clip+'.wav'
            x,fs = sf.read(checked(root/name,manifest[name]),start=int(t)-off[clip]-88,frames=441)
            assert fs==44100 and x.shape==(441,)
            cuts.append(x)
        assert len(set(y))==int(r['rows'])
        yield 'S07',r['component'],r['day'],0,r,np.array(cuts),y


groups = np.array([(1,)+bits for bits in product([0,1],repeat=6) if not all(bits)])
contrast = groups-groups.mean(axis=1,keepdims=True)
contrast /= np.linalg.norm(contrast,axis=1,keepdims=True)


def best(v, standardize=True):
    if standardize:
        size = np.linalg.norm(v,axis=1,keepdims=True)
        if not size.min():
            return '',0.
        v = v/size
    gain = ((contrast@v)**2).sum(axis=1)
    pick = np.flatnonzero(gain>=gain.max()-1e-10)
    mask = ''.join(map(str,groups[pick[0]])) if len(pick)==1 else ''
    return mask,gain.max()/((v-v.mean(axis=0))**2).sum()


def row(panel,file,day,j,r,x,y):
    assert x.shape[0]==7 and abs(x).max()<.999
    x = x-x.mean(axis=1,keepdims=True)
    spec = abs(np.fft.rfft(x*np.hanning(x.shape[1]),axis=1))[:,30:201]
    full,score = best(spec)
    level,lscore = best(np.log(x.std(axis=1,keepdims=True)),False)
    k = len(set(y))
    hit = int(k==2 and full==''.join(map(str,(y==y[0]).astype(int))))
    assert full and abs(score-float(r['spectrum']))<1e-9 and abs(lscore-float(r['level']))<1e-9
    assert (full==level)==float(r['agree'])
    assert hit==float(r['rows_spectrum' if panel=='S07' else 'credit'])
    lo,hi = [best(v-v.mean(axis=1,keepdims=True))[0] for v in [spec[:,:85],spec[:,86:]]]
    for model in (['S04','Remote'] if panel=='S07' else ['full']):
        yield dict(panel=panel,model=model,file=file,day=day,start=j,tracks=k,hit=hit,
                   full=full,low=lo,high=hi,levelmask=level,agree=int(full==level),
                   keep=int(full==lo==hi),level=r['level'],confidence=r[model],
                   issued=int(r[model+'_issue' if panel=='S07' else 'issued']))


def rank(rows,key,by):
    buckets = defaultdict(list)
    for i,r in enumerate(rows):
        buckets[tuple(r[b] for b in by)].append(i)
    p = np.zeros(len(rows))
    for ids in buckets.values():
        n = sum(rows[i]['keep'] for i in ids)
        if n:
            q = np.array([float(rows[i][key]) for i in ids])
            t = sorted(q)[-n]
            p[ids] = (q>t)+(q==t)*((n-(q>t).sum())/(q==t).sum())
    return p


def metrics(rows,w):
    k = np.array([r['tracks'] for r in rows])
    h = np.array([r['hit'] for r in rows])
    return np.array([w.sum(),w@(k==1),w@h,(1-w)@(k==2),w@((k==2)-h),w@(k>2)])


def compare(rows):
    keep = np.array([r['keep'] for r in rows])
    res = {'bands':metrics(rows,keep)}
    field = 'day' if rows[0]['panel']=='S07' else 'file'
    for key in ['confidence','level']:
        for by in [(),('day',),(field,),('agree',),(field,'agree')]:
            m = metrics(rows,rank(rows,key,by))
            assert abs(m[0]-keep.sum())<1e-9
            res['_'.join((key,*by))] = m
    return res


def write(name,rows):
    with (here/f'id-bandagreement-{name}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


data = [item for stream in (corpora(),mono()) for args in stream for item in row(*args)]
write('decisions',data)
output = []
for panel,model in sorted({(r['panel'],r['model']) for r in data}):
    base = [r for r in data if (r['panel'],r['model'])==(panel,model)]
    for mode in ['primary','veto']:
        rows = [r for r in base if mode=='primary' or r['issued']]
        print(panel,model,mode,len(rows),'groups retained',len({r['day'] for r in rows if r['keep']}))
        subsets = [('all','',rows)]
        for attr in ['day','file']:
            for value in sorted({r[attr] for r in rows}):
                subsets.append((attr,value,[r for r in rows if r[attr]==value]))
                subsets.append(('drop_'+attr,value,[r for r in rows if r[attr]!=value]))
        for what,value,subset in subsets:
            if not subset:
                continue
            for key,vals in compare(subset).items():
                if what=='all' and key in ['bands','confidence','confidence_agree','level','confidence_day','confidence_file']:
                    print(key,*vals.round(3))
                output.append(dict(panel=panel,model=model,mode=mode,scope=what,value=value,
                    n=len(subset),method=key,**dict(zip(['issued','false_one','exact','miss','wrong_two','three_plus'],vals.round(8)))))
write('comparisons',output)
