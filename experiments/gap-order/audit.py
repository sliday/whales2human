"""Post-score diagnostics of leverage, role mixing and the strict maximum."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys
from statistics import mean

# Use a sibling explicitly so that 'python -I' can run outside the checkout.
code = runpy.run_path(str(Path(__file__).with_name("score.py")))
groups, counts = code["read"](Path(sys.argv[1]), "S19A")
cues = [u for rows in groups.values() for u in code["eligible"](rows,counts)]
pairs = list(code["match"](cues,"primary"))
tally = Counter(x.tag for x,y in pairs)
roles = {name:len({m.role for m in g}) for name,g in groups.items()}
out = dict(n_by_tag=dict(tally), size=dict(Counter(len(x.gaps)+1 for x,y in pairs)),
           L_has_strict_max=sum(x.gaps[-1]>max(x.gaps[:-1]) for x,y in pairs),
           multi_role=sum(roles[x.rec]>2 for x,y in pairs),
           duration_max_error_us=max(abs(sum(x.gaps)-(x.t-x.s)) for pair in pairs for x in pair))
for name,subset in [
    ("all",pairs),
    ("omit_single_pair_dates",[(x,y) for x,y in pairs if tally[x.tag]>1]),
    ("two_observed_roles",[(x,y) for x,y in pairs if roles[x.rec]==2]),
]:
    r=code["summarize"](subset,groups)
    L,P = r["pooled"]
    out[name]=dict(n=r["pairs"],blocks=r["blocks"],Bfirst=r["estimate"][0],Bwait=r["estimate"][5],
                   pooled_Bfirst=(L[0]-P[0])/len(subset), pooled_Bwait=(P[5]-L[5])/len(subset))
    if name=="all":
        contributions={}
        for tag,(count,vec) in r["dates_detail"].items():
            peers=sum(code["BLOCK"][q]==code["BLOCK"][tag] for q in tally)
            w=1/(peers*r["blocks"])
            contributions[tag]=dict(n=count,weight=w,Bfirst=vec[0]*w,Bwait=vec[5]*w)
        out["contributions"]=contributions
        appeared=Counter()
        for x,y in pairs:
            f=lambda a: code["outcome"](a,groups[a.rec])[3]
            appeared[f(x),f(y)]+=1
        out["any_B_in_L_and_P"]={str(pair):n for pair,n in sorted(appeared.items())}
# Added after #2317. Hold the set of starts fixed; only change their order.
out["one_role_pairs"] = sum(roles[x.rec] == 1 for x, y in pairs)
for side, name in enumerate(("L", "P")):
    check = Counter(windows=0, multiple=0, ties=0, different_role=0, different_side=0)
    for pair in pairs:
        a = pair[side]
        marks = [m for m in groups[a.rec] if 0 < m.s - a.t <= code["H"]]
        if not marks:
            continue
        check["windows"] += 1
        check["multiple"] += len(marks) > 1
        first = min(marks, key=lambda m: m.s)
        done = min(marks, key=lambda m: m.t)
        if sum(m.s == first.s for m in marks) > 1 or sum(m.t == done.t for m in marks) > 1:
            check["ties"] += 1
            continue
        check["different_role"] += first.role != done.role
        check["different_side"] += (first.role == a.role) != (done.role == a.role)
    out["completion_" + name] = dict(check)
print(json.dumps(out,indent=2))
