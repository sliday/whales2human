"""Second listing (itertools) for the float checks 5a, 5b, 6; compares with first-results.json."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first_lib import *
T=pd.read_csv(OUT+"clusters.tsv",sep="\t",keep_default_na=False); R=json.load(open(OUT+"first-results.json"))
def go(t,z):
    v=t.assign(z=z).groupby(["loc","cluster_primary"]).z.mean(); e=list(v.loc["HEL"]);w=list(v.loc["BAL"]);v=e+w;m=len(e);r=len(w);S=sum(v)
    D=abs(sum(e)/m-sum(w)/r);c=0
    for x in itertools.combinations(v,m):
        s=sum(x); c+=abs(s/m-(S-s)/r)>=D-1e-9
    return c
q=lambda t,k0:[float(q_hyper(int(n),int(k),k0)) for n,k in zip(t.n_rows,t.n_foreign_identity)]
B=T[T.n_rows>=50]
for k,c in (("c5a",go(T,q(T,25))),("c5b",go(B,q(B,50))),("c6",go(T,T.n_foreign_identity/T.n_rows))):
    print("PASS" if c==R[k]["count"] else "FAIL",k,c,R[k]["count"])
