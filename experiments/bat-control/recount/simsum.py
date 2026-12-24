import os
import glob, numpy as np
for k in ("null_*_None","null_*_100.0","null_*_10.0"):
    P=np.vstack([np.load(f) for f in glob.glob(f"{os.path.dirname(os.path.abspath(__file__))}/sim_{k}.npy")])
    print(k, len(P), "share p<=.05 Q1/Q2/both", np.round((P<=.05).mean(0),3), "deciles Q1", np.round(np.quantile(P[:,0],[.1,.25,.5,.75,.9]),2))
rng=np.random.default_rng(3)
from recount import flip
p=[flip(e:=rng.standard_t(3,size=2000)*1.0, rng.integers(0,125,2000), rng, 1000)[1] for _ in range(1000)]
print("flip test on symmetric noise: share <=.05", np.mean(np.array(p)<=.05), "quartiles", np.round(np.quantile(p,[.25,.5,.75]),3))
