exec(open('rate.py').read())
rng=np.random.default_rng(2); G=45
def st(f,c1,c2,ref,W): return block(f,c2,c2+W,ref=ref)[0]-block(f,c1-W,c1,ref=ref)[0]
data=[]
for W in (60,90):
    ob=[];pre=[];pos=[];nt=[]
    for k,j,s,L in rests():
        f=feat(env(seg(k,s,L)['Aw'])[1]); ref=ref_rate(f)
        if k in TURNERS:
            z,t1,t2=turn_time(k,s,L); ob.append(st(f,t1,t2,ref,W)/ref); pre.append([st(f,c,c+G,ref,W)/ref for c in np.arange(20+W,t1-G-W+1,20)]); pos.append([st(f,c,c+G,ref,W)/ref for c in np.arange(t2+W+60,L-20-G-W,30)])
        else: nt.append([st(f,c,c+G,ref,W)/ref for c in np.arange(100+W,L-20-G-W,30)])
    ob=np.array(ob); P=np.concatenate([np.array(p) for p in pre]); Q=np.concatenate([np.array(p) for p in pos]); N=np.concatenate(nt)
    late=np.concatenate([np.array(p)[-3:] for p in pre if len(p)]); print('W',W,'turn step/ref',np.round(ob,3),'mean',ob.mean().round(3),'sem',(ob.std(ddof=1)/12**.5).round(3),'n>0',(ob>0).sum())
    print('  placebo pre n',len(P),'mean',P.mean().round(3),'sd',P.std().round(3),'late pre',late.mean().round(3),'post',len(Q),Q.mean().round(3),Q.std().round(3),'no-turn',len(N),N.mean().round(3),N.std().round(3))
    pool=[np.array(list(p)+list(q)) for p,q in zip(pre,pos)]; av=np.array([np.mean([rng.choice(p) for p in pool if len(p)]) for _ in range(20000)]); print('  random-time test all placebo: p',(av>=ob.mean()).mean(), 'max',av.max().round(3))
    has=[i for i,p in enumerate(pre) if len(p)]; av=np.array([np.mean([rng.choice(pre[i]) for i in has]) for _ in range(20000)]); print('  pre-only placebo rests',len(has),'obs',ob[has].mean().round(3),'p',(av>=ob[has].mean()).mean())
    wh=[ob[:3].mean(),ob[3:7].mean(),ob[7:].mean()]; print('  per whale',np.round(wh,3))
