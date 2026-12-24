# parse XML -> npz; mat -> per-site sorted Pm click times (float seconds since 2010-01-01)
import h5py,sys,glob,os,zipfile,re,json
import numpy as np
from multiprocessing import Pool
H='inputs/'
D0=734139.0 # datenum 2010-01-01
import datetime
assert datetime.date(2010,1,1).toordinal()+366==734139
CUT=(datetime.date(2017,5,17).toordinal()+366-D0)*86400
def mat(f):
    with h5py.File(f,'r') as h:
        z=h['zID'][()]
        if z.shape[0]!=3: z=z.T
        ids=[ ''.join(map(chr,h[r][()].ravel())) for r in h['mySpID'][()].ravel()]
    lab=z[1]; pm=[i+1 for i,s in enumerate(ids) if s=='Pm']
    k=np.isin(lab,pm)
    t=np.round((z[0]-D0)*86400,4)
    bad=int((~np.isfinite(t)).sum())
    return os.path.basename(f),ids,z.shape[1],t[k],z[2][k],bad,(np.nanmin(t),np.nanmax(t))
pat=re.compile(rb'<Detection>(.*?)</Detection>',re.S)
def xml(n):
    with zipfile.ZipFile(H+'gulf/gulf.zip') as zf: b=zf.read(n)
    rows=[]
    keys=set()
    for m in pat.finditer(b):
        s=m.group(1)
        st=re.search(rb'<Start>(.*?)</Start>',s).group(1).decode()
        c=float(re.search(rb'<Count>(.*?)</Count>',s).group(1))
        d=dict(re.findall(rb'<([\w\-]+)>([^<]*)</[\w\-]+>',s))
        keys|=set(d)
        dt=datetime.datetime.strptime(st[:19],'%Y-%m-%dT%H:%M:%S')
        ts=(dt-datetime.datetime(2010,1,1)).total_seconds()
        g=lambda k: float(d.get(k,b'nan') or 'nan')
        rows.append((ts,c,g(b'Bin_Effort_sec'),g(b'AdultFemale_Offspring'),g(b'Mid-size'),g(b'Adult_Male')))
    return n,np.array(rows),sorted(k.decode() for k in keys)
if __name__=='__main__':
    fs=sorted(glob.glob(H+'decadal/old/*.mat'))
    out={}
    with Pool(8) as p:
        R=p.map(mat,fs,chunksize=8)
        with zipfile.ZipFile(H+'gulf/gulf.zip') as zf: ns=sorted(x for x in zf.namelist() if x.endswith('.xml'))
        X=p.map(xml,ns,chunksize=4)
    idset={}
    for r in R: idset.setdefault(tuple(r[1]),[]).append(r[0])
    for k,v in idset.items(): print(len(v),k,v[:2])
    print('nonfinite',sum(r[5] for r in R))
    for s in ['GC','MC','DT']:
        t=np.concatenate([r[3] for r in R if r[0].startswith(s)]); sc=np.concatenate([r[4] for r in R if r[0].startswith(s)])
        n0=len(t); o=np.argsort(t,kind='stable'); t=t[o]; sc=sc[o]
        k=t<CUT; t=t[k]; sc=sc[k]
        d=np.diff(t); 
        print(s,'Pm',n0,'before cut',len(t),'range days',t[0]/86400,t[-1]/86400,'exact dup',(d==0).sum(),'<5ms',(d<0.005).sum(), 'score q',np.nanquantile(sc,[0,.1,.5,.9,1]))
        x=np.concatenate([r[1] for r in X if r[0].startswith(s)]); x=x[np.argsort(x[:,0],kind='stable')]
        u=np.unique(x[:,0]); print('  xml slots',len(x),'unique',len(u),'nonint slots',(x[:,0]%300!=0).sum(),'max day',x[-1,0]/86400,'eff>=150',(x[:,2]>=150).sum(), 'eff vals',np.unique(x[:,2])[:5],np.unique(x[:,2])[-3:])
        for j,nm in [(3,'small'),(4,'mid'),(5,'large')]: print('   ',nm,np.unique(x[:,j],return_counts=True))
        np.savez(f'{s}.npz',t=t,sc=sc,x=x)
    ks=set()
    for r in X: ks|=set(r[2])
    print(ks)
    print({r[0]:(r[6][0]/86400,r[6][1]/86400) for r in R if r[0][:5] in('DT_10','GC_09','GC_10','MC_12')})
