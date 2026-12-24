"""Logistic random intercept by whale, first-order Laplace marginal likelihood.

Run python check_laplace.py path/to/codasp_w_urn.csv
No binomial combinatorial constants: log likelihood counts Bernoulli rows.
"""
import csv
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, ndtr

PIN = "7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a"
X = np.array([[1.,u,i] for u in (0,1) for i in (0,1)])
E = np.array([0.,0.,0.,1.])
XP = np.column_stack((X, np.zeros(4)))


def counts(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError("Unexpected codasp_w_urn.csv version")
    with path.open(encoding="utf-8-sig",newline="") as src:
        rows=[r for r in csv.DictReader(src)
              if r["URN"] in ("0","1") and r["handv"] in ("a","i")]
    labels=sorted(set(r["whale"] for r in rows))
    assert "" not in labels
    n=np.zeros((len(labels),4))
    k=np.zeros_like(n)
    for row in rows:
        index=labels.index(row["whale"]), 2*int(row["URN"])+(row["handv"]=="i")
        n[index]+=1
        k[index]+=int(row["mismatchN"])>=2
    return n,k


def objective(theta,n,k):
    logsd=theta[-1]
    prec=np.exp(-2*logsd)
    fixed=X@theta[:3]
    b=np.zeros(len(n))
    # Each whale's conditional log-likelihood is strictly concave.
    for _ in range(100):
        eta=fixed+b[:,None]
        p=expit(eta)
        resid=k-n*p
        weight=n*p*(1-p)
        h=weight.sum(axis=1)+prec
        shift=(resid.sum(axis=1)-prec*b)/h
        if np.max(abs(shift))<2.e-13:
            break
        b+=np.clip(shift,-1,1)
    else:
        raise ArithmeticError("Conditional mode did not converge")
    ll=(k*eta-n*np.logaddexp(0,eta)).sum()
    ll-=.5*prec*(b@b)+len(b)*logsd+.5*np.log(h).sum()
    # Derivative of the log-curvature correction includes mode dependence.
    db=(2*prec*b[:,None]*E-weight@XP)/h[:,None]
    third=weight*(1-2*p)
    dh=third@XP+third.sum(axis=1)[:,None]*db-2*prec*E
    grad=resid.sum(axis=0)@XP+(prec*(b@b)-len(b))*E
    grad-=.5*(dh/h[:,None]).sum(axis=0)
    return -ll,-grad


def fit(n,k):
    opts=[]
    for sd in (.2,.75,1.5):
        result=minimize(objective,[-2.,0.,0.,np.log(sd)],args=(n,k),
                        jac=True,method="BFGS",options={"gtol":1.e-8})
        opts.append(result)
    best=min(opts,key=lambda r:np.linalg.norm(r.jac))
    t=best.x
    assert np.max(np.abs(best.jac))<1.e-5
    assert all(np.max(abs(r.x-t))<1.e-4 for r in opts)
    step=1.e-5
    info=np.array([(objective(t+delta,n,k)[1]-objective(t-delta,n,k)[1])/(2*step)
                   for delta in np.eye(4)*step])
    assert np.allclose(info,info.T,atol=1.e-7) and np.linalg.eigvalsh(info).min()>0
    se=np.sqrt(np.linalg.inv(info)[1,1])
    ci=t[1]+np.array([-1,1])*1.959963984540054*se
    return dict(rows=int(n.sum()),whales=len(n),cases=int(k.sum()),
                intercept=t[0],beta_URN=t[1],beta_i=t[2],sd_whale=np.exp(t[3]),
                se_URN=se,odds_ratio=np.exp(t[1]),odds_wald95=np.exp(ci).tolist(),
                p_wald=2*ndtr(-abs(t[1]/se)),loglik=-best.fun,
                max_gradient=np.max(abs(best.jac)),
                urn0=[int(k[:,:2].sum()),int(n[:,:2].sum())],
                urn1=[int(k[:,2:].sum()),int(n[:,2:].sum())])


if __name__=="__main__":
    print(json.dumps(fit(*counts(Path(sys.argv[1]))),indent=2))
