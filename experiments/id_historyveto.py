"""Compare withholding short-history winners to retraining and rescoring."""
from collections import Counter
import csv
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


here = Path(__file__).resolve().parent
verifier = here / "id_verifier.py"
assert sha256(verifier.read_bytes()).hexdigest() == (
    "a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d")
v = runpy.run_path(str(verifier))
parent = here / "id_unknown.py"
assert sha256(parent.read_bytes()).hexdigest() == (
    "115013dee296b314b8eedde949dc33a1e3a045ec074d0a4ad2da214b4a2f69f1")
sys.argv = [str(parent), sys.argv[1], str(here/"id_waveform.py"), str(here/"id_pulse.py")]
with redirect_stdout(sys.stderr):
    u = runpy.run_path(str(parent))

day, y, keep = u["days"], u["y"], u["keep"]
x = v["features"](u["p"])
assert x.shape == (231, 40)
names = sorted(set(y[keep]))
assert names == ["5560", "5561", "5703", "5727"]
dates = sorted(set(day[keep]))


def scores(train, test):
    z, labels, days = x[train], y[train], day[train]
    model, mu, sd, _ = v["pair_fit"](z, labels, days)
    delta = abs(x[test, None, :]-z).reshape(-1, x.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:, 1].reshape(test.sum(), len(z))
    return {a: np.mean([prob[:, (labels==a) & (days==d)].mean(axis=1)
                        for d in sorted(set(days[labels==a]))], axis=0)
            for a in sorted(set(labels))}


def winners(table):
    ans = []
    for row in zip(*table.values()):
        best = max(row)
        name = list(table)[row.index(best)] if best >= .80 and row.count(best) == 1 else ""
        ans.append((name, float(best)))
    return ans


def fold(task, d, hidden, test):
    train = (day != d) & ~np.isin(y, hidden)
    full = scores(train, test)
    support = {a: len(set(day[train & (y == a)])) for a in full}
    long = {a: s for a,s in full.items() if support[a] >= 3}
    fit = train & np.isin(y, list(long))
    print("gallery", task, d, "+".join(hidden), *(f"{a}={n}" for a,n in support.items()))
    old = winners(full)
    veto = [a if a in long else "" for a, _ in old]
    rerank = winners(long)
    refit = winners(scores(fit, test)) if len(long) >= 2 else [("NA", None)] * len(old)
    n = sum(bool(a) for a in veto)
    ranked = sorted((s for a,s in old if a), reverse=True)
    threshold = ranked[n-1] if n else np.inf
    fraction = (n-sum(s>threshold for s in ranked))/ranked.count(threshold) if n else 0
    mass = [fraction if s==threshold else int(s>threshold and bool(a)) for a,s in old]
    assert np.isclose(sum(mass), n)
    return [(task,d,"+".join(hidden),u["g"]["idx"][i],y[i],*o,b,*r,*f,m)
            for i,o,b,r,f,m in zip(np.flatnonzero(test),old,veto,rerank,refit,mass)]


def tally(rows, method):
    out = np.zeros(5)
    for task,d,hidden,clip,a,old,s,b,r,t,f,p,m in rows:
        pred, k = [(old,1),(b,1),(r,1),(f,1),(old,m)][method]
        assert pred != "NA"
        if a in hidden.split("+"):
            out[:2] += [1, k*bool(pred)]
        else:
            out[2:] += [1, k*(pred==a), k*bool(pred and pred!=a)]
    return out


def summary(tag, rows):
    print(tag, *((" ".join(f"{n:g}" for n in tally(rows, method)) + " |")
                 if method != 3 or all(x[10]!="NA" for x in rows) else "NA |"
                 for method in range(5)))


with (here/"id-historyveto-decisions.csv").open("w") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("task date hidden clip label original score veto rerank ranked_score refit refit_score quota".split())
    for task in ["single", "double", "extra"]:
        records = []
        for d in (["2005-02-01","2005-02-02"] if task=="extra" else dates):
            test = day == d
            if task!="extra":
                test &= keep
            groups = {"single":[(a,) for a in sorted(set(y[test]))],
                      "double":[names[:2]], "extra":[()]}[task]
            for hidden in groups:
                records.extend(fold(task, d, hidden, test))
        writer.writerows(records)
        if task != "extra":
            expected = [190,20,393,143,2] if task=="single" else [111,43,79,67,0]
            assert list(tally(records,0)) == expected
        else:
            assert sum(r[4]=="5130" for r in records)==16
        print(task, "original veto rerank refit quota [missing false known hit wrong]")
        summary("all", records)
        summary("retrainable", [r for r in records if r[10]!="NA"])
        for a in sorted(set(r[4] for r in records)):
            summary(a, [r for r in records if r[4]==a])
        for d in sorted(set(r[1] for r in records)):
            part = [r for r in records if r[1]==d]
            summary(d, part)
            if task=="extra":
                for a in sorted(set(r[4] for r in part)):
                    summary(d+" "+a, [r for r in part if r[4]==a])
            else:
                summary("drop "+d, [r for r in records if r[1]!=d])
