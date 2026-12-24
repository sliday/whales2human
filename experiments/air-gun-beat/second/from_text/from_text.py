import csv
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import fft, ndimage, signal

ROOT = Path(__file__).parent


def band(spec, n, rate, low, high, target):
    z = spec[int(low*n/rate):int(high*n/rate)]
    m = 1 << (max(2*len(z), int(np.ceil(n/rate/target))) - 1).bit_length()
    dt = n/rate/m
    w = round(target/dt)
    a = abs(fft.ifft(z * signal.windows.tukey(len(z), .1), m)) * (2*m/n)
    rms = np.sqrt(np.mean(a[:m//w*w].reshape(-1,w)**2, axis=1))
    times = (np.arange(len(rms))*w + (w-1)/2)*dt
    keep = (times >= 1) & (times <= n/rate-.5)
    return times[keep], rms[keep], w*dt


def shots(t, a, dt):
    y = ndimage.uniform_filter1d(np.log(a), 5, mode='nearest')
    y = np.clip(y-np.median(y), -1, 3)
    y -= y.mean()
    n = len(y)
    lo, hi = int(6/dt), int(16/dt)
    ac = np.correlate(y,y,'full')[n-1:] / np.arange(n,0,-1)
    k = lo + np.argmax(ac[lo:hi])
    half = round(k/2)
    if half >= lo:
        start = max(lo,half-15)
        best = start + np.argmax(ac[start:half+16])
        if ac[best] > .8*ac[k]:
            k = best
    if k in (lo,hi-1) or 4*k > n:
        return 0., np.array([]), 0., 0., 0.
    def cycle(p):
        u = np.arange(int((n-k)/p)+1)[:,None]*p + np.arange(k)
        return np.interp(u, np.arange(n), y).mean(axis=0)
    p = max(k+np.arange(-24,25)/4, key=lambda x: np.sum(cycle(x)**2))
    c = cycle(p)
    rise = 8.686*np.max(c-np.roll(c,15))
    s = np.argmax(np.roll(c,-1)-c)
    c = np.roll(c,-s)
    times, corrs = [], []
    for j in range(int(n/p)+1):
        starts = np.rint(s+j*p+np.arange(-20,21)).astype(int)
        starts = starts[(starts >= 0) & (starts+k//2 <= n)]
        if not len(starts):
            continue
        def corr(i):
            chunk = y[i:i+k]
            return np.corrcoef(chunk, c[:len(chunk)])[0,1]
        scores = [corr(i) for i in starts]
        b = np.argmax(scores)
        if starts[b]+k <= n:
            corrs.append(scores[b])
        elif scores[b] < .4:
            continue
        times.append(t[starts[b]])
    return p*dt, np.array(times), np.median(corrs), min(corrs), rise


def leakage(t, a, dt, stamps, interval):
    if not len(stamps):
        return 0.
    size = round(.05/dt)
    blocks = a[:len(a)//size*size].reshape(-1,size)
    level = 20*np.log10(np.median(blocks, axis=1))
    bt = t[::size][:len(level)] + .025
    bounds = np.r_[stamps[0]-interval, stamps, stamps[-1]+interval]
    bounds = bounds[(bounds >= bt[0]) & (bounds <= bt[-1])]
    if len(bounds) < 4:
        return 0.
    phase = np.arange(0,1,.05/interval)
    cycles = []
    for l,r in zip(bounds,bounds[1:]):
        use = (bt>=l) & (bt<r)
        cycles.append(np.interp(l+(r-l)*phase,bt[use],level[use]))
    avg = ndimage.uniform_filter1d(np.median(cycles,axis=0),5,mode='wrap')
    return max(abs(avg-np.median(avg)))


def peaks(t,a,dt):
    level = np.sqrt(ndimage.uniform_filter1d(a*a,4))
    size = round(2/dt)
    centers, medians = [], []
    for i in range(0,len(a),size):
        block = level[i:i+size]
        if len(block)>size/2:
            centers.append(t[i]+(len(block)-1)*dt/2)
            medians.append(np.median(block))
    height = 20*np.log10(level/np.interp(t,centers,medians))
    idx = signal.find_peaks(height,height=7,distance=.03/dt)[0]
    if len(idx)>400:
        idx = np.sort(idx[np.argsort(height[idx])[-400:]])
    return t[idx], height[idx]


def chain(t,h):
    n = len(t)
    reward = np.minimum(h,30)/15
    score = np.full((n,n),-np.inf)
    pace = np.zeros((n,n))
    prev = np.full((n,n),-1,int)
    start = reward.copy()
    end = reward.copy()
    restart = np.full(n,-1,int)
    last = np.full(n,-1,int)
    for i in range(n):
        gaps = t[i]-t[:i]
        pause = np.flatnonzero((gaps>2.2)&(gaps<=10))
        if len(pause):
            j = pause[np.argmax(end[pause])]
            if end[j]>4:
                start[i] += end[j]-4
                restart[i] = j
        end[i] = start[i]
        before = np.flatnonzero(np.isfinite(score[:i,i]))
        if len(before):
            j = before[np.argmax(score[before,i])]
            if score[j,i]>end[i]:
                end[i], last[i] = score[j,i], j
        after = np.flatnonzero((t-t[i]>=.35)&(t-t[i]<=2.2))
        if not len(after):
            continue
        cost = np.minimum(.5*((h[after]-h[i])/5)**2,3)
        for missed in (0,1):
            logd = np.log((t[after]-t[i])/(1+missed))
            value = np.full(len(after),start[i]-1)
            par = np.full(len(after),-1,int)
            if len(before):
                change = (logd-pace[before,i,None])/.1
                options = score[before,i,None]-np.minimum(.5*change**2,4)
                b = options.argmax(axis=0)
                v = options[b,np.arange(len(after))]
                better = v>value
                value[better], par[better] = v[better], before[b[better]]
            value += reward[after]-cost-1.5*missed
            win = value>score[i,after]
            cols = after[win]
            score[i,cols], pace[i,cols], prev[i,cols] = value[win], logd[win], par[win]
    i = np.argmax(end)
    path = []
    while i>=0:
        j = last[i]
        while j>=0:
            path.append(i)
            i,j = j,prev[j,i]
        path.append(i)
        i = restart[i]
    return end.max(), t[path[::-1]]


def whale(t,h,rng):
    if len(t)<25:
        return []
    value, clicks = chain(t,h)
    if len(clicks)<25 or clicks[-1]-clicks[0]<=20:
        return []
    if not .004<=np.median(abs(np.diff(np.log(np.diff(clicks)))))<=.15:
        return []
    for _ in range(5):
        moved = t+rng.uniform(-.5,.5,len(t))
        order = np.argsort(moved)
        if value < 1.5*chain(moved[order],h[order])[0]:
            return []
    return clicks


def encode(times,scale):
    ticks = np.rint(np.asarray(times)*scale).astype(int)
    assert np.all(np.diff(ticks)>0)
    return ' '.join(map(str,np.diff(ticks,prepend=0)))


def analyze(file,scale,rng):
    x, rate = sf.read(ROOT/'sound'/file)
    x -= x.mean()
    spectrum = fft.rfft(x)
    low = band(spectrum,len(x),rate,40,160,.02)
    high = band(spectrum,len(x),rate,4000,16000,.00025)
    interval, stamps, med, least, rise = shots(*low)
    loud, quiet = 20*np.log10(np.percentile(low[1],[98,10])*scale)
    leak = leakage(*high,stamps,interval)
    clicks = whale(*peaks(*high),rng)
    conditions = med>=.65, least>=.4, rise>=3, len(stamps)>=4
    return dict(file=file,interval=interval,shots=encode(stamps,1000),median_corr=med,
                min_corr=least,rise_db=rise,count=len(stamps),has_shots=int(all(conditions)),
                leak_db=leak,clicks=encode(clicks,10000),loud=loud,quiet=quiet)


if __name__ == '__main__':
    rng = np.random.default_rng(2184)
    with (ROOT/'files.csv').open() as manifest, (ROOT/'first.csv').open('x') as out:
        for i,row in enumerate(csv.DictReader(manifest)):
            result = analyze(row['file'],float(row['full_scale_upa']),rng)
            if not i:
                writer = csv.DictWriter(out,fieldnames=result)
                writer.writeheader()
            writer.writerow(result)
            print(i+1,result['interval'],result['count'],len(result['clicks'].split()),result['leak_db'],flush=True)
        assert i==8
