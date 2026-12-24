"""Delayed veto on fixed seven-mark spectral proposals. See id-trackrepeat.md."""
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.special import expit
import soundfile as sf

here = Path(__file__).resolve().parent
support = runpy.run_path(str(here/'id_trackrepeat_support.py'))
read = support['read']
params = {
    'S04': (.6386461593711293, [0.5968389298186113, -0.23408584725302822, 1.622149559745255,
                                1.8069611689308562, 0.8798698807153084]),
    'Remote': (.7195215232941661, [0.7629854234119887, 0.4753491025428497, 0.9591761297153312,
                                   1.0237195151248737, 1.6080949910263154])
}
splits = np.array([(True,)+bits for bits in product((False,True),repeat=6) if not all(bits)])
keys = ('spectrum','distance','gap','agree')


def models(risk):
    ref = read(risk,'b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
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


def inputs(root, anchors, marks, risk, test, original, panel):
    if panel=='S07':
        rows = read(test,'63906f6fda8dba25186f5ffede66919f9240d930907f525323495d9e66074c51')
        lookup = {r['component']:r for r in rows}
        for ref,trial in support['mono'](root,anchors,marks,True):
            cuts = []
            for t, r in trial:
                v = int(r['local'])
                x,fs = sf.read(root/'S07'/(r['clip']+'.wav'),dtype='int16')
                assert fs==44100
                cuts.append(x[v-88:v+353])
            row = lookup[ref['component']]
            ids = np.array([r['clip'] for _,r in trial])
            assert list(ids[:7])==ref['clips'].split()
            yield (row['component'],0,row['day'],np.array(cuts),ids,
                   (trial[7][0]-trial[6][0])/fs,row['spectral_masks'].replace(' ',''),
                   float(row['rows_spectrum']),row)
    else:
        rows = read(original,'b512dfcafd46a7bccb99202e71403db4a90e7f42e27ec6a326733ddf6618ea4e')
        lookup = {(r['stem'],r['start']):r['mask'] for r in rows if r['panel']==panel}
        for s,r,t,ids,cuts in support['pairs'](root,risk,panel):
            if s!='ok':
                continue
            fs = 96000 if panel=='Remote' else 60000
            yield (r['stem'],int(r['start']),r['block'],cuts,ids,(t[7]-t[6])/fs,
                   lookup[r['stem'],r['start']],float(r['credit']),r)


def maskstr(g):
    return ''.join(str(int(v)) for v in g)


def evaluate(cuts):
    v,g,_ = acoustic(cuts[:7].astype(float))
    _,h,_ = acoustic(cuts[1:].astype(float))
    assert len(g)==1
    a = g[0,1:]
    eligible = 0<a.sum()<6
    stable = eligible and len(h)==1 and np.array_equal(a==a[0],h[0,:6])
    return v[:4],maskstr(g[0]),'|'.join(map(maskstr,h)),int(eligible),int(stable)


def decisions(panel, training, predictor, cases):
    used = set()
    seen = set()
    rows = []
    for stem,start,block,cuts,ids,delay,mask,credit,ref in cases:
        hashes = {sha256(c.copy()).digest() for c in cuts}
        assert len(hashes)==8 and np.max(np.abs(cuts.astype(float)))<.999*32768
        disjoint = not used.intersection(hashes)
        if disjoint:
            used.update(hashes)
        v,first,second,eligible,stable = evaluate(cuts)
        prob = predictor(v)
        gate = int(prob>=params[training][0])
        assert first==mask
        assert abs(prob-float(ref[training if panel=='S07' else 'full']))<1e-12
        assert gate==int(ref[training+'_issue' if panel=='S07' else 'issued'])
        count = len(set(ids[:7]))
        assert int(count==2 and maskstr(ids[:7]==ids[0])==first)==credit
        rows.append(dict(panel=panel,training=training,stem=stem,start=start,block=block,
                         delay_s=delay,tracks=count,credit=int(credit),new=int(ids[7] not in ids[:7]),
                         first=first,second=second,prob=prob,gate=gate,eligible=eligible,stable=stable,
                         retained=gate*stable,disjoint=int(disjoint),first_file=int(stem not in seen)))
        seen.add(stem)
    return rows


def match(values, n):
    if n==0:
        return np.zeros(len(values))
    edge = sorted(values)[-n]
    greater = values>edge
    tied = values==edge
    assert np.isfinite(edge)
    return greater+tied*((n-greater.sum())/tied.sum())


def compare(rows, scope, detailed=False):
    if not rows:
        return
    get = lambda key: np.array([r[key] for r in rows])
    probs = get('prob')
    gate = get('gate')
    keep = get('retained')
    n = keep.sum()
    correct = get('credit')
    count = get('tracks')
    scores = dict(conf=probs,early=np.where(get('eligible'),probs,-np.inf))
    weights = dict(gate=gate,keep=keep)
    for k,s in scores.items():
        weights[k] = match(s,n)
        if detailed:
            group = np.zeros(len(rows))
            for b in np.unique(get('block')):
                idx = get('block')==b
                group[idx] = match(s[idx],keep[idx].sum())
            weights[k+'_block'] = group
    for k,w in weights.items():
        metrics = [w.sum(),w@correct,w@(count==1),w@((count==2)-correct),w@(count>=3)]
        print(scope,len(rows),k,*(f'{z:.6g}' for z in metrics))
        if detailed:
            if k in ("gate","keep"):
                continue
            for r,v in zip(rows,w):
                r[k] = v


def run(root, anchors, marks, risk, test, original):
    fits = models(risk)
    out = []
    for panel in ['S07','Remote','S04']:
        cases = list(inputs(root,anchors,marks,risk,test,original,panel))
        assert len(cases)==dict(S07=53,Remote=293,S04=97)[panel]
        for training,predictor in fits.items():
            if panel==training:
                continue
            rows = decisions(panel,training,predictor,cases)
            print(panel,training,'delay_s_min_median_max',
                  *(f'{z:.5f}' for z in np.quantile([r['delay_s'] for r in rows],[0,.5,1])))
            print('scope cases method proposals correct singles wrong_doubles multi')
            compare(rows,'all',True)
            for k in ['disjoint','first_file','new','eligible']:
                compare([r for r in rows if r[k]],k)
            for b in sorted({r['block'] for r in rows}):
                compare([r for r in rows if r['block']==b],'only_'+b)
                compare([r for r in rows if r['block']!=b],'omit_'+b)
            out.extend(rows)
    with (here/'id-trackrepeat-decisions.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
