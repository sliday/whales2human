"""Register printed Fig. 8 using time only. Hide 25–40 printed seconds completely at fit time."""
import numpy as np
from scipy import fft, ndimage, signal
from pathlib import Path
import subprocess

TRAIN = ((4.,24.5),(40.5,48.5))
HOLDOUT = ((25.5,39.5),)

def envelope(pcm):
    """Band-limited pulse energy in 400 Hz frames, native demultiplexed audio at 40 kHz."""
    sos=signal.butter(3,(2200,13000),btype='bandpass',fs=40000,output='sos')
    y=signal.sosfilt(sos,pcm.astype(float)/32768)
    frames=y[:len(y)//100*100].reshape(-1,100)
    return np.log1p(100*np.sqrt(np.mean(frames**2,axis=1)))

def long_envelope(file):
    """Stream the 19-minute comparison at 32 kHz rather than load a huge raw array."""
    cmd=['ffmpeg','-v','error','-nostdin','-i',str(file),'-af','highpass=f=2500,lowpass=f=12000',
         '-ac','1','-ar','32000','-f','f32le','-']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE);chunks=[];rest=b''
    while data:=p.stdout.read(80*4*2048):
        data=rest+data;end=len(data)//320*320;rest=data[end:]
        if end:
            frames=np.frombuffer(data[:end],'<f4').reshape(-1,80)
            chunks.append(np.sqrt(np.mean(frames.astype(float)**2,axis=1)))
    if p.wait(): raise RuntimeError('ffmpeg decode failed')
    return np.log1p(100*np.concatenate(chunks))

def activity(x,out_hz=40):
    """Local probability-free pulse-train indicator. No chart positions, pulse count or labels used."""
    floor=np.repeat([np.median(x[i:i+4000]) for i in range(0,len(x),4000)],4000)[:len(x)]
    ix=signal.find_peaks(x,height=floor+.35,distance=5)[0]
    a=np.zeros(len(x));a[ix]=np.clip(x[ix]-floor[ix]-.25,0,1)
    peaks=ndimage.maximum_filter1d(a,11);result=np.zeros(len(x))
    for interval in range(20,94,2):  # 50–230 ms between regular impulses
        hits=np.sort(np.stack([np.roll(peaks,j*interval) for j in [-2,-1,0,1,2]]),axis=0)
        result=np.maximum(result,.8*hits[1]+.2*hits[0])
    result[:800]=0;result[-800:]=0
    result=ndimage.gaussian_filter1d(result,34)
    width=400//out_hz
    return np.max(result[:len(result)//width*width].reshape(-1,width),axis=1)

def template(boxes,rate,hz,blocks):
    t=np.arange(round(50*rate*hz))/(rate*hz);use=np.zeros(len(t),bool);q=np.zeros(len(t))
    for lo,hi in blocks:
        ix=np.where((t>=lo)&(t<hi))[0];a=t[ix];occ=np.zeros(len(a))
        for left,right in boxes:
            occ[(a>=left)&(a<=right)]=1
        q[ix]=ndimage.gaussian_filter1d(occ,max(.6,.11*rate*hz),mode='nearest')
        use[ix]=True
    q[use]-=q[use].mean()
    return q,use

def search(y,boxes,rates,hz=40,keep_count=5):
    candidates=[]
    for rate in rates:
        q,use=template(boxes,rate,hz,TRAIN);lo,hi=np.where(use)[0][[0,-1]]
        q=q[lo:hi+1];k=use[lo:hi+1].astype(float)
        if len(q)>len(y):continue
        sm=signal.correlate(y,k,'valid',method='fft');sq=signal.correlate(y*y,k,'valid',method='fft')
        score=signal.correlate(y,q,'valid',method='fft')/(np.linalg.norm(q)*np.sqrt(np.maximum(sq-sm*sm/k.sum(),.006*k.sum())))
        for i in range(keep_count):
            j=int(np.argmax(score));candidates.append((float(score[j]),(j-lo)/hz,float(rate)))
            score[max(0,j-round(2.5*hz)):min(len(score),j+round(2.5*hz)+1)]=-99
    keep=[]
    for c in sorted(candidates,reverse=True):
        if all(abs(c[1]+26*c[2]-v[1]-26*v[2])>2.5 for v in keep):keep.append(c)
        if len(keep)==keep_count:break
    return keep

def register(y,boxes,hz=40):
    grid=np.arange(.45,2.151,.01)
    coarse=search(y,boxes,grid,hz)
    _,_,rate=coarse[0]
    truth,t,rate=search(y,boxes,np.arange(rate-.015,rate+.01501,.001),hz)[0]
    reverse=search(y,50-boxes[::-1,::-1],grid,hz)[0]
    # An executable leakage check: change every central box. The trained weights and mask must stay bit-identical.
    perturbed=boxes.copy()
    ix=(perturbed[:,0]>25)&(perturbed[:,1]<40)
    perturbed[ix]=[30.125,30.25]
    gold=template(boxes,rate,hz,TRAIN);redacted=template(perturbed,rate,hz,TRAIN)
    assert all(np.array_equal(a,b) for a,b in zip(gold,redacted))
    q,m=template(boxes,rate,hz,HOLDOUT);i=np.where(m)[0]
    j=i+round(t*hz)
    assert min(j)>=0 and max(j)<len(y)
    z=y[j]-np.mean(y[j])
    holdout=z@q[i]/(np.linalg.norm(z)*np.linalg.norm(q[i])+1e-15)
    return {'train_NCC':round(truth,5),'chart_zero_in_file_s':round(t,5),'clock_ratio':round(rate,5),
            'central_NCC':round(float(holdout),5),'reverse_train_NCC':round(reverse[0],5),
            'other_placement_train_NCC':round(coarse[1][0],5),'hidden_boxes_zero_influence':int(ix.sum())}
