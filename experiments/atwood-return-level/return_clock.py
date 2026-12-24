"""Do recorded FIRST TWO clicks fit the marked return's narrow timing on the earlier five-click cues?
Run inputs.py DATA --all-starts --fetch first. No stitching of incomplete recordings.
"""
import argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal.windows import tukey
from inputs import inventory, mapping, retrieve, wav_meta, S19
from replay import EARLIER, FS, REF, envelope, gaps, level, sound
from check import energy

def measures(data, i, cat, rec, alter=None):
    r=cat[i]; y=sound(data/f'S07/{i}.wav'); t=np.arange(len(y))/FS
    if alter is not None:y=alter(y.astype(float))
    last=.5+sum(gaps(r)); absolute=t+float(r['TsTo'])-.5
    good=np.ones(len(y),bool)
    for tm in rec[r['REC']]:
        if absolute[0]-.03<tm<absolute[-1]+.03:good&=abs(absolute-tm)>.025
    left=good&(t>=.05)&(t<=.35); right=good&(t>=last+.15)&(t<last+.45)
    if min(left.sum(),right.sum())<.1*FS:raise ValueError('Too little clean background')
    ev,es=level(y); d=energy(y); dx=maximum_filter1d(d,13,axis=0)
    q=np.stack([np.quantile(x[left|right],.90,axis=0) for x in [ev,d]])
    if np.any(q<=0):raise ValueError('Zero background')
    return t,np.stack([es,dx])/q[:,None,:],q

def assess(sc,t,center,width,gap,amp,wiggle=.010):
    # Strictly favor a possible match. Either of two scores may pass at each pulse,
    # with independent timing error for each. A missing possible edge is unresolvable.
    a=center-width-wiggle; b=center+width+wiggle
    lo,hi=gap[0]-2*wiggle,gap[1]+2*wiggle
    f=t[(t>=a)&(t<=b)&(sc>=amp[:,0,None]).any(0)]
    s=t[(t>=a+lo)&(t<=b+hi)&(sc>=amp[:,1,None]).any(0)]
    first_missing=a<t[0]+.020 or b>t[-1]-.020
    second_missing=a+lo<t[0]+.020 or b+hi>t[-1]-.020
    if (not len(f) and not first_missing)or(not len(s)and not second_missing):return 'ruled_out'
    if first_missing or second_missing:return 'unresolved_edge'
    j=np.searchsorted(s,f+lo-1e-12);ok=j<len(s)
    return 'compatible' if np.any(s[j[ok]]<=f[ok]+hi+1e-12) else 'ruled_out'

def preceding(data, cat, fetch=False):
    # Extra four WhAM stereo excerpts; find the offset using an internal short
    # piece, then require every sample in the overlap to agree.
    retrieve(data,dict(wav_meta(i)for i in range(1404,1408)),fetch)
    for (inc,own) in [(1404,1392),(1405,1393),(1406,1394),(1407,1395),(1415,1396)]:
        x=sound(data/f'S07/{inc}.wav');y=sound(data/f'S07/{own}.wav')
        fragment=y[6000:6600].tobytes(); stream=x.tobytes()
        idx=stream.find(fragment)
        if idx<0 or idx%4 or stream.find(fragment,idx+1)>=0:raise ValueError('Expected a unique exact PCM match')
        shift=idx//4-6000;count=min(len(x)-shift,len(y))
        if shift<=0 or count<1200 or not np.array_equal(x[shift:shift+count],y[:count]):
            raise ValueError('Overlapping samples differed')
        def observed(z,row):
            e=envelope(z);tt=.5+np.r_[0,np.cumsum(gaps(row))]
            return np.stack([(n-240+np.argmax(e[n-240:n+241],axis=0))/FS
                             for n in np.rint(tt*FS).astype(int)])
        a=observed(x,cat[inc]);b=observed(y,cat[own])+shift/FS
        print('PCM',inc,own,count,'lead after first (ms)',np.round(1000*(b[0]-a[0]),2),
              'before fifth (ms)',np.round(1000*(a[-1]-b[0]),2))


def run(data, inject=False, history=False, fetch=False):
    retrieve(data,inventory(data,all_starts=True));cat=mapping(data/S19);rec={}
    for r in cat.values():
        rec.setdefault(r['REC'],[]).extend(float(r['TsTo'])+np.r_[0,np.cumsum(gaps(r))])
    calibration=[i for i,r in cat.items() if r['Focal']=='1.0' and r['guy_coda_type']==
        r['decision_tree_coda_type']=='1+1+3' and float(r['TsTo'])<float(cat[1408]['TsTo'])]
    refs=[]
    for i in REF:
        t,q,_=measures(data,i,cat,rec);refs.append(q[:,abs(t-.5)<=.002,:].max(1))
    floor=np.min(refs,axis=0)
    def score(i):
        t,q,_=measures(data,i,cat,rec)
        return t,np.min(q/floor[:,None,:],axis=2)
    ref=[]
    for i in calibration:
        t,s=score(i); gap=float(cat[i]['ICI1'])
        ref.append(np.stack([s[:,abs(t-p)<=.002].max(1) for p in [.5,.5+gap]],axis=1))
    amp=np.min(ref,0)
    gd=[float(cat[i]['ICI1'])for i in range(1392,1400)];g=(min(gd),max(gd))
    sec=float(cat[1396]['TsTo'])-float(cat[1415]['TsTo']);before=sec-sum(gaps(cat[1415]))
    print('prior marked five-click forms:',len(calibration),'first-gap range (s):',tuple(round(x,4)for x in g))
    print('calibration floors [first,second]:',amp.round(4).tolist())
    codes=[i for i in EARLIER if cat[i]['guy_coda_type']==cat[i]['decision_tree_coda_type']=='1+1+3']+[1415]
    out={}
    for i in sorted(set(codes+list(range(1396,1400)))):
        t,s=score(i);end=.5+sum(gaps(cat[i]))
        centers={'after_first':.5+sec,'before_fifth':end+before} if i in codes else {'at_marked_start':.5}
        for key,cc in centers.items():
            for w in [.05,.10,.25]:out[i,key,w]=assess(s,t,cc,w,g,amp)
    for key in ['after_first','before_fifth']:
        for w in [.05,.10,.25]:print(key,w,[(i,out[i,key,w])for i in codes])
    print('other four known wearer starts at own clock:',[out[i,'at_marked_start',.05]for i in range(1396,1400)])
    if history:preceding(data,cat,fetch)
    if inject:
        # Sensitivity only: add two tapered 5-ms ORIGINAL pulses in memory at known
        # positions. Preserve their interchannel shapes and scale to each excerpt's
        # own envelope background. Not six new field experiments.
        donor=1362; _,_,noise=measures(data,donor,cat,rec);y=sound(data/f'S07/{donor}.wav')
        radius=round(.0025*FS);pieces=[]
        for p in (.5,.5+float(cat[donor]['ICI1'])):
            at=round(p*FS);v=y[at-radius:at+radius].astype(float)
            pieces.append((v-np.median(v,axis=0))*tukey(2*radius,.3)[:,None])
        counts={}; totals={}
        for i in codes:
            _,_,target=measures(data,i,cat,rec);scale=target[0]/noise[0]
            for mid in (.5+sec,.5+sum(gaps(cat[i]))+before):
                for jitter in (-.04,0.,.04):
                    for strength in (0.,.3,1.,1.5):
                        grp=(i==1415,strength);totals[grp]=totals.get(grp,0)+1
                        def add(raw):
                            for off,v in zip((0,.47),pieces):
                                j=round((mid+jitter+off)*FS)
                                raw[j-radius:j+radius]+=strength*scale*v
                            return raw
                        t,q,_=measures(data,i,cat,rec,add)
                        s=np.min(q/floor[:,None,:],axis=2)
                        v=assess(s,t,mid,.05,g,amp)
                        counts[grp]=counts.get(grp,0)+(v=='compatible')
        for grp,n in sorted(totals.items()):
            print('injection compatible / placements, known-return-window, scale:',counts[grp],n,*grp)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('data',type=Path)
    p.add_argument('--injection-check',action='store_true');p.add_argument('--preceding',action='store_true')
    p.add_argument('--fetch',action='store_true', help='fetch the four extra preceding recordings, if requested')
    a=p.parse_args();run(a.data,a.injection_check,a.preceding,a.fetch)
