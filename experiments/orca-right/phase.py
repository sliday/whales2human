"""After the score: descent, bottom and way up of dives deeper than 60 m. Usage: phase.py DIR case_study_2_data.csv case_study_1_data.csv"""
import glob,itertools,pathlib,sys,numpy as np
def fl(u):
    u=np.array(u)-.5; z=(np.array(list(itertools.product((1,-1),repeat=len(u)))) if len(u)<17 else np.random.default_rng(1).choice([-1,1],(40000,len(u))))@u; return np.mean(np.abs(z)>=abs(u.sum())-1e-12)
g={'__name__':'score'}; exec(open(pathlib.Path(__file__).with_name('score.py')).read(),g)
S={'2009 to 2014':{},'2020':{}}; D={'2009 to 2014':[],'2020':[]}
def add(where,t,z,r):
    m=z.max()
    if m<60: return
    b=np.flatnonzero(z>.85*m); part=np.where(np.arange(len(z))<b[0],0,np.where(np.arange(len(z))>b[-1],2,1)); k=(z>30)&(np.abs(r)>45)&(np.abs(r)<135)
    S[where].setdefault(t,[]).append(np.c_[part[z>30],k[z>30],r[z>30]>0])
    if k.sum()>=10: D[where].append((t,m,np.mean(r[k]>0)))
for f in sorted(glob.glob(sys.argv[1]+'/oo*.npz')):
    m=np.load(f); z=m['p'].astype(float); r=-np.degrees(m['roll'].astype(float)); d=np.diff(np.r_[0,(z>.5).astype(int),0])
    for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)):
        if z[a:b].max()>60: add('2009 to 2014',f.split('/oo')[1][:7],z[a:b:10],r[a:b:10])
q={}
for w,d,z,r in g['load'](*sys.argv[2:4]): q.setdefault((w,d),[]).append((z,r))
for (w,d),v in q.items(): v=np.array(v); add('2020',w,v[:,0],v[:,1])
for where,o in S.items():
    print(where)
    for i,n in enumerate(('way down','bottom, below 85% of the greatest depth','way up')):
        x,s=[],[]
        for t,v in o.items():
            v=np.concatenate(v); k=v[:,0]==i
            if k.sum()>=30: s.append(v[k,1].mean())
            if (k&(v[:,1]==1)).sum()>=10: x.append(v[k&(v[:,1]==1),2].mean())
        print(f"   {n}: on a side {100*np.mean(s):.0f}% of the time; of that on the right {100*np.mean(x):.0f}%, over half on {sum(a>.5 for a in x)} of {len(x)}, two-sided p {fl(x):.4f}")
    e=D[where]; y=np.array([a for _,_,a in e]); print(f"   single dives with 20 s or more on a side: {len(e)}, right above 80% in {100*np.mean(y>.8):.0f}%, between 20 and 80% in {100*np.mean((y>=.2)&(y<=.8)):.0f}%, below 20% in {100*np.mean(y<.2):.0f}%")
