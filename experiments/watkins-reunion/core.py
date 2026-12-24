"""Clean-room compact waveform-only recount of the 1972 putative two-role reunion.
Input decoded multichannel arrays and printed chart-to-recorder-time calibration.
No coda pulse-count/spacing priors, no coordinates, no receiver or true-distance labels.
"""
from itertools import combinations
import numpy as np
from scipy import fft, ndimage, signal

FS = 20000
LABELS = 'GHIJ'
PAIRS = list(combinations(range(4), 2))
SETTINGS = [((1300, 8500), 16, .005, .085),
            ((1800, 8000), 20, .025, .120),
            ((1000, 6500), 18, .040, .150)]

def match(ref, other, t, band, whiten=.8):
    """GCC around each strong own-channel pulse, allow alternative signed lags, no geographic prior."""
    n, n_fft = 3072, 4096
    m = round(t * FS)
    sl = slice(m - n // 2, m + n // 2)
    window = signal.windows.tukey(n, .29)
    a, b = fft.rfft(ref[sl] * window, n_fft), fft.rfft(other[sl] * window, n_fft)
    spectrum = b * a.conj()
    freq = fft.rfftfreq(n_fft, d=1 / FS)
    mask = (freq >= band[0]) & (freq <= band[1])
    amp = np.abs(spectrum)
    floor = max(np.quantile(amp[mask], .4), 1e-18)
    spectrum[mask] /= np.maximum(amp[mask], floor) ** whiten
    spectrum[~mask] = 0
    lags = np.arange(-round(FS * .055), round(FS * .055) + 1)
    score = np.abs(fft.irfft(spectrum, n_fft)[lags % n_fft])
    return lags / FS * 1000, score / max(score.max(), 1e-18)

def peaks(wave, windows, db, shrink, guard):
    energy = ndimage.uniform_filter1d(wave * wave, 9)
    floor = np.median(energy[FS:50 * FS:9])
    times = signal.find_peaks(energy, height=floor * 10 ** (db / 10), distance=round(FS * .045))[0] / FS
    result = []
    for i, (lo, hi) in enumerate(windows):
        valid = (times >= lo + shrink) & (times <= hi - shrink)
        for j, (a, b) in enumerate(windows):
            if j != i:
                valid &= (times < a - guard) | (times > b + guard)
        result.append(times[valid])
    return result

def median_lag(a, b, tt, band):
    if len(tt) < 3:
        return None
    scores = [match(a, b, t, band) for t in tt]
    grid = scores[0][0]
    score = np.stack([item[1] for item in scores])
    pooled = np.median(ndimage.maximum_filter1d(score, round(.9 / (grid[1]-grid[0]))+1, axis=1), axis=0)
    local = abs(grid - grid[np.argmax(pooled)]) <= .55
    return float(np.median(grid[local][np.argmax(score[:,local], axis=1)]))

def compare(vectors, centers):
    """Only compare even spans bracketed by two scored odd spans. Missing is not zero."""
    results = {}
    for even in range(1,18,2):
        odd = np.arange(0,19,2)
        j = np.searchsorted(centers[odd], centers[even])
        if j == 0 or j == len(odd):
            continue
        lo, hi = odd[j-1], odd[j]
        v = vectors[[lo,even,hi]]  # the three windows may not supply both views everywhere
        if not np.isfinite(v).all():
            results[str(even+1)] = None
            continue
        u = (centers[even]-centers[lo])/(centers[hi]-centers[lo])
        diff = v[1] - ((1-u)*v[0] + u*v[2])
        interval_min = np.maximum(0,np.maximum(np.minimum(v[0],v[2])-v[1],v[1]-np.maximum(v[0],v[2])))
        interval_max = np.maximum(abs(v[0]-v[1]),abs(v[1]-v[2]))
        omit = [max(abs(d) for p,d in zip(PAIRS,diff) if m not in p) for m in range(4)]
        results[str(even+1)] = [round(abs(diff).max(),3),round(interval_min.max(),3),
                                round(interval_max.max(),3),[round(x,3) for x in omit]]
    return results

def measure(raw,windows):
    # Original signed PCM. No channel shift or use of transmitter or putative receiver positions.
    down = [signal.resample_poly(raw[i].astype(float)/32768,1,2) for i in LABELS]
    outputs=[]
    for band,db,shrink,guard in SETTINGS:
        sos = signal.butter(4,band,btype='bandpass',fs=FS,output='sos')
        w=[signal.sosfilt(sos,z) for z in down]
        tt=[peaks(z,windows,db,shrink,guard) for z in w]
        vectors=np.full((19,6),np.nan)
        reciprocity=[]
        for k in range(19):
            errors=[]
            for n,(i,j) in enumerate(PAIRS):
                f=median_lag(w[i],w[j],tt[i][k],band)
                b=median_lag(w[j],w[i],tt[j][k],band)
                if f is not None and b is not None:
                    vectors[k,n]=(f-b)/2
                    errors.append(abs(f+b))
            reciprocity.append(round(np.median(errors),3) if errors else None)
        outputs.append({'band_hz':list(band),'threshold_db':db,'own_shrink_s':shrink,'other_guard_s':guard,
                        'counts_per_bar_min_max_over_mics':[[min(map(len,x)),max(map(len,x))] for x in zip(*tt)],
                        'median_reciprocity_error_ms_per_bar':reciprocity,
                        'source_fingerprint_disparity_ms':compare(vectors,windows.mean(1))})
    return outputs

def synthetic_check():
    rng=np.random.default_rng(1972)
    ref=rng.normal(0,1,2*FS)
    for ms in (-13.4,0,4.7,11.25):
        shift=round(ms*FS/1000)
        other=np.roll(ref,shift)
        grid,score=match(ref,other,1,(1300,8500))
        assert abs(grid[np.argmax(score)]-ms) < .051
    # Two radically separated collinear sources can have functionally indistinguishable fingerprints.
    h=np.array([[0.,0,0],[25,0,0],[0,25,0],[0,0,25]])
    q=np.array([1.,1.,.5]);q/=np.linalg.norm(q)
    a,b=1000*q,2000*q
    get=lambda s:np.array([(np.linalg.norm(s-h[j])-np.linalg.norm(s-h[i]))/1500*1000 for i,j in PAIRS])
    result=float(abs(get(a)-get(b)).max())
    assert result < .1
    return {'toy_separation_m':1000,'max_receiver_lag_disparity_ms':round(result,6)}
