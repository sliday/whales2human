"""Offline stereo-guided pooling on sw061b. Run with the S07/S19A root."""
import csv
from collections import Counter
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import stereo_caller_label as st

root = Path(sys.argv[1])
st.verify(root)
rows = st.load_rows(root/st.S19A_NAME)
st.clusters(rows)
times = np.concatenate([r['t'] for r in rows])
fs = st.FS
sos = butter(4,[2000,45000],fs=fs,btype='bandpass',output='sos')


def extract(c, x, mode="main"):
    pad = 240 if mode=="wide" else 0
    if not c['complete'] or len(c['t']) < 4:
        return 'short'
    profiles, levels, lags = [], [], []
    for t in (c['t'][:2] if mode=='prefix' else c['t'][[0,1,-2,-1]]):
        if np.count_nonzero(abs(times-t) < .012) != 1:
            return 'collision'
        k = round((t-c['start']+.5)*fs)
        # 6 ms before and 12 ms after annotation, with local filtering.
        cut = x[k-720-pad:k+1440+pad]
        if len(cut)!=2160+2*pad:
            return 'edge'
        z = sosfiltfilt(sos,cut,axis=0)
        p = 480+pad+np.argmax(abs(z[480+pad:961+pad]).sum(axis=1))
        if mode=='peak' and np.count_nonzero(abs(times-(t+(p-720-pad)/fs))<.012)!=1:
            return 'collision'
        if abs(cut[p-240:p+960]).max() >= .999:
            return 'clip'
        lag, corr, edge = st.delay_m1(z[p-60:p+60])
        if edge or not np.isfinite(corr) or corr<.7:
            return 'lag'
        v = z[p-240:p+960,0]
        curve = np.correlate(v,v,'full')[1199+240:1199+600]
        a = curve.reshape(30,12).max(axis=1)
        a -= a.mean()
        norm = np.linalg.norm(a)
        if not norm:
            return 'flat'
        profiles.append(a/norm)
        levels.append(np.log(abs(z[p]).max()))
        lags.append(lag)
    return dict(c, lag=np.mean(lags[:2]),level=np.mean(levels[:2]),
                opening=np.mean(profiles[:2],axis=0),target=None if mode=="prefix" else np.mean(profiles[2:],axis=0))


def distance(x,y):
    return float(np.sum((x-y)**2))


def trial(q, group, weight=.5):
    def rank(r):
        return -r['end'],r['line']
    def cost(r):
        return distance((1-weight)*q['opening']+weight*r['opening'],q['target'])
    chosen = dict(lag=min(group,key=lambda r:(abs(r['lag']-q['lag']),rank(r))),
                  recent=min(group,key=rank),
                  level=min(group,key=lambda r:(abs(r['level']-q['level']),rank(r))),
                  profile=min(group,key=lambda r:(distance(r['opening'],q['opening']),rank(r))))
    result = dict(cluster=q['cluster'],line=q['line'],n=len(group),
                  single=distance(q['opening'],q['target']))
    for k,r in chosen.items():
        result[k]=cost(r)
        result[k+'_line']=r['line']
        result[k+'_agree']=int(r['role']==q['role']) if '?' not in (r['role'],q['role']) else -1
    result['random']=np.mean([cost(r) for r in group])
    result['gap']=abs(chosen['lag']['lag']-q['lag'])
    result['cap']=result['lag'] if result['gap']<=2 else result['single']
    return result


methods = 'single lag recent level profile random cap'.split()


def report(records):
    if not records:
        print('no eligible cases')
        return
    groups = sorted({r['cluster'] for r in records})
    losses = []
    print('cluster n',*methods)
    for k in groups:
        subset = [r for r in records if r['cluster']==k]
        losses.append([np.mean([r[m] for r in subset]) for m in methods])
        print(k,len(subset),*np.round(losses[-1],6))
    print('equal',len(records),*np.round(np.mean(losses,axis=0),6))
    print('wins',sum(r['lag']<r['single'] for r in records),
          'within cap',sum(r['gap']<=2 for r in records))
    if len(groups)>1:
        leave = [np.mean(np.delete(losses,i,axis=0),axis=0) for i in range(len(groups))]
        print('omit gains %',*np.round([100*(1-a[1]/a[0]) for a in leave],3))
    for k in ['lag','level','recent','profile']:
        print(k,'role',dict(Counter(r[k+'_agree'] for r in records)))


def sensitivity():
    for ch in (0,1):
        bank = {m:[] for m in ['main','prefix','wide','peak']}
        for clip,c in st.join_clips(rows):
            x,_ = sf.read(root/'S07'/f'{clip}.wav',always_2d=True)
            for m,items in bank.items():
                a = extract(c,x if ch==0 else x[:,::-1],m)
                if isinstance(a,dict):
                    items.append(a)
        print('channel',ch+1,'mode n clusters single lag level profile zero recent random')
        for mode in ('main','prefix','quarter','wide','peak'):
            weight = .25 if mode=='quarter' else .5
            base = bank.get(mode,bank['main']) if mode!='prefix' else bank['main']
            scores = []
            for q in base:
                def eligible(r):
                    return r['rec']==q['rec'] and .02<=q['start']-r['end']<=10
                group = list(filter(eligible,base))
                if len(group)<2:
                    continue
                if mode=='prefix':
                    group = list(filter(eligible,bank['prefix']))
                result = trial(q,group,weight)
                result['zero']=distance((1-weight)*q['opening'],q['target'])
                scores.append(result)
            clusters = sorted({r['cluster'] for r in scores})
            values = [np.mean([np.mean([r[key] for r in scores if r['cluster']==g])
                               for g in clusters])
                      for key in ('single','lag','level','profile','zero','recent','random')]
            print(mode,len(scores),len(clusters),*np.round(values,6))


if '--controls' in sys.argv:
    sensitivity()
    sys.exit()

for ch in (0,1):
    good = []
    excluded = Counter()
    for clip,c in st.join_clips(rows):
        x,rate = sf.read(root/'S07'/f'{clip}.wav',always_2d=True)
        assert rate==fs and x.shape[1]==2 and abs(len(x)-fs*(1+c['duration']))<=2.5
        row = extract(c,x if ch==0 else x[:,::-1])
        if isinstance(row,str):
            excluded[row]+=1
        else:
            good.append(row)
    results = []
    for q in good:
        past = [r for r in good if r['rec']==q['rec'] and .02<=q['start']-r['end']<=10]
        if len(past)>=2:
            results.append(trial(q,past))
    print('channel',ch+1,'usable',len(good),'excluded',dict(excluded))
    with (here/f'id-bearingpool-ch{ch+1}.csv').open('w') as f:
        if results:
            writer = csv.DictWriter(f,fieldnames=list(results[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(results)
    report(results)
    print('lag and level disagree')
    report([r for r in results if r['lag_line']!=r['level_line']])
