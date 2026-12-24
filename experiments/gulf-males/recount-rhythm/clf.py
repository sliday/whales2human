import sys,os; sys.path.insert(0,'.')
import numpy as np
from scipy.optimize import minimize
N=2694*288; NB=65; A=2.0
S=['GC','MC','DT']
def feats(Hown,H3,a=A):
    f=lambda h: np.log((h+a)/(h.mean(1,keepdims=True)+a))
    return np.concatenate([f(H3),f(Hown)],1).astype(np.float32)
def pool3(H):
    P=H.copy(); P[1:]+=H[:-1]; P[:-1]+=H[1:]; return P
def flags(s):
    x=np.load(f'{s}.npz')['x']; xs=(x[:,0]//300).astype(int); k=xs<N
    lab=np.full(N,-1,np.int8); f=np.nan_to_num(x[:,3:]); sg=(f.sum(1)==1)&k; lab[xs[sg]]=f[sg].argmax(1)
    rec=np.zeros(N,bool); rec[xs[k]]=np.nan_to_num(x[k,2])>=150
    return lab,rec
def nearmid(i): q=i%288; return (q<12)|(q>=276)
class LR:
    def fit(s,X,y,w,lam=1e-4):
        s.mu=X.mean(0); s.sd=X.std(0)+1e-6; Z=np.c_[(X-s.mu)/s.sd,np.ones(len(X),np.float32)].astype(np.float32)
        K=3; Y=np.eye(K,dtype=np.float32)[y]; w=(w/w.sum()).astype(np.float32); D=Z.shape[1]
        def f(b):
            B=b.reshape(D,K).astype(np.float32); L=Z@B; L-=L.max(1,keepdims=True); P=np.exp(L); P/=P.sum(1,keepdims=True)
            v=-float((w*np.log(np.maximum((P*Y).sum(1),1e-30))).sum())+lam/2*float((B[:-1]**2).sum())
            G=Z.T@((P-Y)*w[:,None]); G[:-1]+=lam*B[:-1]; return v,G.ravel().astype(float)
        r=minimize(f,np.zeros(D*K),jac=True,method='L-BFGS-B',options=dict(maxiter=400,maxcor=20,ftol=1e-10,gtol=1e-5))
        s.B=r.x.reshape(D,K); s.info=(r.nit,float(np.abs(r.jac).max()),r.message); return s
    def logp(s,X):
        L=((X-s.mu)/s.sd)@s.B[:-1]+s.B[-1]; L-=L.max(1,keepdims=True); return L-np.log(np.exp(L).sum(1,keepdims=True))
def train_set(s,H,P,n,minn=20,cap=None,rng=None):
    lab,rec=flags(s); i=np.flatnonzero((lab>=0)&(n>=minn)); i=i[~nearmid(i)]
    return i,lab[i]
if __name__=='__main__':
    data={}
    for s in S:
        H=np.load(f'{s}_H.npy'); n=np.load(f'{s}_n.npy'); P=pool3(H); i,y=train_set(s,H,P,n); data[s]=(feats(H[i],P[i]),y,i); print(s,len(i),np.bincount(y))
        if 1:
            for c in range(3): 
                m=np.exp(data[s][0][y==c][:,:NB].mean(0)); print('   class',c,'mean pooled shape, every 0.1 s:',np.round(m.reshape(13,5).mean(1),2))
        del H,P
    for mode in ['natural','sqrt','balanced']:
        print('==',mode); tot=np.zeros((3,3),int)
        for te in S:
            tr=[s for s in S if s!=te]; X=np.concatenate([data[s][0] for s in tr]); y=np.concatenate([data[s][1] for s in tr])
            cw=np.bincount(y,minlength=3)/len(y); w={'natural':np.ones(3),'sqrt':1/np.sqrt(cw),'balanced':1/cw}[mode][y]
            m=LR().fit(X,y,w); p=m.logp(data[te][0]).argmax(1); C=np.zeros((3,3),int); np.add.at(C,(data[te][1],p),1); tot+=C
            print(te,m.info,'acc %.3f (always small %.3f)'%((p==data[te][1]).mean(),(data[te][1]==0).mean())); print(C)
        r=tot.diagonal()/tot.sum(1); q=tot.diagonal()/tot.sum(0); print('all: recall',np.round(r,3),'precision',np.round(q,3),'balanced acc %.3f'%r.mean(),'acc %.3f'%(tot.trace()/tot.sum()))
