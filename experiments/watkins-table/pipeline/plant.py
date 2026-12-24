"""Plant real Dominica gap patterns, with made-up clicks, into cuts where the finder saw no candidate. Writes planted sounds for the pictures and the share found."""
import csv,json,sys,pathlib,numpy as np,soundfile as sf
from multiprocessing import Pool
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import finder as F
from scipy.ndimage import median_filter
def click(fs,rng):
    n=int(fs*.02); y=np.zeros(n); ipi=rng.uniform(.0028,.0042); b=rng.standard_normal(int(fs*.0012))*np.hanning(int(fs*.0012))
    for k,a in enumerate((.6,1,.5,.25)):
        i=int(k*ipi*fs); y[i:i+len(b)]+=a*b[:max(0,n-i)]
    return y/np.abs(y).max()
def one(a):
    k,fs,g,db,seed=a; rng=np.random.default_rng(seed); x,_=sf.read(f'flac/{k}.flac'); x=x-x.mean(); T=len(x)/fs; t=np.r_[0,np.cumsum(g)]
    q=1.55*max(g); lo=q+.05; hi=T-t[-1]-q-.05
    if hi<=lo: return None
    t=t+rng.uniform(lo,hi); c=click(fs,rng); b=F.bands(fs)[-1]; e=F.envelope(x,fs,*b); m=median_filter(e,min(401,2*(len(e)//2)-1),mode='reflect')
    pk=F.envelope(np.r_[np.zeros(fs//5),c,np.zeros(fs//5)],fs,*b).max(); y=x.copy()
    for s in t:
        A=10**(db/20)*m[min(len(m)-1,int(s*1000))]/pk; i=int(s*fs); y[i:i+len(c)]+=A*c[:len(y)-i]
    _,C,_=F.scan(y,fs); hit=[v for v in C if len(v['t'])==len(t) and np.abs(v['t']-t).max()<.02 or (len(v['t'])==len(t) and np.abs(np.diff(v['t'])-g).max()<.008 and abs(v['t'][0]-t[0])<.03)]
    near=[v for v in C if v['t'][0]<t[-1] and v['t'][-1]>t[0]]
    if seed%9==0: sf.write(f'planted/{seed}.flac',np.clip(y/max(1,np.abs(y).max()),-1,1),fs)
    return dict(id=k,fs=fs,db=db,seed=seed,t=np.round(t,3).tolist(),hit=bool(hit),closed=any(h['closed'] for h in hit),near=bool(near),got=[len(v['t']) for v in near])
if __name__=='__main__':
    pathlib.Path('planted').mkdir(exist_ok=True); D=[json.loads(l) for l in open('scan.jsonl')]; E=[d for d in D if not d['fw'] and d['dur']>=2.5]
    P=[]
    for r in csv.DictReader(open('DominicaCodas.csv',encoding='utf-8-sig')):
        g=[float(r[f'ICI{i}']) for i in range(1,10)]; g=[v for v in g if v>0]
        if len(g)==int(r['nClicks'])-1>=2 and max(g)<=.5 and min(g)>.045: P.append(g)
    rng=np.random.default_rng(1); J=[]
    for s in range(900):
        d=E[rng.integers(len(E))]; J.append((d['id'],d['fs'],P[rng.integers(len(P))],(12,18,24)[s%3],s))
    with Pool(int(sys.argv[1])) as p: R=[r for r in p.imap_unordered(one,J) if r]
    json.dump(R,open('planted.json','w'))
    for db in (12,18,24):
        v=[r for r in R if r['db']==db]; print(db,'dB planted',len(v),'exact',round(np.mean([r['hit'] for r in v]),3),'closed',round(np.mean([r['closed'] for r in v]),3),'some candidate there',round(np.mean([r['near'] for r in v]),3))
    print('host cuts',len(E))
