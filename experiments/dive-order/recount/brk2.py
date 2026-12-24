import sys; sys.path.insert(0,sys.argv[1])
from recount import *
X=prep(read_xlsx(sys.argv[1]+'/konrad.xlsx'))
D0,_=build(X); J0=joints(D0); K0=keep_pairs(J0)
def two(tag,J,draws=20000,**k):
    K=keep_pairs(J)
    show(tag+' |oth',run(K,draws=draws,**k)); show(tag+' |ear',run(K,'earlier',draws=draws,**k))
print('== larger units of reversal (days close together may not be independent)')
def blocks(g):
    def u(pairs,days,P,D):
        b=[0]
        for a,c in zip(days,days[1:]): b.append(b[-1]+(c-a>g))
        return np.array(b)[D]
    return u
yr={j['day']:j['year'] for j in K0}
def byyear(pairs,days,P,D):
    ys=sorted({yr[d] for d in days}); return np.array([ys.index(yr[days[i]]) for i in D])
def bypairday(pairs,days,P,D): return np.arange(len(D))
for t,u in (('days in a row (gap 1)',blocks(1)),('gap up to 7 days',blocks(7)),('gap up to 30 days',blocks(30)),('whole years',byyear),('each pair-day alone',bypairday)):
    P,D,W,N,pp,dd=arrays(K0); print(t,'units',u(pp,dd,P,D).max()+1); two('  reversal by '+t,J0,unit=u)
print('== forecast from other / earlier YEARS only, or days >30 apart')
def far(cond,tag,J=K0,draws=20000):
    P,D,W,N,pp,dd=arrays(J); da=np.array(dd)[D]; ya=np.array([yr[d] for d in da])
    A=(P[:,None]==P[None])&cond(da,ya); use=A.any(1); A=A.astype(float); tot=N[use].sum()
    f=lambda S:.5+(np.sign(S@A.T)*S)[:,use].sum(1)/(2*tot)
    real=f(W[None].astype(float))[0]; r=np.random.default_rng(1); z=f((r.integers(0,2,(draws,len(dd)))*2.-1)[:,D]*W)
    print('  %-34s score %.1f chance %.1f p %.4f n %d pairs %d'%(tag,100*real,100*z.mean(),(1+(z>=real-1e-12).sum())/(1+draws),tot,len(set(P[use]))))
far(lambda d,y:d[:,None]!=d[None],'all other days (check)')
far(lambda d,y:y[:,None]!=y[None],'other years')
far(lambda d,y:y[None]<y[:,None],'earlier years')
far(lambda d,y:abs(d[:,None]-d[None])>7,'days more than 7 apart')
far(lambda d,y:(y[:,None]==y[None])&(d[:,None]!=d[None]),'other days of the same year')
no=[j for j in K0 if '5562' not in(j['first'],j['second'])]
far(lambda d,y:y[:,None]!=y[None],'other years, no 5562',keep_pairs(no))
print('== single years'); 
for y in sorted(set(yr.values())):
    K=keep_pairs([j for j in J0 if j['year']==y])
    if len(K)>=15: show('only %d'%y,run(K)); show('only %d no 5562'%y,run(keep_pairs([j for j in K if '5562' not in(j['first'],j['second'])])))
print('5562 first/second by year',{y:(sum(j['first']=='5562' for j in J0 if j['year']==y),sum(j['second']=='5562' for j in J0 if j['year']==y)) for y in sorted({j['year'] for j in J0})})
print('5562, one per cluster-day: days mostly first',Counter(np.sign(sum((1 if j['first']=='5562' else -1) for j in J0 if '5562' in(j['first'],j['second']) and j['day']==d)) for d in {j['day'] for j in J0 if '5562' in(j['first'],j['second'])}))
two('without 5562',[j for j in J0 if '5562' not in(j['first'],j['second'])],draws=100000)
two('without 2015',[j for j in J0 if j['year']!=2015],draws=100000)
print('== photographing: time of dive = last photo, middle; quality')
for how in('last','mid'):
    d=[dict(v,t=v['last'] if how=='last' else (v['t']+v['last'])//2) for v in D0]; two('dive time '+how,joints(d))
Xq=[x for x in X if not(x['part'].upper().startswith('F')) or (isinstance(x['q'],(int,float)) and 3<=x['q']<=5)]
two('fluke photos Q 3-5 only',joints(build(Xq)[0]))
print('photos per dive: mean for first %.2f second %.2f'%(np.mean([0]+[]),0) if 0 else '')
nn={v['row']:v['n'] for v in D0}; print('first whale has more photos %d, fewer %d, same %d'%tuple(sum(f(nn[j['rows'][0]],nn[j['rows'][1]]) for j in K0) for f in(lambda a,b:a>b,lambda a,b:a<b,lambda a,b:a==b)))
print('org',{o:len([j for j in K0 if j['day'] in {v['day'] for v in D0 if v['org']==o}]) for o in('DAL','AU')})
for o in('DAL','AU'):
    dy={v['day'] for v in D0 if v['org']==o}; two(o,[j for j in J0 if j['day'] in dy])
print('== short gaps 1-2 s scored by the habit of the >=3 s joint dives on other days')
J1=[j for j in joints(D0,lo=1) if j['dt']<3]; s=n=0
H=defaultdict(list)
for j in J0: H[frozenset((j['first'],j['second']))].append(j)
for j in J1:
    h=[k for k in H[frozenset((j['first'],j['second']))] if k['day']!=j['day']]
    if h: n+=1; a=sum(k['first']==j['first'] for k in h); s+=1 if 2*a>len(h) else .5 if 2*a==len(h) else 0
print('  %.1f of %d'%(s,n))
print('== is it the pair or the whale?')
def whale_only(J,own):
    """forecast by share of firsts on other days; own=False leaves out dives of this very pair"""
    s=n=0
    for j in J:
        sh=[]
        for w,o in((j['first'],j['second']),(j['second'],j['first'])):
            L=[k for k in J0 if k['day']!=j['day'] and w in(k['first'],k['second']) and (own or o not in(k['first'],k['second']))]
            sh.append((sum(k['first']==w for k in L)+1)/(len(L)+2))
        n+=1; s+=1 if sh[0]>sh[1]+1e-12 else 0 if sh[0]<sh[1]-1e-12 else .5
    return 100*s/n,n
print('  forecast by each whale\'s record with OTHER partners: %.1f of %d'%whale_only(K0,False)); print('  with all partners: %.1f of %d'%whale_only(K0,True))
def bt(J,lam=1.):
    ws=sorted({w for j in J for w in(j['first'],j['second'])}); ix={w:i for i,w in enumerate(ws)}
    a=np.array([ix[j['first']] for j in J]); b=np.array([ix[j['second']] for j in J]); th=np.zeros(len(ws))
    for it in range(200):
        p=1/(1+np.exp(-(th[a]-th[b]))); g=-lam*th; np.add.at(g,a,1-p); np.add.at(g,b,-(1-p))
        v=p*(1-p); H=np.eye(len(ws))*lam; np.add.at(H,(a,a),v); np.add.at(H,(b,b),v); np.add.at(H,(a,b),-v); np.add.at(H,(b,a),-v)
        st=np.linalg.solve(H,g); th+=st
        if abs(st).max()<1e-10: break
    return th,ix,abs(g).max()
for lam in(.3,1.,3.):
    th,ix,gr=bt(J0,lam); rg=np.random.default_rng(5); P,D,W,N,pp,dd=arrays(K0); f,_=scorer(P,W,N,D); real=f(W[None].astype(float))[0]
    pa=np.array([1/(1+math.exp(th[ix[b]]-th[ix[a]])) for a,b in pp])[P]
    S=2*rg.binomial(N,pa,(20000,len(N)))-N; z=f(S.astype(float))
    print('  whale strengths only (penalty %.1f, gradient %.0e): pair score expected %.1f sd %.1f, real %.1f, p that pairs add more %.3f'%(lam,gr,100*z.mean(),100*z.std(),100*real,(1+(z>=real-1e-12).sum())/20001))
