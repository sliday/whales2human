import json
from pathlib import Path
import sys
from zlib import crc32

import numpy as np
import soundfile as sf
from scipy import fft, signal, ndimage

ROOT = Path(__file__).parent


def bands(x, r):
    n = fft.next_fast_len(len(x), real=True)
    centered = (x - x.mean(dtype=np.float64)).astype(np.float32)
    spec = fft.rfft(centered, n)
    for lo, hi, spacing, w in [(40, 160, .020, 8), (2000, 3800, .00025, 2)]:
        a, b = int(lo*n/r), int(hi*n/r)
        m = 1 << int(np.ceil(np.log2(max(2*(b-a), n/r/spacing))))
        lines = spec[a:b] * signal.windows.tukey(b-a, .1).astype(np.float32)
        amp = np.abs(fft.ifft(lines, m)) * (2*m/n)
        amp = np.sqrt((amp**2).reshape(-1, w).mean(axis=1))
        times = (np.arange(len(amp))*w + (w-1)/2) * (n/r/m)
        start = times.searchsorted(1.)
        end = times.searchsorted(len(x)/r-.5, side='right')
        yield times[start:end], amp[start:end], w*n/r/m


def middle(x, length):
    full, tail = divmod(len(x), length)
    med = np.median(x[:full*length].reshape(full, length), axis=1)
    if tail > length/2:
        med = np.append(med, np.median(x[-tail:]))
    return np.interp(np.arange(len(x)), (np.arange(len(med))+.5)*length, med)


def corr(a, b):
    a = a - a.mean(axis=-1, keepdims=True)
    b = b - b.mean(axis=-1, keepdims=True)
    return (a*b).sum(axis=-1) / np.sqrt((a*a).sum(axis=-1)*(b*b).sum(axis=-1))


def shots(t, amp, step):
    z = ndimage.uniform_filter1d(np.log(amp), 5, mode='nearest')
    y = np.clip(z - middle(z, round(30/step)), -1, 3)
    n = len(y)
    zero = y-y.mean()
    ac = signal.correlate(zero, zero, mode='full', method='fft')[n-1:] / np.arange(n, 0, -1)
    lo, hi = int(6/step), int(16/step)
    k = int(lo+np.argmax(ac[lo:hi]))
    half = round(k/2)
    if half >= lo:
        left = max(lo, half-15)
        alt = int(left + np.argmax(ac[left:half+16]))
        if ac[alt] > .8*ac[k]:
            k = alt
    cycles = np.lib.stride_tricks.sliding_window_view(y, k)
    starts = np.arange(0, n-3*k, k//4)
    quality = corr(cycles[starts], cycles[starts+k])+corr(cycles[starts+k], cycles[starts+2*k])
    seed = int(starts[quality.argmax()])
    initial = cycles[seed+np.arange(3)*k].mean(axis=0)

    def align(center, width, model):
        places = np.rint(center+np.arange(-width, width+1)).astype(int)
        places = places[(places>=0) & (places<len(cycles))]
        if not len(places):
            return None, None
        coeff = corr(cycles[places], model)
        best = coeff.argmax()
        return places[best], coeff[best]

    found = {0: seed}
    for direction in (1, -1):
        model, period, pos, number, misses = initial, k, seed, 0, 0
        while misses < 3:
            number += direction
            expected = pos+direction*period
            match, like = align(expected, 25, model)
            if match is None:
                break
            if like >= .4:
                if not misses:
                    period += .2*(abs(match-pos)-period)
                model = .9*model+.1*cycles[match]
                pos = found[number] = match
                misses = 0
            else:
                pos = expected
                misses += 1
    if len(found) < 3:
        return np.array([]), np.array([], dtype=int), 0., 0.
    nums = np.array(sorted(found))
    places = [found[i] for i in nums]
    mean = cycles[places].mean(axis=0)
    places = np.array([align(i, 10, mean)[0] for i in places])
    mean = cycles[places].mean(axis=0)
    offset = np.argmax(np.roll(mean, -1)-mean)
    like = np.median(corr(cycles[places], mean))
    rise = np.max(mean-np.roll(mean, 15))*8.686
    return t[places+offset], nums-nums[0], round(float(like), 3), round(float(rise), 2)


def leakage(t, amp, step, times, nums):
    length = round(.05/step)
    count = len(amp)//length
    db = 20*np.log10(np.median(amp[:count*length].reshape(count, length), axis=1))
    centers = t[:count*length:length]+.025
    use = (centers>=times[0]) & (centers<=times[-1])
    values = np.clip(db-middle(db, 600), -3, 3)[use]
    phase = np.interp(centers[use], times, nums)

    def distance(k):
        bins = ((phase*(1+k/np.ptp(phase)) % 1)*20).astype(int)
        means = np.bincount(bins, values)/np.bincount(bins)
        return np.max(np.abs(means-np.median(means)))

    return round(float(distance(0)-np.mean([distance(i) for i in (-5,-4,-3,-2,2,3,4,5)])), 3)


def chain(t, h):
    # A state is a pair (previous, current); row n denotes a fresh stretch.
    n = len(t)
    reward = np.minimum(h/15, 2)
    score = np.full((n+1, n), -np.inf)
    pace = np.zeros_like(score)
    parent = np.full((n+1, n), -1, dtype=int)
    best = np.zeros(n)
    source = np.empty(n, dtype=int)
    for i in range(n):
        score[n, i] = reward[i]
        gaps = t[i]-t[:i]
        pauses = np.flatnonzero((gaps>2.2) & (gaps<=10))
        if pauses.size:
            p = pauses[best[pauses].argmax()]
            if best[p]>4:
                score[n, i] += best[p]-4
                parent[n, i] = p
        source[i] = score[:, i].argmax()
        best[i] = score[source[i], i]
        gaps = t[i+1:]-t[i]
        j = i+1+np.flatnonzero((gaps>=.35) & (gaps<=2.2))
        if not j.size:
            continue
        delta = np.log(t[j]-t[i])
        prev = np.flatnonzero(np.isfinite(score[:i, i]))
        win = np.full(len(j), score[n, i]-1)
        parent[i, j] = n
        pace[i, j] = delta
        if prev.size:
            for missed in (0, 1):
                rate = delta-missed*np.log(2)
                cost = np.minimum(.5*((rate-pace[prev, i, None])/.1)**2, 4)
                options = score[prev, i, None]-cost-1.5*missed
                idx = options.argmax(axis=0)
                top = options[idx, np.arange(len(j))]
                use = top>win
                win[use] = top[use]
                parent[i, j[use]] = prev[idx[use]]
                pace[i, j[use]] = rate[use]
        score[i, j] = win+reward[j]-np.minimum(.5*((h[j]-h[i])/5)**2, 3)
    end = best.argmax()
    i, j = source[end], end
    chosen = []
    while j >= 0:
        chosen.append(j)
        if i == n:
            j = parent[n, j]
            if j >= 0:
                i = source[j]
        else:
            i, j = parent[i, j], i
    return best[end], np.array(chosen[::-1])


def whale(t, amp, step, seed):
    level = np.sqrt(ndimage.uniform_filter1d(amp**2, round(.001/step), mode='constant'))
    db = 20*np.log10(level/middle(level, round(2/step)))
    peaks = signal.find_peaks(db, height=7, distance=round(.03/step))[0]
    if len(peaks)<25:
        return None
    if len(peaks)>400:
        peaks = np.sort(peaks[np.argsort(db[peaks])[-400:]])
    tc, q = t[peaks].round(4), db[peaks].round(1)
    h = 1.5*(q-5)
    score, ids = chain(tc, h)
    times = tc[ids]
    if len(ids)<25 or np.ptp(times)<=20:
        return None
    change = np.median(np.abs(np.diff(np.log(np.diff(times)))))
    if not .004<=change<=.15:
        return None
    rng = np.random.default_rng([20261223, seed])
    for _ in range(5):
        moved = tc + rng.uniform(-.5, .5, len(tc))
        order = moved.argsort()
        if score<=1.5*chain(moved[order], h[order])[0]:
            return None
    return dict(tc=times.tolist(), q=q[ids].tolist())


def rebuild(name):
    x, rate = sf.read(ROOT/'sound'/name, dtype='float32')
    low, high = bands(x, rate)
    times, nums, like, rise = shots(*low)
    p10, p98 = np.percentile(low[1], [10, 98])
    loud = round(float(20*np.log10(p98/p10)), 1)
    present = len(nums)>=20 and len(nums)>=.9*(nums[-1]+1) and like>=.65 and rise>=3
    leak = leakage(*high, times, nums) if present else 0
    t, amp, step = high
    seed = crc32(name.encode()) % 2**31
    edges = t.searchsorted(t[0]+np.arange(int((t[-1]-t[0])/61.4)+1)*61.4)
    pieces = [whale(t[a:b], amp[a:b], step, seed+i) for i, (a,b) in enumerate(zip(edges, edges[1:]))]
    assert len(pieces)==11 and np.all(np.diff(times)>0)
    return dict(shots=times.round(2).tolist(), numbers=nums.tolist(), like=like, rise=rise,
                loud=loud, leak=leak, pieces=pieces)


if __name__ == '__main__':
    names = (ROOT/'files.txt').read_text().splitlines()
    rows = {name: rebuild(name) for name in names}
    assert len(rows)==14
    with (ROOT/sys.argv[1]).open('x') as out:
        json.dump(rows, out, allow_nan=False, indent=2)
