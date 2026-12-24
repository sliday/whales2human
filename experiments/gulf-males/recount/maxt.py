import sys; sys.path.insert(0,'.')
from core import *
G={s:grid(s) for s in SITES}
for s in SITES:
    g=G[s]; g['un']=g['clk']&~g['mid']&~g['large']; g['any']=g['clk']
H=12
wins={'0-1':(0,12),'0-3':(0,36),'0-6':(0,72),'1-3':(12,24),'1-4':(12,36),'1-7':(12,72),'3-6':(36,36),'6-12':(72,72),'12-24':(144,144),'1-13':(12,144),'1-25':(12,288),'1-49':(12,576),'0-24':(0,288),'25-49':(300,288),'49-73':(588,288)}
subs={'all':lambda x:x['s']!='','DT':lambda x:x['s']=='DT','GC':lambda x:x['s']=='GC','MC':lambda x:x['s']=='MC','noDT':lambda x:x['s']!='DT','noGC':lambda x:x['s']!='GC','noMC':lambda x:x['s']!='MC',
 '<=2013':lambda x:np.array([yr(i) for i in x['a']])<=2013,'>=2014':lambda x:np.array([yr(i) for i in x['a']])>=2014}
U=np.arange(30000); keys=set(); looks=[]
for j in (72,144,288):
  for wn,(gp,wi) in wins.items():
    for lab in ('small','un','mid','any'):
      d,o=table(G,join=j,gap=gp,win=wi,group=lab); x=d[o]
      for sn,f in subs.items():
        y=x[f(x)]
        if len(y)<5: continue
        u,Bf,A=weeks(y); df=A-Bf
        if (df!=0).sum()<4: continue
        looks.append((j,wn,lab,sn,len(y),(df!=0).sum(),y['hb'].mean()*24,y['ha'].mean()*24,A.sum()/Bf.sum() if Bf.sum() else np.inf,df.sum()/np.sqrt((df**2).sum()),dict(zip(u.tolist(),df.tolist())))); keys|=set(u.tolist())
keys=np.array(sorted(keys)); pos={k:i for i,k in enumerate(keys)}
M=np.zeros((len(looks),len(keys)))
for i,l in enumerate(looks):
    v=l[10]
    for k,q in v.items(): M[i,pos[k]]=q
M/=np.sqrt((M**2).sum(1))[:,None]
z=np.array([l[9] for l in looks]); rng=np.random.default_rng(5); N=19999
fams={'whole grid':np.ones(len(looks),bool),
 'join12 only':np.array([l[0]==144 for l in looks]),
 'join12, small label':np.array([l[0]==144 and l[2]=='small' for l in looks]),
 'asked: join12, small, 0-6 & 1-7, all+3 sites':np.array([l[0]==144 and l[2]=='small' and l[1] in('0-6','1-7') and l[3] in('all','DT','GC','MC') for l in looks])}
mx={k:[] for k in fams}; one=np.zeros(len(looks)); 
for _ in range(20):
    S=rng.integers(0,2,(1000,len(keys)))*2-1.; T=np.abs(S@M.T)
    one+=(T>=np.abs(z)-1e-9).sum(0)
    for k,f in fams.items(): mx[k].append(T[:,f].max(1))
one=(1+one)/20001
print('looks',len(looks),'with p<=.05:',(one<=.05).sum(),' p<=.01:',(one<=.01).sum())
for k,f in fams.items():
    m=np.concatenate(mx[k]); idx=np.where(f)[0]; o=idx[np.argsort(-np.abs(z[idx]))[:6]]
    print('==',k,f.sum(),'looks, p<=.05 in',(one[f]<=.05).sum())
    for i in o: l=looks[i]; print('  join%dh %s h %s %s n=%d wk=%d before %.2f after %.2f ratio %.2f z=%.2f p=%.4f family p=%.4f'%(l[0]/12,l[1],l[2],l[3],*l[4:10],one[i],(1+(m>=abs(z[i])-1e-9).sum())/(len(m)+1)))
