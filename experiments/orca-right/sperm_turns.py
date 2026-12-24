"""The turns of turns.py, part A, for sperm whales below 100 m. Usage: sperm_turns.py S06_DIR S06_NEW_DIR"""
import glob,re,sys,itertools,numpy as np,scipy.io,scipy.signal as sg
o={}; rng=np.random.default_rng(1)
fl=lambda u: np.mean(np.abs(rng.choice([-1,1],(40000,len(u)))@np.array(u))>=abs(sum(u))-1e-12)
for f in sorted(glob.glob(sys.argv[1]+'/sw*prh*.mat')+glob.glob(sys.argv[2]+'/sw*prh*.mat')):
    t=re.search(r'sw(\d\d_\d+[a-z])',f)[1]
    if t in('14_106b','14_114b','14_119b','16_133b'): continue
    m=scipy.io.loadmat(f,variable_names=['Aw','Mw','roll','pitch','p','fs']); k=int(round(float(m['fs'].squeeze())/5)); fs=float(m['fs'].squeeze())/k
    lo=lambda x: sg.sosfiltfilt(sg.butter(2,.2,fs=fs,output='sos'),np.nan_to_num(x[::k].astype(float)),axis=0)
    a,b=lo(m['Aw']),lo(m['Mw']); u=a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9); n=b-(b*u).sum(1,keepdims=True)*u; w=np.degrees(np.gradient(np.unwrap(np.arctan2(n[:,2]*u[:,1]-n[:,1]*u[:,2],n[:,0]))))*fs
    r,q,z=np.degrees(np.nan_to_num(m['roll'].ravel()[::k])),np.degrees(np.nan_to_num(m['pitch'].ravel()[::k])),np.nan_to_num(m['p'].ravel()[::k])
    ok=(z>100)&(np.abs(q)<50)&(np.abs(w)<60)
    for name,j in (('right',ok&(r<-45)&(r>-135)),('left',ok&(r>45)&(r<135)),('upright',ok&(np.abs(r)<30))):
        if j.sum()>=150: o.setdefault(name,{})[t]=w[j].mean()
for n,v in o.items(): x=list(v.values()); print('sperm whales on',n,'%+.1f degrees a second, to the right on %d of %d, p %.4f'%(np.mean(x),sum(e>0 for e in x),len(x),fl(x)))
