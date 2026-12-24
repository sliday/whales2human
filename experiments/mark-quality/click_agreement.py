"""Exploratory check of the published >=2 minority-click outcome."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp, roots_hermitenorm
from noise_agreement import data, lookup, score


def fit(rows, order):
    """Fixed Gauss-Hermite integration over the standard-normal random effect."""
    # Sufficient statistics for each whale and the four fixed-factor levels.
    animals=sorted({r['whale'] for r in rows})
    X=np.array([[1,u,c] for u in (0,1) for c in (0,1)],float)
    trials=np.zeros((len(animals),4),float)
    successes=np.zeros_like(trials)
    for r in rows:
        k=animals.index(r['whale']), 2*int(r['URN'])+int(r['handv']=='i')
        trials[k]+=1
        successes[k]+=int(r['mismatchN'])>=2
    z,w=roots_hermitenorm(order)
    z,w=z[w>1.e-280],w[w>1.e-280]
    prior=np.log(w/np.sqrt(2*np.pi))

    def likelihood(theta):
        intercept=np.exp(theta[-1])*z
        eta=intercept[:,None]+(X@theta[:3])[None,:]
        joint=successes@eta.T-trials@np.logaddexp(0.,eta).T+prior[None,:]
        integrated=logsumexp(joint,axis=1)
        posterior=np.exp(joint-integrated[:,None])
        error=successes[:,None,:]-trials[:,None,:]*expit(eta)[None,:,:]
        gradient=(posterior[:,:,None]*error).sum(axis=0)
        return -integrated.sum(),-np.r_[gradient.sum(axis=0)@X,gradient.sum(axis=1)@intercept]

    res=minimize(likelihood,[-3,.5,1,-1],jac=True,method='BFGS',options={'gtol':1.e-7})
    assert np.abs(res.jac).max()<1.e-5
    steps=np.eye(4)*1.e-5
    H=np.array([(likelihood(res.x+d)[1]-likelihood(res.x-d)[1])/2.e-5 for d in steps])
    assert np.linalg.eigvalsh(H).min()>0
    se=np.sqrt(np.linalg.inv(H)[1,1])
    beta=res.x[1]
    return dict(order=order,whales=len(animals),n=len(rows),loglike=-res.fun,
                intercept=res.x[0],beta_urn=beta,beta_i=res.x[2],
                sigma=np.exp(res.x[-1]),se_urn=se,z_urn=beta/se,OR=np.exp(beta),
                approx_Wald_OR_95=[np.exp(beta-1.96*se),np.exp(beta+1.96*se)])


def main(noise, folder):
    events,_=data(noise,folder)
    book,raw=lookup(noise)
    for r in raw:
        pattern=r['autovpkcodastr']
        assert set(pattern)<=set('ai')
        n=min(pattern.count('a'),pattern.count('i'))
        assert n==int(r['mismatchN'])
        assert (n>0)==(r['autovbycoda']=='?')
    keep=[r for r in raw if r['URN'] in ('0','1') and r['handv'] in ('a','i')]
    assert len(keep)==len(events)==1114
    new=[]
    for r,e in zip(keep,events,strict=True):
        row=book[r['codanum']][0]
        assert (e['rec'],e['category'],e['noise'])==(row['REC'],r['handv'],r['URN'])
        new.append(dict(e,err=int(int(r['mismatchN'])>=2)))
    models=[fit(keep,n) for n in (200,400)]
    assert abs(models[0]['beta_urn']-models[1]['beta_urn'])<1.e-5
    drop_whale={k:fit([r for r in keep if r['whale']!=k],200)['beta_urn']
                for k in sorted({r['whale'] for r in keep})}
    drop_day={k:fit([r for r,e in zip(keep,events) if e['day']!=k],200)['beta_urn']
              for k in sorted({e['day'] for e in events})}
    match_len=[len(r['autovpkcodastr'])==e['clicks'] for r,e in zip(keep,events)]
    length_fit=fit([r for r,b in zip(keep,match_len) if b],200)
    levels={k:dict(Counter(r['URN'] for r in keep if r['whale']==k)) for k in drop_whale}
    return dict(whale_by_urn=levels,omit_whale_beta=drop_whale,omit_date_beta=drop_day,
                equal_length_model=length_fit,
                equal_length_main=score([e for e,b in zip(new,match_len) if b], include_uncertain=True),
                checked=len(raw),uncertain=sum(r['autovbycoda']=='?' for r in raw),
                whale_counts=dict(Counter(r['whale'] for r in keep)),
                lengths_different=sum(len(r['autovpkcodastr'])!=e['clicks'] for r,e in zip(keep,events)),
                models=models,main=score(new,include_uncertain=True),
                same_excerpt=score(new,'rec',True),depth=score(new,'bin',True))


if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
