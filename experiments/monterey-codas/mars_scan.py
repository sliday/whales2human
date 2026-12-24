"""Monterey Bay 256 kHz: one 60 s window every 4 h, clicks in 2-20 kHz (PLAN.md part B). modal run mars_scan.py --trial | modal run --detach mars_scan.py"""
import modal,os
app=modal.App("mars-sperm-scan"); vol=modal.Volume.from_name("whale-history"); image=modal.Image.debian_slim(python_version="3.11").pip_install("numpy<2","scipy==1.13.1","requests").env({"OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"})
B="https://pacific-sound-256khz-%s.s3.us-west-2.amazonaws.com/"
@app.function(image=image,timeout=600,retries=2,region="us-west",max_containers=20)
def keys(ym):
    import requests,re
    y,m=ym; o=[]; t=None
    while True:
        r=requests.get(B%y,params={'list-type':'2','prefix':f'{m:02d}/',**({'continuation-token':t} if t else {})},timeout=30)
        if r.status_code in(403,404): return o
        r.raise_for_status(); o+=[(y,k) for k in re.findall(r'<Key>([^<]+\.wav)</Key>',r.text)]; n=re.search(r'<NextContinuationToken>([^<]+)',r.text)
        if not n: return o
        t=n[1].replace('&amp;','&')
def measure(v,sr,seed):
    import numpy as np
    from scipy.signal import butter,sosfiltfilt,find_peaks
    g=np.random.default_rng(seed); ms=sr//1000; DUR=len(v)/sr
    def env(lo,hi): e=np.abs(sosfiltfilt(butter(4,(lo,hi),'bp',fs=sr,output='sos'),v)).astype('f4'); return e[:len(e)//ms*ms].reshape(-1,ms).max(1)
    e=env(2000,20000); n=float(np.median(e)); pk,_=find_peaks(e,height=8*n,distance=40); s=env(36000,40000); ping,_=find_peaks(s,height=20*np.median(s),distance=300)
    b=np.arange(.4,2.0,.02)
    def st(u): d=(u[None]-u[:,None]).ravel(); h=np.convolve(np.histogram(d[(d>.4)&(d<2)],b)[0],[1,1,1],'same'); return int(h.max()),float(b[h.argmax()]+.01)
    t=pk/1000; gap,p,hit=0.,1.,0
    if 12<=len(t)<=1200: hit,gap=st(t); p=float(np.mean([st(np.sort(g.uniform(0,DUR,len(t))))[0]>=hit for _ in range(200)]))
    N=int(.006*sr); w=np.hanning(N); nf=8192; f=np.fft.rfftfreq(nf,1/sr); E=np.exp(np.linspace(np.log(.5),np.log(60),161))*1000; S=[];Q=[];L=[]
    for i in pk[np.argsort(-e[pk])][:60]:
        a=i*ms+int(np.argmax(np.abs(v[i*ms:(i+1)*ms])))
        if a<2*N or a+N>len(v): continue
        D=np.maximum(np.abs(np.fft.rfft(v[a-N//2:a-N//2+N]*w,nf))**2-np.abs(np.fft.rfft(v[a-2*N:a-N]*w,nf))**2,0); k=(f>=500)&(f<=20000); c=np.cumsum(D[k]); 
        if c[-1]<=0: continue
        Q.append([f[k][min(np.searchsorted(c,q*c[-1]),k.sum()-1)] for q in(.05,.5,.95)]); C=np.r_[0,np.cumsum(D)]; S.append(np.diff(np.interp(E,np.r_[f-f[1]/2,f[-1]],C))/c[-1]); L.append(20*np.log10(e[i]/n))
    return dict(n=len(pk),gap=gap,hit=hit,p=p,pings=len(ping),noise=n,times=t[:400].astype('f4'),q=np.array(Q,'f4').reshape(-1,3),spec=np.mean(S,0).astype('f4') if S else np.zeros(160,'f4'),level=np.array(L,'f4'))
def fetch(y,k,at,dur):
    import requests,struct,numpy as np
    h=requests.get(B%y+k,headers={'Range':'bytes=0-65535'},timeout=(10,30)); h.raise_for_status(); size=int(h.headers['Content-Range'].split('/')[1]); h=h.content; p=12
    while h[p:p+4]!=b'data':
        n=struct.unpack('<I',h[p+4:p+8])[0]
        if h[p:p+4]==b'fmt ': fmt,ch,sr,br,ba,bits=struct.unpack('<HHIIHH',h[p+8:p+24])
        p+=8+n+n%2
    assert (bits,ch)==(24,1),(bits,ch); a=p+8+int(at)*sr*3; assert a+dur*sr*3<=size,'short file'
    r=requests.get(B%y+k,headers={'Range':f'bytes={a}-{a+dur*sr*3-1}'},timeout=(10,60)); r.raise_for_status(); b=np.frombuffer(r.content,np.uint8).reshape(-1,3); q=np.zeros((len(b),4),np.uint8); q[:,1:]=b; return (q.view('<i4')[:,0]/2**31).astype('f4'),sr
@app.function(image=image,cpu=1,memory=2048,timeout=900,retries=2,region="us-west",max_containers=100,volumes={"/out":vol})
def batch(j):
    import pickle,time
    name,L=j; path=f'/out/mars256/{name}.pkl'
    if os.path.exists(path): return name,0,0,0.
    t=time.time(); R=[]
    for y,k,at in L:
        try: v,sr=fetch(y,k,at,60); R.append(((y,k,at,sr),measure(v,sr,at)))
        except Exception as e: R.append(((y,k,at,0),repr(e)[:100]))
    os.makedirs('/out/mars256',exist_ok=True); pickle.dump(R,open(path+'.t','wb')); os.rename(path+'.t',path); vol.commit(); return name,len(R),sum(isinstance(r,str) for _,r in R),time.time()-t
@app.function(image=image,timeout=14400,volumes={"/out":vol},memory=4096)
def everything():
    import re,datetime,collections,zipfile,glob,json
    A=[k for r in keys.map([(y,m) for y in range(2015,2027) for m in range(1,13)]) for k in r]; slot={}
    for y,k in A:
        m=re.search(r'(\d{8})_(\d{6})',k)
        if m: slot.setdefault((m[1],int(m[2][:2])//4),(y,k,60))
    J=[slot[s] for s in sorted(slot)]; print(len(A),'files',len(J),'windows',collections.Counter(s[0][:4] for s in slot),flush=True); vol.reload(); n=bad=0; T=0.
    for i,r in enumerate(batch.map([(f'b{i:05d}',J[i:i+24]) for i in range(0,len(J),24)],order_outputs=False,return_exceptions=True)):
        if isinstance(r,tuple): n+=r[1]; bad+=r[2]; T+=r[3]
        else: print('failed',repr(r)[:150],flush=True)
        if i%100==0: print(i,'batches',n,'windows',bad,'bad',round(T/3600,1),'h',flush=True)
    vol.reload()
    with zipfile.ZipFile('/out/mars256.zip','w') as z:
        for f in sorted(glob.glob('/out/mars256/*.pkl')): z.write(f,os.path.basename(f))
    vol.commit(); print('DONE',n,bad,round(T/3600,1),'h',flush=True)
@app.local_entrypoint()
def main(trial:bool=False):
    if trial:
        P=[('2022','11/MARS_20221130_183455.wav',304),('2022','11/MARS_20221130_211455.wav',7),('2020','03/MARS_20200328_014217.wav',120),('2020','09/MARS_20200906_183819.wav',120),('2024','03/MARS_20240314_094643.wav',120),('2022','05/MARS_20220524_115656.wav',60)]
        import pickle; print('TRIAL',batch.remote(('trial6',P)))
    else: print('spawned',everything.spawn().object_id)
