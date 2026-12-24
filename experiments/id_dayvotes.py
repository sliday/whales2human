"""Require separate confirming dates under a fixed pair verifier."""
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


all_dates = sorted(set(day))


def fold(task, date, hide, test, train):
    train = train & ~np.isin(y, hide)
    z, labels, days = x[train], y[train], day[train]
    model, mu, sd, _ = v["pair_fit"](z, labels, days)
    delta = abs(x[test, None, :]-z).reshape(-1, x.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:, 1].reshape(test.sum(), len(z))
    by_day, scores = {}, {}
    for a in sorted(set(labels)):
        by_day[a] = {d: prob[:, (labels==a) & (days==d)].mean(axis=1)
                     for d in sorted(set(days[labels==a]))}
        scores[a] = np.mean(list(by_day[a].values()), axis=0)
    rows = []
    for j, i in enumerate(np.flatnonzero(test)):
        a = y[i]
        win = max(scores, key=lambda k: scores[k][j])
        score = scores[win][j]
        issue = score >= .80 and sum(s[j]==score for s in scores.values())==1
        votes = sum(int(s[j]>=.80) for s in by_day[win].values())
        arrival = task in ("latest","previous") and a=="5130" and date=="2005-02-02"
        role = "missing" if a in hide else "arrival" if arrival else "known"
        if role=="known":
            assert a in scores
        rows.append(dict(task=task, date=date, hidden="+".join(hide), clip=u["g"]["idx"][i],
                         label=a, role=role, true_days=len(by_day.get(a,{})), winner=win,
                         score=score, winner_days=len(by_day[win]), votes=votes,
                         original=win if issue else "", confirmed=win if issue and votes>=2 else "",
                         evidence=" ".join(f"{d}={s[j]}" for d,s in by_day[win].items())))
    main = [r for r in rows if r["role"]!="arrival"]
    quota = sum(bool(r["confirmed"]) for r in main)
    scores = sorted((r["score"] for r in main if r["original"]), reverse=True)
    threshold = scores[quota-1] if quota else np.inf
    partial = float(quota-sum(s>threshold for s in scores))/scores.count(threshold) if quota else 0
    for r in rows:
        s = r["score"]
        r["quota"] = "" if r["role"]=="arrival" else (
            partial if s==threshold else int(bool(r["original"]) and s>threshold))
    assert np.isclose(sum(r["quota"] for r in main),quota)
    return rows


def summary(tag, rows):
    h = [r for r in rows if r["role"]=="missing"]
    c = [r for r in rows if r["role"]=="known"]
    def counts(k):
        def credit(r):
            return r[k]!="" if k!="quota" else r[k]
        return (sum(credit(r) for r in h),
                sum(credit(r) for r in c if r["original"]==r["label"]),
                sum(credit(r) for r in c if r["original"]!=r["label"]))
    veto = [r for r in h+c if r["original"] and not r["confirmed"]]
    differ = [r for r in h+c if bool(r["confirmed"])!=r["quota"]]
    print(tag, len(h), len(c), sum(r["true_days"]>=2 for r in c),
          *(counts(k) for k in ("original","confirmed","quota")),
          sum(r["winner_days"]==1 for r in veto),sum(r["winner_days"]>=2 for r in veto),
          len(differ),len(set((r["date"],r["hidden"]) for r in differ)))
    return counts("original")


records = []
for task in ["latest","previous","single","double"]:
    rows = []
    past = task in ("latest","previous")
    test_dates = all_dates[3:] if past else dates
    for d in test_dates:
        test = (day==d) if past else (day==d)&keep
        train = day!=d
        if past:
            train = day < (d if task=="latest" else all_dates[all_dates.index(d)-1])
        for hide in ([names[:2]] if task=="double" else [(a,) for a in sorted(set(y[test]))]):
            rows.extend(fold(task,d,hide,test,train))
    print(task, "missing known true_supported (false hit wrong) original confirmed quota veto_short veto_score changed_rows changed_folds")
    expected = {"latest":(20,47,2), "previous":(21,45,2), "single":(20,143,2), "double":(43,67,0)}
    assert summary("all",rows) == expected[task]
    for d in test_dates:
        summary(d,[r for r in rows if r["date"]==d])
        summary("drop "+d,[r for r in rows if r["date"]!=d])
    for a in sorted(set(r["label"] for r in rows)):
        summary(a,[r for r in rows if r["label"]==a])
    for r in rows:
        if r["role"]=="arrival":
            print("arrival",r["clip"],repr(str(r["original"])),repr(str(r["confirmed"])))
    records.extend(rows)

with (here/"id-dayvotes-decisions.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
for role in ["missing","known"]:
    def status(r):
        return "withhold" if not r["confirmed"] else "hit" if r["label"]==r["confirmed"] else "wrong"
    def results(task):
        return {(r["clip"],r["hidden"]):status(r) for r in records if r["role"]==role and r["task"]==task}
    old, new = results("previous"), results("latest")
    assert old.keys()==new.keys()
    print(role,"previous to latest", sorted(Counter((old[i],new[i]) for i in old).items()))
