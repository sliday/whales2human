"""Independent pulse-correlation and summary check for s07_pulse_shape.py."""
import argparse, csv, hashlib, math, wave
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt

FS=120000

def load_pcm(path):
    with wave.open(str(path),'rb') as w:
        assert w.getframerate()==FS and w.getnchannels()==2 and w.getsampwidth()==2
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)

def independent_ncc(x,y):
    # Explicit DFT/Fourier evaluation of the same cross-correlation interpolation.
    n=len(x); L=2*n; N=32; h=np.hanning(n)
    a=np.zeros(L); b=np.zeros(L)
    a[:n]=(x-x.mean())*h; b[:n]=(y-y.mean())*h
    k=np.arange(L//2+1); j=np.arange(L)
    basis=np.exp(-2j*np.pi*np.outer(k,j)/L)
    cross=(basis@a).conj()*(basis@b)
    q=np.arange(-n*N,n*N+1); use=np.abs(q)<=153
    phase=np.exp(2j*np.pi*np.outer(q[use]/(L*N),k[1:]))
    value=(cross[0]+2*np.real(phase@cross[1:]))/L
    den=math.sqrt(float(a@a)*float(b@b))
    return float(np.max(np.abs(value))/den) if den else 0.0

def polyphase_sensitivity(x,y):
    # Earlier, non-equivalent resampling/taper estimator retained as sensitivity only.
    x=resample_poly(x,32,1)*np.hanning(len(x)*32)
    y=resample_poly(y,32,1)*np.hanning(len(y)*32)
    x=x-x.mean(); y=y-y.mean()
    den=math.sqrt(float(x@x)*float(y@y))
    return max(abs(float(x[max(0,s):min(len(x),len(x)+s)] @ y[max(0,-s):min(len(y),len(y)-s)]))/den for s in range(-153,154))

def main():
    p=argparse.ArgumentParser(); p.add_argument('root',type=Path); p.add_argument('result',type=Path); a=p.parse_args()
    expected={}
    with a.result.open(encoding='utf-8') as f:
        for line in f:
            q=line.strip().split(',')
            if len(q)==7 and q[0].isdigit():
                expected[int(q[0]),int(q[2]),int(q[4])]=(float(q[3]),float(q[5]),float(q[6]),int(q[1]))
    if not expected: raise SystemExit('no event rows found')
    sos=butter(4,[2000,45000],fs=FS,btype='bandpass',output='sos')
    cache={}; groups=defaultdict(list); err=0.0; polyerr=0.0
    for (clip,mark,decoy),(cm,cd,delta,component) in expected.items():
        if clip not in cache:
            raw=load_pcm(a.root/'S07'/f'{clip}.wav')
            cache[clip]=(raw,sosfiltfilt(sos,raw,axis=0))
        raw,z=cache[clip]
        for center in (mark,decoy):
            if np.max(np.abs(raw[center-60:center+61])) >= .999*32767:
                raise SystemExit('clipped sample in a selected candidate window')
        am=independent_ncc(z[mark-60:mark+60,0],z[mark-60:mark+60,1])
        ad=independent_ncc(z[decoy-60:decoy+60,0],z[decoy-60:decoy+60,1])
        pam=polyphase_sensitivity(z[mark-60:mark+60,0],z[mark-60:mark+60,1])
        pad=polyphase_sensitivity(z[decoy-60:decoy+60,0],z[decoy-60:decoy+60,1])
        polyerr=max(polyerr,abs((pam-pad)-delta))
        err=max(err,abs((am-ad)-delta)); groups[component].append(am-ad)
    score={g:float(np.median(v)) for g,v in groups.items()}
    pos=sum(v>0 for v in score.values()); n=len(score)
    tail=sum(math.comb(n,k) for k in range(pos,n+1))/2**n
    # Resampling and finite-window edge conventions can move correlations slightly.
    if err>1e-10: raise SystemExit(f'exact DFT disagreement: max paired delta error {err:.6g}')
    summary=next(line.strip().split(',') for line in a.result.read_text(encoding='utf-8').splitlines() if line.startswith('summary,'))
    if int(summary[1])!=len(expected) or int(summary[2])!=n or int(summary[4])!=pos or abs(float(summary[6])-tail)>1e-12:
        raise SystemExit('summary count or exact sign tail mismatch')
    if abs(float(summary[3])-float(np.median(list(score.values()))))>0.02: raise SystemExit('median disagreement')
    print(f'exact DFT check: {len(expected)} event pairs, {n} components; max delta difference {err:.3g}; sign tail {tail:.12g}')
    print(f'polyphase sensitivity (non-equivalent taper/interpolation): max paired delta difference {polyerr:.8g}; not used for verification')
if __name__=='__main__': main()
