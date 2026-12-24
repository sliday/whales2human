"""Apply the frozen #2167 full models to the audited 2005 S07 mono windows."""
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.special import expit

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
params = {
    'S04': (.6386461593711293, [0.5968389298186113, -0.23408584725302822, 1.622149559745255,
                                1.8069611689308562, 0.8798698807153084]),
    'Remote': (.7195215232941661, [0.7629854234119887, 0.4753491025428497, 0.9591761297153312,
                                   1.0237195151248737, 1.6080949910263154])
}
splits = np.array([(True,)+bits for bits in product((False,True),repeat=6) if not all(bits)])
keys = ('spectrum','distance','gap','agree')


def read(file,digest):
    assert sha256(file.read_bytes()).hexdigest()==digest
    with file.open() as f:
        return list(csv.DictReader(f))


def models():
    ref = read(Path(sys.argv[2]),'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    result = {}
    for panel,(cut,b) in params.items():
        train = [r for r in ref if r['panel']==panel]
        test = [r for r in ref if r['panel']!=panel]
        x = np.array([[float(r[k]) for k in keys] for r in train])
        mu,sd = x.mean(0),x.std(0)
        sd[sd==0] = 1
        def predict(values,mu=mu,sd=sd,b=b):
            return expit(b[0]+((values-mu)/sd)@b[1:])
        pred = predict(np.array([[float(r[k]) for k in keys] for r in test]))
        assert np.allclose(pred,[float(r['full']) for r in test],rtol=0,atol=1e-12)
        assert np.array_equal(pred>=cut,[int(r['issued']) for r in test])
        assert all(float(r['full_cut'])==cut for r in test)
        print(panel,'verified',len(test),'original probabilities and decisions')
        result[panel] = predict
    return result


def partition(x):
    total = np.sum((x-x.mean(0))**2)
    costs = np.zeros(63)
    for g in (splits,~splits):
        centers = (g@x)/g.sum(1,keepdims=True)
        costs += np.sum(((x-centers[:,None])*g[:,:,None])**2,axis=(1,2))
    winners = splits[costs<=costs.min()+1e-10]
    return (1-costs.min()/total if total else 0.),winners,np.diff(np.sort(costs)[:2])[0]


def acoustic(cuts):
    z = cuts-cuts.mean(axis=1,keepdims=True)
    spec = abs(np.fft.rfft(z*np.hanning(z.shape[1]),axis=1))[:,30:201]
    spec /= np.maximum(1e-30,np.linalg.norm(spec,axis=1,keepdims=True))
    score,winners,gap = partition(spec)
    level,lw,_ = partition(np.log(np.sqrt((z*z).mean(axis=1,keepdims=True))))
    g = winners[0]
    distance = np.linalg.norm(spec[g].mean(0)-spec[~g].mean(0)) if len(winners)==1 else 0.
    agree = int(len(winners)==len(lw)==1 and np.array_equal(g,lw[0]))
    return np.array([score,distance,gap,agree,level]),winners,lw


def masks(groups):
    return {' '.join(map(str,(g==g[0]).astype(int))) for g in groups}


def score():
    predictors = models()
    # Read the support table pinned to the timing-only commit.
    manifest = read(here/'id-riskmono-support.csv',
                    'af0f5a75687033bbe81b794e35ab164e4caa845094f31188aced256eb4e00863')
    support = runpy.run_path(str(here/'id_riskmono_support.py'))
    read_audio = support['samples']
    metadata = {int(r['clip']):r['label'] for r in read(here/'id-pooledlag-features.csv',
                '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    anchor = read(Path(sys.argv[3]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    shifts = {int(r['clip']):int(r['offset']) for r in anchor}
    rng = np.random.default_rng(2163)
    records = []
    for r in manifest:
        if int(r['clipped']):
            continue
        times = np.fromstring(r['times'],sep=' ',dtype=int)
        ids = np.fromstring(r['clips'],sep=' ',dtype=int)
        # Extract each native cut from its owning crop. The audit checks
        # exact agreement on all intersections before waveform scores.
        cuts = np.stack([read_audio(i)[t-shifts[i]-88:t-shifts[i]+353] for i,t in zip(ids,times)])
        assert cuts.shape==(7,441) and abs(cuts.astype(float)).max()<.999*32768
        order = rng.permutation(7)
        feat,s,l = acoustic(cuts[order].astype(float))
        rev,sr,lr = acoustic(cuts[order[::-1]].astype(float))
        assert np.allclose(rev,feat,rtol=0,atol=1e-12)
        assert masks(s)==masks(sr[:,::-1]) and masks(l)==masks(lr[:,::-1])
        result = dict(zip((*keys,'level'),feat))
        for panel,f in predictors.items():
            value = f(feat[:4])
            result[panel] = value
            result[panel+'_issue'] = int(value>=params[panel][0])
        for kind,ref in [('rows',ids),('names',np.array([metadata[i] for i in ids]))]:
            labels = ref[order]
            n = len(set(labels))
            assert int(r[kind])==n
            result[kind] = n
            for key,groups in [('spectrum',s),('level',l)]:
                hit = np.mean(np.all(groups==(labels==labels[0]),axis=1)) if n==2 else 0.
                result[kind+'_'+key] = hit
        records.append(dict(component=r['component'],day=r['day'],common=int(r['common']),**result,
                            spectral_masks='|'.join(sorted(masks(s[:,order.argsort()]))),
                            level_masks='|'.join(sorted(masks(l[:,order.argsort()])))))
    return records


def rank(values,count):
    if not count:
        return np.zeros(len(values))
    border = np.sort(values)[-count]
    top = values>border
    return top+(values==border)*((count-top.sum())/(values==border).sum())


def report(data):
    def col(k):
        return np.array([r[k] for r in data])
    day = col('day')
    dates = sorted(set(day))
    mixed = [d for d in dates if {1,2}<=set(col('rows')[day==d])]
    print('mixed dates',*mixed)
    print('unusual component rows names S04_issue Remote_issue rows_spectrum names_spectrum')
    for r in data:
        if r['rows']!=r['names']:
            print(r['component'], r['rows'], r['names'], r['S04_issue'], r['Remote_issue'], r['rows_spectrum'], r['names_spectrum'])
    for kind in ('rows','names'):
        tracks = col(kind)
        single = tracks==1
        for panel in params:
            active = col(panel+'_issue')
            print(kind,panel,'training, cutoff',params[panel][0])
            print('subset singles doubles more issued correct errors single_calls 3+calls error_rate false_rate matched spectrum/level correct,single_calls')
            subsets = [('all',np.ones(len(data),bool)),('common',col('common')==1),
                       ('mixed',np.isin(day,mixed))]
            subsets.extend(('only'+d,day==d) for d in dates)
            subsets.extend(('omit'+d,day!=d) for d in dates)
            for label,idx in subsets:
                w = active[idx]
                n = w.sum()
                hit = w@col(kind+'_spectrum')[idx]
                raw = []
                for key in ('spectrum','level'):
                    matched = rank(col(key)[idx],n)
                    raw.extend([matched@col(kind+'_'+key)[idx],matched@single[idx]])
                error = round(1-hit/n,5) if n else None
                false = round((w@single[idx])/single[idx].sum(),5) if single[idx].sum() else None
                print(label,single[idx].sum(),(tracks[idx]==2).sum(),(tracks[idx]>2).sum(),
                      n,hit,n-hit,w@single[idx],w@(tracks[idx]>2),error,false,*raw)
            for key in ('spectrum','level'):
                w = np.zeros(len(data))
                for d in dates:
                    idx = day==d
                    w[idx] = rank(col(key)[idx],active[idx].sum())
                print('day matched',key,'issued correct single_calls',w.sum(),w@col(kind+'_'+key),w@single)


data = score()
report(data)
with (here/'id-riskmono-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)
