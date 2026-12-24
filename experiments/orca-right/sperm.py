"""Do sperm whales lie on one side at depth? Usage: sperm.py S06_DIR S06_NEW_DIR   (three tags with a turned axis are left out, T-1613)"""
import glob,re,sys,numpy as np,scipy.io,itertools
o={}
for f in sorted(glob.glob(sys.argv[1]+'/sw*prh*.mat')+glob.glob(sys.argv[2]+'/sw*prh*.mat')):
    t=re.search(r'sw(\d\d_\d+[a-z])',f)[1]
    if t in('14_106b','14_114b','14_119b'): continue
    m=scipy.io.loadmat(f,variable_names=['roll','pitch','p','fs']); k=int(float(m['fs'].squeeze())); r,q,z=(np.degrees(np.nan_to_num(m[x].ravel()[::k])) for x in('roll','pitch','p')); z=np.radians(z)
    for name,a,b in (('0-100',5,100),('100-400',100,400),('400+',400,3000)):
        w=(z>a)&(z<=b)&(np.abs(q)<60); s=w&(np.abs(r)>45)&(np.abs(r)<135)
        if s.sum()>=60: o.setdefault(name,{})[t]=(np.mean(r[s]<0),s.sum()/w.sum())
for n,v in o.items():
    x=np.array([a for a,_ in v.values()]); print('sperm whales',n,len(x),'tags, on the right %.0f%%, over half in %d, share of time on a side %.0f%%'%(100*x.mean(),(x>.5).sum(),100*np.median([b for _,b in v.values()])))
