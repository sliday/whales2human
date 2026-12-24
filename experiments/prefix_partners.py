"""Search for loud partners of a two-path account chosen after the first replay."""
from fractions import Fraction as Q
from hashlib import sha256
from math import floor, ceil
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
import sys
import numpy as np


def window(q, anchors, e):
    """Integer sample bounds. K applies to positive and negative intervals."""
    K = Q(1460,1440)**2
    low, high = [], []
    for x,y in anchors:
        products = [(q-x+u)*r for u in (-2*e,2*e) for r in (1/K,K)]
        low.append(y+min(products)-2*e)
        high.append(y+max(products)+2*e)
    a,b = max(low),min(high)
    return (floor(a),ceil(b)) if a<=b else None


def maxima(z, a, b, limit):
    """Inclusive search, ±50 ms centered RMS. Suppress neighbors after gating."""
    assert 25000<=a<=b<len(z)-25000
    t = np.abs(z[a-1:b+2])
    q = np.r_[0.,np.cumsum(z[a-25000:b+25001]**2)]
    rms2 = (q[50001:]-q[:-50001])/50001
    keep = (t[1:-1]>t[:-2]) & (t[1:-1]>=t[2:]) & (t[1:-1]**2>=limit**2*rms2)
    order = sorted(np.flatnonzero(keep)+a,key=lambda i:(-abs(z[i]),i))
    selected = []
    for i in order:
        if all(abs(i-j)>300 for j in selected):
            selected.append(int(i))
    return selected


def passes(w, sound, u, d):
    a,b,z = sound
    _,long,short = w.projection(d)
    f = w.FRAME
    t = z[u-f:u+f]
    v,r,g = w.match(t,a,u+long,750)
    k,q,h = w.match(a[v-f:v+f],b,v,400)
    return v-u if r>=.60 and q>=.60 and min(g,h)>=.04 and abs(k-v-short)<=50 else None


def synth():
    # Nominal x to y is a delay of 50. Reverse the map and extrapolate too.
    for q in (-300,25,1200):
        lo,hi = window(q,[(0,50),(100,150)],0)
        assert lo<=q+50<=hi
        lo,hi = window(q+50,[(50,0),(150,100)],0)
        assert lo<=q<=hi
    assert window(25,[(0,50),(100,1100)],5) is None
    z = np.zeros(100000)
    z[50000:50002] = 4
    z[50300],z[50302] = 3,2
    assert maxima(z,50000,50302,6)==[50000,50302]


def replay(w, sound, marks, delays):
    peaks, copies = {},{}
    for k in (420,421):
        peaks[k] = []
        for j,t in enumerate(marks[k]):
            ok,u,v,h,*_ = w.test_mark(sound,t,delays[k])
            assert ok and passes(w,sound,u,delays[k]) is not None
            peaks[k].append(u)
            if j==0:
                _,long,short = w.projection(delays[k])
                y = u+long+v
                f = w.FRAME
                copies[k] = [(x-u,s[x-f:x+f].copy())
                             for s,x in zip(sound,(y,y+short+h,u))]
    a,b = peaks[420],peaks[421]
    links = [(a[0],b[0]),(a[1],b[2])]
    shifts = [s*j*125000 for j in range(2,17) for s in (-1,1)]
    queries = [(421,x,links) for x in a[2:]] + [
        (420,b[j],[(y,x) for x,y in links]) for j in (1,3,4,5)]

    def search(k, bounds, limit, shift=0, amplitude=0, keep=None):
        if bounds is None:
            return False,False
        lo,hi = [t+shift for t in bounds]
        mid = (lo+hi)//2
        # The independent cutout covers RMS, search and inter-phone delays.
        start = lo-50000
        assert start>=0 and hi+50001<len(sound[0])
        clip = [s[start:hi+50001].copy() for s in sound]
        if amplitude:
            for channel,(offset,copy) in zip(clip,copies[k]):
                t = mid-start+offset
                channel[t-w.FRAME:t+w.FRAME] += amplitude*copy
        results = set()
        for u in maxima(clip[2],lo-start,hi-start,limit):
            x = passes(w,clip,u,delays[k])
            y = passes(w,clip,u,delays[421 if k==420 else 420])
            results.add((x is not None,y is not None))
            if keep is not None and x is not None and y is None:
                keep.append((u+start,x))
        return (True,False) in results, (False,True) in results

    extras = {}
    for level in (6,3):
        print('level',level,'selected sites',
              sum(search(k,(u-500,u+500),level)[0] for k in peaks for u in peaks[k]))
        for e in (125,500):
            windows = [(k,window(x,L,e)) for k,x,L in queries]
            print('e ms',e/500,'window lengths in samples',
                  [r[1]-r[0]+1 if r else None for k,r in windows])
            winners = [[] for _ in windows]
            observed = [search(k,r,level,keep=store) for (k,r),store in zip(windows,winners)]
            if e==125:
                extras[level] = winners
                # After the planned count. Can both apparent extra peaks correspond?
                print('extra peaks, time and 1 minus 6 us',
                      [[(2*u,2*x) for u,x in group] for group in winners])
                if level==6 and len(winners[3])==len(winners[5])==1:
                    (p,x),(q,y) = winners[3][0],winners[5][0]
                    K = Q(1460,1440)**2
                    gap_a,gap_b = 2*(q-p),2*(b[5]-b[3])
                    print('A and B gaps us',gap_a,gap_b,'minimum error us',
                          float((gap_a-K*gap_b)/(2*(1+K))))
                    j,k = a[1:3]
                    print('lag dip 1 minus 6 us',
                          2*passes(w,sound,j,delays[420]),2*x,
                          2*passes(w,sound,k,delays[420]),'ordered',j<p<k)
            print('target and exchanged',*[list(map(int,q)) for q in zip(*observed)])
            dis = [sum(search(k,r,level,shift=s)[0] for k,r in windows) for s in shifts]
            print('displaced',dis)
            for h in (.5,1.):
                print('injected',h,[int(search(k,r,level,amplitude=h)[0]) for k,r in windows])

    # Separate post hoc check of the actual positive windows, without rescoring.
    def stamp(u,x):
        return 2*int(u),2*int(u+x)
    anchors = [stamp(u,passes(w,sound,u,delays[k]))
               for k,chosen in [(420,a[:3]),(421,(b[0],b[2],b[3],b[5]))] for u in chosen]
    prime = extras[6][3]
    second = [x for x in extras[3][3] if x not in prime]
    last = extras[6][5]
    assert len(prime)==len(second)==len(last)==1 and last==extras[3][5]
    check(anchors,[stamp(*p) for p in prime+second+last])


US = 1_000_000
R = Q(73, 72)  # either direction between emission and arrival intervals
E = 250


def chord(x, y, lag):
    """x and y are triples of arrivals from the same three proposed emissions.

    lag is the measured middle x time minus another receipt of the same emission.
    Returns lower and upper bounds on the middle deficit in x−y, in microseconds.
    """
    a, d = x[1]-x[0], x[2]-x[0]
    b, h = y[1]-y[0], y[2]-y[0]
    pairs = ((a, d), (b, h))
    assert all(2*E < gap < span-2*E for gap, span in pairs)
    lo = max((gap-2*E)/(R**2*(span+2*E)) for gap, span in pairs)
    hi = min(R**2*(gap+2*E)/(span-2*E) for gap, span in pairs)
    assert 0 < lo <= hi < 1
    lower = b-a+min(lo*(d-h), hi*(d-h))-4*E

    # w bounds lambda*(1-lambda). S and T bound full emission and receipt spans.
    u = min(hi, max(lo, Q(1, 2)))
    w = u*(1-u)
    S = R*(min(d, h)+2*E)/US
    T = Q(max(d, h)+2*E, US)
    J = 5*w*(S*S+T*T)  # 10 m/s^2 for source and receiver
    D = 10*(S+T)        # 10 m/s for source and receiver
    r = Q(1450*(lag-2*E), US)
    assert 2*r > J
    upper = (2*J+w*D*D/(2*r-J))*US/1440
    return lower, upper


def check(anchors, candidates):
    """Inputs (phone 6 time, phone 1 time) in absolute integer microseconds.

    anchors in order A1,A2,A3,B1,B3,B4,B6. Candidates in order primary B4,
    extra 3 RMS B4 and primary B6, all on the proposed A route.
    """
    if not __debug__:
        raise ValueError("enable checks")
    a1, a2, a3, b1, b3, b4, b6 = anchors
    c4, c4extra, c6 = candidates
    err = ((c6[0]-c4[0])-R**2*(b6[0]-b4[0]))/(2*(1+R**2))
    assert err > E
    print("minimum us per pick, joint B4 B6", float(err))
    for label, p, q, m in (
        ("B4", (a2, c4, a3), (a2, c4, a3), c4),
        ("extra B4", (a2, c4extra, a3), (a2, c4extra, a3), c4extra),
        ("B6", (a1, a2, c6), (b1, b3, b6), a2),
    ):
        x = tuple(t[1] for t in p)
        y = tuple(t[1 if label == "B6" else 0] for t in q)
        low, high = chord(x, y, m[1]-m[0])
        assert low > high
        print(label, "required and allowed us", float(low), float(high))


def synthetic():
    # Static endpoints with the same lag on all three marks are feasible.
    low, high = chord((12000, 112000, 212000), (0, 100000, 200000), 12000)
    assert low <= 0 <= high
    low, high = chord((12000, 110000, 212000), (0, 100000, 200000), 10000)
    assert low > high


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Run without optimization')
    synth()
    synthetic()
    if len(sys.argv)>1:
        root = Path(sys.argv[1])
        name = Path(__file__).with_name('prefix_phones.py')
        pin = 'e106b737700fd3ae729658c8a1f630a43dffe7fbcaaf36a1b058686380659256'
        if (name.is_symlink() or not name.is_file() or name.stat().st_size>20000
                or sha256(name.read_bytes()).hexdigest()!=pin):
            raise ValueError('Check companion source')
        w = SimpleNamespace(**run_path(str(name)))
        w.check(root)
        times,directions = w.catalog(root)
        n = (60-w.OFFSET)*w.FS*12
        raw = sys.stdin.buffer.read(n+1)
        if len(raw)!=n or sha256(raw).hexdigest()!=(
                'bfa6871aa4d353ff81fb86652ae425bdcaa0e99f6bb156c5628d6a1500df1d55'):
            raise ValueError('Decode final 23 s as six-channel little-endian 16-bit PCM')
        signal = np.frombuffer(raw,'<i2').reshape(-1,6)
        replay(w,[w.filter_audio(signal[:,j]) for j in (0,1,5)],times,directions)
