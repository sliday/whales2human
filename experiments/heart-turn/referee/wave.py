exec(open('rate.py').read())
# beat waveform: DP beat picks from the envelope only (no axis information), then vector averages per part; odd/even split; template refine on ONE axis only and judge the others
from scipy.signal import find_peaks
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=10; lag=np.arange(-H,H+1)
def dp(f,per,a,b,al=30.):
    """Ellis-type beat tracker; per in samples (array)"""
    n=b-a; x=f[a:b]; D=np.full(n,-1e9); B=np.full(n,-1); 
    for i in range(n):
        p=per[a+i]; js=np.arange(max(0,i-int(1.7*p)),i-int(.55*p)); D[i]=x[i]
        if len(js):
            c=D[js]-al*np.log((i-js)/p)**2; m=c.argmax()
            if c[m]>0: D[i]+=c[m]; B[i]=js[m]
    i=int(n-int(per[b-1])+D[n-int(per[b-1]):].argmax()); o=[]
    while i>=0: o.append(i+a); i=B[i]
    return np.array(o[::-1])
def cc(u,v): return float((u*v).sum()/np.sqrt((u**2).sum()*(v**2).sum()))
def ave(y,b): 
    b=b[(b>H+3)&(b<len(y)-H-4)]; return y[b[:,None]+lag].mean(0)
def align(y,b,it=6,ax=2):
    """shift +-3 samples to correlate with running template on axis ax"""
    b=b[(b>H+6)&(b<len(y)-H-7)]; tp=y[b[:,None]+lag][:,:,ax]; 
    # start from the beat most correlated with the others over shifts
    tm=tp[np.abs(tp@tp.T).sum(1).argmax()]; s=b.copy()
    for _ in range(it):
        c=np.array([[y[q+d+lag,ax]@tm for d in range(-3,4)] for q in b]); s=b+c.argmax(1)-3; tm=y[s[:,None]+lag][:,:,ax].mean(0); tm=tm/np.linalg.norm(tm)
    return s,tm
if __name__=='__main__':
    rng=np.random.default_rng(1); fig,axs=plt.subplots(3,12,figsize=(30,8)); W={}
    from scipy.ndimage import uniform_filter1d as u
    for i,(k,j,s,L) in enumerate(rests(True)):
        A=seg(k,s,L)['Aw']; y,e=env(A,.7,4.6); y=np.clip(y*1e3,-6,6); z,t1,t2=turn_time(k,s,L); f=feat(env(A)[1]); T,r,*_=track(A,40.); per=600/np.interp(np.arange(len(A))/fs,T,r)
        bp1=dp(f,per,int(max(20,t1-260)*fs),int((t1-3)*fs)); bq=dp(f,per,int((t2+3)*fs),int(min(t2+300,L-22)*fs))
        # template learned on z in post, applied (z only) to pre; x,y are out of sample
        out=[];wv={}
        for axr in (2,1,0):
            sq,tm=align(y,bq,ax=axr); app=lambda b:np.array([q-3+np.argmax([y[q+d+lag,axr]@tm for d in range(-3,4)]) for q in b if H+4<q<len(y)-H-5])
            sp=app(bp1); wp,wq=ave(y,sp),ave(y,sq); wv[axr]=(wp,wq); ot=[a for a in range(3) if a!=axr]
            nu=[]
            for _ in range(200):
                rb=app(rng.integers(int(max(20,t1-260)*fs),int((t1-3)*fs),len(bp1))); nu.append(cc(ave(y,rb)[:,ot],wq[:,ot]))
            out.append((cc(wp[:,ot],wq[:,ot]),np.quantile(nu,.95),np.quantile(nu,.05),cc(wp[:,[axr]],wq[:,[axr]])))
        # split half within post
        sq,tm=align(y,bq); sh=cc(ave(y,sq[::2])[:,:2],ave(y,sq[1::2])[:,:2]); wp,wq=wv[2]; W[f'{k}_{s}']=(wp,wq)
        ib=lambda b:np.median(np.diff(b))/fs
        print(k,s,'n',len(bp1),len(bq),'rate from beats',np.round(60*fs/np.mean(np.diff(bp1[bp1>(t1-120)*fs])),2),np.round(60*fs/np.mean(np.diff(bq[bq<(t2+120)*fs])),2),'pp mg pre',np.round(np.ptp(wp,axis=0),2),'post',np.round(np.ptp(wq,axis=0),2),'| cc other axes (null5,95) trig z/y/x',[tuple(np.round((o[0],o[2],o[1]),2)) for o in out],'split-half',round(sh,2),flush=True)
        for a in range(3): axs[a,i].plot(lag/fs,wp[:,a],'b');axs[a,i].plot(lag/fs,wq[:,a],'r');axs[a,i].set_title(f'{k} {s} {"xyz"[a]}',fontsize=8);axs[a,i].set_ylim(-1.8,1.8)
    plt.tight_layout();plt.savefig('wave.png',dpi=45)
    ks=list(W); X=np.array([[cc(W[a][0],W[b][1]) for b in ks] for a in ks]); print('pre(row) vs post(col) whole-vector cc across rests');print(np.round(X,2))
