"""Run the finder forward, backward and with shuffled gaps on every cut; write clicks and candidates."""
import csv,sys,json,pathlib,numpy as np,soundfile as sf
from multiprocessing import Pool
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import finder as F
def rate(r,sib):  # a channel with an odd header takes its siblings' rate
    return sib.get((r['tape'],r['cue'],r['frames']),int(r['rate_flac']))
def one(a):
    r,fs=a; x,_=sf.read(f"flac/{r['id']}.flac"); out=[]; 
    if x.ndim>1: x=x[:,0]
    if len(x)<fs*.12: return dict(id=r['id'],fs=fs,dur=len(x)/fs,n=[0],fw=[],bw=[],sh=None)
    pack=lambda C:[dict(t=np.round(c['t'],3).tolist(),closed=c['closed'],band=c['band'],drop=c['drop'],lv=np.round(c['lv'],1).tolist()) for c in C]
    K,C,T=F.scan(x,fs); _,B,_=F.scan(x[::-1],fs); sh=None
    rng=np.random.default_rng(int(r['id'][:5])*1000+len(x)%997); t,lv,_=max(K,key=lambda k:len(k[0]))
    if len(t)>=8:
        real=sum(c['closed'] for c in F.pick(F.candidates(t,lv,T))); s=[]
        for _ in range(200):
            q=t[0]+np.r_[0,np.cumsum(rng.permutation(np.diff(t)))]; s.append(sum(c['closed'] for c in F.pick(F.candidates(q,rng.permutation(lv),T))))
        sh=[real,float(np.mean(s)),float(np.mean(np.array(s)>=real))]
    return dict(id=r['id'],fs=fs,dur=T,n=[len(k[0]) for k in K],fw=pack(C),bw=pack(B),sh=sh,ck=[np.round(k[0],3).tolist() for k in K])
if __name__=='__main__':
    R=[r for r in csv.DictReader(open('tech.csv'))]; R4=[r for r in R if r['nc']=='4']; have={(r['tape'],r['cue']) for r in R if r['nc'].startswith(('41','44'))}
    G={}
    for r in R: G.setdefault((r['tape'],r['cue'],r['frames']),[]).append(int(r['rate_flac']))
    sib={k:max(set(v),key=v.count) for k,v in G.items() if len(v)>2}
    J=[(r,rate(r,sib)) for r in R if r['nc']!='4']
    print('four-channel files',len(R4),'without single channels',[r['id'] for r in R4 if (r['tape'],r['cue']) not in have],'odd rates',[(r['id'],r['rate_flac'],f) for r,f in J if f!=int(r['rate_flac'])],file=sys.stderr)
    with Pool(int(sys.argv[1])) as p, open('scan.jsonl','w') as o:
        for d in p.imap_unordered(one,J,chunksize=4): o.write(json.dumps(d)+'\n')
