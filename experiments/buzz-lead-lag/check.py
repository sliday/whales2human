from __future__ import annotations
import argparse, csv, hashlib, itertools, math, pathlib, sys
import rdata

PAIRS=[("241","sw19_241a","sw19_241b"),("244","sw19_244a","sw19_245a"),("255","sw19_255b","sw19_255c"),("259","sw19_259a","sw19_259b")]
TOL=1e-5
LIMITS=(100.0,100.0,30.0,30.0)
EXPECTED_SHA256="aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
def oknum(x):
    try: return math.isfinite(float(x))
    except (TypeError,ValueError): return False
def flag(x):
    if not oknum(x) or float(x) not in (0.0,1.0): return None
    return int(x)
def rows_for(df,base,tag):
    ix=[k for k in range(len(df)) if str(df.iloc[k]["ind"])==tag]
    ix.sort(key=lambda k:(float(df.iloc[k]["datetime"]) if oknum(df.iloc[k]["datetime"]) else float("inf"),k))
    rows=[]
    for k in ix:
        q=df.iloc[k]
        rows.append(dict(time=float(q["datetime"]) if oknum(q["datetime"]) else float("nan"),
                         dep=float(q["depth_first"]) if oknum(q["depth_first"]) else float("nan"),
                         start=flag(q["BUZZ_pres"]), base=bool(base[k]), source=k+1))
    for i,q in enumerate(rows):
        q["run"]=-1
        if not q["base"]: continue
        if i==0 or not rows[i-1]["base"] or not oknum(q["time"]) or not oknum(rows[i-1]["time"]) or abs(q["time"]-rows[i-1]["time"]-60)>TOL:
            q["run"]=(rows[i-1]["run"]+1) if i and rows[i-1]["run"]>=0 else (max([z["run"] for z in rows[:i]]+[ -1 ])+1)
        else: q["run"]=rows[i-1]["run"]
    return rows

def consecutive(r,ids):
    if not ids or any(i<0 or i>=len(r) for i in ids): return False
    return all(r[i]["base"] for i in ids) and all(oknum(r[i]["time"]) for i in ids) and all(abs(r[b]["time"]-r[a]["time"]-60)<=TOL for a,b in zip(ids,ids[1:]))
def construct(a,b):
    out=[]
    # i+1 must exist; include the final anchor whose following minute exists.
    for i in range(3,len(a)-1):
        if not consecutive(a,list(range(i-3,i+2))): continue
        if any(a[j]["start"] is None for j in range(i-3,i+2)): continue
        if any(not oknum(a[j]["dep"]) for j in (i-3,i-2)) or min(a[i-3]["dep"],a[i-2]["dep"])<20: continue
        at=a[i]["time"]
        leads=[j for j in range(len(b)) if oknum(b[j]["time"]) and b[j]["time"]+60<=at+TOL]
        lags=[j for j in range(len(b)) if oknum(b[j]["time"]) and b[j]["time"]>=at+60-TOL]
        if not leads or not lags: continue
        lead,lag=leads[-1],lags[0]
        if lag<=lead or lead<2: continue
        if not consecutive(b,list(range(lead-2,lag+1))): continue
        if any(b[j]["start"] is None for j in range(lead-2,lag+1)): continue
        if any(not oknum(b[j]["dep"]) for j in (lead-2,lead-1)) or min(b[lead-2]["dep"],b[lead-1]["dep"])<20: continue
        if a[i-3]["run"]!=a[i+1]["run"] or b[lead-2]["run"]!=b[lag]["run"]: continue
        fs=(a[i-2]["dep"],b[lead-1]["dep"],a[i-2]["dep"]-a[i-3]["dep"],b[lead-1]["dep"]-b[lead-2]["dep"])
        hist=tuple(a[j]["start"] for j in (i-3,i-2))+tuple(b[j]["start"] for j in (lead-2,lead-1))
        out.append(dict(at=at,source=a[i]["source"],event=a[i]["start"],arun=a[i]["run"],brun=b[lead-2]["run"],fs=fs,hist=hist,
                        lead=b[lead]["start"],lag=b[lag]["start"],lr=b[lead]["source"],gr=b[lag]["source"]))
    return out

def match(cases,controls):
    all_edges=[]
    for c in cases:
        for z in controls:
            sep=abs(c["at"]-z["at"])
            if c["arun"]!=z["arun"] or c["brun"]!=z["brun"] or not 300-TOL<=sep<=1200+TOL or c["hist"]!=z["hist"]: continue
            delta=tuple(c["fs"][i]-z["fs"][i] for i in range(4))
            if any(abs(delta[i])>LIMITS[i]+TOL for i in range(4)): continue
            cost=sum((delta[i]/LIMITS[i])**2 for i in range(4))
            all_edges.append((cost,sep,c["at"],z["at"],c["source"],z["source"],c,z))
    all_edges.sort(key=lambda e:e[:6]); used=set(); chosen=[]
    for e in all_edges:
        c,z=e[-2:]
        if c["source"] in used or z["source"] in used: continue
        used.add(c["source"]);used.add(z["source"]);chosen.append((c,z,e[0],e[1]))
    return chosen

def first_failures(a,b,eligible,chosen):
    """Independent candidate census, stratified by the donor's observed A flag."""
    good={q['source']:q for q in eligible}
    used={q['source'] for c,z,_,_ in chosen for q in (c,z)}
    result={k:{} for k in ('case','control','unknown')}
    for i in range(3,len(a)-1):
        cls={1:'case',0:'control'}.get(a[i]['start'],'unknown'); d=result[cls]
        def fail(reason): d[reason]=d.get(reason,0)+1
        ai=range(i-3,i+2)
        if any(j<0 or j>=len(a) for j in ai) or not consecutive(a,list(ai)):
            fail('A_coverage_or_gap'); continue
        if any(a[j]['start'] is None for j in ai): fail('A_missing_flag'); continue
        if any(not oknum(a[j]['dep']) for j in (i-3,i-2)): fail('A_missing_depth'); continue
        if min(a[i-3]['dep'],a[i-2]['dep'])<20: fail('A_shallow'); continue
        t=a[i]['time']
        l=[j for j,q in enumerate(b) if oknum(q['time']) and q['time']+60<=t+TOL]
        r=[j for j,q in enumerate(b) if oknum(q['time']) and q['time']>=t+60-TOL]
        if not l or not r or r[0]<=l[-1] or l[-1]<2: fail('B_no_lead_or_lag'); continue
        lead,lag=l[-1],r[0]; bi=range(lead-2,lag+1)
        if not consecutive(b,list(bi)): fail('B_coverage_or_gap'); continue
        if any(b[j]['start'] is None for j in bi): fail('B_missing_flag'); continue
        if any(not oknum(b[j]['dep']) for j in (lead-2,lead-1)): fail('B_missing_depth'); continue
        if min(b[lead-2]['dep'],b[lead-1]['dep'])<20: fail('B_shallow'); continue
        if a[i-3]['run']!=a[i+1]['run'] or b[lead-2]['run']!=b[lag]['run']: fail('run_boundary'); continue
        source=a[i]['source']
        if source not in good: raise SystemExit('eligible candidate census differs from construct()')
        fail('matched' if source in used else 'eligible_unmatched')
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument("input");ap.add_argument("cases");args=ap.parse_args()
    digest=hashlib.sha256(pathlib.Path(args.input).read_bytes()).hexdigest()
    if digest!=EXPECTED_SHA256: raise SystemExit(f"S160W SHA-256 mismatch: {digest}")
    obj=rdata.read_rda(args.input);df=obj["mtab"].reset_index(drop=True);base=obj["fitBool_baseline"]
    expected=[];dirmeans={};dircounts={};groupmeans={};groups={}
    for g,x,y in PAIRS:
        for a_tag,b_tag in ((x,y),(y,x)):
            a=rows_for(df,base,a_tag);b=rows_for(df,base,b_tag);aa=construct(a,b)
            mm=match([q for q in aa if q["event"]==1],[q for q in aa if q["event"]==0])
            census=first_failures(a,b,aa,mm)
            for cls,counts in census.items():
                print('abstentions',g,f'{a_tag}->{b_tag}',cls,','.join(f'{k}={v}' for k,v in sorted(counts.items())))
            for cls,value in (('case',sum(q['event']==1 for q in aa)),('control',sum(q['event']==0 for q in aa))):
                reported=sum(census[cls].values())
                if reported < value or census[cls].get('matched',0)+census[cls].get('eligible_unmatched',0)!=value:
                    raise SystemExit(f'candidate/class reconciliation failed: {g} {a_tag}->{b_tag} {cls}')
            ds=[]
            for n,(c,z,cost,sep) in enumerate(mm,1):
                d=(c["lag"]-c["lead"])-(z["lag"]-z["lead"]);ds.append(d)
                expected.append((g,f"{a_tag}->{b_tag}",n,c["source"],z["source"],c["lr"],c["gr"],z["lr"],z["gr"],c["lead"],c["lag"],z["lead"],z["lag"],d))
            direction=f"{a_tag}->{b_tag}";dircounts[(g,direction)]=len(mm)
            if ds:dirmeans[(g,direction)]=sum(ds)/len(ds)
    with open(args.cases,newline="",encoding="utf-8-sig") as f: got=list(csv.DictReader(f))
    observed=[]
    for q in got:
        observed.append((q["group"],q["direction"],int(q["match"]),int(q["case_A_row"]),int(q["control_A_row"]),int(q["case_B_lead_row"]),int(q["case_B_lag_row"]),int(q["control_B_lead_row"]),int(q["control_B_lag_row"]),int(q["case_lead"]),int(q["case_lag"]),int(q["control_lead"]),int(q["control_lag"]),float(q["contrast"])))
    if observed!=expected: raise SystemExit(f"Mismatch in matched rows: checker {len(expected)} scorer {len(observed)}")
    for g,_,_ in PAIRS:
        n=sum(v for (gg,d),v in dircounts.items() if gg==g)
        # derive the group's directions directly; empty directions are absent from the mean
        ds=[v for (gg,d),v in dirmeans.items() if gg==g]
        if n>=10 and ds: groups[g]=sum(ds)/len(ds)
        print("group",g,"matches",n,"supported",n>=10,"equal_nonempty_direction_mean",groups.get(g,""))
    print("independent_rows",len(expected),"groups_supported",len(groups))
    if len(groups)>=3:
        vals=list(groups.values()); obs=abs(sum(vals)/len(vals)); signs=list(itertools.product((-1,1),repeat=len(vals)))
        p=sum(abs(sum(s*x for s,x in zip(sig,vals))/len(vals))>=obs-1e-12 for sig in signs)/len(signs)
        print("exact two-sided sign-flip",p,"enumerated",len(signs),"minimum two-sided",2/len(signs))
    print("Independent recount agrees with every case/control match and contrast.")
if __name__=="__main__":main()
