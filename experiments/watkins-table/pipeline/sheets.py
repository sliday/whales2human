"""Blind sheets of whole short cuts (RULE2.md), packed into rows of 15 s. usage: sheets.py short|long part parts"""
import json,sys,csv,pathlib,numpy as np,soundfile as sf,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import finder as F, plant as P
from scipy.signal import spectrogram
ROW=15.; mode,part,parts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
fs={d['id']:d['fs'] for d in map(json.loads,open('scan.jsonl'))}; U=list(csv.DictReader(open('uniq.csv'))); rng=np.random.default_rng(221 if mode=='short' else 222)
PAT=[]
for r in csv.DictReader(open('DominicaCodas.csv',encoding='utf-8-sig')):
    g=[float(r[f'ICI{i}']) for i in range(1,10)]; g=[v for v in g if v>0]
    if len(g)==int(r['nClicks'])-1>=2 and max(g)<=.4 and min(g)>.045: PAT.append(g)
J=[]
if mode=='short':
    H=[r for r in U if float(r['dur'])<15 and int(r['clicks'])>=3]; few=[r for r in U if .3<=float(r['dur'])<15 and int(r['clicks'])<3]
    for r in H: J.append(dict(kind='real',id=r['id'],a=0,d=float(r['dur'])))
    for i in rng.permutation(len(few))[:60]: J.append(dict(kind='few',id=few[i]['id'],a=0,d=min(6.,float(few[i]['dur']))))
    for i in rng.permutation(len(H))[:60]: J.append(dict(kind='back',id=H[i]['id'],a=0,d=float(H[i]['dur'])))
    h=[r for r in H if 2.5<=float(r['dur'])<=7]
else:
    L=json.load(open('long_pick.json')); h=[]
    for c in L: J.append(dict(kind='real',id=c['id'],a=c['a'],d=c['d'],t=c['t'],s=c['s']))
    B=[L[i] for i in rng.permutation(len(L))[:40]]
    for c in B: J.append(dict(kind='back',id=c['id'],a=c['a'],d=c['d'],t=c['t']))
    h=[dict(id=L[i]['id'],a=L[i]['a'],dur=L[i]['d']) for i in rng.permutation(len(L))[:50]]
for m in range(60 if mode=='short' else 40):
    r=h[rng.integers(len(h))] if mode=='short' else h[m%len(h)]; g=PAT[rng.integers(len(PAT))]; d=float(r['dur']); hi=d-sum(g)-.15
    if hi<.2: continue
    J.append(dict(kind='plant',id=r['id'],a=r.get('a',0) or 0,d=d,db=(18,24)[m%2],t=(rng.uniform(.15,hi)+np.r_[0,np.cumsum(g)]).round(3).tolist(),seed=m))
J=[J[i] for i in rng.permutation(len(J))]
for n,j in enumerate(J): j['n']=n+1
rows=[]; GAP=.35
for j in J:
    for r in rows[-14:]:
        if r['w']+j['d']+GAP<=ROW: r['j'].append((r['w'],j)); r['w']+=max(j['d'],.45)+GAP; break
    else: rows.append(dict(w=max(j['d'],.45)+GAP,j=[(0.,j)]))
if part==0: json.dump(J,open(f'key_{mode}.json','w')); print('panels',len(J),'rows',len(rows),'sheets',-(-len(rows)//7))
pathlib.Path('sheets_'+mode).mkdir(exist_ok=True)
for s in range(0,len(rows),7):
    if s//7%parts!=part: continue
    fig=plt.figure(figsize=(20,15.2))
    for q,r in enumerate(rows[s:s+7]):
        for x0,j in r['j']:
            f=fs[j['id']]; a0=int(j['a']*f); x,_=sf.read(f"flac/{j['id']}.flac",start=a0,frames=int(j['d']*f)); x=x if x.ndim==1 else x[:,0]; x=x-x.mean()
            if j['kind']=='back': x=x[::-1]
            b=F.bands(f)[-1]
            if j['kind']=='plant':
                g=np.random.default_rng(j['seed']); c0=P.click(f,g); md=np.median(F.envelope(x,f,*b)); pk=F.envelope(np.r_[np.zeros(f//5),c0,np.zeros(f//5)],f,*b).max(); x=x.copy()
                for u in j['t']:
                    c=c0+.33*g.standard_normal(len(c0))*np.abs(c0); i=int(u*f); x[i:i+len(c)]+=(10**((j['db']+g.normal(0,2))/20)*md/pk*c)[:len(x)-i]
            l=.012+x0/ROW*.98; w=j['d']/ROW*.98; top=1-(q*.1425+.013)
            A=fig.add_axes([l,top-.078,w,.078]); B=fig.add_axes([l,top-.121,w,.042]); nf=max(32,int(f*.005))
            f_,t_,S=spectrogram(x,f,nperseg=nf,noverlap=nf//2,nfft=max(nf,256)); S=10*np.log10(S+1e-14); z=(f_<=14000)&(f_>=300); S=S[z]-np.median(S[z],1,keepdims=True)
            A.imshow(S,aspect='auto',origin='lower',extent=(0,len(x)/f,.3,f_[z][-1]/1e3),cmap='gray_r',vmin=0,vmax=25); e=F.envelope(x,f,*b); e=20*np.log10(e/np.median(e)+1e-3)
            B.plot(np.arange(len(e))/1000,e,lw=.7,c='k'); B.set_ylim(-4,min(60,max(24,e.max()+3)))
            for v in(A,B): v.set_xlim(0,j['d']); v.set_xticks(np.arange(0,j['d'],.5)); v.tick_params(labelsize=6,pad=1,length=2); v.set_yticks([]); v.grid(axis='x',lw=.3,alpha=.5)
            A.set_xticklabels([]); B.set_xticklabels([f'{v:g}' if v%1==0 else '' for v in np.arange(0,j['d'],.5)]); A.text(0,1.01,f"#{j['n']}",transform=A.transAxes,fontsize=10,fontweight='bold',va='bottom')
    fig.savefig(f'sheets_{mode}/s{s//7:03d}.png',dpi=100); plt.close(fig)
