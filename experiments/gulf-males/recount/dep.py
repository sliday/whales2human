import sys; sys.path.insert(0,'.')
from core import *
G={s:grid(s) for s in SITES}
d,ok=table(G)
print('by deployment block'); X=[]
for s in SITES:
    a=Z[s]; t=(a[:,0]/300).astype(int); cut=list(np.where(np.diff(t)>200)[0])
    # deployments that follow each other without a gap, from the table
    for w in {'GC':['2012-12-12 16:55'],'MC':['2010-12-20 10:35','2011-03-22 06:35','2012-12-11 12:35','2014-09-29 06:35'],'DT':['2012-12-07 22:35']}[s]:
        v=int((D.datetime.strptime(w,'%Y-%m-%d %H:%M')-B).total_seconds()/300); cut.append(np.searchsorted(t,v)-1)
    cut=np.unique(cut); st=np.r_[0,cut+1]; en=np.r_[cut,len(t)-1]
    for i,j in zip(st,en):
        if j-i<200: continue
        q=slice(t[i],t[j]+1); g=G[s]; n=g['rec'][q].sum(); k=(g['clk'][q]&g['rec'][q]).sum(); nl=(g['clk']&~g['small']&~g['mid']&~g['large'])[q].sum()
        e=(d['s']==s)&(d['a']>=t[i])&(d['a']<=t[j]); y=d[e&ok]
        print(s,ts(t[i])[:10],ts(t[j])[:10],'%4.0f d, small %.2f h/d, nolabel %.3f of click slots, large eps %d = %.1f per 100 d, counted %d'%(n/288,g['small'][q].sum()/n*24,nl/max(k,1),e.sum(),e.sum()/n*28800,(e&ok).sum()), 'b %.1f a %.1f'%(y['hb'].mean()*24,y['ha'].mean()*24) if len(y) else '')
        X.append((nl/max(k,1),e.sum()/n*28800))
X=np.array(X); r=lambda v:np.argsort(np.argsort(v)); print('rank corr nolabel share v episodes per day %.2f, n=%d'%(np.corrcoef(r(X[:,0]),r(X[:,1]))[0,1],len(X)))
x=d[ok]; y=np.array([yr(i) for i in x['a']])
print('MC before / after the 2014 move of 15 km'); q=(x['s']=='MC'); show('MC to 2013',test(x[q&(y<=2013)])); show('MC from 2014',test(x[q&(y>=2014)]))
# overlap: slots used both as after of one and before of another; episodes whose window holds another episode's flags
n1=n2=0
for r in x:
    g=G[r['s']]['large']; n1+=g[r['a']-300:r['a']-12].any() or g[r['b']+13:r['b']+301].any()
print('episodes whose windows hold large flags of another episode',n1)
print('length h quantiles',np.percentile((x['b']-x['a']+1)/12,[0,25,50,75,100]).round(2),'one-flag',(x['k']==1).sum(),'small flag inside or same slot',sum(G[r['s']]['small'][r['a']:r['b']+1].any() for r in x))
print('largest week shares of all hours'); u,b,a=weeks(x); t=a+b; o=np.sort(t)[::-1]; print((o[:10].sum()/t.sum()).round(3),'top 10 weeks; effective weeks by hours %.0f, by squared differences %.0f'%(t.sum()**2/(t**2).sum(),((a-b)**2).sum()**2/((a-b)**4).sum()))
v=x[x['k']>=5]; show('>=5 flags',test(v))
