"""One-day stereo proxy, retrospective within-role comparisons on sw061b."""
import csv
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
cache = here/'id-axisview-pairs.csv'


def extract(root):
    import soundfile as sf
    from scipy.io import loadmat
    from scipy.signal import butter, sosfiltfilt
    sys.path.insert(0,str(here))
    import stereo_caller_label as st

    st.verify(root)
    mat = root/'S06/sw15_061bprh10.mat'
    assert sha256(mat.read_bytes()).hexdigest() == '3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861'
    motion = loadmat(mat, variable_names=['head','pitch','fs'], squeeze_me=True)
    assert motion['fs']==10
    rows = st.load_rows(root/st.S19A_NAME)
    st.clusters(rows)
    times = np.concatenate([r['t'] for r in rows])
    sos = butter(4,[2000,45000],fs=st.FS,btype='bandpass',output='sos')

    def measure(c, x, pad):
        # Reproduce #1968 main eligibility and extraction locally.
        if not c['complete'] or len(c['t']) < 4:
            return 'short'
        lags, levels, profiles = [], [], []
        for t in c['t'][[0,1,-2,-1]]:
            if np.count_nonzero(abs(times-t)<.012)!=1:
                return 'collision'
            k = round((t-c['start']+.5)*st.FS)
            cut = x[k-720-pad:k+1440+pad]
            if len(cut)!=2160+2*pad:
                return 'edge'
            z = sosfiltfilt(sos,cut,axis=0)
            p = 480+pad+np.argmax(abs(z[480+pad:961+pad]).sum(axis=1))
            if abs(cut[p-240:p+960]).max()>=.999:
                return 'clip'
            lag, corr, edge = st.delay_m1(z[p-60:p+60])
            if edge or not np.isfinite(corr) or corr<.7:
                return 'lag'
            v = z[p-240:p+960,0]
            a = np.correlate(v,v,'full')[1439:1799].reshape(30,12).max(axis=1)
            a -= a.mean()
            if np.linalg.norm(a)==0:
                return 'flat'
            profiles.append(a/np.linalg.norm(a))
            levels.append(np.log(abs(z[p]).max()))
            lags.append(lag)
        if c['role']=='?' or c['end']>=26800:
            return 'guard'
        idx = int(np.floor(10*c['start']))
        h,p = motion['head'][idx],motion['pitch'][idx]
        if not np.isfinite([h,p]).all():
            return 'motion'
        axis = [np.cos(h)*np.cos(p),np.sin(h)*np.cos(p),np.sin(p)]
        return dict(c,axis=axis,lag=np.mean(lags[:2]),level=np.mean(levels[:2]),
                    target=np.mean(profiles[2:],axis=0))

    for mode in ('main','reverse','wide'):
        groups = defaultdict(list)
        counts = Counter()
        for clip,c in st.join_clips(rows):
            x,rate = sf.read(root/'S07'/f'{clip}.wav',always_2d=True)
            assert rate==st.FS and x.shape[1]==2 and abs(len(x)-rate*(1+c['duration']))<=2.5
            v = measure(c,x[:,::-1] if mode=='reverse' else x,240 if mode=='wide' else 0)
            if isinstance(v,str):
                counts[v]+=1
            else:
                groups[c['rec'],c['role']].append(v)
                counts['usable']+=1
        for group in groups.values():
            group.sort(key=lambda c:(c['start'],c['line']))
            for a,b in zip(group,group[1:]):
                if a['cluster']!=b['cluster'] or not .02<=b['start']-a['end']<=10:
                    counts['gap']+=1
                    continue
                counts['pairs']+=1
                yield dict(mode=mode,cluster=b['cluster'],role=b['role'],prior=a['line'],
                           line=b['line'],onset=b['start'],dt=b['start']-a['start'],
                           level=abs(a['level']-b['level']),lag=abs(a['lag']-b['lag']),
                           angle=np.arccos(np.clip(np.dot(a['axis'],b['axis']),-1,1)),
                           change=np.sum((a['target']-b['target'])**2))
        print(mode,dict(counts),'REC-role groups',len(groups))


def assess(records, full=False):
    if not records:
        return
    records = sorted(records,key=lambda r:(float(r['onset']),int(r['line'])))
    groups = defaultdict(list)
    for i,r in enumerate(records):
        groups[r['cluster'],r['role']].append(i)
    dt,level,lag,angle,change = np.array([[float(r[k]) for k in
        ('dt','level','lag','angle','change')] for r in records]).T
    X = np.zeros((len(records),len(groups)))
    for j,g in enumerate(groups.values()):
        X[g,j]=1
    controls = np.column_stack([X,np.log(dt),level])

    def partial(x,z):
        design = np.column_stack([controls,z])
        both = np.column_stack([x,change])
        u,v = (both-design@np.linalg.lstsq(design,both,rcond=None)[0]).T
        return float(u@v/(np.linalg.norm(u)*np.linalg.norm(v)))

    print('n lag angle',len(records),round(partial(lag,angle),6),round(partial(angle,lag),6))
    if full:
        print('sizes',sorted((k,len(v)) for k,v in groups.items()))
        null = []
        for k in range(1,100):
            shifted = lag.copy()
            for g in groups.values():
                shifted[g] = np.roll(lag[g],k*len(g)//100)
            null.append(partial(shifted,angle))
        print('rotation p95',round(sorted(null)[94],6),'at least observed',
              sum(v>=partial(lag,angle) for v in null),'of 99')


if len(sys.argv)>1:
    pairs = list(extract(Path(sys.argv[1])))
    with cache.open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(pairs[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(pairs)

with cache.open() as f:
    data = list(csv.DictReader(f))
for mode in ('main','reverse','wide'):
    sample = [r for r in data if r['mode']==mode]
    print(mode)
    assess(sample,True)
    for role in ('W','O'):
        print(role,end=' ')
        assess([r for r in sample if r['role']==role])
    for cluster in sorted({r['cluster'] for r in sample}):
        print('omit',cluster,end=' ')
        assess([r for r in sample if r['cluster']!=cluster])

print('post-score by role')
for role in ('W','O'):
    sample = [r for r in data if r['mode']=='main' and r['role']==role]
    print(role)
    assess(sample,True)
    biggest = max(sample,key=lambda r:float(r['lag']))
    print('largest lag pair',biggest['prior'],biggest['line'],round(float(biggest['lag']),6),
          'change',round(float(biggest['change']),6),
          'median',round(np.median([float(r['change']) for r in sample]),6))
    for cluster in sorted({r['cluster'] for r in sample}):
        print('omit',cluster,end=' ')
        assess([r for r in sample if r['cluster']!=cluster])
