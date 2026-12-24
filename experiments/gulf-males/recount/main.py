import sys; sys.path.insert(0,'.')
from core import *
for s in SITES:
    a=Z[s]; j=np.isnan(a[:,2])|np.isnan(a[:,1])|np.isnan(a[:,3])
    print(s,'NaN rows',[(ts(r[0]/300),r[1:6].tolist()) for r in a[j]])
def counts(G,lab,**k):
    d,ok=table(G,**k); print('--',lab)
    for s in SITES:
        q=d['s']==s; g=G[s]
        print('  ',s,'rec h %.1f (slots %d)'%(g['rec'].sum()/12,g['rec'].sum()),'effort h %.1f'%(np.nansum(Z[s][:,2])/3600),'episodes',q.sum(),'ok',(q&ok).sum(),'weeks',len(set(d['w'][q&ok])),'fail before only',(q&(d['cb']<.95)&(d['ca']>=.95)).sum(),'after only',(q&(d['cb']>=.95)&(d['ca']<.95)).sum(),'both',(q&(d['cb']<.95)&(d['ca']<.95)).sum(),
          'group h/d overall %.3f'%((g['small']&g['rec']).sum()/g['rec'].sum()*24))
    print('   total ep',len(d),'ok',ok.sum(),'site-weeks',len(weeks(d[ok])[0]))
    return d,ok
G={s:grid(s) for s in SITES}
d,ok=counts(G,'main reading')
show('VOTE',test(d[ok])); show('VOTE other seed',test(d[ok],seed=2)); show('VOTE strat boot',test(d[ok],strat=True))
Gr={s:grid(s,rnd=True) for s in SITES}
e=counts(Gr,'149.999 rounded to 150'); show('  rounded',test(e[0][e[1]]))
e=counts(G,'after window from start of last slot',endshift=0); show('  endshift0',test(e[0][e[1]]))
Gl={s:dict(G[s]) for s in SITES}
for s in SITES: Gl[s]['large']=G[s]['large']&G[s]['rec']
e=counts(Gl,'large flags only in recorded slots'); show('  recflags',test(e[0][e[1]]))
e=counts(G,'join end->start 12h (145)',join=145); show('  join145',test(e[0][e[1]]))
x=d[ok].copy(); x['w']=x['b']//2016; show('week by last flag',test(x))
x['w']=(x['a']+x['b'])//2//2016; show('week by middle',test(x))
x=d[ok]
for s in SITES: show('site '+s,test(x[x['s']==s])); show('without '+s,test(x[x['s']!=s]))
print('(*) lines')
def near(q,lo,hi): # any small flag in slots
    return q
def quiet(x,mode):
    k=[]
    for r in x:
        f=G[r['s']]['small']; a,b=r['a'],r['b']
        if mode=='outside': v=f[a-36:a].any() or f[b+1:b+37].any()
        elif mode=='outside_incl': v=f[a-36:a+1].any() or f[b:b+37].any()
        elif mode=='both_sides': v=f[a-36:a+37].any() or f[b-36:b+37].any()
        elif mode=='outside_and_inside': v=f[a-36:b+37].any()
        k.append(not v)
    return np.array(k)
for m in ('both_sides','outside_incl','outside','outside_and_inside'): show('*1 quiet 3h '+m,test(x[quiet(x,m)]))
G2={s:dict(G[s]) for s in SITES}
for s in SITES: G2[s]['small']=G[s]['clk']&~G[s]['mid']&~G[s]['large']
e,o=table(G2); show('*2 clicks w/o mid/large = group',test(e[o]))
G3={s:dict(G[s]) for s in SITES}
for s in SITES: G3[s]['small']=G[s]['small']|(G[s]['clk']&~G[s]['mid']&~G[s]['large'])
e,o=table(G3); show('*2b small flag OR clicks w/o mid/large',test(e[o]))
Y=np.array([yr(i) for i in x['a']])
print('years',{s:dict(zip(*[q.tolist() for q in np.unique(Y[x['s']==s],return_counts=True)])) for s in SITES})
show('*3 without GC 2016',test(x[~((x['s']=='GC')&(Y==2016))]))
show('*4 without MC 2012',test(x[~((x['s']=='MC')&(Y==2012))]))
u,Bf,A=weeks(x); o=np.argsort(-abs(A-Bf)); print('top weeks',[(SITES[u[i]//10000],ts((u[i]%10000)*2016)[:10],round(Bf[i]*24,2),round(A[i]*24,2)) for i in o[:8]])
key=np.array([SITES.index(s)*10000 for s in x['s']])+x['w']
show('*5 without 3 weeks most different',test(x[~np.isin(key,u[o[:3]])]))
print('middle')
e,o=table(G,group='mid'); show('mid heard before/after LARGE episodes',test(e[o]))
e,o=table(G,src='mid'); print('mid episodes',len(e),o.sum(),{s:int((o&(e['s']==s)).sum()) for s in SITES}); show('small before/after MID episodes',test(e[o]))
for s in SITES: q=e[o]; show('   '+s,test(q[q['s']==s]))
for k,v in dict(w48=dict(win=576),w12=dict(win=144),j6=dict(join=72),j24=dict(join=288),j50=dict(join=600)).items():
    e,o=table(G,**v); show(k,test(e[o]))
np.savez('eps.npz',x=x)
