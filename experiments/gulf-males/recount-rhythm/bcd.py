import sys,os; sys.path.insert(0,'.')
import numpy as np
from clf import N,S
def labels(s,kind='aug_loso',thr=.7,minn=20):
    z=np.load(f'{s}_lab.npz'); L=z[kind]; n=z['n']; q=np.full(N,-1); k=n>=minn; m=L[k]; a=m.argmax(1); 
    if kind.startswith('aug'): a[m.max(1)<np.log(thr)]=3
    q[k]=a; return q,z['rec']
def episodes(mask,brk):
    """join slots with silent break of up to brk slots between them"""
    i=np.flatnonzero(mask)
    if not len(i): return np.zeros((0,3),int)
    g=np.flatnonzero(np.diff(i)-1>brk); st=np.r_[0,g+1]; en=np.r_[g,len(i)-1]
    return np.c_[i[st],i[en],en-st+1]
def flip(d,wk,rng,n=20000):
    u,inv=np.unique(wk,return_inverse=True); D=np.bincount(inv,weights=d); obs=D.sum(); D=D[D!=0]
    if not len(D): return 1.0
    T=(rng.integers(0,2,(n,len(D)),dtype=np.int8)*2-1)@D; return (1+(np.abs(T)>=abs(obs)-1e-9).sum())/(n+1)
def taskB(kind,thr,minn,minslots=1,gap=12,win=288,brk=144,which=(2,),hours='slots',cov=.95,sites=S,detail=False,t0=None,t1=None):
    rows=[]
    for si,s in enumerate(sites):
        q,rec=labels(s,kind,thr,minn); q=np.where(rec,q,-1); e=episodes(np.isin(q,which),brk); sm=q==0
        for a,b,c in e:
            if c<minslots or (t0 is not None and a<t0) or (t1 is not None and a>=t1): continue
            i0,i1=a-gap-win,a-gap; j0,j1=b+1+gap,b+1+gap+win
            if i0<0 or j1>N: continue
            if rec[i0:i1].mean()<cov or rec[j0:j1].mean()<cov: continue
            f=(lambda x:x.sum()/12) if hours=='slots' else (lambda x:x.reshape(-1,12).any(1).sum())
            rows.append((si,(a+b)//2//2016,f(sm[i0:i1]),f(sm[j0:j1]),a,b,c))
    R=np.array(rows,float); rng=np.random.default_rng(1)
    if len(R)<3: return None
    wk=R[:,0]*10000+R[:,1]; u,inv=np.unique(wk,return_inverse=True); B=np.bincount(inv,weights=R[:,2]); A=np.bincount(inv,weights=R[:,3])
    r=A.sum()/B.sum(); k=rng.integers(0,len(u),(10000,len(u))); bs=A[k].sum(1)/np.maximum(B[k].sum(1),1e-9)
    p=flip(R[:,3]-R[:,2],wk,rng); per=[(sites[i],int((R[:,0]==i).sum()),round(float(R[R[:,0]==i,2].mean()),2),round(float(R[R[:,0]==i,3].mean()),2)) for i in range(len(sites)) if (R[:,0]==i).any()]
    o=dict(n=len(R),weeks=len(u),before=round(R[:,2].mean(),3),after=round(R[:,3].mean(),3),ratio=round(r,3),ci=np.round(np.quantile(bs,[.025,.975]),3).tolist(),p=round(p,4),per=per)
    return (o,R) if detail else o
def rowsC(kind,thr,minn,minslots=1,brk=144,win=48,cov=.95,which=(1,2),sites=S,relabel=None):
    rows=[]
    for si,s in enumerate(sites):
        q,rec=labels(s,kind,thr,minn) if relabel is None else relabel[s]; q=np.where(rec,q,-1); e=episodes(np.isin(q,which),brk); sm=q==0
        for a,b,c in e:
            if c<minslots or a<win or b+1+win>N: continue
            if rec[a-win:a].mean()<cov or rec[b+1:b+1+win].mean()<cov: continue
            x=np.flatnonzero(sm[a-win:a][::-1]); y=np.flatnonzero(sm[b+1:b+1+win])
            rows.append((si,(a+b)//2//2016,x[0] if len(x) else 999,y[0] if len(y) else 999,a,b,c))
    return np.array(rows,int).reshape(-1,7)
def countC(R,g,rng):
    """g in slots: first small starts at least g slots away; other side: nothing within 4 h"""
    bef=R[:,2]; aft=R[:,3]; A=(aft<999)&(aft>=g)&(bef==999); B=(bef<999)&(bef>=g)&(aft==999); wk=R[:,0]*10000+R[:,1]
    return int(A.sum()),int(B.sum()),round(flip(A.astype(float)-B,wk,rng),4)
def visits(kind,thr,minn,brk=48,mind=12,edge=True,sites=S,relabel=None,t0=None,t1=None):
    out=[]
    for si,s in enumerate(sites):
        q,rec=labels(s,kind,thr,minn) if relabel is None else relabel[s]; q=np.where(rec,q,-1); m=(q>=0)&(q<3); e=episodes(m,brk)
        for a,b,c in e:
            if b-a+1<mind or c<6: continue
            if (t0 is not None and a<t0) or (t1 is not None and a>=t1): continue
            l=q[a:b+1]; l=l[(l>=0)&(l<3)]
            if (l==0).mean()<=.5: continue
            if edge and (a<brk or b+1+brk>N or rec[a-brk:a].mean()<.95 or rec[b+1:b+1+brk].mean()<.95): continue
            sl=l>0; out.append((si,(a+b)//2//2016,sl[:3].sum(),sl[-3:].sum(),sl.sum(),len(l),a,b))
    return np.array(out,int)
def sumD(V,rng):
    f=V[:,2];l=V[:,3]; A=(f>0)&(l==0); B=(l>0)&(f==0); wk=V[:,0]*10000+V[:,1]
    mid=(V[:,4]-f-l).sum()/max((V[:,5]-6).sum(),1)
    return dict(visits=len(V),first3=round(f.sum()/len(V)/3,4),last3=round(l.sum()/len(V)/3,4),between=round(mid,4),p_share=round(flip((f-l).astype(float),wk,rng),4),only_first=int(A.sum()),only_last=int(B.sum()),both=int(((f>0)&(l>0)).sum()),p=round(flip(A.astype(float)-B,wk,rng),4))
VAR=[('aug_loso',.7,20),('aug_loso',.5,20),('aug_loso',.8,20),('aug_loso',.7,50),('aug_all',.7,20),('sqrt_loso',0,20),('natural_loso',0,20),('balanced_loso',0,20)]
if __name__=='__main__':
    rng=np.random.default_rng(3)
    for v in VAR:
        print('=====',v)
        # midnight
        for w,nm in ((None,'any label change'),(2,'large on/off')):
            c0=t0=c1=t1=0
            for s in S:
                q,rec=labels(s,*v); ok=(q>=0)&(q<3); b=ok[1:]&ok[:-1]; ch=b&((q[1:]!=q[:-1]) if w is None else ((q[1:]==w)!=(q[:-1]==w))); md=np.arange(1,N)%288==0
                c0+=ch[md].sum(); t0+=b[md].sum(); c1+=ch[~md].sum(); t1+=b[~md].sum()
            print('midnight',nm,'%d/%d=%.4f other %d/%d=%.4f'%(c0,t0,c0/t0,c1,t1,c1/t1))
        for ms in (1,3): print('B min',ms,'slots',taskB(*v,minslots=ms))
        print('B clock hours',taskB(*v,hours='h'))
        for ms in (1,3):
            R=rowsC(*v,minslots=ms); print('C min',ms,'episodes',len(R),{g*5:countC(R,g,rng) for g in (0,6,12)})
        print('D',sumD(visits(*v),rng))
