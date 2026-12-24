#!/usr/bin/env python3
"""Frozen S01 common-scale versus relative-convergence analysis."""
import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078c": "2015-03-19",
    "sw078b": "2015-03-19",
    "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31",
    "sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
    "sw100a": "2015-04-10", "sw100b": "2015-04-10", "sw114b": "2014-04-24",
    "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}
BAN = {"sw061b002_14375", "sw085a001_1109", "sw085a002_9376"}
CANON = {"2015-03-02":"sw061b", "2015-03-19":"sw078a", "2015-03-26":"sw085a",
         "2015-03-31":"sw090a", "2015-04-01":"sw091a", "2015-04-07":"sw097a",
         "2015-04-10":"sw100a", "2014-04-24":"sw114b", "2014-04-29":"sw119a",
         "2016-05-12":"sw133a"}

def load(path):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != PIN:
        raise SystemExit(f"input SHA mismatch: {digest}")
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    for i, r in enumerate(rows, 2):
        r["_line"] = i
        r["_ts"] = float(r["TsTo"])
        tag = r["REC"][:6]
        if tag not in DATES:
            raise SystemExit(f"unknown tag prefix at CSV line {i}: {tag}")
        r["_date"] = DATES[tag]
    return rows

def pairs_for(rows, canonical=None):
    grouped = defaultdict(lambda: defaultdict(list))
    for r in rows:
        rec, n, role = r["REC"], int(r["nClicks"]), r["Whale"]
        if rec in BAN or role not in ("1", "2"):
            continue
        if canonical is not None and r["REC"][:6] != canonical.get(r["_date"]):
            continue
        grouped[(r["_date"], rec, n)][role].append(r)
    runs = []
    for (date, rec, n), roles in sorted(grouped.items()):
        seq = {}
        for role in ("1", "2"):
            z = sorted(roles.get(role, []), key=lambda q: q["_ts"])
            freq = Counter(q["_ts"] for q in z)
            seq[role] = [q for q in z if freq[q["_ts"]] == 1]
        cur = []
        def flush():
            nonlocal cur
            if len(cur) >= 3:
                runs.append({"date":date, "rec":rec, "nclicks":n, "pairs":cur})
            cur = []
        for a, b in zip(seq["1"], seq["2"]):
            if a["_ts"] == b["_ts"] or abs(a["_ts"]-b["_ts"]) > 8.0:
                flush(); continue
            vals = []
            for q in (a, b):
                gaps = []
                for j in range(1, n):
                    v = float(q[f"ICI{j}"])
                    if math.isfinite(v) and v > 0:
                        gaps.append(v)
                vals.append(math.log(statistics.median(gaps)) if len(gaps) >= 3 else None)
            if None in vals:
                flush(); continue
            cur.append({"line1":a["_line"], "line2":b["_line"], "t1":a["_ts"], "t2":b["_ts"],
                        "x1":vals[0], "x2":vals[1], "m":(vals[0]+vals[1])/2, "d":vals[1]-vals[0]})
        flush()
    return runs

def transitions(runs):
    out=[]
    for ri, run in enumerate(runs):
        for k, (a,b) in enumerate(zip(run["pairs"],run["pairs"][1:])):
            out.append({"date":run["date"],"rec":run["rec"],"nclicks":run["nclicks"],"run":ri,
                        "k":k,"d0":a["d"],"d1":b["d"],"u0":abs(a["d"]),"u1":abs(b["d"]),
                        "m0":a["m"],"m1":b["m"],"x10":a["x1"],"x11":b["x1"],"x20":a["x2"],"x21":b["x2"],
                        "line10":a["line1"],"line20":a["line2"],"line11":b["line1"],"line21":b["line2"]})
    return out

def fit(rows, xkey, ykey):
    # rows already carry equal-date, equal-run, equal-transition weights.
    w=defaultdict(list)
    for r in rows: w[(r["date"],r["rec"],r["nclicks"])].append(r)
    nd=len({r["date"] for r in rows})
    xs=[]; ys=[]; ws=[]
    runs_per_date=Counter(key[0] for key in w)
    for key, group in w.items():
        wt=1/(nd*runs_per_date[key[0]]*len(group))
        for r in group: xs.append(r[xkey]);ys.append(r[ykey]);ws.append(wt)
    sw=sum(ws); xm=sum(a*b for a,b in zip(xs,ws))/sw; ym=sum(a*b for a,b in zip(ys,ws))/sw
    den=sum(a*(x-xm)**2 for x,a in zip(xs,ws))
    b=sum(a*(x-xm)*(y-ym) for x,y,a in zip(xs,ys,ws))/den if den else 0.0
    return ym-b*xm,b

def analyze(rows, canonical=None):
    runs=pairs_for(rows,canonical)
    ts=transitions(runs)
    dates=sorted({r["date"] for r in ts})
    run_count=Counter((r["date"],r["rec"],r["nclicks"]) for r in ts)
    scored=[]
    for held in dates:
        train=[r for r in ts if r["date"]!=held]
        a,b=fit(train,"d0","d1"); c,e=fit(train,"u0","u1")
        for r in ts:
            if r["date"]==held:
                q=abs(a+b*r["d0"])-r["u1"]
                qa=c+e*r["u0"]-r["u1"]
                scored.append({**r,"q":q,"q_abs":qa,"nochange":r["u0"]-r["u1"],"a":a,"b":b,"c":c,"e":e})
    date_scores={}
    for date in dates:
        rg=defaultdict(list)
        for r in scored:
            if r["date"]==date: rg[(r["rec"],r["nclicks"])].append(r)
        date_scores[date]={k:sum(sum(r[k] for r in grp)/len(grp) for grp in rg.values())/len(rg) for k in ("q","q_abs","nochange")}
    common={}
    for date in dates:
        rg=defaultdict(list)
        for r in ts:
            if r["date"]==date:
                rg[(r["rec"],r["nclicks"])].append(r)
        vals={"delta_m":[],"delta_d":[],"dx_product":[]}
        for grp in rg.values():
            vals["delta_m"].append(sum(((r["x11"]-r["x10"])+(r["x21"]-r["x20"])) / 2 for r in grp)/len(grp))
            vals["delta_d"].append(sum(r["d1"]-r["d0"] for r in grp)/len(grp))
            vals["dx_product"].append(sum((r["x11"]-r["x10"])*(r["x21"]-r["x20"]) for r in grp)/len(grp))
        common[date]={k:sum(v)/len(v) for k,v in vals.items()}
    def avg(key, drop=None):
        z=[v[key] for d,v in date_scores.items() if d!=drop]
        return sum(z)/len(z) if z else None
    shift=[]
    # Secondary only: circular shifts join run endpoints and do not preserve trend.
    for ri,run in enumerate(runs):
        ps=run["pairs"]; n=len(ps)
        for off in range(1,n):
            ds=[ps[(i+off)%n]["x2"]-ps[i]["x1"] for i in range(n)]
            shift.append({"date":run["date"],"rec":run["rec"],"nclicks":run["nclicks"],"run":ri,"off":off,"n":n,"mean_abs":sum(map(abs,ds))/n,
                          "actual_mean_abs":sum(abs(p["d"]) for p in ps)/n})
    per_run=defaultdict(list)
    for r in shift:
        per_run[(r["run"],r["date"],r["rec"],r["nclicks"])].append(r["mean_abs"]-r["actual_mean_abs"])
    per_date=defaultdict(list)
    for (_,date,_,_),vals in per_run.items(): per_date[date].append(sum(vals)/len(vals))
    shift_by_date={d:sum(v)/len(v) for d,v in per_date.items()}
    return {"n_runs":len(runs),"n_pairs":sum(len(r["pairs"]) for r in runs),"n_transitions":len(ts),
            "dates":dates,"date_scores":date_scores,"mean_q":avg("q"),"mean_q_abs":avg("q_abs"),
            "positive_q_abs_dates":sum(v["q_abs"]>0 for v in date_scores.values()),
            "leave_one_date_q_abs":{d:avg("q_abs",d) for d in dates},"transition_ledger":scored,
            "common_mode_date_scores":common,"circular_shifts":shift,
            "circular_shift_by_date":shift_by_date,
            "circular_shift_mean":sum(shift_by_date.values())/len(shift_by_date)}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("input"); ap.add_argument("--canonical",action="store_true"); args=ap.parse_args()
    rows=load(args.input); result=analyze(rows,CANON if args.canonical else None)
    result["input_sha256"]=PIN; result["canonical_sensitivity"]=args.canonical
    print(json.dumps(result,sort_keys=True,separators=(",",":")))
if __name__=="__main__": main()
