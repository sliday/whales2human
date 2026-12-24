import sys; sys.path.insert(0,'.')
from core import *
G={s:grid(s) for s in SITES}; hm=lambda b:'%02d:%02d'%(b//12,b%12*5)
d10=int((D.datetime(2016,7,20)-B).total_seconds()/300)
def code(s): g=G[s]; return np.where(g['large'],3,np.where(g['mid'],2,np.where(g['small'],1,0)))
K={s:code(s) for s in SITES}
print('1. label before -> next label, up to 3 h apart, silence allowed: every clock boundary crossed by the pair')
N=np.zeros(288);X=np.zeros(288);NL=np.zeros(288);out={}
for s in SITES:
    i=np.where(K[s]>0)[0]; a,b=i[:-1],i[1:]; o=(b-a)<=36; a,b=a[o],b[o]; c=K[s][a]!=K[s][b]; n=np.zeros(288);x=np.zeros(288); l=np.zeros(288)
    for u,v,w in zip(a[c],b[c],(K[s][a[c]]==3)|(K[s][b[c]]==3)): x[np.arange(u+1,v+1)%288]+=1/(v-u); l[np.arange(u+1,v+1)%288]+=w/(v-u)
    for k in range(1,37):
        q=(b-a)==k
        for j in range(1,k+1): n+=np.bincount((a[q]+j)%288,minlength=288)
    # share of pairs that differ among all pairs spanning a boundary
    y=np.zeros(288)
    for u,v in zip(a[c],b[c]): y[np.arange(u+1,v+1)%288]+=1
    r=y/n; print(s,'pairs spanning 00:00 that differ %d of %d = %.3f; other boundaries mean %.3f, max %.3f at %s'%(y[0],n[0],r[0],r[1:].mean(),r[1:].max(),hm(int(np.argmax(r[1:]))+1))); N+=n;X+=y;NL+=l
r=X/N; print('all %d of %d = %.3f; others mean %.4f sd %.4f max %.3f; ranks of 23:50..00:10'%(X[0],N[0],r[0],r[1:].mean(),r[1:].std(),r[1:].max()),r[[286,287,0,1,2]].round(3))
print('2. 24 h windows holding more than one class, by where the 24 h begin (0 = UTC day)')
def mixed(s,off,sel=None):
    k=K[s][off:]; m=len(k)//288; k=k[:m*288].reshape(m,288); h=np.stack([(k==c).any(1) for c in(1,2,3)]).sum(0); return (h>1).sum(),(h>0).sum(),((k==3).any(1)&(k==1).any(1)).sum(),(k==3).any(1).sum()
for s in SITES+('all',):
    v=np.array([np.sum([mixed(q,o) for q in (SITES if s=='all' else (s,))],0) for o in range(0,288,6)]); f=v[:,0]/v[:,1]; g=v[:,2]/v[:,3]
    print('  ',s,'UTC day: mixed %d of %d labelled days = %.3f; begun at other hours mean %.3f min %.3f (at %s) max %.3f | days with large that also have small %.3f, other begins mean %.3f min %.3f'%(v[0,0],v[0,1],f[0],f[1:].mean(),f[1:].min(),hm(6*(1+int(np.argmin(f[1:])))),f[1:].max(),g[0],g[1:].mean(),g[1:].min()))
print('3. episodes whose edge IS the day edge: first large = first label of the UTC day with small/mid in the X h before 00:00; last large = last label of the day with small/mid in the X h after 24:00')
def edges(x,Kx,X=36,cls=(1,2)):
    st=[];en=[]
    for r in x:
        k=Kx[r['s']]; m=r['a']//288*288; e=(r['b']//288+1)*288
        st.append((k[m:r['a']]==0).all() and np.isin(k[max(m-X,0):m],cls).any() and r['a']-m<=X); en.append((k[r['b']+1:e]==0).all() and np.isin(k[e:e+X],cls).any() and e-r['b']<=X)
    return np.array(st,bool),np.array(en,bool)
d,ok=table(G); x=d[ok]
for nm,z in (('all',d),('168',x),('GC',x[x['s']=='GC']),('GC10',x[(x['s']=='GC')&(x['a']>=d10)]),('MC',x[x['s']=='MC']),('DT',x[x['s']=='DT'])):
    a,b=edges(z,K); a1,b1=edges(z,K,cls=(1,)); print('  ',nm,len(z),'start cut',a.sum(),'end cut',b.sum(),'both',(a&b).sum(),'| with small only: start',a1.sum(),'end',b1.sum())
# placebo: same definition with the day begun at other hours
pl=[]
for o in range(12,288,12):
    Ks={s:np.concatenate([np.zeros(288-o,int),K[s]]) for s in SITES}; z=d.copy(); z['a']+=288-o; z['b']+=288-o; a,b=edges(z,Ks); pl.append((a.sum(),b.sum()))
print('   placebo, day begun at 01..23 h: start cut mean %.1f max %d; end cut mean %.1f max %d'%(np.mean([p[0] for p in pl]),max(p[0] for p in pl),np.mean([p[1] for p in pl]),max(p[1] for p in pl)))
print('4. filters on the vote and on the first hours')
def filt(z,Kx):
    a,b=edges(z,Kx); f=z['a']%288; l=z['b']%288
    return {'none':np.ones(len(z),bool),'drop start-cut or end-cut (reads small)':~(a|b),'drop start-cut only':~a,'drop end-cut only':~b,'clock: first 00-01 or last 23-24':~((f<12)|(l>=276)),'clock: first or last within 1 h of 00:00, either side':~((f<12)|(f>=276)|(l<12)|(l>=276)),'clock: within 3 h, either side':~((f<36)|(f>=252)|(l<36)|(l>=252))}
for gp,wi,nm in ((12,288,'24 h'),(0,72,'0-6 h'),(12,72,'1-7 h')):
    e,o=table(G,gap=gp,win=wi); y=e[o]
    for lab,q in filt(y,K).items():
        show(nm+' '+lab[:38],test(y[q],N=19999,nb=4000)); g=(y['s']=='GC'); 
        if nm!='24 h' and lab in('none','drop start-cut or end-cut (reads small)','clock: first 00-01 or last 23-24','clock: first or last within 1 h of 00:00, either side','clock: within 3 h, either side'): show('      GC10 only',test(y[q&g&(y['a']>=d10)],N=19999,nb=4000))
print('   the affected episodes alone, 24 h'); a,b=edges(x,K); show('start-cut',test(x[a],N=9999,nb=2000)); show('end-cut',test(x[b],N=9999,nb=2000))
print('   any clicks (label ignored)'); 
for s in SITES: G[s]['any']=G[s]['clk']
for gp,wi,nm in ((12,288,'24 h'),(0,72,'0-6 h'),(12,72,'1-7 h')):
    e,o=table(G,gap=gp,win=wi,group='any'); y=e[o]; show(nm+' any clicks all',test(y,N=19999,nb=4000)); show(nm+' any clicks GC10',test(y[(y['s']=='GC')&(y['a']>=d10)],N=19999,nb=4000))
