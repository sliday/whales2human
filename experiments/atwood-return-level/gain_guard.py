"""Background-normalized sensitivity to independent constant gains per file and microphone.
Optional check, not an alternative caller classifier. No calibrated sound level is implied.
"""
import argparse,csv,itertools
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter1d
from inputs import inventory,mapping,retrieve,S19
from replay import REF,EARLIER,gaps,level,sound,FS
from check import energy

def check_gain(data):
    retrieve(data,inventory(data))
    meta=mapping(data/S19); final=1415;cues=EARLIER+(final,)
    with (data/S19).open(newline='') as f:
        pulses=np.sort(np.concatenate([float(r['TsTo'])+np.r_[0,np.cumsum(gaps(r))]
               for r in csv.DictReader(f) if r['REC']==meta[1395]['REC']]))
    measures=('envelope','differences'); keys=list(itertools.product(measures,
            ('before','after','both'),(.50,.75,.90,.95)))
    baselines={k:[] for k in keys}; cached={}
    for c in REF+cues:
        raw=sound(data/f'S07/{c}.wav'); r=meta[c]; n=len(raw)
        t=np.arange(n)/FS; last=.5+gaps(r).sum(); absolute=t+float(r['TsTo'])-.5
        clear=np.ones(n,bool)
        for mark in pulses[(pulses>absolute[0]-.03)&(pulses<absolute[-1]+.03)]:
            clear &= abs(absolute-mark)>.025
        before=clear&(t>=.05)&(t<=.35);after=clear&(t>=last+.15)&(t<last+.45)
        if min(before.sum(),after.sum())<.1*FS:raise ValueError('insufficient recorded background')
        flanks={'before':before,'after':after,'both':before|after}
        whole=(t>=.498)&(t<=(.502 if c in REF else last+.002))
        env,es=level(raw); ds=energy(raw); masks={'envelope':(env,es),
                             'differences':(ds,maximum_filter1d(ds,13,axis=0))}
        for measure in measures:
            x,sm=masks[measure]; w=sm[whole]; backgrounds={}
            for side,mask in flanks.items():
                q=np.quantile(x[mask],[.5,.75,.9,.95],axis=0)
                if np.any(q<=0):raise ValueError('zero background reference')
                for frac,v in zip((.5,.75,.9,.95),q):backgrounds[side,frac]=v
            if c in REF:
                peak=w.max(axis=0)
                for (side,frac),v in backgrounds.items():baselines[measure,side,frac].append(peak/v)
            else:cached[c,measure]=w,backgrounds
    out={}
    for k in keys:
        m,side,frac=k;floor=np.min(baselines[k],axis=0);scores=[]
        for c in cues:
            w,bg=cached[c,m];sc=bg[side,frac]
            original=np.min(w/(sc*floor),axis=1).max()
            # Unequal gains in archived units must cancel when applied to both signal and local background.
            g=np.array([.2+.5*(c%7),.3+1.5*(c%3)])
            if not np.isclose(original,np.min((w*g)/(sc*g*floor),axis=1).max(),rtol=5e-12):
                raise ValueError('gain test failed')
            scores.append(float(original))
        out[k]=scores
    for m in measures:
        print(m,'combined 90th percentile: max first seven, eighth:',
              *(round(v,4) for v in (max(out[m,'both',.90][:-1]),out[m,'both',.90][-1])))
    print('eighth exceeds all seven:',sum(x[-1]>max(x[:-1])for x in out.values()),'of',len(out))
    print('eighth reaches four-start reference:',sum(x[-1]>=1 for x in out.values()),'of',len(out))
    return out
def start_sensitivity(data):
    """Same-day comparison, not independent positives or a population false-negative rate."""
    retrieve(data,inventory(data,all_starts=True))
    meta=mapping(data/S19)
    records={}
    for r in meta.values():
        records.setdefault(r['REC'],[]).extend(float(r['TsTo'])+np.r_[0,np.cumsum(gaps(r))])
    records={name:np.sort(values) for name,values in records.items()}
    scores={}; excluded=[]
    for c,r in meta.items():
        if r['Focal']!='1.0' and c not in EARLIER+(1415,):continue
        raw=sound(data/f'S07/{c}.wav'); t=np.arange(len(raw))/FS
        s=float(r['TsTo']); absolute=t+s-.5; last=.5+gaps(r).sum()
        pulses=records[r['REC']]; keep=np.ones(len(t),bool)
        for tm in pulses[(pulses>absolute[0]-.03)&(pulses<absolute[-1]+.03)]:
            keep &= abs(absolute-tm)>.025
        before=keep&(t>=.05)&(t<=.35); after=keep&(t>=last+.15)&(t<last+.45)
        if min(before.sum(),after.sum())<.1*FS:
            excluded.append(c);continue
        w=(t>=.498)&(t<=(.502 if r['Focal']=='1.0' else last+.002))
        ev,es=level(raw); d=energy(raw); scores[c]={}
        for name,x,sm in [('envelope',ev,es),('differences',d,maximum_filter1d(d,13,axis=0))]:
            bg=np.quantile(x[before|after],.9,axis=0)
            if np.any(bg<=0):raise ValueError('Zero background reference')
            scores[c][name]=sm[w]/bg
    remaining=[c for c in scores if meta[c]['Focal']=='1.0' and c not in REF]
    other_same=[c for c in remaining if meta[c]['REC']==meta[1395]['REC']]
    miss=[]; soft=[]
    for name in ('envelope','differences'):
        floor=np.min([scores[c][name].max(axis=0) for c in REF],axis=0)
        strength={c:np.min(m[name]/floor,axis=1).max() for c,m in scores.items()}
        bound=max(strength[c] for c in EARLIER)
        miss.append({c for c in remaining if strength[c]<1})
        soft.append({c for c in remaining if strength[c]<=bound})
        print(name, 'starts below four-start reference:',len(miss[-1]),'of',len(remaining),
              'in same section:',len(miss[-1]&set(other_same)),'of',len(other_same))
    print('below reference on both scores:',len(set.intersection(*miss)))
    print('no louder than strongest earlier cue on both scores:',sorted(set.intersection(*soft)))
    print('excluded due to a short clean background:',excluded)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('data',type=Path)
    ap.add_argument('--all-starts',action='store_true')
    args=ap.parse_args();check_gain(args.data)
    if args.all_starts:start_sensitivity(args.data)
