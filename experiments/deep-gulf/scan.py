"""python3 scan.py DEP BYTES JOBS [every] - trains of the first BYTES of every hour-long file, one pickle for each 50 files"""
import sys,json,os,pickle,subprocess,time,re
from multiprocessing import Pool
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); U='https://storage.googleapis.com/noaa-passive-bioacoustic/'
FIRST=10000000                                             # bytes read of every file, about 30 s. Fewer than 6 clicks there: no more is read
def get(n,lo,hi):
    for k in range(6):
        r=subprocess.run(['curl','-s','-f','-m','120','-r',f'{lo}-{hi-1}',U+n],capture_output=True)
        if r.returncode==0 and len(r.stdout)==hi-lo: return r.stdout
        time.sleep(2**k)
def one(a):
    n,size,B=a; B=min(B,size); F=min(FIRST,B)
    from rock import decode,trains,clicks,FS
    b=get(n,0,F)
    if b is None: return dict(file=n,error='download')
    try:
        x=decode(b); t,_,noise,_=clicks(x)
        if len(t)<6: return dict(file=n.split('/')[-1],seconds=len(x)/FS,trains=[],noise=float(noise),clicks=len(t),first=True,t=t.astype(np.float32),chains=[],stacks=[])
        c=get(n,F,B) if B>F else b''
        if c is None: return dict(file=n,error='download')
        x=decode(b+c); K={}; R,c,noise=trains(x,keep=K); return dict(file=n.split('/')[-1],seconds=len(x)/FS,trains=R,noise=float(noise),clicks=c,**K)
    except Exception as e: return dict(file=n.split('/')[-1],error=repr(e))
if __name__=='__main__':
    dep,B,J=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ev=int(sys.argv[4]) if len(sys.argv)>4 else 1
    L=sorted((n,s) for n,s in json.load(open(f'{H}/list_{dep}.json')) if n.endswith('.flac') and s>3e6)[::ev]
    os.makedirs(f'{H}/T/{dep}',exist_ok=True); t0=time.time()
    with Pool(J) as P:
        for i in range(0,len(L),50):
            f=f'{H}/T/{dep}/{i:05d}.pkl'
            if os.path.exists(f): continue
            o=P.map(one,[(n,s,B) for n,s in L[i:i+50]],chunksize=1); pickle.dump(o,open(f+'.x','wb')); os.rename(f+'.x',f)
            print(i,round(time.time()-t0),'s',sum(len(q.get('trains',[])) for q in o),'trains',sum('error' in q for q in o),'errors',flush=True)
    print('ALLDONE',flush=True)
