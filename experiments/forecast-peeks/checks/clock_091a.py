# which sensor time does the click file's depth belong to, before and after the skip on sw15_091a?
import sys, numpy as np
from scipy.io import loadmat
d=sys.argv[1]
p=np.asarray(loadmat(d+"/S06/sw15_091aprh10.mat",variable_names=["p"],squeeze_me=True)["p"],float)
t,z=[],[]
for l in open(d+"/clall.txt","rb"):
    if b'"sw15_091a"' in l:
        a=l.split(); 
        if a[3]!=b"NA": t.append(float(a[1])); z.append(float(a[3]))
t,z=np.array(t),np.array(z); s=np.arange(len(p))/10
for name,k in (("before 6,400 s",t<6400),("after 6,500 s",t>6500)):
    e=[(np.median(abs(np.interp(t[k]+q,s,p)-z[k])),q) for q in np.arange(-15,15.01,.25)]
    print(name,k.sum(),"clicks; listed depth fits pressure at click time + %.2f s (median miss %.2f m), at +0 s %.2f m, at -11.25 s %.2f m"%(min(e)[1],min(e)[0],[x for x,q in e if abs(q)<1e-9][0],[x for x,q in e if abs(q+11.25)<1e-9][0]))
