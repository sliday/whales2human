exec(open('rate.py').read())
from scipy.signal import welch, coherence, detrend
from lib import track
from scipy.ndimage import uniform_filter1d as u
# order tracking: warp time by tracked beat phase, look for lines at order .5,1,2 in low-frequency channels
CH=['Ax','Ay','Az','pitch','roll*','headrate','depth','ENV']
def chans(d,A):
    M=d['Mw']/np.linalg.norm(d['Mw'],axis=1).mean()
    f=feat(env(A)[1]); X=[A[:,0]*1e3,A[:,1]*1e3,A[:,2]*1e3, np.degrees(d['pitch']), M[:,1]*57, M[:,2]*57, d['p']*100, f]
    X=np.array(X).T; return X-np.array([u(c,150) for c in X.T]).T
def orders(X,r,seglen=12,spb=16):
    ph=np.cumsum(r/60/fs); g=np.arange(0,ph[-1],1/spb); Y=np.array([np.interp(g,ph,c) for c in X.T])
    o,P=welch(Y,fs=spb,nperseg=seglen*spb,detrend='linear'); return o,P
def ratio(o,P,k,w=.09):
    c=np.abs(o-k)<=w; b=(np.abs(o-k)>.15)&(np.abs(o-k)<=.36); return P[:,c].mean(1)/np.exp(np.log(P[:,b]).mean(1))
print('channels',CH,'(last three mag y, mag z in deg-equivalent, depth cm)')
allr={'pre':[],'post':[],'none':[]}; rng=np.random.default_rng(0); nul={1:[],.5:[],2:[]}
for k,j,s,L in rests():
    d=seg(k,s,L); A=d['Aw']; X=chans(d,A); t=np.arange(len(A))/fs; T,r,*_=track(A,40.,5.); r=np.interp(t,T,r)
    if k in TURNERS: z,t1,t2=turn_time(k,s,L); parts={'pre':(max(20,t1-300),t1-5),'post':(t2+5,min(t2+480,L-25))}
    else: parts={'none':(60,L-60)}
    for nm,(a,b) in parts.items():
        m=(t>=a)&(t<b); o,P=orders(X[m],r[m]); q=[ratio(o,P,h) for h in (.5,1,2)]
        allr[nm].append(q); 
        ex=np.sqrt((X[m]**2).mean(0)); print(k,s,nm,'order1',np.round(q[1],2),'| order.5',np.round(q[0],1),'| order2',np.round(q[2],1),flush=True)
for nm,v in allr.items(): print(nm,'geomean order .5/1/2');print(np.round(np.exp(np.log(np.array(v)).mean(0)),2))
