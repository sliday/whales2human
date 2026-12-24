"""Do other channels support the proposed paths? Isolated CPython, NumPy, SciPy."""
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

FS = 500000
FRAME = 150                    # symmetric half-length, samples
FILE = "1706_20170719_004046_861"
OFFSET = 37                    # seconds cropped before processing
GROUPS = ((417,418),(420,421),(429,430,431))
EDGES = [(417,418),(420,421),(429,431),(430,431)]
PINS = {
    "H1539/hawaii-codas.csv":"04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "H1539/hawaii-codas-minutes.csv":"f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8",
    "S08/"+FILE+".flac":"d6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda",
}


def check(root):
    for name,pin in PINS.items():
        path = root/name
        if path.is_symlink() or not path.is_file() or path.stat().st_size>200000000:
            raise ValueError("Check file")
        with path.open("rb") as f:
            if sha256(f.read()).hexdigest()!=pin:
                raise ValueError("Check digest")


def catalog(root):
    def records(suffix):
        with (root/("H1539/hawaii-codas"+suffix+".csv")).open() as f:
            return list(csv.DictReader(f))
    minute, = [r for r in records("-minutes") if r["file"]==FILE]
    base = Decimal(minute["start"])+OFFSET
    assert base==2446+OFFSET
    raw = records("")
    marks,delays = {},{}
    for group in GROUPS:
        for i in group:
            row = raw[i-2]
            assert row["encounter"]==minute["encounter"]
            t = (Decimal(row["start"])-base)*FS
            times = [int(t)]
            for g in row["gaps_ms"].split():
                times.append(times[-1]+int(Decimal(g)*500))
            marks[i] = times
            delays[i] = float(row["delay_ms"])*500
            assert len(times)==int(row["clicks"])
    return marks,delays


def filter_audio(x):
    sos = butter(4,(3000,20000),btype="bandpass",fs=FS,output="sos")
    return sosfiltfilt(sos,x)


def match(ref,signal,center,width):
    """Signed cosine. The template and each trial have length 300."""
    lo,hi = center-width-FRAME,center+width+FRAME
    if lo<0 or hi>len(signal):
        return None
    trial = signal[lo:hi]
    sums = np.r_[0.,np.cumsum(trial**2)]
    energy = sums[len(ref):]-sums[:-len(ref)]
    norm = np.sqrt(np.maximum(0,(ref@ref)*energy))
    r = np.divide(np.correlate(trial,ref),norm,
                  out=np.zeros_like(norm),where=norm>0)
    k = int(r.argmax())
    alt = r[np.abs(np.arange(len(r))-k)>30].max()
    return center-width+k,float(r[k]),float(r[k]-alt)


def projection(d):
    # Phone 6 relative to 4, then 1 relative to 6, then 2 relative to 1.
    return tuple(round(d*v/(-36.56)) for v in (1.96,-40.50,.98))


def find6(z,t,delay,width):
    start = t+projection(delay)[0]
    if start-width<FRAME or start+width+FRAME>=len(z):
        return None
    return start-width+int(abs(z[start-width:start+width+1]).argmax())


def test_mark(audio,t,d,width=750,shift=0,plant=False):
    a,b,z = audio
    u = find6(z,t,d,width)
    if u is None:
        return None
    ref = z[u-FRAME:u+FRAME]
    _,long,short = projection(d)
    s = u+long+shift
    # Copy only the local span. Include all locations possible on phone 2.
    margin = width+400+FRAME
    if s-margin<0 or s+margin>len(a):
        return None
    y,w = a[s-margin:s+margin],b[s-margin:s+margin]
    if plant:
        y,w = y.copy(),w.copy()
        for h,diff in ((y,0),(w,short)):
            h[margin+diff-FRAME:margin+diff+FRAME] += .5*ref
    v,r,g = match(ref,y,margin,width)
    k,q,h = match(y[v-FRAME:v+FRAME],w,v,400)
    ok = r>=.60 and q>=.60 and min(g,h)>=.04 and abs(k-v-short)<=50
    local = z[max(0,u-25000):u+25000]
    rms = np.sqrt(np.mean(local**2))
    peak = abs(z[u])/rms if rms else 0
    return ok,u,v-margin,k-v-short,r,g,q,h,peak


def synthetic():
    m = 100000
    rng = np.random.default_rng(81459)
    a,b,z = rng.normal(0,.01,(3,m))
    ref = filter_audio(rng.normal(size=300)*np.hanning(300))
    ref[150] = abs(ref).max()+.02
    t,d = m//2,5000
    rear,long,short = projection(d)
    u = t+rear+6
    v = u+long-22
    def add(x,j):
        x[j-FRAME:j+FRAME] += ref
    add(z,u)
    add(a,v)
    assert not test_mark((a,b,z),t,d)[0]
    add(b,v+short+4)
    obs = test_mark((a,b,z),t,d)
    assert obs[0] and obs[1:4]==(u,-22,4)
    assert not test_mark((a,b,z),t,-d)[0]
    add(a,v+420)
    assert not test_mark((a,b,z),t,d)[0]
    assert test_mark((a,b,z),t,d,shift=-30000,plant=True)[0]
    print("synthetic checks passed")


def replay(audio,marks,delays):
    for width in (750,375,1500):
        clean = {}
        for group in GROUPS:
            for i in group:
                hits,unique = [],[]
                for j,t in enumerate(marks[i]):
                    x = test_mark(audio,t,delays[i],width)
                    assert x is not None
                    rivals = [test_mark(audio,t,delays[k],width) for k in group if i!=k]
                    hits.append(int(x[0]))
                    unique.append(int(x[0] and all(r and not r[0] for r in rivals)))
                    if width==750 and j<3:
                        print("mark",i,j+1,"own and unique",hits[-1],unique[-1],
                              "errors us",2*x[2],2*x[3],"r gaps and peak",
                              *(round(r,4) for r in x[4:]))
                clean[i] = all(hits[:3]),all(unique[:3])
                print("width",width,i,"pass",''.join(map(str,hits)),
                      "unique",''.join(map(str,unique)))
        for k in (0,1):
            print("edges",width,k,[(i,j) for i,j in EDGES if clean[i][k] and clean[j][k]])
    for delay in (-.25,.25,-.50,.50,-1,1):
        for plant in ([False,True] if delay==-.25 else [False]):
            available = matched = actual = full = triples = 0
            opening = 0
            for i in marks:
                flags = []
                for t in marks[i]:
                    obs = test_mark(audio,t,delays[i],shift=round(delay*FS),plant=plant)
                    if obs is not None:
                        available += 1
                        matched += obs[0]
                        actual += test_mark(audio,t,delays[i])[0]
                    flags.append(None if obs is None else obs[0])
                opening += sum(bool(b) for b in flags[:3])
                full += None not in flags[:3]
                triples += all(flags[:3])
            print("displacement",delay,plant,available,matched,"actual",actual,
                  "first three",opening,"complete prefixes",full,triples)
    z = audio[-1]
    for i,j in ((420,421),(420,420),(421,421)):
        peaks = [[find6(z,t,delays[k],750) for t in marks[k]] for k in (i,j)]
        pairs = [(0,0),(1,2)] if i!=j else [(0,r) for r in range(1,len(marks[i]))]
        for x,y in pairs:
            s,t = peaks[0][x],peaks[1][y]
            k,r,gap = match(z[s-FRAME:s+FRAME],z,t,1000)
            print("waveform",i,x+1,j,y+1,"peak gap ms",round((k-s)/500,4),
                  "r and margin",round(r,4),round(gap,4))


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    synthetic()
    if len(sys.argv)>1:
        root = Path(sys.argv[1])
        check(root)
        times,directions = catalog(root)
        n = (60-OFFSET)*FS*12
        raw = sys.stdin.buffer.read(n+1)
        if len(raw)!=n or sha256(raw).hexdigest()!=(
                "bfa6871aa4d353ff81fb86652ae425bdcaa0e99f6bb156c5628d6a1500df1d55"):
            raise ValueError("Decode the final 23 s, six-channel 16-bit little-endian")
        signal = np.frombuffer(raw,"<i2").reshape(-1,6)
        replay([filter_audio(signal[:,j]) for j in (0,1,5)],times,directions)
