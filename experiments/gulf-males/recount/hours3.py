import sys; sys.path.insert(0,'.')
from core import *
from math import sqrt,log
exec(open('hours2.py').read().split("print('1. label")[0].split('from core import *')[1])
src=open('hours2.py').read()
exec(src[src.index('def edges('):src.index("d,ok=table(G); x=d[ok]")]); exec(src[src.index('def filt('):src.index("for gp,wi,nm in ((12,288,'24 h')")])
# worlds without order in time: the real labels, forwards and turned round whole; bias = sqrt(ratio forwards * ratio turned)
rng=np.random.default_rng(21)
base={}
for s in SITES:
    n=len(K[s])//288*288; base[s]=(K[s][:n],G[s]['rec'][:n],G[s]['clk'][:n])
def world(turn,q,kind):
    H={};KK={}
    for s in SITES:
        k,r,c=base[s]
        if turn: k,r,c=k[::-1],r[::-1],c[::-1]
        k=k.copy(); m=len(k)//288; Kd=k.reshape(m,288); hit=rng.random(m)<q
        for j in np.where(hit&(Kd.max(1)>0))[0]:
            v=Kd[j]; w=np.where(v>0)[0]; u=v[w]
            if (u==u[0]).all(): continue
            if kind=='first': v[w]=u[0]
            elif kind=='most': v[w]=np.argmax(np.bincount(u,minlength=4))
            elif kind in('stickL','stickS'):
                c0=3 if kind=='stickL' else 1; i=np.where(u==c0)[0]
                if len(i): v[w[i[0]:]]=c0
        pad=np.zeros(4000,int); k=np.concatenate([pad[:2016],k,pad]); r=np.concatenate([pad[:2016]>0,r,pad>0]); c=np.concatenate([pad[:2016]>0,c,pad>0])
        H[s]=dict(rec=r,clk=c,small=k==1,mid=k==2,large=k==3,n=len(k)); KK[s]=k
    return H,KK

SH={'none':'none','drop start-cut or end-cut (reads small)':'both-cut','drop start-cut only':'start-cut','drop end-cut only':'end-cut','clock: first 00-01 or last 23-24':'clock 1h','clock: within 3 h, either side':'clock 3h'}
NM={'none':'as recorded','first':'first label of the day kept all day','most':'commonest label of the day','stickL':'LARGE kept to the end of the day once given','stickS':'SMALL kept to the end of the day once given'}
import sys
for kind in ('none','first','most','stickL','stickS'):
    for q in ((0,) if kind=='none' else (.3,1.)):
        acc={};cut=[]
        for _ in range(1 if q in(0,1.) else 25):
            for turn in (0,1):
                H,KK=world(turn,q,kind); dd,_o=table(H); a,b=edges(dd[_o],KK); cut.append((_o.sum(),a.sum(),b.sum()))
                for gp,wi,nm in ((12,288,'24h'),(0,72,'0-6h'),(12,72,'1-7h')):
                    e,o=table(H,gap=gp,win=wi); y=e[o]; F=filt(y,KK)
                    for lab,f in F.items():
                        if lab not in SH: continue
                        for w,z in ((SH[lab],y[f]),('GC '+SH[lab],y[f&(y['s']=='GC')])):
                            if w.startswith('GC') and SH[lab]!='none': continue
                            A,Bb=z['ha'].sum(),z['hb'].sum(); acc.setdefault((nm,w),[]).append((A,Bb) if not turn else (Bb,A)); acc.setdefault(('d'+nm,w),[]).append((A,Bb))
        print('==',NM[kind],'on %.0f%% of days | episodes %.0f start-cut %.0f end-cut %.0f'%(100*q,*np.mean(cut,0)))
        for nm in ('24h','0-6h','1-7h'):
            # push: sum of after over sum of before, forward and turned worlds pooled = 1 when nothing is pushed
            print('   ',nm,'; '.join('%s %.3f'%(w,(lambda v:v[:,0].sum()/v[:,1].sum())(np.array(acc['d'+nm,w]))) for w in ('none','both-cut','start-cut','end-cut','clock 1h','clock 3h','GC none') if ('d'+nm,w) in acc and np.array(acc['d'+nm,w])[:,1].sum()>0))
