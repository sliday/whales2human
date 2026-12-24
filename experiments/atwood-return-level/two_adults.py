"""Independent transfer at a distant date: turn timing in an observer-identified pair.
Run with optional --fetch in a data folder outside git. No waveform, workbook or GPS is redistributed.
"""
import argparse, collections, csv, itertools, math
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, hilbert, correlate
from openpyxl import load_workbook
from inputs import ROOT, digest, retrieve, wav_meta

CAT = 'S01/DominicaCodas.csv'
CAT_PIN = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
REG = 'S82R-original.xlsx'
REG_PIN = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'
REC = '2005-02010101_processedSTEREO441-PIN-PUZ'
COL = '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55'
IDS = range(165, 197)
FS = 44100
PEER = {'5130':3.15, '5560':3.40}  # published coda estimates; two candidates in this episode only

def source(data, fetch):
    entries = dict(wav_meta(i) for i in IDS)
    entries[CAT] = (CAT_PIN, 'https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv')
    entries[REG] = (REG_PIN, 'https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx')
    retrieve(data, entries, fetch)
    cross = ROOT/'experiments/s07-join-audit/clip-rows.csv'
    if digest(cross) != COL:
        raise ValueError('Verify the upstream clip crosswalk.')
    idx = {int(r['clip']):int(r['line']) for r in csv.DictReader(cross.open())}
    allrows = dict(enumerate(csv.DictReader((data/CAT).open(encoding='utf-8-sig')),2))
    meta = {i:allrows[idx[i]] for i in IDS}
    book = load_workbook(data/REG, read_only=True, data_only=True)
    it = book['allcodas'].iter_rows(values_only=True); h = next(it); keys = ('codaNUM2018','REC','IDN','nClicks','Date','TsTo','Tag on + TsTo')
    ix = [h.index(k) for k in keys]
    rr = {}
    for row in it:
        n, rec, sub, nc, date, rel, tod = (row[j] for j in ix)
        if rec == REC:
            rr[int(n)] = str(sub), int(nc), str(date)[:10], rel, tod
    book.close()
    waves = {}
    for i, r in meta.items():
        fs,w = wavfile.read(data/f'S07/{i}.wav')
        if fs != FS or w.ndim != 1 or r['Date'] != '01/02/2005':
            raise ValueError((i, 'wrong source block'))
        if rr[int(r['codaNUM2018'])] != (r['IDN'], int(r['nClicks']), '2005-02-01', None, None):
            raise ValueError((i, 'source or click clock changed'))
        if r['IDN'] not in PEER:
            raise ValueError('Unexpected whale ID')
        waves[i]=w
    return meta, waves

def shared(a,b):
    """Offset b relative to a. Any supported offset must agree exactly everywhere the files overlap."""
    raw=a.tobytes(); found=set()
    # Nonperiodic anchors at 8ms intervals. Straddling the boundary costs at most 8ms.
    for j in range(0, len(b)-64+1, FS*8//1000):
        x=b[j:j+64]
        if int(x.max())-int(x.min())<8 or len(np.unique(x))<6: continue
        key=x.tobytes(); k=raw.find(key)
        if k<0 or k%a.itemsize or raw.find(key,k+1)>=0: continue
        off=k//a.itemsize-j; lo=max(0,-off);hi=min(len(b),len(a)-off)
        if hi-lo >= round(.032*FS) and np.array_equal(a[off+lo:off+hi],b[lo:hi]):
            found.add((off,hi-lo))
    if len(found)>1: raise ValueError('ambiguous acoustic clock')
    return next(iter(found)) if found else None

def gaps(row):
    return np.array([float(row[f'ICI{j}']) for j in range(1,int(row['nClicks']))])

def marks(w, g, band):
    y=sosfiltfilt(butter(4,band,fs=FS,btype='bandpass',output='sos'),w.astype(float))
    en=abs(hilbert(y));ns=np.r_[0,np.cumsum(g)]+.5
    def measure(dt):
        ts=[];scores=[]
        for t in ns+dt:
            k=round(t*FS);rad=round(.002*FS);j=k-rad+int(np.argmax(en[k-rad:k+rad+1]));ts.append(j)
            flank=np.r_[en[k-round(.030*FS):k-round(.015*FS)],en[k+round(.015*FS):k+round(.030*FS)]]
            scores.append(20*math.log10(max(en[j],1e-12)/max(np.percentile(flank,95),1e-12)))
        ts=np.array(ts);err=max(abs(np.diff(ts)/FS-g))
        return err,min(scores),ts
    err,snr,ts=max((measure(d) for d in [-.004,-.002,0,.002,.004]),key=lambda z:(z[0]<=.002,z[1],-z[0]))
    curves=[]
    for j in ts:
        v=y[j-round(.004*FS):j+round(.010*FS)].copy();v-=v.mean()
        curves.append(correlate(v,v,'full',method='fft')[len(v)-1:]/max(np.dot(v,v),1e-15))
    return ts/FS,snr,err,np.array(curves)

def label(curves, mask):
    if sum(mask)<3: return None,0.
    ac=np.median(curves[mask],axis=0);t=np.arange(len(ac))*1000/FS
    score={s:max(ac[abs(t-p)<=.060001]) for s,p in PEER.items()}
    votes=sorted(score,key=score.get,reverse=True)
    return votes[0],score[votes[0]]-score[votes[1]]

def fit_copy(a,b,max_rate=.03):
    """Minimax residual in seconds, allowing a constant delay or a changing delay (up to +/-3% scale)."""
    a=a-a[0];b=b-b[0]
    slopes=[1.-max_rate,1.+max_rate,1.]
    for i,j in itertools.combinations(range(len(a)),2):
        v=(b[i]-b[j])/(a[i]-a[j])
        if abs(v-1.)<=max_rate:slopes.append(v)
    return min(np.ptp(b-k*a)/2 for k in slopes), np.ptp(b-a)/2

def run(data,fetch,detail):
    meta,waves=source(data,fetch); E=[]
    for i,j in itertools.combinations(IDS,2):
        m=shared(waves[i],waves[j])
        if not m: continue
        off,n=m
        if off<0:i,j,off=j,i,-off
        E.append((i,j,off,n))
    if len({k for i,j,*_ in E for k in (i,j)})!=2*len(E):
        raise ValueError('Multiple physical edges now overlap; collapse into components first.')
    cache={(k,b):marks(waves[k],gaps(meta[k]),b) for k in IDS for b in [(1500,18000),(3000,13000),(2000,10000)]}
    out=[]
    for i,j,off,n in sorted(E):
        A=meta[i];B=meta[j];tests=[]
        for band in [(1500,18000),(3000,13000),(2000,10000)]:
            ta,sa,ea,ca=cache[i,band];tb,sb,eb,cb=cache[j,band];tb=tb+off/FS
            aa,bb=[min(abs(t-tb))>.008 for t in ta],[min(abs(t-ta))>.008 for t in tb]
            va,ma=label(ca,aa);vb,mb=label(cb,bb)
            strong=min(sa,sb)>=6 and max(ea,eb)<=.002 and min(ma,mb)>=.04 and va==A['IDN'] and vb==B['IDN']
            tests.append((int(sum(ta<tb[0])),(tb[0]-ta[0])*1000,(tb[0]-ta[-1])*1000,(tb[0]-ta[1])*1000,strong))
        aa,_,_,_=cache[i,(1500,18000)];bb,_,_,_=cache[j,(1500,18000)]
        errs=fit_copy(aa,bb) if len(aa)==len(bb) else (np.nan,np.nan)
        if len({x[0] for x in tests})>1: raise ValueError('Contributing-click count depends on band; report as ambiguous.')
        out.append(dict(i=i,j=j,A=A['CodaType'],B=B['CodaType'],N=tests[0][0],before5=-tests[0][2],v=all(v[-1] for v in tests)))
        if detail or (i,j) in [(174,185),(175,186),(167,165),(168,166),(194,172)]:
            print(f'{i}>{j} {A["IDN"]}>{B["IDN"]} {A["CodaType"]}>{B["CodaType"]} shared={n} before_entry={tests[0][0]} first/second/end-to-entry(ms)={tests[0][1]:.1f}/{tests[0][3]:.1f}/{tests[0][2]:.1f} independently-attributed={all(v[-1] for v in tests)} copy residual (scaled/fixed ms)={1000*errs[0]:.2f}/{1000*errs[1]:.2f}')
    print('Field source leads across physically joined excerpt pairs:', dict(sorted(collections.Counter(meta[z["i"]]["IDN"] for z in out).items())))
    print('All released originals by catalogued source:',dict(sorted(collections.Counter(meta[k]["IDN"] for k in IDS).items())))
    both=[z for z in out if z['A']==z['B']=='1+1+3']
    print(f'32 original excerpts; {len(E)} disjoint sample-identical pairs. Matched 1+1+3 forms: n={len(both)}; starts by # cues already arrived: {dict(sorted(collections.Counter(z["N"] for z in both).items()))}.')
    print('Restricted (both survive 3 band/role checks):',dict(sorted(collections.Counter(z['N'] for z in both if z['v']).items())))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('data',type=Path);ap.add_argument('--fetch',action='store_true');ap.add_argument('--detail',action='store_true');a=ap.parse_args();run(a.data,a.fetch,a.detail)
