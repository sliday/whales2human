"""Cross scorer and reference updates on 2005 and 2007 future clips."""
from contextlib import redirect_stdout
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


here = Path(__file__).resolve().parent
transfer = here/"id_verifier_transfer.py"
assert sha256(transfer.read_bytes()).hexdigest()=="f51d0999d3f543d21deca71c4cf6378703c3963cbeee7f233c31624d7486d0bc"
t = runpy.run_path(str(transfer))
v = t["pinned"](here/"id_verifier.py", "a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d")
with redirect_stdout(sys.stderr):
    o = t["pinned"](here/"id_outsiders.py", "ffd3b22b8e0c073406b1209c2e9c515b286d6e762a2b129bd68e7c3f988a924f")
p = o["pulse"]
x, y, day = v["features"](p), p["y"], p["days"]
clips = np.array(p["g"]["idx"])
external, z = t["external"](o,v)
assert np.array_equal(x, v["features"](p)) and x.shape==(231,40)
dates = sorted(set(day))
keys = ["old","refs","fit","both"]


@lru_cache(None)
def fit(mask):
    m = np.array(mask)
    return v["pair_fit"](x[m], y[m], day[m])[:3]


def score(fitted, refs, queries):
    model, mu, sd = fit(tuple(fitted))
    delta = abs(queries[:,None,:]-x[refs]).reshape(-1,x.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(queries),refs.sum())
    labels, days = y[refs],day[refs]
    names = sorted(set(labels))
    matrix = []
    for a in names:
        means = [prob[:, (labels==a)&(days==d)].mean(axis=1)
                 for d in sorted(set(days[labels==a]))]
        matrix.append(np.mean(means,axis=0))
    return [(names[r.argmax()] if r.max()>=.80 and sum(r==r.max())==1 else "",
             float(r.max())) for r in np.array(matrix).T]


def cross(old,new,queries):
    results = [score(m,r,queries) for m in (old,new) for r in (old,new)]
    return [{field:value for key,(a,s) in zip(keys,row)
             for field,value in ((key,a),(key+"_score",s))}
            for row in zip(*results)]


def quota(rows):
    data = [r for r in rows if r["role"]!="arrival"]
    n = min(sum(bool(r[k]) for r in data) for k in ("refs","both"))
    for key in ("refs","both"):
        scores = sorted((r[key+"_score"] for r in data if r[key]),reverse=True)
        cut = scores[n-1] if n else np.inf
        frac = (n-sum(s>cut for s in scores))/scores.count(cut) if n else 0
        for r in rows:
            s = r[key+"_score"]
            r[key+"_mass"] = "" if r["role"]=="arrival" else (
                frac if s==cut and r[key] else int(s>cut and bool(r[key])))
        assert np.isclose(sum(r[key+"_mass"] for r in data),n)


def save(label, rows):
    with (here/f"id-frozenupdate-{label}.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(tag, data, detail=False):
    h,c,a = [[r for r in data if r["role"]==role] for role in ("hidden","known","arrival")]
    def totals(key,matched=False):
        def mass(r):
            return r[key+"_mass"] if matched else int(bool(r[key]))
        return (sum(mass(r) for r in h),
                sum(mass(r) for r in c if r[key]==r["label"]),
                sum(mass(r) for r in c if r[key]!=r["label"]))
    print(tag, len(h), len(c), *(totals(k) for k in keys), "quota",totals("refs",True),totals("both",True))
    if detail:
        for i,j in [("old","refs"),("refs","both"),("old","fit"),("fit","both")]:
            print(i,j,"new prevented gained lost",
                  sum(not r[i] and bool(r[j]) for r in h),
                  sum(bool(r[i]) and not r[j] for r in h),
                  sum(r[i]!=r["label"] and r[j]==r["label"] for r in c),
                  sum(r[i]==r["label"] and r[j]!=r["label"] for r in c))
        print("arrivals",len(a), "hit wrong", *((sum(r[k]==r["label"] for r in a),
              sum(bool(r[k]) and r[k]!=r["label"] for r in a)) for k in keys))
    return totals("old"),totals("both")


rows = []
for k,d in enumerate(dates[3:],3):
    test = day==d
    for hidden in sorted(set(y[test])):
        for j in range(2,k):
            old = (day<dates[j]) & (y!=hidden)
            new = (day<=dates[j]) & (y!=hidden)
            assert max(day[new])<d
            batch = []
            for i,res in zip(np.flatnonzero(test),cross(old,new,x[test])):
                role = "hidden" if y[i]==hidden else "known" if y[i] in y[old] else "arrival"
                batch.append(dict(latest=int(j==k-1),date=d,update=dates[j],hidden=hidden,
                                  clip=clips[i],label=y[i],role=role,**res))
            quota(batch)
            rows.extend(batch)
save("decisions",rows)
for primary,data in [(True,[r for r in rows if r["latest"]]),(False,rows)]:
    print("latest" if primary else "prefixes","missing known (false hits wrong) old refs fit both quota refs both")
    counts = report("total",data,True)
    assert counts == (((21,45,2),(20,47,2)) if primary else ((29,145,2),(48,178,4)))
    for field in (["date","hidden"] if primary else ["update","date"]):
        for val in sorted(set(r[field] for r in data)):
            report(field+"="+val,[r for r in data if r[field]==val],field=="update" and val=="2005-02-01")
            if field!="hidden":
                report("drop "+field+"="+val,[r for r in data if r[field]!=val])

print("2007 step channel old refs fit both / first clip per component")
outsiders = []
for j in list(range(2,len(dates)))+[None]:
    step = dates[j] if j else "initial-final"
    old = day<dates[j if j else 2]
    new = day<=dates[j if j else -1]
    result = cross(old,new,z)
    for channel in range(2):
        part = []
        seen = set()
        for i,r in zip(external,result[channel*13:(channel+1)*13]):
            comp = o["comp"][i]
            part.append(dict(step=step,channel=channel+1,clip=i,component=comp,
                             first=int(comp not in seen),label=o["labels"][i],**r))
            seen.add(comp)
        assert len(seen)==12
        full = [sum(bool(r[k]) for r in part) for k in keys]
        if j is None:
            assert full[-1]==3
        print(step,channel+1,*full,"/",*(sum(bool(r[k]) for r in part if r["first"]) for k in keys))
        outsiders.extend(part)
save("transfer",outsiders)
