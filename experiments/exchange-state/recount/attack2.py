import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from recount import *
dep,cod,win=load();ex=build(dep,cod,win);part=sys.argv[1]
S=Set(ex,OPN);H=Set(ex,HLD)
fine=defaultdict(dict)
for r in csv.DictReader(open(I+'situations.csv')): fine[r['tag'][2:]][int(r['window_start_s'])//10]=r['situation']
for x in ex:
    ws=[fine[x['tag']].get(w,'none') for w in range(int(x['t0']//10),int(x['t1']//10)+1)]
    x['sub']=Counter(w for w in ws if MAP.get(w,3)==x['y']).most_common(1)[0][0]
def med(e): return np.median([c[1] for c in e])
if part=='sub':
    print('sub-situations:');
    for k in('deep_descent','sinking_shallow','deep_ascent','rising_shallow','stay'):
        for nm,es in(('open',OPN),('held',HLD)):
            q=[x for x in ex if x['sub']==k and x['enc'] in es]
            if q: print('  %-16s %s n=%2d mean coda duration %.2f s, share 5R %.2f, share 1+1+3 %.2f'%(k,nm,len(q),np.mean([np.mean([c[1] for c in x['e']]) for x in q]),np.mean([signs(x['e'])[9] for x in q]),np.mean([signs(x['e'])[8] for x in q])))
    for nm,ks in(('deep_descent v rest of classes',{'deep_descent','deep_ascent','rising_shallow','stay'}),('small moves only: sinking, rising, stay',{'sinking_shallow','rising_shallow','stay'}),('deep only for DOWN and UP',{'deep_descent','deep_ascent','stay'})):
        e=[x for x in ex if x['sub'] in ks];show(nm,Set(e,OPN),Set(e,HLD),2000,detail=nm.startswith('small'))
    # trained on everything, tested on small sinking only
    V=loo(S,S.y);
    for nm,T,V in(('open',S,V),('held',H,H.Z@train(S.Z,S.y))):
        i=np.array([x['sub']!='deep_descent' for x in T.ex]);print('small sinking v UP and SHALLOW, full rule',nm,['%s %s%s %dx%d %.0f%%'%(p[0],CL[p[1]][0],CL[p[2]][0],p[3],p[4],100*p[5]) for p in pairs(V[i],T.y[i],T.enc[i],T.encs) if p[1]==0])
    print('061 values D-S, D-U:',[(int(x['t0']),CL[x['y']][0],round(v[0]-v[2],2),round(v[0]-v[1],2)) for x,v in zip(S.ex,loo(S,S.y)) if x['tag']=='061b'])
if part=='us':
    e=[x for x in ex if x['y']!=0]
    show('UP v SHALLOW, trained on these only',Set(e,OPN),Set(e,HLD),2000,detail=True)
    k=[u for u in OPN if u!='061'];h=run_open(Set(e,k),2000);print('same without 061: open %.1f%% p=%.3f'%(100*h[0],h[3]))
    allp=pairs(loo(S,S.y),S.y,S.enc,OPN)+pairs(H.Z@train(S.Z,S.y),H.y,H.enc,HLD)
    q=[p for p in allp if p[1:3]==(1,2)];print('UP v SHALLOW main rule all encounters %.1f%%, without 061 %.1f%%'%(100*avg(q),100*avg([p for p in q if p[0]!='061'])))
    e=build(dep,cod,win,lab='depth');T=Set(e,OPN);h=Set(e,HLD);print('depth-only labels, by pair:',[(p[0],CL[p[1]][0]+CL[p[2]][0],p[3],p[4],round(100*p[5])) for p in pairs(loo(T,T.y),T.y,T.enc,OPN)+pairs(h.Z@train(T.Z,T.y),h.y,h.enc,HLD)])
    lab={(x['tag'],x['t0']):x['y'] for x in ex};ct=Counter((CL[lab[(x['tag'],x['t0'])]] if (x['tag'],x['t0']) in lab else 'not kept',CL[x['y']]) for x in e);print('movement label -> depth label',dict(ct))
if part=='B':
    # B again: exchange means, rotation inside a tag, merged events, by speaker; and how 1+1+3 looks in DOWN
    rows=[];ici={}
    for r in csv.DictReader(open(I+'codas.csv')): ici[(r['Tag'][2:],float(r['TsTo']),float(r['Duration']))]=([float(r['ICI%d'%k] or 0) for k in range(1,6)],r['guy_coda_type'],r['nClicks'])
    def stat(items,y,q):
        n=dd=0
        for u in OPN+HLD:
            A=[m for (e,t,m),c in zip(items,y) if e==u and c==q[0]];C=[m for (e,t,m),c in zip(items,y) if e==u and c==q[1]]
            if A and C: w=len(A)*len(C)/(len(A)+len(C));n+=w*(np.mean(A)-np.mean(C));dd+=w
        return n/dd if dd else np.nan
    for nm,f in(('all',lambda c:True),('tagged whale',lambda c:c[4]),('other whales',lambda c:not c[4]),('only codas 0.7 s or longer',lambda c:c[1]>=.7)):
        it=[];y=[]
        for x in ex:
            d=[c[1] for c in x['e'] if c[3]=='1+1+3' and f(c)]
            if d: it.append((x['enc'],x['tag'],np.mean(d)));y.append(x['y'])
        y=np.array(y);tg=np.array([a[1] for a in it]);rng=np.random.default_rng(4)
        for q in PAIRS:
            o=stat(it,y,q);nul=[]
            for _ in range(3000):
                z=y.copy()
                for t in np.unique(tg): i=np.where(tg==t)[0];z[i]=np.roll(y[i],rng.integers(len(i)))
                nul.append(stat(it,z,q))
            nul=np.array(nul);nul=nul[~np.isnan(nul)];print('B %-26s %s - %s %+.3f s, rotation two-sided p=%.3f'%(nm,CL[q[0]],CL[q[1]],o,(1+np.sum(abs(nul)>=abs(o)-1e-12))/(1+len(nul))))
    for a in range(3):
        L=[(x,c) for x in ex if x['y']==a for c in x['e'] if c[3]=='1+1+3'];d=np.array([c[1] for _,c in L]);h=np.histogram(d,[0,.3,.4,.5,.6,.7,.8,.9,1,1.1,1.2,1.3,1.5,2,9])[0]
        R=np.array([ici[(x['tag'],c[0],c[1])][0][:4] for x,c in L]);g=Counter(ici[(x['tag'],c[0],c[1])][1] for x,c in L).most_common(5);sh=d<.7
        print(CL[a],'1+1+3 durations by bin 0,.3,.4,.5,.6,.7,.8,.9,1,1.1,1.2,1.3,1.5,2:',h,'| other coder',g,'| <0.7 s: n=%d'%sh.sum(),'share of duration in 4 gaps',np.round((R[sh]/d[sh,None]).mean(0),2) if sh.any() else '','others',np.round((R[~sh]/d[~sh,None]).mean(0),2))
if part=='companion':
    # clock offset between tags of one day from codas with the same click intervals or the same (duration, clicks) pattern
    rows=list(csv.DictReader(open(I+'codas.csv')));full=defaultdict(list)
    for r in rows: full[r['Tag'][2:]].append((float(r['TsTo']),tuple(round(float(r['ICI%d'%k] or 0),3) for k in range(1,8)),r['TagOnTime'],r['Name']))
    allx=build(dep,cod,win,onetag=False);tot=Counter();rowsout=[]
    for a,b in(('119a','119b'),('090a','090b'),('091a','091b'),('100a','100b'),('078a','078c'),('106a','106b')):
        D=[x[0]-y[0] for x in full[a] for y in full[b] if max(abs(p-q) for p,q in zip(x[1],y[1]))<=.002]
        D=np.array(D);hh=[int(x) for x in full[a][0][2].split(':')];hb=[int(x) for x in full[b][0][2].split(':')];clk=(hb[0]-hh[0])*3600+(hb[1]-hh[1])*60+hb[2]-hh[2]
        if len(D)<3: print(a,b,'no shared codas; clock difference',clk);continue
        best=max(D,key=lambda v:np.sum(abs(D-v)<3));n=np.sum(abs(D-best)<3);off=np.median(D[abs(D-best)<3]);print(a,b,'offset from shared codas %.1f s (%d codas), from tag clocks %d s'%(off,n,clk))
        if n<8: continue
        for s,t,o in((a,b,-off),(b,a,off)):
            for x in allx:
                if x['tag']!=s: continue
                t0,t1=x['t0']+o,x['t1']+o
                if t0<dep[t][0] or t1>dep[t][1]: continue
                ws=[fine[t].get(w,'none') for w in range(int(t0//10),int(t1//10)+1)];c=situ(win[t],t0,t1)
                share=np.mean([s_[9] for s_ in [signs(x['e'])]]);rowsout.append((s,CL[x['y']],(CL+['other'])[c],np.mean([q[1] for q in x['e']]),share))
    T=defaultdict(list)
    for r in rowsout: T[(r[1],r[2])].append(r[3])
    print('own class, companion class: n, mean coda duration');[print('  ',k,len(v),round(np.mean(v),2)) for k,v in sorted(T.items())]
if part=='nokinds':
    e=build(dep,cod,win,filt=lambda c:c[3]!='1+1+3' and not c[3].startswith('5R'));show('no 5R and no 1+1+3 codas',Set(e,OPN,[0,1,2,3,4,5,6,7,10,11,12]),Set(e,HLD,[0,1,2,3,4,5,6,7,10,11,12]),2000)
    e=build(dep,cod,win,filt=lambda c:c[3]!='1+1+3');show('no 1+1+3 codas',Set(e,OPN),Set(e,HLD),2000)
    e=build(dep,cod,win,filt=lambda c:c[4]);show('tagged whale only',Set(e,OPN),Set(e,HLD),2000)
    # inputs: how many codas and exchanges are lost
    for t in sorted(set(x['tag'] for x in ex)):
        c=cod[t];a=split(c,0,1e9,minm=1);k=[x for x in ex if x['tag']==t];p,fs=depth(t);z=p[int(dep[t][0]*fs):int(dep[t][1]*fs)]
        print('INPUT',t,'codas',len(c),'in kept',sum(len(x['e']) for x in k),'exchanges any size',len(a),'>=3',sum(len(q)>=3 for q in a),'kept',len(k),'last coda at %.0f%% of time on whale'%(100*c[-1][0]/dep[t][1]),'depth on whale %.0f..%.0f'%(z.min(),z.max()))
