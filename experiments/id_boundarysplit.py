"""Single mark sensitivity of frozen seven-mark proposals."""
import csv
from collections import defaultdict
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd
from scipy.special import expit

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
            yield panel,stem,r['block'],j,r,x[t[:,None]+np.arange(-fs//400,fs*17//2000),0],y,t


def mono():
    off = {r['clip']:int(r['offset']) for r in read('2171-id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')}
    support = {r['component']:r for r in read('2173-id-riskmono-support.csv','af0f5a75687033bbe81b794e35ab164e4caa845094f31188aced256eb4e00863')}
    for r in read('2173-id-riskmono-decisions.csv','63906f6fda8dba25186f5ffede66919f9240d930907f525323495d9e66074c51'):
        s = support[r['component']]
        y = np.array(s['clips'].split())
        cuts = []
        for clip,t in zip(y,s['times'].split()):
            name = 'S07/'+clip+'.wav'
            x,fs = sf.read(checked(root/name,manifest[name]),start=int(t)-off[clip]-110,frames=485)
            assert fs==44100 and x.shape==(485,)
            cuts.append(x)
        assert len(set(y))==int(r['rows'])
        yield 'S07',r['component'],r['day'],0,r,np.array(cuts),y,np.array(s["times"].split(),int)


groups = np.array([(1,)+bits for bits in product([0,1],repeat=6) if not all(bits)])
contrast = groups-groups.mean(axis=1,keepdims=True)
contrast /= np.linalg.norm(contrast,axis=1,keepdims=True)


params = {
    'S04': (.6386461593711293, [0.5968389298186113, -0.23408584725302822, 1.622149559745255,
                                1.8069611689308562, 0.8798698807153084]),
    'Remote': (.7195215232941661, [0.7629854234119887, 0.4753491025428497, 0.9591761297153312,
                                   1.0237195151248737, 1.6080949910263154])
}


def classifiers():
    rows = read('2173-id-partitionrisk-decisions.csv','b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    result = {}
    for model,(cut,b) in params.items():
        x = np.array([[float(r[key]) for key in ('spectrum','distance','gap','agree')]
                      for r in rows if r['panel']==model])
        result[model] = (cut,np.array(b),x.mean(0),x.std(0))
    return result


def partition(x):
    gain = np.sum((contrast@x)**2,axis=1)
    winners = np.flatnonzero(gain>=gain.max()-1e-10)
    fraction = gain.max()/np.sum((x-x.mean(0))**2)
    return winners,fraction,np.diff(np.sort(gain)[-2:])[0]


def describe(x,y):
    z = x-x.mean(1,keepdims=True)
    spec = abs(np.fft.rfft(z*np.hanning(z.shape[1]),axis=1))[:,30:201]
    spec /= np.linalg.norm(spec,axis=1,keepdims=True)
    wins,fraction,gap = partition(spec)
    level,_,_ = partition(np.log(z.std(axis=1,keepdims=True)))
    g = groups[wins[0]].astype(bool)
    distance = np.linalg.norm(spec[g].mean(0)-spec[~g].mean(0)) if len(wins)==1 else 0
    agree = int(len(wins)==len(level)==1 and wins[0]==level[0])
    exact = float(np.mean(np.all(groups[wins]==(y==y[0]),axis=1))) if len(set(y))==2 else 0.
    return np.array([fraction,distance,gap,agree]),tuple(wins),exact,len(level)>1


def trials(models,panel,file,day,j,r,x,y,t):
    step = {'S04':30,'Remote':48,'S07':22}[panel]
    width = x.shape[1]-2*step
    assert width in (600,960,441)
    base = {}
    for variant in [0,*range(-7,0),*range(1,8)]:
        offsets = np.zeros(7,int)
        offsets[abs(variant)-1] = step*np.sign(variant)
        cut = x[np.arange(7)[:,None],step+offsets[:,None]+np.arange(width)]
        clip = int(abs(cut).max()>=.999)
        overlap = int(np.diff(t+offsets).min()<width)
        v,wins,exact,ltie = describe(cut,y)
        for train,(cutoff,b,mu,sd) in models.items():
            if panel==train:
                continue
            p = expit(b[0]+((v-mu)/sd)@b[1:])
            call = int(p>=cutoff)
            if variant==0:
                mono_case = panel=='S07'
                assert not clip and not overlap
                assert abs(float(r[train if mono_case else 'full'])-p)<1e-10
                assert int(r[train+'_issue' if mono_case else 'issued'])==call
                assert float(r['rows_spectrum' if mono_case else 'credit'])==exact
                base[train] = wins,call
            old,issued = base[train]
            changed = int(old!=wins)
            two = len(set(y))==2
            yield dict(panel=panel,train=train,file=file,day=day,start=j,tracks=len(set(y)),
                       shift=variant,clip=clip,overlap=overlap,tie=int(len(wins)>1 or ltie),
                       masks=' '.join(''.join(map(str,groups[i])) for i in wins),p=round(float(p),12),
                       call=call,raw_change=changed,both_change=changed*int(call!=issued),
                       lost=int(call<issued),new=int(call>issued),false_one=call*int(len(set(y))==1),
                       exact=int(call*exact),wrong=int(call*(two-exact)),three=call*int(len(set(y))>2))


def save(kind,data):
    with (here/f'id-boundarysplit-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


def report(rows):
    by = defaultdict(list)
    for r in rows:
        by[r['file'],r['start']].append(r)
    units = []
    terms = 'call raw_change both_change lost new false_one exact wrong three'.split()
    for block in by.values():
        a = block[0]
        assert len(block)==15 and not a['shift']
        v = block[1:]
        single = int(a['tracks']==1 and not a['call'])
        u = dict(n=1,orig_exact=a['exact'],stable=min(r['exact'] for r in block),
                 single_refused=single,vulnerable=single*max(r['call'] for r in v),
                 any_partition=max(r['raw_change'] for r in v),
                 any_gate=max(r['lost']+r['new'] for r in v),
                 any_clip=max(r['clip'] for r in v),any_overlap=max(r['overlap'] for r in v))
        for r in block:
            r['refused_hit'] = a['exact']*r['lost']
            r['wrong_hit'] = a['exact']*r['wrong']
            r['new_hit'] = (1-a['exact'])*r['exact']
        units.append((a,u,block))
    terms += ['refused_hit','wrong_hit','new_hit']
    full = np.array([[r[key] for r in block for key in terms] for a,u,block in units]).reshape(-1,15,len(terms))
    for mode in ('all','clean'):
        mask = np.array([mode=='all' or not (u['any_clip'] or u['any_overlap']) for a,u,b in units])
        for shift,values in zip([0,*range(-7,0),*range(1,8)],full[mask].sum(0)):
            totals.append(dict(panel=panel,train=train,mode=mode,shift=shift,n=int(mask.sum()),**dict(zip(terms,values))))
        subsets = [('all','',mask)]
        for attr in ['day','file']:
            for key in sorted({a[attr] for a,u,b in units}):
                eq = np.array([a[attr]==key for a,u,b in units])
                subsets.extend([(attr,key,mask & eq),('drop_'+attr,key,mask & ~eq)])
        for scope,key,take in subsets:
            if not take.any():
                continue
            counts = {k:sum(u[k] for flag,(a,u,b) in zip(take,units) if flag) for k in units[0][1]}
            avg = dict(zip(terms,full[take,1:].sum(0).mean(0).round(6)))
            summary.append(dict(panel=panel,train=train,mode=mode,scope=scope,key=key,**counts,**avg))
            if scope=='all':
                print(panel,train,mode,list(counts.values()),list(map(float,avg.values())))


models = classifiers()
rows = [r for source in (corpora(),mono()) for args in source for r in trials(models,*args)]
assert len(rows)==(391+146+2*67)*15 and not any(r['tie'] for r in rows)
totals,summary = [],[]
for panel,train in sorted({(r['panel'],r['train']) for r in rows}):
    report([r for r in rows if (r['panel'],r['train'])==(panel,train)])
save('decisions',rows)
save('variants',totals)
save('summary',summary)
