"""Which cuts of one tape hold the same stretch of sound? Three looks at every pair of moments of a tape, none of which knows where codas are:
wave    band-passed sound against sound at equal speed (any lag); clicks  the click times themselves, any speed from .88 to 1.14 and any lag;
level   blocks of the 4 ms click level at speeds .93 to 1.07. Each has a control: sound played backward, or the map shifted by up to 6 s.
join    decides, writes recuts.csv (one line per linked pair: time in b = speed * time in a + start) and uniq_joined.csv (uniq.csv with recuts joined).
usage: recuts.py wave|clicks|level|across|join [processes]. Written after the review of 22 December 2026, so post hoc."""
import csv,json,sys,functools,pathlib,collections,numpy as np
from fractions import Fraction; from multiprocessing import Pool
sys.path.insert(0,str(pathlib.Path(__file__).parent))
rows=lambda p:list(csv.DictReader(open(p)))
def data():
    global D,U,T,G
    D={d['id']:d for d in map(json.loads,open('scan.jsonl'))}; T={r['id']:r for r in rows('tech.csv')}; U={u['id']:float(u['dur']) for u in rows('uniq.csv')}; G=collections.defaultdict(list)
    for u,d in U.items(): G[u[:5]].append((d,u))
    for v in G.values(): v.sort(reverse=True)
def raw(i):
    import soundfile as sf
    x,_=sf.read(f'flac/{i}.flac')
    if len(x)!=int(T[i]['frames']): sys.exit(f'{i}: file is not complete')
    x=x if x.ndim==1 else x[:,0]; return x-x.mean()
# ---- wave
def wav(i,R=10000):
    from scipy.signal import resample_poly,butter,sosfiltfilt
    q=Fraction(R,D[i]['fs']).limit_denominator(400); return sosfiltfilt(butter(4,(1200,4500),'bandpass',fs=R,output='sos'),resample_poly(raw(i),q.numerator,q.denominator))
def ncc(a,b,m):
    """largest correlation over lags with at least m shared samples, normalized over the shared part: r, lag, shared"""
    N=1<<int(np.ceil(np.log2(len(a)+len(b)-1))); f=lambda u,v:np.fft.irfft(np.fft.rfft(u,N)*np.conj(np.fft.rfft(v,N)),N); o=np.r_[np.arange(0,len(a)),np.arange(N-len(b)+1,N)]
    ea=f(a*a,np.ones(len(b))); eb=f(np.ones(len(a)),b*b); k=f(np.ones(len(a)),np.ones(len(b)))
    r=np.where(k>m-.5,f(a,b)/np.sqrt(np.maximum(ea,1e-30)*np.maximum(eb,1e-30)),0)[o]; r=np.where(np.minimum(ea/(a*a).sum(),eb/(b*b).sum())[o]>1e-3,r,0)
    i=int(np.argmax(np.abs(r))); return r[i],(o[i] if o[i]<len(a) else o[i]-N),k[o[i]]
def wave(t):
    L=[x for x in G[t] if x[0]<200]; W={i:wav(i) for _,i in L}; O=[]   # longer cuts are left to the other two looks
    for n,(d,a) in enumerate(L):
        for e,b in L[n+1:]:
            y=W[b]; best=(0,0,0); rb=0; B=[(0,y)] if len(y)<=10000 else [(s,y[s:s+10000]) for s in range(0,len(y)-5000,10000)]
            for s,z in (B[::len(B)//40+1] if len(B)>40 else B):
                m=int(max(min(1500,.9*len(z)),1)); r=ncc(W[a],z,m); q=ncc(W[a],z[::-1],m)[0]
                if abs(r[0])>abs(best[0]): best=(r[0],(r[1]-s)/1e4,r[2]/1e4)
                if abs(q)>abs(rb): rb=q
            O.append((a,b,*[round(float(v),4) for v in best],round(float(rb),4)))
    return O
# ---- level
@functools.lru_cache(None)
def level(i):
    import finder as F; from scipy.ndimage import median_filter,uniform_filter1d
    f=D[i]['fs']; e=F.envelope(raw(i),f,1200,min(4500,.45*f)); e=20*np.log10(e+1e-7*e.max()+1e-12); e=np.clip(e-median_filter(e,min(401,2*(len(e)//2)-1),mode='reflect'),0,25)
    n=len(e)//4; return uniform_filter1d(e[:4*n].reshape(n,4).max(1),3).astype('f4')
def find(A,b):
    best=(0,0,0); N=1<<int(np.ceil(np.log2(len(A)+len(b)*1.1))); FA=np.fft.rfft(A,N); c1=np.r_[0,np.cumsum(A,dtype=float)]; c2=np.r_[0,np.cumsum(A.astype(float)**2)]
    for s in np.arange(.93,1.0701,.003):
        n=int(len(b)/s)
        if n>len(A): continue
        z=np.interp(np.arange(n)*s,np.arange(len(b)),b); z=z-z.mean(); c=np.fft.irfft(FA*np.conj(np.fft.rfft(z,N)),N)[:len(A)-n+1]
        m=(c1[n:]-c1[:-n])/n; v=(c2[n:]-c2[:-n])/n-m*m; r=c/(n*np.sqrt(np.maximum(v,.5))*max(z.std(),.5)); i=int(np.argmax(r))
        if r[i]>best[0]: best=(float(r[i]),i,float(s))
    return best
def blocks(a):
    X,Y=level(a[0]),level(a[1]); L=1500; O=[]; long=len(Y)>1.5*L
    for s in (np.unique(np.linspace(0,len(Y)-L,min(5,len(Y)//L)).astype(int)) if long else [0]):
        b=Y[s:s+L] if long else Y
        if not long and len(b)>.9*len(X): s=len(Y)//4; b=b[s:3*s]
        r=find(X,b); O.append((*a,round(s/250,2),round(len(b)/250,2),round(r[0],3),r[1]/250,round(r[2],4),round(find(X,b[::-1])[0],3)))
    return O
# ---- clicks
def seeds():
    """five clicks in a row whose four gaps have the same proportions in two cuts, joined into one speed and lag. Pairs from different tapes come too: they show how often chance passes"""
    from scipy.spatial import cKDTree
    M=[];X=[];m=4
    for u in U:
        for t in D[u].get('ck',[]):
            t=np.array(t); g=np.log(np.diff(t)) if len(t)>m else []
            for i in range(len(g)-m+1):
                if g[i:i+m].max()<=np.log(8): M.append((u,t[i],t[i+m]-t[i])); X.append(g[i:i+m]-np.mean(g[i:i+m]))
    tree=cKDTree(np.array(X)); V=collections.defaultdict(list)
    for a,L in enumerate(tree.query_ball_point(X,.03)):
        for b in L:
            if M[a][0]<M[b][0] and .88<M[b][2]/M[a][2]<1.14: V[M[a][0],M[b][0]].append((M[a][1],M[b][1],M[b][2]/M[a][2]))
    for (a,b),L in V.items():
        L=np.array(L); best=(0,)
        for x,y,s in L:
            k=(np.abs(L[:,1]-(y+s*(L[:,0]-x)))<.3+.02*np.abs(L[:,0]-x))&(np.abs(L[:,2]-s)<.03); n=len(set(np.round(L[k,0],1)))
            if n>best[0]: best=(n,s,x,y)
        if best[0]>=2: yield a,b,*best[1:]
def near(B,P): j=np.clip(np.searchsorted(B,P),1,len(B)-1); return j-(P-B[j-1]<B[j]-P)
def fit(j):
    """grow a straight map from the seed, then count clicks that meet within 10 ms, beside the best of 232 shifted maps"""
    a,b,s,x,y=j; best=None
    for A in map(np.array,D[a]['ck']):
        for B in map(np.array,D[b]['ck']):
            if len(A)<3 or len(B)<3: continue
            c=np.array([s,y-s*x]); w=4.
            while True:
                k=np.abs(A-x)<=w; P=A[k]*c[0]+c[1]; n=near(B,P); e=np.abs(B[n]-P)<.02
                if e.sum()>=4 and np.ptp(A[k][e])>1: c=np.polyfit(A[k][e],B[n][e],1)
                if w>max(A[-1]-x,x-A[0]): break
                w*=1.6
            def meet(d): P=A*c[0]+c[1]+d; P=P[(P>=0)&(P<=D[b]['dur'])]; return int((np.abs(B[near(B,P)]-P)<.01).sum()) if len(P) else 0
            z=(B-c[1])/c[0]; n=min(((A*c[0]+c[1]>=0)&(A*c[0]+c[1]<=D[b]['dur'])).sum(),((z>=0)&(z<=D[a]['dur'])).sum())
            h=meet(0); q=max(meet(d) for d in np.r_[np.arange(-6,-.24,.05),np.arange(.25,6.01,.05)]); best=max(best or (-99,),(h-q,h,q,int(n),round(float(c[0]),5),round(float(c[1]),3)))
    return (a,b,*best) if best else None
# ---- join
def line(L):
    """three or more blocks of b that fall within .15 s of one straight line in a: speed and start, or None"""
    L=np.array(L); best=None
    for i in range(len(L)-2):
        for j in range(i+1,len(L)):
            k=(L[j,1]-L[i,1])/(L[j,0]-L[i,0]); e=np.abs(L[:,1]-L[i,1]-k*(L[:,0]-L[i,0]))<.15
            if 1/1.07<k<1/.93 and e.sum()>=3 and (best is None or e.sum()>best[0]): best=(int(e.sum()),np.polyfit(L[e,1],L[e,0],1))
    return best and tuple(map(float,best[1]))
def place(i):
    """tape position of the start of a cut, in seconds on the clock its position string names"""
    p=T[i]['cue'].replace('B',' B').split(); v=0.
    if len(p)<3 and not (len(p)==1 and '-' in p[0]): return None
    for q in p[-1].split('-')[0].split(':'): v=v*60+float(q)
    return ' '.join(p[:-1]),v
def join():
    data(); rd=lambda n:[l.split(',') for l in open(n).read().split()]; K={}; P={i:place(i) for i in U}
    say=lambda a,b:P[b][1]-P[a][1] if P[a] and P[b] and P[a][0]==P[b][0] else None   # start of b inside a by tape time
    def put(a,b,s,o,how):   # b time = s * a time + o
        if a>b: a,b,s,o=b,a,1/s,-o/s
        K.setdefault((a,b),[]).append((how,s,o))
    for a,b,r,lag,ov,_ in rd('wave.csv'):
        r,lag,ov=abs(float(r)),float(lag),float(ov); q=say(a,b)
        off=9 if q is None else abs(q-lag)   # how far the sound match lies from the tape positions
        if (off<=.1 and r>=.5) or (off<=.5 and r>=.7 and ov>=.1) or (r>=.9 and ov>=.1): put(a,b,1.,-lag,'wave')
    B=collections.defaultdict(list); across=0
    for a,b,s,d,r,lag,v,_ in rd('level.csv')+rd('across.csv'): B[a,b].append((float(s),float(lag),float(v),float(r)))
    for (a,b),L in B.items():
        best=line(L)
        if best and a[:5]==b[:5]: put(a,b,*best,'level')
        across+=bool(best and a[:5]!=b[:5])
    print('long cuts of different tapes of one year with blocks on one line:',across)
    C=[(a,b,int(e),int(h),int(q),int(n),float(s),float(o)) for a,b,e,h,q,n,s,o in rd('clicks.csv')]; far=0
    for a,b,e,h,q,n,s,o in C:
        if not (e>=7 or e>=5 and h>=12 and abs(s-1)<.015) or not (h>=1.6*q or h>=.8*n): continue
        if a[:5]!=b[:5]: far+=1; continue
        t=say(a,b)
        if e<20 and t is not None and abs(t+o/s)>2: continue   # a short match that the tape times rule out
        put(a,b,s,o,'clicks')
    print('click test: pairs of one tape',sum(a[:5]==b[:5] for a,b,*_ in C),'| of different tapes',sum(a[:5]!=b[:5] for a,b,*_ in C),'of these pass',far)
    # a weaker click match counts if it falls where the strong ones put the tape: position on one clock against place inside one cut
    Z=collections.defaultdict(list)
    for (a,b),v in K.items():
        if P[a]:
            for how,s,o in v:
                if how=='clicks': Z[b,P[a][0]].append((P[a][1],o))
    for a,b,e,h,q,n,s,o in C:
        z=np.array(Z.get((b,P[a][0]),[])) if P[a] else []
        if a[:5]==b[:5] and (a,b) not in K and len(z)>=3 and e>=2:
            c=np.polyfit(z[:,0],z[:,1],1)
            if abs(c[0]-1)<.03 and abs(np.polyval(c,P[a][1])-o)<.5: put(a,b,s,o,'clicks and tape time')
    # stretches
    par={i:i for i in U}
    def root(i):
        while par[i]!=i: i=par[i]
        return i
    O=[]
    for (a,b),v in sorted(K.items()):
        how,s,o=sorted(v,key=lambda x:('clicks','level','wave','clicks and tape time').index(x[0]))[0]; lo=max(0,-o/s); hi=min(U[a],(U[b]-o)/s)
        if hi-lo<=0: continue
        q=say(a,b); O.append((a,b,U[a],U[b],round(s,5),round(o,3),round(hi-lo,2),'+'.join(sorted({x[0] for x in v})),'' if q is None else round(q+o/s,2))); par[root(a)]=root(b)
    with open('recuts.csv','w',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow('a b seconds_a seconds_b speed start shared_s found_by tape_time_minus_sound_s'.split()); w.writerows(O)
    H=collections.defaultdict(list); N=collections.defaultdict(list); R={r['id']:r for r in rows('uniq.csv')}
    for a,b,_,_,s,o,*_ in O: N[a].append((b,s,o)); N[b].append((a,1/s,-o/s))
    for i in U: H[root(i)].append(i)
    J=[]
    for v in H.values():
        m=max(v,key=lambda i:(U[i],i)); at={m:(1.,0.)}; q=[m]   # every cut on the clock of the longest
        while q:
            i=q.pop()
            for k,s,o in N[i]:
                if k not in at: at[k]=(at[i][0]/s,at[i][1]-at[i][0]*o/s); q.append(k)
        I=sorted((o,o+s*U[i]) for i,(s,o) in at.items()); tot=0; e=-1e9
        for x,y in I: tot+=max(0,y-max(x,e)); e=max(e,y)
        J.append((m,round(tot,2),max(int(R[i]['clicks']) for i in v),' '.join(sorted(c for i in v for c in R[i]['cuts'].split())),' '.join(f'{i}:{at[i][0]:.5f}:{at[i][1]:.3f}' for i in sorted(v))))
    with open('uniq_joined.csv','w',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(['id','dur','clicks','cuts','clock']); w.writerows(sorted(J))
    print('moments',len(U),'linked pairs',len(O),collections.Counter(x[7] for x in O),'different stretches',len(J),'joined',sum(' ' in x[4] for x in J),'minutes',round(sum(U.values())/60,1),'different minutes',round(sum(x[1] for x in J)/60,1))
def run(f,J,name,n):
    with Pool(n) as p,open(name,'w') as o:
        for r in p.imap(f,J):
            for x in (r if isinstance(r,list) else [r] if r else []): print(*x,sep=',',file=o)
if __name__=='__main__':
    m=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 4; data()
    if m=='wave': run(wave,list(G),'wave.csv',n)
    if m=='level': run(blocks,[(a[1],b[1]) for L in G.values() for i,a in enumerate(L) for b in L[i+1:] if b[0]>=1],'level.csv',n)
    if m=='across': run(blocks,[(a[1],b[1]) for y in {t[:2] for t in G} for L in [sorted((x for t in G if t[:2]==y for x in G[t] if x[0]>=15),reverse=True)] for i,a in enumerate(L) for b in L[i+1:] if a[1][:5]!=b[1][:5]],'across.csv',n)   # long cuts of different tapes of one year
    if m=='clicks': run(fit,list(seeds()),'clicks.csv',n)
    if m=='join': join()
