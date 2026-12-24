"""Independent recount from METHOD.md. Usage: recount.py <part> [args]; parts are at the bottom.

Choices fixed before scoring
 - situation ties: the class met first in the exchange wins (alt: 'drop' = drop the exchange, 'last' = latest class wins).
 - 'kept exchanges' for choosing one tag a day = after dropping 'other' (alt reported).
 - covariance taken around the shrunk means ('these three means'; alt: raw means).
 - rotation: each tag's list of kept labels rolled by uniform 0..n-1.
 - p = (1 + #null>=obs)/(1 + N).
 - A: exchanges keep their borders and situation, the codas are removed from inside them, same tags kept.
 - C (depth only): v = (depth at last start+1 s - depth at first start) / time between; span at least 10 s
   (short ones are widened symmetrically). DOWN v>=0.3 m/s, UP v<=-0.3, SHALLOW |v|<0.3 and mean depth<50 m,
   otherwise other (dropped). C2: same with 0.15 m/s; C3: with 0.5 m/s.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,csv,math,glob
from collections import defaultdict,Counter
import numpy as np
from scipy.io import loadmat
B=os.path.dirname(os.path.abspath(__file__))+'/'; I=B+'in/'
OPEN=[('061',),('078',),('090','091'),('103',),('106',),('115',),('133','134')]
HELD=[('085',),('097','100'),('119',),('114',)]
ENC={d:'+'.join(e) for e in OPEN+HELD for d in e}
OPN=['+'.join(e) for e in OPEN]; HLD=['+'.join(e) for e in HELD]
CL=['DOWN','UP','SHALLOW']
MAP={'sinking_shallow':0,'deep_descent':0,'rising_shallow':1,'deep_ascent':1,'stay':2}
PAIRS=[(0,1),(0,2),(1,2)]

def load():
    dep={r['tag'].split('_')[1]:(float(r['on_whale_s']),float(r['off_whale_s'])) for r in csv.DictReader(open(I+'deployments.csv'))}
    cod=defaultdict(list)
    for r in csv.DictReader(open(I+'codas.csv')):
        t=r['Tag'][2:]
        if t=='133b' or t[:3] not in ENC: continue
        cod[t].append((float(r['TsTo']),float(r['Duration']),int(float(r['nClicks'])),r['decision_tree_coda_type'],r['Focal'] in('1','1.0'),r['Unit']))
    for t in cod: cod[t].sort(key=lambda c:c[0])
    win=defaultdict(dict)
    for r in csv.DictReader(open(I+'situations.csv')): win[r['tag'][2:]][int(r['window_start_s'])//10]=MAP.get(r['situation'],3)
    return dep,cod,win

_D={}
def depth(t):
    if t not in _D:
        f=glob.glob(I+'movement/sw??_%sprh*.mat'%t)[0]; m=loadmat(f,variable_names=['p','fs'])
        _D[t]=(m['p'].ravel(),float(m['fs'].ravel()[0]))
    return _D[t]

def split(codas,on,off,gap=30.,minm=3):
    ex=[];cur=[]
    for c in codas:
        if cur and c[0]-cur[-1][0]>=gap: ex.append(cur);cur=[]
        cur.append(c)
    if cur: ex.append(cur)
    return [e for e in ex if len(e)>=minm and e[0][0]>=on+20 and e[-1][0]<=off-60]

def situ(win,a,b,tie='first'):
    ws=[win.get(w,3) for w in range(int(a//10),int(b//10)+1)]
    c=Counter(ws); m=max(c.values()); top=[k for k in c if c[k]==m]
    if len(top)==1: return top[0]
    if tie=='drop': return 3
    return next(w for w in (ws if tie=='first' else ws[::-1]) if w in top)

def situ_depth(t,a,b,thr=0.3):
    p,fs=depth(t)
    mid=(a+b)/2; h=max(b-a,10.)/2; i=max(0,int((mid-h)*fs)); j=min(len(p)-1,int((mid+h)*fs))
    v=(p[j]-p[i])/((j-i)/fs)
    if v>=thr: return 0
    if v<=-thr: return 1
    return 2 if np.mean(p[i:j+1])<50 else 3

def signs(e):
    s=np.array([c[0] for c in e]);d=np.maximum([c[1] for c in e],.05);n=np.array([c[2] for c in e],float);k=[c[3] for c in e];m=len(e)
    pace=np.log(d/np.maximum(n-1,1)); end=np.maximum.accumulate(s+np.array([c[1] for c in e]))
    return [math.log(m), math.log(60*(m-1)/max(s[-1]-s[0],1.)), math.log(np.median(np.diff(s))+.2), float(np.mean(s[1:]<end[:-1])),
        np.log(d).mean(), np.log(n).mean(), pace.mean(), pace.std(), np.mean([x=='1+1+3' for x in k]), np.mean([x.startswith('5R') for x in k]),
        np.mean([x.startswith('4R') for x in k]), np.mean(n>=7), len(set(k))/math.sqrt(m)]

def build(dep,cod,win,lab='move',tie='first',keepby='kept',onetag=True,filt=None,thr=.3,gap=30.,shift=None):
    """list of dicts, one per kept exchange. filt: function on codas, applied inside exchanges after labelling."""
    per={}
    for t,c in cod.items():
        L=[]
        for e in split(c,*dep[t],gap=gap):
            a,b=e[0][0],e[-1][0]
            y=situ(win[t],a,b,tie) if lab=='move' else situ_depth(t,a,b,thr)
            L.append(dict(tag=t,enc=ENC[t[:3]],e=e,y=y,t0=a,t1=b))
        per[t]=L
    if onetag:
        day=defaultdict(list)
        for t in per: day[t[:3]].append(t)
        for d,ts in day.items():
            cnt=lambda t:len([x for x in per[t] if keepby=='all' or x['y']<3])
            best=max(ts,key=lambda t:(cnt(t),t))
            for t in ts:
                if t!=best: del per[t]
    out=[x for t in sorted(per) for x in per[t] if x['y']<3]
    if filt:
        for x in out: x['e']=[c for c in x['e'] if filt(c)]
        out=[x for x in out if len(x['e'])>=3]
    return out

def scale(X,enc,ref=.15):
    Z=np.empty_like(X);g=X.std(0)
    for u in np.unique(enc):
        i=enc==u; den=X[i].std(0)+ref*g; Z[i]=(X[i]-X[i].mean(0))/np.where(den>0,den,1)
    return Z

def train(Z,y,cov='shrunk'):
    K=Z.shape[1];M=np.zeros((3,K));raw=np.zeros((3,K))
    for a in range(3):
        i=y==a;n=i.sum()
        if n: raw[a]=Z[i].mean(0);M[a]=raw[a]*n/(n+3)
    R=Z-(M if cov=='shrunk' else raw)[y];S=R.T@R/len(y)
    S=.5*S+.5*np.eye(K)*np.trace(S)/K
    return np.linalg.solve(S,M.T)      # K x 3

def pairs(V,y,enc,encs):
    out=[]
    for u in encs:
        i=enc==u;v=V[i];yy=y[i]
        for a,b in PAIRS:
            A=(v[yy==a,a]-v[yy==a,b]);C=(v[yy==b,a]-v[yy==b,b])
            if len(A) and len(C):
                D=A[:,None]-C[None,:]
                out.append((u,a,b,len(A),len(C),(np.sum(D>1e-12)+.5*np.sum(np.abs(D)<=1e-12))/D.size))
    return out
def avg(P):
    if not P: return float('nan')
    w=np.array([p[3]*p[4]/(p[3]+p[4]) for p in P]);return float(np.dot(w,[p[5] for p in P])/w.sum())

class Set:
    def __init__(s,ex,encs,cols=None,X=None):
        s.ex=[x for x in ex if x['enc'] in encs];s.encs=encs
        s.y=np.array([x['y'] for x in s.ex],int);s.enc=np.array([x['enc'] for x in s.ex]);s.tag=np.array([x['tag'] for x in s.ex])
        s.X=np.array([signs(x['e']) for x in s.ex]) if X is None else X
        if cols is not None: s.X=s.X[:,cols]
        s.Z=scale(s.X,s.enc)
def loo(S,y,cov='shrunk',Z=None):
    Z=S.Z if Z is None else Z;V=np.zeros((len(y),3))
    for u in S.encs:
        i=S.enc==u
        if i.any() and (~i).any(): V[i]=Z[i]@train(Z[~i],y[~i],cov)
    return V
def rot(S,rng):
    y=S.y.copy()
    for t in np.unique(S.tag):
        i=np.where(S.tag==t)[0];y[i]=np.roll(S.y[i],rng.integers(len(i)))
    return y
def run_open(S,N=2000,seed=1,cov='shrunk'):
    P=pairs(loo(S,S.y,cov),S.y,S.enc,S.encs);o=avg(P);rng=np.random.default_rng(seed);nul=[]
    for _ in range(N): y=rot(S,rng);nul.append(avg(pairs(loo(S,y,cov),y,S.enc,S.encs)))
    nul=np.array(nul);return o,nul.mean(),nul.std(),(1+np.sum(nul>=o-1e-12))/(N+1),P
def run_held(S,H,N=2000,seed=2,cov='shrunk'):
    V=H.Z@train(S.Z,S.y,cov);P=pairs(V,H.y,H.enc,H.encs);o=avg(P);rng=np.random.default_rng(seed);nul=[]
    for _ in range(N): y=rot(H,rng);nul.append(avg(pairs(V,y,H.enc,H.encs)))
    nul=np.array(nul);return o,nul.mean(),nul.std(),(1+np.sum(nul>=o-1e-12))/(N+1),P
def counts(S):
    return {u:tuple(int(np.sum((S.enc==u)&(S.y==a))) for a in range(3)) for u in S.encs}
def show(name,S,H,N=2000,cov='shrunk',detail=False):
    o=run_open(S,N,cov=cov);h=run_held(S,H,N,cov=cov)
    print('%-34s open n=%3d %s  %.1f%% chance %.1f (sd %.1f) p=%.4f | held n=%3d %s  %.1f%% chance %.1f (sd %.1f) p=%.4f'%(name,len(S.y),tuple(np.bincount(S.y,minlength=3)),100*o[0],100*o[1],100*o[2],o[3],len(H.y),tuple(np.bincount(H.y,minlength=3)),100*h[0],100*h[1],100*h[2],h[3]),flush=True)
    if detail:
        for w,r in(('open',o),('held',h)):
            for p in r[4]: print('   ',w,p[0],CL[p[1]],'v',CL[p[2]],p[3],p[4],'%.1f%%'%(100*p[5]))
    return o,h

# ---------- made-up data
def fake(ex,rng,link=0.,smooth=False):
    """real layout of labels/tags/encounters; made-up signs. link = size of class shift; smooth = signs drift slowly along a tag"""
    y=np.array([x['y'] for x in ex]);tag=np.array([x['tag'] for x in ex]);X=rng.normal(size=(len(ex),13))
    if smooth:
        for t in np.unique(tag):
            i=np.where(tag==t)[0]
            for j in range(1,len(i)): X[i[j]]=.9*X[i[j-1]]+math.sqrt(1-.81)*X[i[j]]
    if link:
        d=np.zeros((3,13));d[0,4]=link;d[1,7]=link;d[2,0]=link;X=X+d[y]
    return X
def main():
    part=sys.argv[1];dep,cod,win=load()
    ex=build(dep,cod,win)
    if part=='counts':
        for k,encs in(('open',OPN),('held',HLD)):
            S=Set(ex,encs);print(k,'total D/U/S',np.bincount(S.y,minlength=3));
            for u,c in counts(S).items(): print('  ',u,c,'tags',dict(Counter(S.tag[S.enc==u])))
        a=build(dep,cod,win,onetag=False);c=defaultdict(Counter)
        for t in cod:
            for e in split(cod[t],*dep[t]): c[t][situ(win[t],e[0][0],e[-1][0])]+=1
        print('all tags, D/U/S/other:');[print('  ',t,[c[t][k] for k in range(4)]) for t in sorted(cod)]
    if part=='fake':
        job=int(sys.argv[2]);S0=[x for x in ex if x['enc'] in OPN];H0=[x for x in ex if x['enc'] in HLD]
        for nm,link,sm in(('none',0,False),('none,smooth',0,True),('strong',1.5,False)):
            R=[]
            for r in range(40 if link==0 else 5):
                rng=np.random.default_rng([job,r,int(sm),int(link>0)])
                S=Set(ex,OPN,X=fake(S0,rng,link,sm));H=Set(ex,HLD,X=fake(H0,rng,link,sm))
                o=run_open(S,99,seed=r);h=run_held(S,H,99,seed=r);R.append((o[0],o[3],h[0],h[3]))
            for r in R: print('FAKE',nm.replace(' ',''),*['%.4f'%v for v in r])
    if part=='main':
        show('MAIN',Set(ex,OPN),Set(ex,HLD),N=5000,detail=True)
    if part=='alt':
        N=2000;no10=[j for j in range(13) if j!=9]
        V={'cov':lambda:show('cov around raw means',Set(ex,OPN),Set(ex,HLD),N,cov='raw'),
         'keep':lambda:(lambda e:show('tag choice before dropping other',Set(e,OPN),Set(e,HLD),N))(build(dep,cod,win,keepby='all')),
         'tie':lambda:[(lambda e:show('tie -> '+q,Set(e,OPN),Set(e,HLD),N))(build(dep,cod,win,tie=q)) for q in('drop','last')],
         'A':lambda:[(lambda e:show('A no 5R codas',Set(e,OPN,no10),Set(e,HLD,no10),N))(build(dep,cod,win,filt=lambda c:not c[3].startswith('5R'))),
                     (lambda e:show('A other whales only',Set(e,OPN),Set(e,HLD),N))(build(dep,cod,win,filt=lambda c:not c[4])),
                     (lambda e:show('A other whales, no 5R',Set(e,OPN,no10),Set(e,HLD,no10),N))(build(dep,cod,win,filt=lambda c:not c[4] and not c[3].startswith('5R')))],
         'C':lambda:[(lambda e:show('C depth only, %.2f m/s'%q,Set(e,OPN),Set(e,HLD),N))(build(dep,cod,win,lab='depth',thr=q)) for q in(.3,.15,.5)]}
        V[sys.argv[2]]()
    if part=='B':
        for lab in('move','depth'):
            e2=build(dep,cod,win,lab=lab);print('B, situations by',lab);rows=[]
            for u in OPN+HLD:
                q=[[],[],[]];xm=[[],[],[]]
                for x in e2:
                    if x['enc']!=u: continue
                    d=[c[1] for c in x['e'] if c[3]=='1+1+3']
                    if d: q[x['y']]+=d;xm[x['y']].append(np.mean(d))
                print('  %-8s'%u,'  '.join('%s %s'%(CL[a],'%.3f s (%d codas, %d exch)'%(np.mean(q[a]),len(q[a]),len(xm[a])) if q[a] else '-') for a in range(3)))
                rows.append(xm)
            rng=np.random.default_rng(5)
            for a,b in PAIRS:
                g=[(np.mean(r[a])-np.mean(r[b])) for r in rows if r[a] and r[b]]
                num=den=0
                for r in rows:
                    if r[a] and r[b]:
                        w=len(r[a])*len(r[b])/(len(r[a])+len(r[b]));num+=w*(np.mean(r[a])-np.mean(r[b]));den+=w
                nul=[]
                for _ in range(10000):
                    k=0
                    for r in rows:
                        if r[a] and r[b]:
                            z=np.array(r[a]+r[b]);rng.shuffle(z);n=len(r[a]);w=n*(len(z)-n)/len(z);k+=w*(z[:n].mean()-z[n:].mean())
                    nul.append(k/den)
                o=num/den;print('   %s - %s: exchange means, weighted %.4f s, higher in %d of %d encounters, two-sided shuffle p=%.3f'%(CL[a],CL[b],o,sum(v>0 for v in g),len(g),(1+np.sum(np.abs(nul)>=abs(o)-1e-12))/10001))
if __name__=='__main__': main()
