"""Mains hum as a clock: for every tape and header rate, how far 60 Hz and its multiples stand above their surroundings if the header rate is right (1) or 4/3 too high (0.75)."""
import csv,collections,numpy as np,soundfile as sf,pathlib
def line(S,f,f0):
    df=f[1]-f[0]; o=[]
    for m in (1,2,3,4,5,6):
        c=np.abs(f-f0*m)<=max(1.0,df*.6); s=(np.abs(f-f0*m)<=12)&(np.abs(f-f0*m)>3)
        if c.any() and s.any(): o.append(10*np.log10(S[c].max()/np.median(S[s])))
    return o
G=collections.defaultdict(list)
for r in csv.DictReader(open('tech.csv')):
    p=pathlib.Path(f"flac/{r['id']}.flac")
    if not p.exists() or float(r['dur'])<.7: continue
    c=float(r['cut_size'] or 0); q=int(r['frames'])/c/int(r['rate_flac']) if c else 0
    if len(G[r['tape'],r['rate_flac'],abs(q-.75)<.03])<25: G[r['tape'],r['rate_flac'],abs(q-.75)<.03].append(r['id'])
for k,v in sorted(G.items()):
    fs=int(k[1]); n=int(fs*1.0); acc=0
    for i in v:
        x,_=sf.read(f'flac/{i}.flac'); x=x[:fs*60]; x=x-x.mean(); h=max(1,n//2); W=np.hanning(min(n,len(x)))
        for a in range(0,max(1,len(x)-n+1),h):
            s=x[a:a+n]; S=np.abs(np.fft.rfft(s*np.hanning(len(s)),n))**2; acc=acc+S/ (S[20:400].sum()+1e-20)
    f=np.fft.rfftfreq(n,1/fs)
    a,b,d,e=[line(acc,f,z) for z in (60,80,50,66.7)]
    print(*k,len(v),'60:',*np.round(a).astype(int),'| 80:',*np.round(b).astype(int),'| 50:',*np.round(d).astype(int),'| 66.7:',*np.round(e).astype(int))
