import sys; sys.path.insert(0,'.')
from core import *
G={s:grid(s) for s in SITES}; C={}
for s in SITES:
    a=Z[s]; c=np.zeros(G[s]['n']); c[(a[:,0]/300).astype(int)]=np.nan_to_num(a[:,1]); C[s]=c
hm=lambda b:'%02d:%02d'%(b//12,b%12*5)
def bd(s): # boundary index of slot i vs i-1
    n=G[s]['n']; return np.arange(1,n)%288
def pairs(s,kind):
    g=G[s]; lab=g['small']|g['mid']|g['large']
    ok={'label':lab[1:]&lab[:-1],'click':g['clk'][1:]&g['clk'][:-1],'rec':g['rec'][1:]&g['rec'][:-1]}[kind]
    return ok
def ch(s,f):
    x=G[s][f]; return x[1:]!=x[:-1]
print('A. change of flag between neighbours that both carry a label; all sites')
for f in ('small','mid','large'):
    N=np.zeros(288);K=np.zeros(288)
    for s in SITES:
        ok=pairs(s,'label'); b=bd(s); N+=np.bincount(b[ok],minlength=288); K+=np.bincount(b[ok&ch(s,f)],minlength=288)
    r=K/N; o=np.argsort(-r)[:6]; rest=np.arange(288)!=0
    print(f,'midnight %d/%d = %.3f; other 287: %d/%d = %.4f; max of others %.4f'%(K[0],N[0],r[0],K[rest].sum(),N[rest].sum(),K[rest].sum()/N[rest].sum(),r[rest].max()),'top',[(hm(i),int(K[i]),int(N[i]),round(r[i],3)) for i in o])
print('   any change by hour of boundary (midnight boundary taken out):')
N=np.zeros(288);K=np.zeros(288)
for s in SITES:
    g=G[s]; ok=pairs(s,'label'); b=bd(s); c=ch(s,'small')|ch(s,'mid')|ch(s,'large'); N+=np.bincount(b[ok],minlength=288);K+=np.bincount(b[ok&c],minlength=288)
K2=K.copy();N2=N.copy();K2[0]=N2[0]=0; print('  ',(1000*K2.reshape(24,12).sum(1)/N2.reshape(24,12).sum(1)).round(1),'per 1000; total changes',K.sum(),'at midnight',K[0],'expected there %.1f'%(N[0]*K2.sum()/N2.sum()))
print('B. by site, any label change'); 
for s in SITES:
    ok=pairs(s,'label'); b=bd(s); c=ch(s,'small')|ch(s,'mid')|ch(s,'large'); m=b==0
    print(s,'midnight %d/%d = %.3f others %d/%d = %.4f'%((ok&c&m).sum(),(ok&m).sum(),(ok&c&m).sum()/(ok&m).sum(),(ok&c&~m).sum(),(ok&~m).sum(),(ok&c&~m).sum()/(ok&~m).sum()))
    a=Z[s]; t=(a[:,0]/300).astype(int); cut=list(np.where(np.diff(t)>200)[0])
    for w in {'GC':['2012-12-12 16:55'],'MC':['2010-12-20 10:35','2011-03-22 06:35','2012-12-11 12:35','2014-09-29 06:35'],'DT':['2012-12-07 22:35']}[s]:
        v=int((D.datetime.strptime(w,'%Y-%m-%d %H:%M')-B).total_seconds()/300); cut.append(np.searchsorted(t,v)-1)
    cut=np.unique(cut); st=np.r_[0,cut+1]; en=np.r_[cut,len(t)-1]
    for i,j in zip(st,en):
        if j-i<200: continue
        q=np.zeros(len(ok),bool); q[t[i]:t[j]]=True; k=ok&q; ls=ch(s,'large')
        ep=[e for e in episodes(G[s]['large']) if t[i]<=e[0]<=t[j]]
        print('   ',ts(t[i])[:10],'midnight %3d/%3d others %4d/%5d = %.4f | episodes %d start 00:00 %d end 24:00 %d'%((k&c&m).sum(),(k&m).sum(),(k&c&~m).sum(),(k&~m).sum(),(k&c&~m).sum()/max((k&~m).sum(),1),len(ep),sum(e[0]%288==0 for e in ep),sum(e[1]%288==287 for e in ep)))
print('C. clicks at each boundary: both slots recorded')
R={}
for nm,fn in (('click slot on/off change',lambda s:(G[s]['clk'][1:]!=G[s]['clk'][:-1]).astype(float)),('abs log2 count ratio (both>0)',lambda s:np.where((C[s][1:]>0)&(C[s][:-1]>0),np.abs(np.log2(np.maximum(C[s][1:],1)/np.maximum(C[s][:-1],1))),np.nan)),('click slot share (slot after)',lambda s:G[s]['clk'][1:].astype(float)),('count in slot after',lambda s:C[s][1:]),('recorded slot after',None)):
    S=np.zeros(288);N=np.zeros(288)
    for s in SITES:
        b=bd(s)
        if fn is None: 
            h=G[s]['has']; day=np.zeros(len(h),bool); i=np.where(h)[0]; v=np.zeros(len(b),bool)
            # days with >=200 slots present
            dd=np.bincount(i//288,minlength=len(h)//288+1); v=dd[np.arange(1,len(h))//288]>=200; val=G[s]['rec'][1:].astype(float)
        else: v=pairs(s,'rec'); val=fn(s); v=v&~np.isnan(val)
        S+=np.bincount(b[v],val[v],minlength=288); N+=np.bincount(b[v],minlength=288)
    m=S/N; ot=m[1:]; nb=np.r_[m[-6:],m[1:7]]; print('  %-32s 00:00 %.4f; 23:30-00:30 neighbours %.4f; others mean %.4f sd %.4f min %.4f max %.4f; rank of midnight from top %d/288'%(nm,m[0],nb.mean(),ot.mean(),ot.std(),ot.min(),ot.max(),(m>m[0]).sum()+1), 'top',[(hm(i),round(m[i],3)) for i in np.argsort(-m)[:3]])
print('D. large episodes over the day')
d,ok=table(G)
for nm,z in (('all 267',d),('168',d[ok])):
    f=z['a']%288; l=z['b']%288
    print(nm,'first flag by hour',np.bincount(f//12,minlength=24).tolist(),'slot 00:00 exactly:',(f==0).sum()); print('    last flag by hour',np.bincount(l//12,minlength=24).tolist(),'slot 23:55 exactly:',(l==287).sum(),'both',((f==0)&(l==287)).sum(),'either',((f==0)|(l==287)).sum())
    for s in SITES: q=z['s']==s; print('     ',s,'n',q.sum(),'start 00:00',(f[q]==0).sum(),'end 23:55',(l[q]==287).sum(),'either',((f[q]==0)|(l[q]==287)).sum())
    i,k=np.unique(f,return_counts=True); j=np.argsort(-k)[:3]; print('    commonest first',[(hm(i[v]),int(k[v])) for v in j]); i,k=np.unique(l,return_counts=True); j=np.argsort(-k)[:3]; print('    commonest last',[(hm(i[v]),int(k[v])) for v in j])
gc=(d['s']=='GC')&(d['a']>=int((D.datetime(2016,7,20)-B).total_seconds()/300)); f=d['a'][gc]%288; l=d['b'][gc]%288; print('GC10',gc.sum(),(f==0).sum(),(l==287).sum())
print('E. what the slots next to midnight carry: 00:00 start -> slots before; 23:55 end -> slots after (first 12 slots)')
def L(s,i): g=G[s]; return 'B' if g['small'][i] and g['large'][i] else 'S' if g['small'][i] else 'L' if g['large'][i] else 'M' if g['mid'][i] else 'u' if g['clk'][i] else '.' if g['rec'][i] else ' '
import collections
for nm,q,rg in (('before 00:00 starts',d['a']%288==0,lambda r:range(r['a']-12,r['a'])),('after 23:55 ends',d['b']%288==287,lambda r:range(r['b']+1,r['b']+13)),('before other starts',d['a']%288!=0,lambda r:range(r['a']-12,r['a'])),('after other ends',d['b']%288!=287,lambda r:range(r['b']+1,r['b']+13))):
    for site in ('all','GC'):
        z=d[q&((d['s']==site)|(site=='all'))]; cn=collections.Counter(L(r['s'],i) for r in z for i in rg(r)); tot=max(sum(cn.values()),1); print('  ',nm,site,'n',len(z),{k:round(v/tot,3) for k,v in sorted(cn.items())})
print('F. transitions at midnight and elsewhere (both slots labelled, single label each)')
for m0 in (True,False):
    cn=collections.Counter()
    for s in SITES:
        g=G[s]; k=np.where(g['large'],2,np.where(g['mid'],1,0)); o=pairs(s,'label')&((bd(s)==0)==m0); i=np.where(o)[0]
        for a_,b_ in zip(k[i],k[i+1]): cn['SML'[a_]+'SML'[b_]]+=1
    print('  midnight' if m0 else '  elsewhere',dict(sorted(cn.items())))
