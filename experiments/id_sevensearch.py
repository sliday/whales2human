"""Bounded seven-peak retrieval on the #2172 common PCM components."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys
import tempfile

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt


here = Path(__file__).resolve().parent
upstream = Path(sys.argv[4])
sos = butter(4,[3000,20000],fs=44100,btype='bandpass',output='sos')
pins = {
    'id_riskmono.py':'f78a81d1a9aefa5107b518ea1d8d09e54b08025549de774e1ce4045b08663f7d',
    'id_riskmono_support.py':'d7202cd178eb1e68981080c96b92049a14b4c9405a3fe5ac6804f70b67ed879a',
    'id-riskmono-support.csv':'af0f5a75687033bbe81b794e35ab164e4caa845094f31188aced256eb4e00863',
    'id-riskmono-decisions.csv':'63906f6fda8dba25186f5ffede66919f9240d930907f525323495d9e66074c51'
}


def replay():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name,digest in pins.items():
            raw = (upstream/name).read_bytes()
            if sha256(raw).hexdigest()!=digest:
                raise ValueError(f"Unexpected SHA-256 for {name}")
            if name!='id-riskmono-decisions.csv':
                (tmp/name).write_bytes(raw)
        (tmp/'id-pooledlag-features.csv').write_bytes((here/'id-pooledlag-features.csv').read_bytes())
        with redirect_stdout(io.StringIO()):
            parent = runpy.run_path(str(tmp/'id_riskmono.py'))
        for new,old in zip(parent['data'],csv.DictReader((upstream/'id-riskmono-decisions.csv').read_text().splitlines()),strict=True):
            for key in ('S04','Remote','S04_issue','Remote_issue','rows_spectrum'):
                assert abs(float(old[key])-new[key])<1e-12
        return parent


def pcm(crops,lo,hi):
    audio = np.zeros(hi-lo+1,dtype=np.int16)
    seen = np.zeros(len(audio),dtype=bool)
    for i,origin in sorted(crops.items()):
        x = samples(i)
        a,b = max(lo,origin),min(hi+1,origin+len(x))
        if a>=b:
            continue
        take = slice(a-lo,b-lo)
        source = x[a-origin:b-origin]
        assert np.array_equal(audio[take][seen[take]],source[seen[take]])
        audio[take] = source
        seen[take] = True
    assert seen.all()
    return audio


def candidates(audio):
    z = abs(sosfiltfilt(sos,audio.astype(float)))
    peaks = find_peaks(z)[0]
    legal = peaks[(peaks>=882)&(peaks<len(z)-882)]
    return legal[np.argsort(-z[legal],kind='stable')]


def find(audio,spacing):
    picked = []
    for p in candidates(audio):
        if all(abs(p-q)>spacing for q in picked):
            picked.append(p)
            if len(picked)==7:
                break
    return np.array(sorted(picked),dtype=int)


def stringify(items):
    return ' '.join(map(str,items))


def classify(audio,positions,labels,order,complete):
    cuts = audio[positions[:,None]+np.arange(-88,353)].astype(float)
    clipped = int(np.any(abs(cuts)>=.999*32768))
    signals = dict(clipped=clipped,mask='',credit=0.)
    for panel in models:
        signals[panel] = ''
        signals[panel+'_issue'] = 0
    if len(cuts)!=7 or np.any(np.ptp(cuts,axis=1)==0):
        return signals
    features,groups,_ = base['acoustic'](cuts[order])
    for panel,f in models.items():
        prob = f(features[:4])
        signals[panel] = prob
        signals[panel+'_issue'] = int(prob>=base['params'][panel][0])
    signals['mask'] = '|'.join(sorted(base['masks'](groups[:,order.argsort()])))
    if complete and len(set(labels))==2:
        signals['credit'] = np.mean(np.all(groups==(labels[order]==labels[order[0]]),axis=1))
    return signals


def collect(spacing=441):
    read = base['read']
    anchors = read(Path(sys.argv[3]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    crops = defaultdict(dict)
    marks = defaultdict(set)
    for a in anchors:
        k = a['component']
        crops[k][int(a['clip'])] = int(a['offset'])
        marks[k].add(int(a['local'])+int(a['offset']))
    rng = np.random.default_rng(2163)
    ref = {r['component']:r for r in base['data']}
    for r in read(upstream/'id-riskmono-support.csv',pins['id-riskmono-support.csv']):
        if int(r['clipped']):
            continue
        comp = r['component']
        t = np.fromstring(r['times'],sep=' ',dtype=int)
        lo = t[0]//2205*2205-1102-882
        hi = -((-t[-1])//2205)*2205+1102+882
        audio = pcm(crops[comp],lo,hi)
        p = find(audio,spacing)+lo
        diff = abs(p[:,None]-t)
        hits = diff<=88
        assert np.all(hits.sum(0)<=1) and np.all(hits.sum(1)<=1)
        matched = int(hits.sum())
        shifted = t.copy()
        i,j = np.nonzero(hits)
        shifted[j] = p[i]
        extra = p[~hits.any(1)]
        others = marks[comp]-set(t)
        linked = sum(any(abs(v-u)<=88 for u in others) for v in extra)
        labels = np.fromstring(r['clips'],sep=' ',dtype=int)
        result = dict(component=comp,day=r['day'],rows=int(r['rows']),common=int(r['common']),
                      first=lo+882,last=hi-882,reference=stringify(t),picked=stringify(p),
                      matches=matched,m44=int((diff<=44).sum()),m176=int((diff<=176).sum()),
                      extra=len(extra),linked=linked,delta=stringify(p[i]-t[j]))
        order = rng.permutation(7)
        for stage,positions in [('oracle',t),('search',p),('shift',shifted)]:
            scores = classify(audio,positions-lo,labels,order,stage!='search' or matched==7)
            if stage=='oracle':
                assert scores['credit']==ref[comp]['rows_spectrum']
                assert scores['mask']==ref[comp]['spectral_masks']
                for panel in models:
                    assert abs(scores[panel]-ref[comp][panel])<1e-12
                    assert scores[panel+'_issue']==ref[comp][panel+'_issue']
            result.update({stage+'_'+k:v for k,v in scores.items()})
        yield result


def report(rows,title):
    def total(k):
        return sum(r[k] for r in rows)
    print(title,len(rows),'matches full at 44/88/176',
          [(total(k),sum(r[k]==7 for r in rows)) for k in ('m44','matches','m176')],
          'extra linked clip',total('extra'),total('linked'),total('search_clipped'))
    for panel in models:
        print(panel,end=' ')
        for key in ('oracle','search','shift'):
            active = [r for r in rows if r[key+'_'+panel+'_issue']]
            hits = sum(r[key+'_credit'] for r in active)
            print(key,len(active),hits,sum(r['rows']==1 for r in active),
                  round(hits/len(active),5) if active else None,end=' ')
        losses = np.zeros(4)
        for r in rows:
            a = r['oracle_'+panel+'_issue']*r['oracle_credit']
            b = r['search_'+panel+'_issue']*r['search_credit']
            losses[0 if r['matches']<7 else 1] += max(0,a-b)
            losses[2] += min(a,b)
            losses[3] += max(0,b-a)
        print('composition timing retained new',*losses)


base = replay()
samples = runpy.run_path(str(upstream/'id_riskmono_support.py'))['samples']
models = base['models']()
if __name__=='__main__':
    data = list(collect())
    assert len(data)==67
    with (here/'id-sevensearch-decisions.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(data)
    print('Each method shows issued exact singleton_calls precision')
    report(data,'all')
    report([r for r in data if r['common']],'common')
    report([r for r in data if r['rows']==2],'doubles')
    for day in sorted({r['day'] for r in data}):
        report([r for r in data if r['day']==day],'day '+day)
        report([r for r in data if r['day']!=day],'omit '+day)
