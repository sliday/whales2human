from __future__ import annotations
import argparse, csv, hashlib, itertools, math, pathlib, sys
import numpy as np
import pandas as pd
import rdata

PAIRS = [("241", "sw19_241a", "sw19_241b"), ("244", "sw19_244a", "sw19_245a"),
         ("255", "sw19_255b", "sw19_255c"), ("259", "sw19_259a", "sw19_259b")]
CAL = (100.0, 100.0, 30.0, 30.0)  # depth A/B, one-minute depth step A/B
EPS = 1e-5
EXPECTED_SHA256 = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"

def finite(x):
    try: return math.isfinite(float(x))
    except (TypeError, ValueError): return False

def exact_flag(x):
    if not finite(x): return None
    y = float(x)
    return int(y) if y in (0.0, 1.0) else None

def read_input(path):
    digest=hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256: raise ValueError(f"S160W SHA-256 mismatch: {digest}")
    obj = rdata.read_rda(str(path))
    m = obj["mtab"].copy()
    base = np.asarray(obj["fitBool_baseline"], dtype=bool)
    if len(base) != len(m): raise ValueError("fitBool_baseline length differs from mtab")
    m["_base"] = base
    m["_row"] = np.arange(1, len(m) + 1)
    return m

def run_ids(rows):
    out = [-1] * len(rows); run = -1
    for i, r in enumerate(rows):
        if not r["base"]:
            continue
        if i == 0 or not rows[i-1]["base"] or not finite(r["time"]) or not finite(rows[i-1]["time"]) or abs(r["time"]-rows[i-1]["time"]-60.0) > EPS:
            run += 1
        out[i] = run
    return out

def build_rows(m, tag):
    sub = m[m["ind"].astype(str) == tag].sort_values(["datetime", "_row"], kind="mergesort")
    rows=[]
    for _, r in sub.iterrows():
        rows.append({"time":float(r["datetime"]) if finite(r["datetime"]) else float("nan"),
                     "depth":float(r["depth_first"]) if finite(r["depth_first"]) else float("nan"),
                     "flag":exact_flag(r["BUZZ_pres"]), "base":bool(r["_base"]), "row":int(r["_row"])})
    runs=run_ids(rows)
    for i,r in enumerate(rows): r["run"]=runs[i]
    return rows

def adjacent(rows, inds):
    return all(0 <= i < len(rows) for i in inds) and all(rows[i]["base"] for i in inds) and all(finite(rows[i]["time"]) for i in inds) and all(abs(rows[b]["time"]-rows[a]["time"]-60.0)<=EPS for a,b in zip(inds,inds[1:]))

def anchors(a, b):
    out=[]; bt=np.array([r["time"] for r in b], dtype=float)
    # i+1 must exist; include the final anchor whose following minute exists.
    for i in range(3, len(a)-1):
        ai=list(range(i-3,i+2))
        if not adjacent(a,ai): continue
        if any(a[j]["flag"] is None for j in ai): continue
        if any(not finite(a[j]["depth"]) for j in (i-3,i-2)) or min(a[i-3]["depth"],a[i-2]["depth"])<20: continue
        at=a[i]["time"]
        # B lead is the latest complete interval ending before A's row starts;
        # lag is the earliest complete interval starting after A's row ends.
        lead=int(np.searchsorted(bt, at-60.0+EPS, side="right")-1)
        lag=int(np.searchsorted(bt, at+60.0-EPS, side="left"))
        if lead < 2 or lag >= len(b) or lag <= lead: continue
        bi=list(range(lead-2,lag+1))
        if not adjacent(b,bi): continue
        if any(b[j]["flag"] is None for j in bi): continue
        if any(not finite(b[j]["depth"]) for j in (lead-2,lead-1)) or min(b[lead-2]["depth"],b[lead-1]["depth"])<20: continue
        if a[i-3]["run"] != a[i+1]["run"] or b[lead-2]["run"] != b[lag]["run"]: continue
        feat=(a[i-2]["depth"], b[lead-1]["depth"], a[i-2]["depth"]-a[i-3]["depth"], b[lead-1]["depth"]-b[lead-2]["depth"])
        out.append({"idx":i,"time":at,"flag":a[i]["flag"],"arun":a[i]["run"],"brun":b[lead-2]["run"],
                    "hist":tuple(a[j]["flag"] for j in (i-3,i-2))+tuple(b[j]["flag"] for j in (lead-2,lead-1)),
                    "feat":feat,"lead":b[lead]["flag"],"lag":b[lag]["flag"],"leadrow":b[lead]["row"],"lagrow":b[lag]["row"],
                    "arow":a[i]["row"],"a":a,"b":b,"dir":""})
    return out

def abstentions(a, b, eligible, pairs):
    """Exhaustive first-failure counts by A event class; eligible means passed anchors()."""
    accepted={x['arow']:x for x in eligible}
    matched={x['arow'] for c,z,_,_ in pairs for x in (c,z)}
    counts={k:{} for k in ('case','control','unknown')}
    bt=np.array([r['time'] for r in b],dtype=float)
    for i in range(3,len(a)-1):
        cls={1:'case',0:'control'}.get(a[i]['flag'],'unknown'); d=counts[cls]
        def add(reason): d[reason]=d.get(reason,0)+1
        ai=list(range(i-3,i+2))
        if not adjacent(a,ai): add('A_coverage_or_gap'); continue
        if any(a[j]['flag'] is None for j in ai): add('A_missing_flag'); continue
        if any(not finite(a[j]['depth']) for j in (i-3,i-2)): add('A_missing_depth'); continue
        if min(a[i-3]['depth'],a[i-2]['depth'])<20: add('A_shallow'); continue
        at=a[i]['time']; lead=int(np.searchsorted(bt,at-60+EPS,side='right')-1); lag=int(np.searchsorted(bt,at+60-EPS,side='left'))
        if lead<2 or lag>=len(b) or lag<=lead: add('B_no_lead_or_lag'); continue
        bi=list(range(lead-2,lag+1))
        if not adjacent(b,bi): add('B_coverage_or_gap'); continue
        if any(b[j]['flag'] is None for j in bi): add('B_missing_flag'); continue
        if any(not finite(b[j]['depth']) for j in (lead-2,lead-1)): add('B_missing_depth'); continue
        if min(b[lead-2]['depth'],b[lead-1]['depth'])<20: add('B_shallow'); continue
        if a[i-3]['run']!=a[i+1]['run'] or b[lead-2]['run']!=b[lag]['run']: add('run_boundary'); continue
        row=a[i]['row']
        if row not in accepted: raise AssertionError('eligible anchor absent from anchor builder')
        add('matched' if row in matched else 'eligible_unmatched')
    return counts

def match(cases, controls, direction):
    edges=[]
    for c in cases:
        for z in controls:
            gap=abs(c["time"]-z["time"])
            if c["arun"]!=z["arun"] or c["brun"]!=z["brun"] or not (300.0-EPS <= gap <= 1200.0+EPS): continue
            if c["hist"]!=z["hist"]: continue
            diffs=tuple(c["feat"][k]-z["feat"][k] for k in range(4))
            if any(abs(d)>CAL[k]+EPS for k,d in enumerate(diffs)): continue
            dist=sum((d/CAL[k])**2 for k,d in enumerate(diffs))
            edges.append((dist,gap,c["time"],z["time"],c["arow"],z["arow"],c,z))
    edges.sort(key=lambda e:e[:6]); usedc=set(); usedz=set(); kept=[]
    for e in edges:
        c,z=e[-2:]
        if c["arow"] in usedc or z["arow"] in usedz: continue
        usedc.add(c["arow"]); usedz.add(z["arow"])
        kept.append((c,z,e[0],e[1]))
    return kept

def signflip(vals):
    obs=abs(sum(vals)/len(vals)); signs=list(itertools.product((-1,1),repeat=len(vals)))
    tail=sum(abs(sum(s*x for s,x in zip(sig,vals))/len(vals)) >= obs-1e-12 for sig in signs)/len(signs)
    return tail,len(signs)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("input"); ap.add_argument("--cases",required=True); args=ap.parse_args()
    m=read_input(args.input); allrows=[]; summary=[]
    for group,ta,tb in PAIRS:
        for donor,recv in ((ta,tb),(tb,ta)):
            a,b=build_rows(m,donor),build_rows(m,recv)
            aa=anchors(a,b); cases=[x for x in aa if x["flag"]==1]; controls=[x for x in aa if x["flag"]==0]
            direction=f"{donor}->{recv}"
            pairs=match(cases,controls,direction)
            diag=abstentions(a,b,aa,pairs)
            print('abstentions',group,direction,','.join(f'{cl}:{reason}={n}' for cl in diag for reason,n in sorted(diag[cl].items())))
            vals=[]
            for k,(c,z,dist,gap) in enumerate(pairs,1):
                d=(c["lag"]-c["lead"])-(z["lag"]-z["lead"]); vals.append(d)
                allrows.append({"group":group,"direction":direction,"match":k,"case_A_row":c["arow"],"control_A_row":z["arow"],"case_utc":f"{c['time']:.3f}","control_utc":f"{z['time']:.3f}","case_B_lead_row":c["leadrow"],"case_B_lag_row":c["lagrow"],"control_B_lead_row":z["leadrow"],"control_B_lag_row":z["lagrow"],"case_lead":c["lead"],"case_lag":c["lag"],"control_lead":z["lead"],"control_lag":z["lag"],"contrast":d,"match_distance":f"{dist:.12g}","anchor_gap_s":f"{gap:.3f}"})
            summary.append({"group":group,"direction":direction,"anchors":len(aa),"case_anchors":len(cases),"control_anchors":len(controls),"matches":len(pairs),"case_lead_rate":sum(x["lead"] for x,_,_,_ in pairs)/len(pairs) if pairs else "","case_lag_rate":sum(x["lag"] for x,_,_,_ in pairs)/len(pairs) if pairs else "","control_lead_rate":sum(z["lead"] for _,z,_,_ in pairs)/len(pairs) if pairs else "","control_lag_rate":sum(z["lag"] for _,z,_,_ in pairs)/len(pairs) if pairs else "","mean_contrast":sum(vals)/len(vals) if vals else ""})
    out=pathlib.Path(args.cases); out.parent.mkdir(parents=True,exist_ok=True)
    fields=list(allrows[0]) if allrows else ["group","direction","match"]
    with out.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(allrows)
    print("environment Python",sys.version.split()[0],"rdata",rdata.__version__,"numpy",np.__version__,"pandas",pd.__version__)
    print("group,direction,anchors,cases,controls,matches,case_lead,case_lag,control_lead,control_lag,contrast")
    for x in summary: print(",".join(str(x[k]) for k in ("group","direction","anchors","case_anchors","control_anchors","matches","case_lead_rate","case_lag_rate","control_lead_rate","control_lag_rate","mean_contrast")))
    groupvals={}
    for g,_,_ in PAIRS:
        ds=[x["mean_contrast"] for x in summary if x["group"]==g and x["matches"]>0]
        ns=[x["matches"] for x in summary if x["group"]==g]
        if sum(ns)>=10 and ds: groupvals[g]=sum(ds)/len(ds)
        print("deployment",g,"matches",sum(ns),"supported",sum(ns)>=10,"equal_direction_mean",groupvals.get(g,""))
    vals=list(groupvals.values())
    print("supported_groups",len(vals),"group_mean",sum(vals)/len(vals) if vals else "")
    if len(vals)>=3:
        p,n=signflip(vals); print("exact_group_signflip_two_sided",p,"permutations",n,"min_two_sided_resolution",2/n)
        print("leave_one_group_out",[sum(vals[:i]+vals[i+1:])/(len(vals)-1) for i in range(len(vals))])
    print("cases_csv",out)

if __name__ == "__main__": main()
