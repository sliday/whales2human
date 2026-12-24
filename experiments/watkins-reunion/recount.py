"""Independent, non-negative energy-only arrival estimator: no primary scorer or waveform correlation."""
import argparse,json
from pathlib import Path
from itertools import combinations
import numpy as np
from scipy import ndimage,signal
from inputs import source,channels,panel

def energy(w,band):
    filt=signal.butter(3,band,btype='bandpass',fs=40000,output='sos')
    return [ndimage.gaussian_filter1d(signal.sosfilt(filt,x.astype(float)/32768)**2,10,mode='nearest')[::4]
            for x in w.values()]

def independent(e,boxes,db,guard):
    rate=10000;times=[]
    for wave in e:
        pk=signal.find_peaks(wave,height=np.median(wave[rate:50*rate])*10**(db/10),distance=.04*rate)[0]
        t=pk/rate;rows=[]
        for k,(lo,hi) in enumerate(boxes):
            take=(t>lo+.015)&(t<hi-.015)
            for j,(a,b) in enumerate(boxes):
                if j!=k: take &= (t<a-guard)|(t>b+guard)
            rows.append(pk[take])
        times.append(rows)
    measured=np.full((19,6),np.nan)
    for bar in range(19):
        for at,(a,b) in enumerate(combinations(range(4),2)):
            out=[]
            for i,j in [(a,b),(b,a)]:
                pk=times[i][bar]
                if len(pk)<3:break
                offs=np.arange(-350,351)
                power=e[j][pk[:,None]+offs[None,:]]
                power=power/(power.max(1)[:,None]+1.e-18)
                smooth=ndimage.maximum_filter1d(power,9,axis=1)
                mode=np.argmax(np.median(smooth,axis=0))
                sub=np.abs(offs-offs[mode])<=5
                out.append(np.median(offs[sub][np.argmax(power[:,sub],axis=1)])/10)
            if len(out)==2:
                measured[bar,at]=(out[0]-out[1])/2
    centers=boxes.mean(1);odd=np.arange(0,19,2);result={}
    for j in range(1,18,2):
        k=np.searchsorted(centers[odd],centers[j]);a,b=odd[k-1:k+1]
        if not np.isfinite(measured[[a,j,b]]).all():
            result[str(j+1)]=None
        else:
            u=(centers[j]-centers[a])/(centers[b]-centers[a])
            ref=(1-u)*measured[a]+u*measured[b]
            result[str(j+1)]=round(float(np.max(np.abs(measured[j]-ref))),3)
    return result

def run(cache,record):
    w=channels(source(cache,'7200900F.flac'));box=panel(source(cache,'oceanusv2002wood.pdf'))
    off,sc=record['combined_clock_offset_rate']
    box=off+sc*box;results=[]
    for band,db,g in [((1300,8200),14,.10),((1800,6500),18,.13),((1000,6500),16,.12),((2300,9500),20,.14)]:
        results.append({'band_hz':list(band),'threshold_db':db,'guard_s':g,'even_max_ms':independent(energy(w,band),box,db,g)})
    # Fail visibly on a wrong ordering rather than asserting the claim by construction.
    for result in results:
        q=result['even_max_ms'];assert q['2']>q['4']>q['6']>q['8'];assert q['10'] is None and q['12'] is None
    return results
if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument('cache',type=Path);arg.add_argument('replay_output',type=Path)
    args=arg.parse_args()
    print(json.dumps(run(args.cache,json.loads(args.replay_output.read_text())),indent=2))
