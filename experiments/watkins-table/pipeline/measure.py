"""Clicks inside each labelled coda: the run of the labelled number of clicks (one more or fewer allowed) nearest the labelled centre, alike in level. Runs on real, backward and planted panels; planted ones have known times and test it."""
import json,sys,pathlib,itertools,numpy as np,soundfile as sf; from multiprocessing import Pool
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import finder as F, plant as P; from labels import read
fs={d['id']:d['fs'] for d in map(json.loads,open('scan.jsonl'))}
def sound(j):
    f=fs[j['id']]; x,_=sf.read(f"flac/{j['id']}.flac",start=int(j['a']*f),frames=int(j['d']*f)); x=x if x.ndim==1 else x[:,0]; x=x-x.mean()
    if j['kind']=='back': x=x[::-1]
    if j['kind']=='plant':
        b=F.bands(f)[-1]; g=np.random.default_rng(j['seed']); c0=P.click(f,g); md=np.median(F.envelope(x,f,*b)); pk=F.envelope(np.r_[np.zeros(f//5),c0,np.zeros(f//5)],f,*b).max(); x=x.copy()
        for u in j['t']:
            c=c0+.33*g.standard_normal(len(c0))*np.abs(c0); i=int(u*f); x[i:i+len(c)]+=(10**((j['db']+g.normal(0,2))/20)*md/pk*c)[:len(x)-i]
    return x,f
def best(t,lv,n,c):
    o=None
    for cut in np.unique(np.round(lv))[::-1]:
        k=lv>=cut; T,L=t[k],lv[k]
        for m,pen in((n,0),(n-1,3),(n+1,3)):
            if m<3: continue
            for i in range(len(T)-m+1):
                a,b=T[i],T[i+m-1]; g=np.diff(T[i:i+m])
                if g.max()>.55 or b-a>2.6: continue
                e=abs((a+b)/2-c)
                if e>.25: continue
                L0=T[i]-T[i-1] if i else 9; R0=T[i+m]-T[i+m-1] if i+m<len(T) else 9; iso=min(L0,R0)/g.max()
                s=pen+e/.05+L[i:i+m].std()/2+2*max(0,1.5-iso)
                if o is None or s<o[0]: o=(float(s),T[i:i+m].round(3).tolist(),L[i:i+m].round(1).tolist(),round(float(min(iso,9)),2))
    return o
def one(a):
    j,L=a; x,f=sound(j); K=[F.clicks(x,f,*b)[:2] for b in F.bands(f)]; r=[]
    for n,c,y,e in L:
        q=[b for b in(best(t,lv,n,c) for t,lv in K) if b]; b=min(q) if q else None
        r.append(dict(n=n,c=c,y=y,e=e,s=b and round(b[0],2),t=b and b[1],lv=b and b[2],iso=b and b[3]))
    return dict(j,labels=r)
if __name__=='__main__':
    for m in('short','long'):
        L=read(f'eye_{m}.txt'); J=[(j,L[j['n']]) for j in json.load(open(f'key_{m}.json')) if j['n'] in L]
        with Pool(3) as p: R=p.map(one,J,chunksize=4)
        json.dump(R,open(f'measured_{m}.json','w')); A=[l for r in R if r['kind']!='plant' for l in r['labels']]; ok=c=n=0
        for r in R:
            if r['kind']!='plant': continue
            for l in r['labels']:
                if not r['t'][0]-.1<=l['c']<=r['t'][-1]+.1: continue
                n+=1
                if l['t'] and len(l['t'])==len(r['t']): c+=1; ok+=np.abs(np.diff(l['t'])-np.diff(r['t'])).max()<=.01
        print(m,'labels',len(A),'measured',sum(bool(l['t']) for l in A),'same count as eye',sum(bool(l['t'] and len(l['t'])==l['n']) for l in A),'| planted',n,'count true',c,'all gaps within 10 ms',ok)
