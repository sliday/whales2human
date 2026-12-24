"""T-2259. Evaluate the unchanged #2255 forecasts on sw061b."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from scipy.signal import butter,find_peaks,sosfiltfilt
from scipy.stats import spearmanr
import soundfile as sf

here = Path(__file__).parent.resolve()
fs = 120000


def load(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-eighthtag-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def manifest(key):
    for line in (here/(key+'.sha256')).read_text().splitlines():
        if line.strip():
            yield line.split(maxsplit=1)


def verify(root):
    train = {h for k in ('paired-opening','may-audio') for h,p in manifest(k)
             if p.lower().endswith(('.flac','.wav'))}
    stereo = set()
    for digest,name in manifest('stereo-caller-label'):
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
        if name.endswith('.wav'):
            stereo.add(digest)
    assert len(stereo)==219 and len(train)==60 and not stereo.intersection(train)


def selections(root):
    verify(root)
    rows = []
    records = {}
    for i,r in enumerate(load(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv'),2):
        if r['Tag']!='sw061b':
            continue
        times = [float(r['TsTo'])]
        for j in range(1,41):
            delta = float(r[f'ICI{j}'] or 0)
            if delta<=0 or len(times)>=int(float(r['nClicks'])):
                break
            times.append(times[-1]+delta)
        rec = records.setdefault(r['REC'],len(records))
        rows.append(dict(start=times[0],times=times,duration=float(r['Duration']),line=i,
                         order=(rec,int(float(r['Whale'] or 0)),i)))
    reach,cluster = -np.inf,-1
    for r in sorted(rows,key=lambda a:(a['start'],a['line'])):
        if r['start']>reach+30:
            cluster += 1
        r['cluster'] = cluster
        reach = max(reach,r['times'][-1])
    raw = sorted((round(t*fs),r['line']) for r in rows for t in r['times'])
    isolated = [(k,line) for i,(k,line) in enumerate(raw)
                if (i==0 or k-raw[i-1][0]>1200) and (i+1==len(raw) or raw[i+1][0]-k>1200)]
    clips = (j for j in range(1204,1423) if j!=1390)
    joined = zip(clips,sorted([r for r in rows if r['line']<=219],key=lambda a:a['order']),strict=True)
    components = []
    end = -np.inf
    for j,r in sorted(joined,key=lambda a:(a[1]['start'],a[0])):
        if r['start']-.5>end:
            components.append([])
        components[-1].append((j,r))
        end = max(end,r['start']+r['duration']+.5)
    assert (len(raw),len(isolated),len(components))==(7164,6868,148)
    seen = set()
    for group in components:
        opts = []
        for j,r in group:
            h = sf.info(root/'S07'/f'{j}.wav')
            assert h.channels==2 and h.samplerate==fs
            origin = round((r['start']-.5)*fs)
            local = [(k-origin,l) for k,l in isolated if origin+3840<=k<=origin+h.frames-960]
            for i in range(len(local)-6):
                if local[i+6][0]-local[i][0]<=2*fs:
                    opts.append((local[i][0]+origin,j,local[i:i+7]))
        if not opts:
            continue
        _,j,pairs = min(opts)
        frames,labels = zip(*pairs)
        x,_ = sf.read(root/'S07'/f'{j}.wav',always_2d=True)
        cuts = x[np.array(frames)[:,None]+np.arange(-240,960),0]
        hashes = {sha256(row.tobytes()).digest() for row in cuts}
        repeated = len(hashes)!=7 or bool(seen.intersection(hashes))
        seen.update(hashes)
        yield dict(component=group[0][0],clip=j,cluster=group[0][1]['cluster'],tracks=len(set(labels)),
                   labels=' '.join(map(str,labels)),frames=' '.join(map(str,frames)),repeated=int(repeated),
                   clipped=int(abs(cuts).max()>=.999),constant=int(np.any(np.ptp(cuts,axis=1)==0)))


def spans(root):
    data = list(selections(root))
    write('support',data)
    if sha256((here/'id-eighthtag-support.csv').read_bytes()).hexdigest()!='2429e3c4013244e3c685ff952ea5b62f133138764c2ac8ac89c67ae71bbf5afd':
        raise ValueError('local support mismatch')
    for r in data:
        if r['clipped'] or r['constant'] or r['repeated']:
            continue
        x,_ = sf.read(root/'S07'/f"{r['clip']}.wav",always_2d=True)
        t = np.array(list(map(int,r['frames'].split())))
        lo,hi = t[0]//6000*6000-5400,-(-t[-1]//6000)*6000+5400
        if lo<0 or hi>=len(x):
            print('short crop',r['clip'],lo,hi,len(x))
            continue
        z = x[lo:hi+1]
        assert np.isfinite(z).all() and np.all(np.ptp(z,axis=0)>0) and not np.array_equal(z[:,0],z[:,1])
        yield r,t,lo,hi,z


def extract(z,t,lo):
    amplitude = abs(sosfiltfilt(butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos'),z))
    peaks = find_peaks(amplitude)[0]
    peaks = peaks[(peaks>=2400)&(peaks<len(amplitude)-2400)]
    picks = []
    for p in peaks[np.argsort(-amplitude[peaks],kind='stable')]:
        if all(abs(p-q)>1200 for q in picks):
            picks.append(p)
            if len(picks)==8:
                break
    d = abs(np.array(picks[:7])[:,None]+lo-t)
    assert np.all((d<=240).sum(axis=0)<=1) and np.all((d<=240).sum(axis=1)<=1)
    cuts = z[np.array(picks[:7],int)[:,None]+np.arange(-240,960)]
    med = float(np.median(amplitude))
    h7 = amplitude[picks[6]] if len(picks)>=7 else 0
    h8 = amplitude[picks[7]] if len(picks)>=8 else 0
    return dict(picks=' '.join(str(v+lo) for v in picks),clipped_pick=int(np.any(abs(cuts)>=.999)),
                median=med,h7=h7,h8=h8,ratio=h7/med if med else 0,gap=np.log(h7/h8) if h8 else 0,
                marks=int((d<=240).sum()),complete=int((d<=240).sum()==7))


# #2255 fixed coefficients on source-standardized features, intercept first.
params = {
    'S04': ([0.4635484755898917,1.528310746348039],
            [0.6180811872754011,0.699477925166788,1.867887095661617]),
    'Remote': ([-0.6093980180634074,0.22713612364639515],
               [-0.5679232173181189,0.15775078344770346,1.6506594935255514])
}


def predict(data,table):
    if sha256(table.read_bytes()).hexdigest()!='8abe0479ebacd650bde3ce01fa6d8971b8360dcd8298b067c5c771c8a190157e':
        raise ValueError(table)
    tab = load(table)
    for panel,(b,c) in params.items():
        src = [r for r in tab if r['panel']==panel]
        target = [r for r in tab if r['panel']!=panel]
        values = np.array([[float(r[k]) for k in ('ratio','gap')] for r in src])
        y = np.array([int(r['complete']) for r in src])
        mu,sd = values.mean(0),values.std(0)
        z = np.column_stack((np.ones(len(y)),(values[:,1]-mu[1])/sd[1]))
        d = np.zeros(2)
        reg = np.diag([0,1])
        for _ in range(50):
            p = expit(z@d)
            grad = z.T@(p-y)+reg@d
            if max(abs(grad))<1e-10:
                break
            d -= np.linalg.solve(z.T@((p*(1-p))[:,None]*z)+reg,grad)
        assert max(abs(grad))<1e-10
        for r in target+data:
            a,g = (np.array([float(r['ratio']),float(r['gap'])])-mu)/sd
            baseline = expit(b[0]+b[1]*a)
            aug = expit(c[0]+c[1]*a+c[2]*g)
            if 'panel' in r:
                assert abs(float(r['base'])-baseline)<1e-12 and abs(float(r['aug'])-aug)<1e-12
            else:
                r[panel+'_prior'] = y.mean()
                r[panel+'_base'] = baseline
                r[panel+'_aug'] = aug
                r[panel+'_gap_only'] = expit(d[0]+d[1]*g)


def summary(data):
    clusters = sorted(set(r['cluster'] for r in data))
    sets = {'all':data}
    for c in clusters:
        sets[f'cluster_{c}'] = [r for r in data if r['cluster']==c]
        sets[f'drop_{c}'] = [r for r in data if r['cluster']!=c]
    for k in (1,2):
        sets[f'rows_{k}'] = [r for r in data if r['tracks']==k]
    for subset,group in sets.items():
        for channel in (1,2):
            rows = [r for r in group if r['channel']==channel]
            for panel in params:
                stats = {k:np.mean([(r[panel+'_'+k]-r['complete'])**2 for r in rows])
                         for k in ('prior','base','aug','gap_only')}
                out = dict(subset=subset,channel=channel,train=panel,n=len(rows),
                           complete=sum(r['complete'] for r in rows),
                           clipped=sum(r['clipped_pick'] for r in rows),
                           no_median=sum(not r['median'] for r in rows),
                           no_seven=sum(not r['h7'] for r in rows),
                           no_eight=sum(not r['h8'] for r in rows),**stats)
                if subset=='all':
                    print(*out.values())
                yield out


def agreement(data):
    grouped = defaultdict(dict)
    for r in data:
        grouped[r['component']][r['channel']] = r
    pairs = [(v[1],v[2]) for v in grouped.values() if v[1]['h8']>0 and v[2]['h8']>0]
    groups = {'all':pairs}
    for c in sorted(set(a['cluster'] for a,b in pairs)):
        groups[f'cluster_{c}'] = [(a,b) for a,b in pairs if a['cluster']==c]
        groups[f'drop_{c}'] = [(a,b) for a,b in pairs if a['cluster']!=c]
    for subset,batch in groups.items():
        u,v = np.array([(a['gap'],b['gap']) for a,b in batch]).T
        counts = {name:sum((a['complete'],b['complete'])==state for a,b in batch)
                  for name,state in [('both',(1,1)),('neither',(0,0)),('first',(1,0)),('second',(0,1))]}
        out = dict(subset=subset,n=len(batch),rho=spearmanr(u,v).statistic,
                   median_absolute_gap_difference=np.median(abs(u-v)),**counts)
        if subset=='all':
            print(out)
        yield out


if __name__=='__main__':
    root,table = map(Path,sys.argv[1:])
    data = []
    for r,t,lo,hi,z in spans(root):
        for j in (0,1):
            data.append(dict(component=r['component'],clip=r['clip'],cluster=r['cluster'],
                             tracks=r['tracks'],frames=r['frames'],lo=lo,hi=hi,channel=j+1,
                             **extract(z[:,j],t,lo)))
    assert len(data)==134
    predict(data,table)
    write('decisions',data)
    print('subset channel train n complete clipped no_median no_seven no_eight prior base aug gap_only')
    write('summary',list(summary(data)))
    write('agreement',list(agreement(data)))
