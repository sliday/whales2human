"""Do saved Monterey click times hold coda-like groups? Then the same search with real coda rhythms planted.
usage: python3 codas.py monterey_clicks.parquet sperm-whale-dialogues.csv"""
import sys,numpy as np,pandas as pd
d=pd.read_parquet(sys.argv[1]); d=d[d.start_s==60]   # without the five trial windows, see search.py
g=np.random.default_rng(0)
def groups(t):   # joined by gaps up to 600 ms, 4-20 clicks, 600 ms clear on both sides, middle gap 80-400 ms
    return sum(4<=len(x)<=20 and x[0]>.6 and x[-1]<59.4 and .08<=np.median(np.diff(x))<=.4 for x in np.split(t,np.flatnonzero(np.diff(t)>.6)+1))
def look(t,n=10):
    q=np.diff(t); return groups(t),float(np.mean([groups(np.r_[t[0],t[0]+np.cumsum(g.permutation(q))]) for _ in range(n)]))
use=d[d.clicks.between(4,399)]; R=np.array([look(np.asarray(t,float)) for t in use.click_times_s]); stand=(R[:,0]>=3)&(R[:,0]>3*R[:,1]+1)&(use.pings_38khz.values<5)
print(f'real: {len(use)} windows, {R[:,0].sum():.0f} groups, shuffled {R[:,1].sum():.0f}, windows that stand out {stand.sum()}')
c=pd.read_csv(sys.argv[2]); I=c[[x for x in c.columns if x.upper().startswith('ICI')]].to_numpy(float); C=[np.r_[0,np.cumsum(r[(r>0)&np.isfinite(r)])] for r in I]; C=[x for x in C if 4<=len(x)<=20]; print(len(C),'real coda rhythms to plant')
def plant(t,k):
    for _ in range(200):
        s=np.sort(g.uniform(1,55,k)); 
        if k==1 or np.diff(s).min()>3: break
    return np.sort(np.r_[t,np.concatenate([a+C[g.integers(len(C))] for a in s])])
for name,q in (('quiet, 0-3 clicks',d[d.clicks<4]),('4-49 clicks',d[d.clicks.between(4,49)]),('50-399 clicks',d[d.clicks.between(50,399)])):
    q=q.sample(min(300,len(q)),random_state=1); out=[]
    for k in(3,6,10):
        A=np.array([look(plant(np.asarray(t,float),k)) for t in q.click_times_s]); out.append(f'{k} codas {((A[:,0]>=3)&(A[:,0]>3*A[:,1]+1)).mean():.0%} (groups {A[:,0].sum():.0f} v {A[:,1].sum():.0f})')
    print('planted in',name,len(q),'windows, stand out:',' | '.join(out))
