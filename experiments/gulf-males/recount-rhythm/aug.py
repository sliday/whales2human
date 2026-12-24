import sys,os; sys.path.insert(0,'.')
import numpy as np, pickle
from clf import *; from feat import hist
from multiprocessing import Pool
KP=(1.0,.5,.25,.12)
def job(a):
    s,keep,seed=a; rng=np.random.default_rng(seed); c=np.load(f'{s}_clean.npy'); lab,rec=flags(s); n0=np.load(f'{s}_n.npy'); i=np.flatnonzero((lab>=0)&(n0>=20)); i=i[~nearmid(i)]
    if keep<1:
        sm=i[lab[i]==0]; 
        if len(sm)>30000: sm=rng.choice(sm,30000,replace=False)
        i=np.sort(np.r_[i[lab[i]>0],sm]); need=np.zeros(N+1,bool); need[i]=need[i-1]=need[i+1]=True
        c=c[need[(c//300).astype(int)]]; c=c[rng.random(len(c))<keep]
    n=np.bincount((c//300).astype(int),minlength=N)[:N]; H=hist(c,N) if keep<1 else np.load(f'{s}_H.npy'); P=pool3(H); j=i[n[i]>=20]
    return s,keep,feats(H[j],P[j]),lab[j],j
if __name__=='__main__':
    with Pool(4) as p: R=p.map(job,[(s,k,100+q) for q,(s,k) in enumerate((s,k) for s in S for k in KP)],chunksize=1)
    M={}
    for te in S+['none']:
        X=[];y=[];w=[]
        for s,k,F,l,j in R:
            if s==te: continue
            cw=np.bincount(l,minlength=3); X.append(F); y.append(l); w.append((1/cw)[l])   # every site x thinning x class weighs the same
        m=LR().fit(np.concatenate(X),np.concatenate(y).astype(int),np.concatenate(w),lam=1e-3); M[te]=m; print(te,m.info)
    pickle.dump({k:(m.mu,m.sd,m.B) for k,m in M.items()},open('aug.pkl','wb'))
    for thr in (0,.6,.7,.8):
        tot=np.zeros((3,4),int)
        for s,k,F,l,j in R:
            L=M[s].logp(F); q=L.argmax(1); q[L.max(1)<np.log(thr+1e-9)]=3; C=np.zeros((3,4),int); np.add.at(C,(l,q),1)
            if k==1: tot+=C
            if thr==.7: print('thr',thr,s,'keep',k,'rows hand small/mid/large -> small,mid,large,undecided',(C/C.sum(1,keepdims=True)).round(3).tolist(),'n',C.sum(1).tolist())
        d=tot[:,:3]; print('THR',thr,'full data all sites',tot.tolist(),'coverage %.3f'%(d.sum()/tot.sum()),'recall of decided',np.round(d.diagonal()/d.sum(1),3),'precision',np.round(d.diagonal()/d.sum(0),3),'acc decided %.3f'%(d.trace()/d.sum()),'slow vs small: small wrongly slow %.4f slow wrongly small %.4f'%(d[0,1:].sum()/tot[0].sum(),d[1:,0].sum()/tot[1:].sum()))
    for s in S:
        z=dict(np.load(f'{s}_lab.npz')); H=np.load(f'{s}_H.npy'); P=pool3(H); i=np.flatnonzero(z['n']>=5)
        for who,key in (('loso',s),('all','none')):
            L=np.full((N,3),np.nan,np.float32)
            for q in np.array_split(i,20): L[q]=M[key].logp(feats(H[q],P[q]))
            z['aug_'+who]=L
        np.savez(f'{s}_lab.npz',**z); L=z['aug_loso']; k=(z['n']>=20)&z['rec']; q=L[k].argmax(1); q[L[k].max(1)<np.log(.7)]=3; print(s,'labels small,mid,large,undecided',np.bincount(q,minlength=4))
