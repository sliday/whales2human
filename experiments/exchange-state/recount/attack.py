import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from recount import *
import recount as R
from datetime import datetime,timedelta
dep,cod,win=load();ex=build(dep,cod,win);part=sys.argv[1];N=2000
NAMES=['lnm','rate','gap','ovl','dur','ncl','pace','sdpace','113','5R','4R','n7','kinds']
S=Set(ex,OPN);H=Set(ex,HLD)
def pooled(S,V,y):
    P=pairs(V,y,S.enc,S.encs);return [avg([p for p in P if p[1:3]==q]) for q in PAIRS]
if part=='perpair':
    for nm,T,f in(('open',S,lambda y:loo(S,y)),('held',H,lambda y:H.Z@train(S.Z,S.y))):
        o=np.array(pooled(T,f(T.y),T.y));rng=np.random.default_rng(3);nul=[]
        for _ in range(N): y=rot(T,rng);nul.append(pooled(T,f(y),y))
        nul=np.array(nul)
        for j,q in enumerate(PAIRS):
            g=nul[:,j][~np.isnan(nul[:,j])];print('PAIR %s %s v %s %.1f%% chance %.1f p=%.4f'%(nm,CL[q[0]],CL[q[1]],100*o[j],100*g.mean(),(1+np.sum(g>=o[j]-1e-12))/(1+len(g))))
    P=pairs(loo(S,S.y),S.y,S.enc,OPN);w=np.array([p[3]*p[4]/(p[3]+p[4]) for p in P])
    for u in OPN: print('WEIGHT open',u,'%.0f%%'%(100*sum(a for a,p in zip(w,P) if p[0]==u)/w.sum()))
    P=pairs(H.Z@train(S.Z,S.y),H.y,H.enc,HLD);w=np.array([p[3]*p[4]/(p[3]+p[4]) for p in P])
    for u in HLD: print('WEIGHT held',u,'%.0f%%'%(100*sum(a for a,p in zip(w,P) if p[0]==u)/w.sum()))
if part=='signs':
    for nm,c in (('length only 1,2,3,4',[0,1,2,3]),('without 1,2,13',[2,3,4,5,6,7,8,9,10,11]),('kinds only 9,10,11,13',[8,9,10,12]),('duration only',[4]),('no kinds, no duration/pace',[0,1,2,3,5,7,11]),('duration and pace out',[0,1,2,3,5,7,8,9,10,11,12])):
        show(nm,Set(ex,OPN,c),Set(ex,HLD,c),N)
if part=='events':
    # one row for every run of same-class exchanges of one tag less than 10 min apart (same descent / ascent / stay)
    G=[];last=None
    for x in ex:
        if last and x['tag']==last['tag'] and x['y']==last['y'] and x['t0']-last['t1']<600: G[-1].append(x)
        else: G.append([x])
        last=x
    rows=[dict(g[0],X=np.mean([signs(x['e']) for x in g],0)) for g in G]
    f=lambda E:Set(rows,E,X=np.array([r['X'] for r in rows if r['enc'] in E]))
    show('events merged (<10 min)',f(OPN),f(HLD),N,detail=False);print({**counts(f(OPN)),**counts(f(HLD))})
if part=='mixed':
    # purity: share of windows in the winning class
    pur=[]
    for x in ex:
        ws=[win[x['tag']].get(w,3) for w in range(int(x['t0']//10),int(x['t1']//10)+1)];x['pur']=np.mean([w==x['y'] for w in ws]);pur.append(x['pur'])
    print('purity <0.6:',[(x['tag'],int(x['t0']),CL[x['y']],round(x['pur'],2),len(x['e'])) for x in ex if x['pur']<.6])
    e=[x for x in ex if x['pur']>=.8];show('purity>=0.8 only',Set(e,OPN),Set(e,HLD),N)
    e=[x for x in ex if x['t1']-x['t0']<300];show('span <300 s only',Set(e,OPN),Set(e,HLD),N)
    def dp(x):
        p,fs=depth(x['tag']);return np.median(p[int(x['t0']*fs):int(x['t1']*fs)+1])
    e=[x for x in ex if x['y']<2 and 30<dp(x)<300];show('DOWN v UP, median depth 30-300 m',Set(e,OPN),Set(e,HLD),N)
if part=='drift':
    t=lambda S:np.array([[x['t0'],x['t0']**2] for x in S.ex])
    show('time in record alone',Set(ex,OPN,X=t(S)),Set(ex,HLD,X=t(H)),N)
    def det(S):
        X=S.X.copy()
        for g in np.unique(S.tag):
            i=S.tag==g
            if i.sum()>=4:
                a=np.vander((S.t0[i]-S.t0[i].mean())/S.t0[i].std(),2);X[i]-=a@np.linalg.lstsq(a,X[i],rcond=None)[0]-X[i].mean(0)
        return X
    for T in(S,H): T.t0=np.array([x['t0'] for x in T.ex])
    show('signs with straight drift removed',Set(ex,OPN,X=det(S)),Set(ex,HLD,X=det(H)),N)
    for nm,T,V in(('open',S,loo(S,S.y)),('held',H,H.Z@train(S.Z,S.y))):
        a=[]
        for i in range(len(T.y)):
            for j in range(len(T.y)):
                if T.tag[i]==T.tag[j] and T.y[i]<T.y[j] and abs(T.t0[i]-T.t0[j])<1200:
                    d=(V[i,T.y[i]]-V[i,T.y[j]])-(V[j,T.y[i]]-V[j,T.y[j]]);a.append(d>0)
        print('NEAR pairs <20 min apart, same tag',nm,sum(a),'of',len(a))
if part=='timeline':
    # null 2: slide the whole movement timeline of each tag against the codas and label again, so that length of exchange v length of situation stays linked
    def slid(rng):
        w2={}
        for t in win:
            if t not in keep: continue
            a,b=int(dep[t][0]//10),int(dep[t][1]//10);L=[win[t].get(k,3) for k in range(a,b)];L=np.roll(L,rng.integers(60,len(L)-60)) if len(L)>200 else np.array(L)
            w2[t]={a+i:int(v) for i,v in enumerate(L)}
        return w2
    keep=set(x['tag'] for x in ex);seed=int(sys.argv[2]);rng=np.random.default_rng([9,seed]);D={t:cod[t] for t in keep}
    E={t:split(D[t],*dep[t]) for t in keep};Q={t:[signs(e) for e in E[t]] for t in keep}
    for _ in range(300):
        w=slid(rng);ex2=[];X=[]
        for t in sorted(keep):
            for e,q in zip(E[t],Q[t]):
                y=situ(w[t],e[0][0],e[-1][0])
                if y<3: ex2.append(dict(tag=t,enc=ENC[t[:3]],e=e,y=y,t0=e[0][0],t1=e[-1][0]));X.append(q)
        X=np.array(X);io=np.array([x['enc'] in OPN for x in ex2])
        S2=Set(ex2,OPN,X=X[io]);H2=Set(ex2,HLD,X=X[~io])
        print('SLIDE %.4f %.4f %d %d'%(avg(pairs(loo(S2,S2.y),S2.y,S2.enc,OPN)),avg(pairs(H2.Z@train(S.Z,S.y),H2.y,H2.enc,HLD)) if len(H2.y) else np.nan,len(S2.y),len(H2.y)))
if part=='encounters':
    for u in OPN:
        k=[v for v in OPN if v!=u];o=run_open(Set(ex,k),500);h=run_held(Set(ex,k),H,500);print('LEAVE OUT %-8s open %.1f%% p=%.3f held %.1f%% p=%.3f'%(u,100*o[0],o[3],100*h[0],h[3]),flush=True)
    for u in HLD:
        h=run_held(S,Set(ex,[v for v in HLD if v!=u]),500);print('LEAVE OUT %-8s held %.1f%% p=%.3f'%(u,100*h[0],h[3]))
    k=['061','090+091'];print('only 061 and 090+091 train each other: %.1f%%'%(100*run_open(Set(ex,k),20)[0]))
if part=='units':
    unit={t:Counter(c[5] for c in cod[t]).most_common(1)[0][0] for t in cod}
    names={r['Tag'][2:]:(r['Name'],r['Unit']) for r in csv.DictReader(open(I+'codas.csv'))}
    used=sorted(set(x['tag'] for x in ex));print('wearers',{t:names[t] for t in used})
    # held out: train only on open exchanges of other units (and so of other whales); one encounter at a time
    P=[]
    for t in used:
        if t[:3] not in [d for e in HELD for d in e]: continue
    for u in HLD:
        us={unit[x['tag']] for x in ex if x['enc']==u};e=[x for x in ex if x['enc'] in OPN and unit[x['tag']] not in us]
        T=Set(e,OPN);h=Set(ex,[u]);p=pairs(h.Z@train(T.Z,T.y),h.y,h.enc,[u]);P+=p;print('UNIT held',u,us,'trained on',len(e),['%s%s %.0f%%'%(CL[q[1]][0],CL[q[2]][0],100*q[5]) for q in p])
    print('UNIT held total %.1f%%'%(100*avg(P)));P=[]
    for u in OPN:
        us={unit[x['tag']] for x in ex if x['enc']==u};e=[x for x in ex if x['enc'] in OPN and x['enc']!=u and unit[x['tag']] not in us]
        if not e: continue
        T=Set(e,OPN);h=Set(ex,[u]);p=pairs(h.Z@train(T.Z,T.y),h.y,h.enc,[u]);P+=p;print('UNIT open',u,us,'trained on',len(e),['%s%s %.0f%%'%(CL[q[1]][0],CL[q[2]][0],100*q[5]) for q in p])
    print('UNIT open total %.1f%%'%(100*avg(P)))
if part=='dups':
    rows=[r for r in csv.DictReader(open(I+'codas.csv'))];ici=lambda r:tuple(round(float(r['ICI%d'%k] or 0),4) for k in range(1,41))
    seen=defaultdict(list)
    for r in rows: seen[ici(r)].append((r['Tag'],float(r['TsTo'])))
    c=Counter();
    for v in seen.values():
        if len(v)>1: c[tuple(sorted(a for a,_ in v))]+=1
    print('same click intervals to 0.1 ms, by tags:',dict(c))
    bt=defaultdict(list)
    for r in rows: bt[r['Tag'][2:]].append(r)
    for t in sorted(bt):
        q=sorted(bt[t],key=lambda r:float(r['TsTo']));n=0;same=0
        for a,b in zip(q,q[1:]):
            if float(b['TsTo'])-float(a['TsTo'])<.05: n+=1;same+=abs(float(a['Duration'])-float(b['Duration']))<.02*float(a['Duration']) and a['nClicks']==b['nClicks']
        if n: print('CLOSE <50 ms',t,n,'of which same duration and clicks',same)
    c2={}
    for t in cod:
        o=[]
        for q in cod[t]:
            if o and q[0]-o[-1][0]<.05 and q[2]==o[-1][2] and abs(q[1]-o[-1][1])<.02*q[1]: continue
            o.append(q)
        c2[t]=o
    e=build(dep,c2,win);show('double codas removed',Set(e,OPN),Set(e,HLD),N)
    c3={t:[q for i,q in enumerate(cod[t]) if not(i and q[0]-cod[t][i-1][0]<.05)] for t in cod};e=build(dep,c3,win);show('all codas <50 ms after another removed',Set(e,OPN),Set(e,HLD),N)
if part=='sametag':
    # the other tags of the same days as test and as training
    e=[x for x in build(dep,cod,win,onetag=False)];used=set(x['tag'] for x in ex);o=[x for x in e if x['tag'] not in used]
    print('other tags',Counter(x['tag'] for x in o))
    ho=Set(o,HLD);oo=Set(o,OPN);print('other tags of held days, rule from open: %.1f%% n=%d'%(100*avg(pairs(ho.Z@train(S.Z,S.y),ho.y,ho.enc,HLD)),len(ho.y)))
    sw=[x for x in e if x['tag'] in (used-{'119b'})|{'119a'}];show('119a instead of 119b',Set(sw,OPN),Set(sw,HLD),N)
    show('all tags of all days',Set(e,OPN),Set(e,HLD),N)
    # one depth-only look at what the companion tag did in the same clock time
if part=='gap':
    for g in(15,60,120): e=build(dep,cod,win,gap=g);show('gap %d s'%g,Set(e,OPN),Set(e,HLD),1000)
    for g in(4,6,10): e=[x for x in ex if len(x['e'])>=g];show('at least %d codas'%g,Set(e,OPN),Set(e,HLD),1000)
