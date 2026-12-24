exec(open('rate.py').read())
exec(open('lf.py').read().split("rate.py').read())")[1].split("print('channels'")[0])
from scipy.signal import hilbert
from scipy.stats import rankdata
rng=np.random.default_rng(3)
def plv(pb,ps,q): return np.abs(np.exp(1j*(pb-q*ps)).mean())
def test(eb,es,q,n=300):
    pb,ps=np.angle(eb),np.angle(es); N=len(pb); v=plv(pb,ps,q); u0=[plv(np.roll(pb,s),ps,q) for s in rng.integers(150,N-150,n)]; return v,np.mean(np.array(u0)>=v),np.median(u0)
C2=CH[:7]; res={'pre':[],'post':[],'none':[]}; rs={}
SW=[]
for k,j,s,L in rests():
    d=seg(k,s,L); A=d['Aw']; X=chans(d,A); T,r,*_=track(A,40.); 
    if k in TURNERS: z,t1,t2=turn_time(k,s,L); parts={'pre':(max(20,t1-260),t1-5),'post':(t2+5,min(t2+480,L-22))}
    else: parts={'none':(60,L-60)}
    for nm,(a,b) in parts.items():
        m=slice(int(a*fs),int(b*fs)); x=X[m]; r0=block(x[:,-1],0,b-a)[0]/60
        B=hilbert(bp(x,r0*.72,r0*1.35,2),axis=0); H2=hilbert(bp(x,r0*.33,r0*.67,2),axis=0)
        one=[test(B[:,7],B[:,c],1) for c in range(7)]; two=[test(B[:,7],H2[:,c],2) for c in range(7)]
        # sway frequency: spectral centroid & peak .05-.16
        fr,P=welch(x[:,[0,1,2,3]].T,fs=fs,nperseg=min(1000,len(x)),nfft=8192,detrend='linear'); w=(fr>.05)&(fr<.17); pk=fr[w][P[:,w].argmax(1)]; cen=(P[:,w]*fr[w]).sum(1)/P[:,w].sum(1)
        # amplitude of LF part locked to beat phase, mg / equivalent
        amp=[np.abs((B[:,c]*np.exp(-1j*np.angle(B[:,7]))).mean()) for c in range(7)]
        res[nm].append([[o[1] for o in one],[o[1] for o in two],[o[0]-o[2] for o in one],[o[0]-o[2] for o in two]]); rs[(k,s,nm)]=(r0,pk,cen); 
        print(k,s,nm,'beat/2 Hz',round(r0/2,3),'sway peak x,y,z,pitch',np.round(pk,3),'centroid',np.round(cen,3),'| 1:1 p',np.round([o[1] for o in one],2),'| 2:1 p',np.round([o[1] for o in two],2),'| locked amp',np.round(amp,2),flush=True)
for nm,v in res.items(): v=np.array(v); print(nm,C2,'\n mean excess PLV 1:1',np.round(v[:,2].mean(0),3),'n p<.05',(v[:,0]<.05).sum(0),'\n mean excess PLV 2:1',np.round(v[:,3].mean(0),3),'n p<.05',(v[:,1]<.05).sum(0),'of',len(v))
K=[q[:2] for q in rs if q[2]=='pre']; R1=np.array([rs[(*q,'post')][0]/rs[(*q,'pre')][0] for q in K]); 
for t,n in ((1,'peak'),(2,'centroid')):
    Q=np.array([rs[(*q,'post')][t]/rs[(*q,'pre')][t] for q in K]); print('ratio post/pre: beat',np.round(R1.mean(),3),'sway',n,'median',np.round(np.median(Q,0),3),'iqr',np.round(np.percentile(Q,[25,75],axis=0),2).tolist(),'corr of log ratios',np.round([np.corrcoef(rankdata(R1),rankdata(Q[:,c]))[0,1] for c in range(4)],2))
