exec(open('rate.py').read())
from scipy.ndimage import uniform_filter1d as u
rng=np.random.default_rng(int(sys.argv[1])); 
def surr(y,rng):
    a=np.sqrt(u(y**2,300,axis=0)); w=y/a; X=np.fft.rfft(w,axis=0); ph=np.exp(2j*np.pi*rng.random(len(X)))[:,None]
    return np.fft.irfft(X*ph,len(y),axis=0)*a
tt=np.arange(-1,1.5,1/fs); 
def tmpl(d,t): 
    x=t-d; return np.where(x>0,np.exp(-x/.35)*np.sin(2*np.pi*2.2*x),0)
rows=[]
for k,j,s,L in rests(True):
    A=seg(k,s,L)['Aw']; y=bp(A,.8,4.8); z,t1,t2=turn_time(k,s,L); t=np.arange(len(y))/fs; ref0=ref_rate(feat(env(A)[1])); _T,_l,_C=acg(feat(env(A)[1]),50.,5.); print(k,s,'real score',round(sc(_l,_C.mean(0)).max(),2))
    for st in (0.,.1):
      for amp in (3.0,4.5):
        n=surr(y,rng); r0=ref0*rng.uniform(.9,1.1); bt=[rng.random()*4]; 
        while bt[-1]<L:
            q=r0*(1+st*np.clip((bt[-1]-t1)/(t2-t1),0,1)); bt.append(bt[-1]+60/q*(1+.06*rng.standard_normal()))
        bt=np.array(bt); x=n.copy(); g=np.array([.5,.4,1.])*amp*1e-3*1.6
        for b in bt:
            m=(t>b)&(t<b+2); x[m]+=tmpl(b,t[m])[:,None]*g
        f=feat(env(x)[1]); b,ref=blocks(f,t1,t2,BL[:4]); true=[60/np.mean(np.diff(bt[(bt>o+a)&(bt<o+c)])) for (a,c) in BL[:4] for o in [t1 if c<=0 else t2]]
        T,l,C=acg(f,50.,5.); rows.append((st,amp,sc(l,C.mean(0)).max(),*(b-true),b[2]-b[1],true[2]-true[1]))
rows=np.array(rows)
np.save(f'sim{sys.argv[1]}.npy',rows)
for st in (0,.1):
    for amp in (3,4.5):
        m=(rows[:,0]==st)&(rows[:,1]==amp); r=rows[m]; print(st,amp,'score',r[:,2].mean().round(2),'err by block median',np.round(np.nanmedian(r[:,3:7],0),2),'sd',np.round(np.nanstd(r[:,3:7],0),2),'step err med/sd',np.round([np.median(r[:,7]-r[:,8]),np.std(r[:,7]-r[:,8])],2))
