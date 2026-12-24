"""Compare adjacent past galleries with the same deliberately omitted ID."""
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
from functools import lru_cache
from statistics import mean

dates = sorted(set(day))
assert len(dates) == 9
clips = u["g"]["idx"]


@lru_cache(None)
def predict(mask, hidden):
    train = np.array(mask)
    assert hidden not in y[train]
    test = day > max(day[train])
    issued, _ = v["verify"](x[train], y[train], day[train], x[test])
    return dict(zip(np.flatnonzero(test), (a or "" for a in issued)))


rows = []
for k, d in enumerate(dates[3:], 3):
    test = day == d
    for hidden in sorted(set(y[test])):
        for j in range(2,k):
            added = dates[j]
            old = (day < added) & (y != hidden)
            new = (day <= added) & (y != hidden)
            common = new & np.isin(y, y[old])
            if not np.array_equal(new, common):
                assert added == "2005-02-01" and set(y[new])-set(y[old]) == {"5130"}
            stages = [old, common, new]
            predictions = []
            for m in stages:
                assert len(set(y[m])) >= 2
                assert any(len(set(day[m & (y==a)])) >= 2 for a in set(y[m]))
                assert max(day[m]) < d
                predictions.append(predict(tuple(m), hidden))
            for i in np.flatnonzero(test):
                role = "hidden" if y[i]==hidden else "known" if y[i] in y[old] else "arrival"
                rows.append(dict(latest=int(j==k-1), update=added, date=d, hidden=hidden,
                                 seen_before=int(np.any((day<added)&(y==hidden))),
                                 seen_after=int(np.any((day<=added)&(y==hidden))),
                                 clip=clips[i], label=y[i], role=role,
                                 added_existing=int(common.sum()-old.sum()),
                                 added_new=int(new.sum()-common.sum()),
                                 **dict(zip(("old","common","new"),(p[i] for p in predictions)))))
with (here/"id-forwardaudit-decisions.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def report(tag, data, a="old", b="new"):
    h = [r for r in data if r["role"]=="hidden"]
    c = [r for r in data if r["role"]=="known"]
    extra = [r for r in data if r["role"]=="arrival"]
    by_id = []
    for name in sorted(set(r["label"] for r in h)):
        sub = [r for r in h if r["label"]==name]
        by_id.append(mean(mean(int(bool(r[b]))-int(bool(r[a])) for r in sub if r["date"]==d)
                          for d in sorted(set(r["date"] for r in sub))))
    print(tag, len(h), sum(bool(r[a]) for r in h), sum(bool(r[b]) for r in h),
          sum(not r[a] and bool(r[b]) for r in h), sum(bool(r[a]) and not r[b] for r in h),
          sum(bool(r[a]) and bool(r[b]) and r[a]!=r[b] for r in h),
          round(mean(by_id),5) if by_id else "NA", "|", len(c),
          sum(r[a]==r["label"] for r in c), sum(r[b]==r["label"] for r in c),
          sum(r[a]!=r["label"] and r[b]==r["label"] for r in c),
          sum(r[a]==r["label"] and r[b]!=r["label"] for r in c),
          sum(bool(r[a]) and r[a]!=r["label"] for r in c),
          sum(bool(r[b]) and r[b]!=r["label"] for r in c), "|", len(extra),
          sum(bool(r[a]) for r in extra), sum(r[b]==r["label"] for r in extra),
          sum(bool(r[b]) and r[b]!=r["label"] for r in extra))


latest = [r for r in rows if r["latest"]]
assert len(set(r["clip"] for r in latest if r["role"]=="hidden")) == 115
for name, data in [("latest",latest), ("all prefixes",rows)]:
    print(name, "hidden old new added prevented changed weighted_delta | known hits_old hits_new gained lost wrong_old wrong_new | arrivals issued_old hit_new wrong_new")
    report("total", data)
    for key in ["date","hidden","update","seen_before","seen_after"]:
        for val in sorted(set(r[key] for r in data)):
            report(f"{key}={val}", [r for r in data if r[key]==val])
            if key in ("date","update"):
                report(f"omit_{key}={val}", [r for r in data if r[key]!=val])
    step = [r for r in data if r["update"]=="2005-02-01"]
    for a,b in [("old","common"),("common","new")]:
        report(a+"->"+b,step,a,b)
        field = "added_existing" if a=="old" else "added_new"
        for size in sorted(set(r[field] for r in step)):
            report(field+"="+str(size),[r for r in step if r[field]==size],a,b)

print("diagnostic: Feb 1 in both orders")
step = [r for r in rows if r["update"]=="2005-02-01"]
position = {i:j for j,i in enumerate(clips)}
for r in step:
    reverse = ((day < r["update"]) | ((day == r["update"]) & (y == "5130"))) & (y != r["hidden"])
    r["reverse"] = predict(tuple(reverse), r["hidden"])[position[r["clip"]]]
with (here/"id-forwardaudit-order.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=step[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(step)
for a,b in [("old","common"),("common","new"),("old","reverse"),("reverse","new")]:
    report(a+"->"+b, step,a,b)
    for name in sorted(set(r["hidden"] for r in step)):
        report(name,[r for r in step if r["hidden"]==name],a,b)
