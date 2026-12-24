#!/usr/bin/env python3
"""Independent recount of the T-463 pre-confirmation audit; no scorer import."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATE = {"sw106a":"2014-04-16","sw114b":"2014-04-24","sw119b":"2014-04-29",
        "sw061b":"2015-03-02","sw078a":"2015-03-19","sw085a":"2015-03-26",
        "sw090b":"2015-03-31"}
PEERS = {"2014-04-16":{"sw106a","sw106b"},"2014-04-24":{"sw114a","sw114b"},
         "2014-04-29":{"sw119a","sw119b"},"2015-03-02":{"sw061b"},
         "2015-03-19":{"sw078a","sw078b","sw078c"},"2015-03-26":{"sw085a"},
         "2015-03-31":{"sw090a","sw090b"}}
ALL_TAGS = {tag: day for day, tags in PEERS.items() for tag in tags}
E = 1e-12


def table(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN: raise SystemExit("bad S01 digest")
    out=[]
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.reader(f); h=next(reader); ix={name:i for i,name in enumerate(h)}
        for line,r in enumerate(reader,2):
            tag=r[ix["REC"]][:6]
            if tag not in ALL_TAGS: continue
            n=int(r[ix["nClicks"]]); gaps=[float(r[ix[f"ICI{i}"]]) for i in range(1,n)]
            tm=[float(r[ix["TsTo"]])]
            for g in gaps: tm.append(tm[-1]+g)
            out.append({"line":line,"tag":tag,"date":ALL_TAGS[tag],"rec":r[ix["REC"]],
                        "role":r[ix["Whale"]],"n":n,"gaps":gaps,"times":tm,
                        "start":tm[0],"end":tm[-1]})
    return out


def eligible(g):
    h=g[:8]
    if len(h)!=8 or min(h)<.015-1e-8 or max(h[0],h[1])>.230+1e-7: return False
    a=1 if h[1]>h[0] else 0
    vals=sorted(h[a+1:a+7] if h[a]>=.100-1e-10 else h[:6])
    m=(vals[2]+vals[3])/2
    return .030<=m<=.060


def clone(c, allrows):
    for x in allrows:
        if x["date"]!=c["date"] or x["tag"]==c["tag"] or x["n"]!=c["n"]: continue
        if c["n"] < 2: continue
        if max(abs(a-b) for a,b in zip(c["gaps"],x["gaps"]))<.002: return True
    return False


def selected_role(c,t,byrec):
    pool=defaultdict(list)
    for x in byrec[c["rec"]]:
        if x["role"]!=c["role"]: pool[x["role"]].append(x)
    done={r:sorted([x for x in xs if x["end"]<=t+E],key=lambda x:(x["end"],x["start"],x["line"]))
          for r,xs in pool.items() if any(x["end"]<=t+E for x in xs)}
    if not done:return None,"no_recipient"
    role=max(done,key=lambda r:done[r][-1]["end"]); hist=done[role]; last=hist[-1]
    age=t-last["end"]
    if age>10+E:return None,"inactive"
    if age<=0:return None,"recency"
    if len(hist)<2:return None,"history"
    interval=last["start"]-hist[-2]["start"]
    if interval<=0 or interval>30+E:return None,"history"
    if any(x["start"]<=t+E<x["end"] for x in pool[role]):return None,"active"
    if any(c["start"]<x["start"]<=t+E for x in pool[role]):return None,"already_calling"
    return role,"ok"


def recount(path, drop_disputed=True, full_min=False):
    rows=table(path); byrec=defaultdict(list)
    for x in rows:
        if x["tag"] in DATE: byrec[x["rec"]].append(x)
    stats=Counter(); byk=defaultdict(Counter); cases=[]
    for c in rows:
        if c["tag"] not in DATE: continue
        same=[x for x in rows if x["date"]==c["date"] and x["tag"] in PEERS[c["date"]]]
        if clone(c,same) and drop_disputed: stats["disputed"]+=1; continue
        if c["n"]<9 or not eligible(c["gaps"]): stats["ineligible"]+=1; continue
        if full_min and min(c["gaps"])<.015-1e-8:
            stats["whole_coda_short_gap_excluded"]+=1; continue
        stats["eligible"]+=1; g=c["gaps"]; t=c["times"]
        if min(g)<.015-1e-8:
            stats["whole_coda_short_gap_excluded"]+=1
            f=next((j+2 for j in range(7,len(g)) if g[j]>=.100),None)
            if f is not None and any(x<.015-1e-8 for x in g[f-1:]): stats["postwarning_short_tail_excluded"]+=1
            elif f is not None and any(x<.015-1e-8 for x in g[8:f-1]): stats["prewarning_short_gap_excluded"]+=1
            elif f is None: stats["no_warning_short_gap_excluded"]+=1
        hits=[i+2 for i in range(7,len(g)) if g[i]>=.100]
        k0=hits[0] if hits else None
        if k0 is not None: stats["retrospective_triggers"]+=1
        else: stats["no_completed_trigger"]+=1
        if g[7]>=.100:
            stats["k9_boundary_trigger"]+=1; byk[9]["boundary_trigger"]+=1
            cases.append({"line":c["line"],"date":c["date"],"tag":c["tag"],"rec":c["rec"],"role":c["role"],"kind":"k9_boundary_trigger"}); continue
        byk[9]["below_threshold_boundary"]+=1
        chosen=None
        for i in range(8,len(g)):
            k=i+2
            if g[i]>=.100:
                chosen=(k,i); byk[k]["first_warning"]+=1; stats["prospective_triggers"]+=1; break
            byk[k]["below_threshold"]+=1
        if chosen is None:
            stats["no_prospective_trigger"]+=1; stats["terminal_censored"]+=1
            byk[c["n"]+1]["terminal_censored"]+=1
            cases.append({"line":c["line"],"date":c["date"],"tag":c["tag"],"rec":c["rec"],"role":c["role"],"kind":"terminal_censored"}); continue
        k,i=chosen; d=t[k-2]+.100; tc=t[k-1]
        rd,qd=selected_role(c,d,byrec); ro,qo=selected_role(c,tc,byrec)
        item={"line":c["line"],"date":c["date"],"tag":c["tag"],"rec":c["rec"],"role":c["role"],
              "kind":"first_warning","k":k,"deadline":d,"click_time":tc,"recipient_d":rd,
              "reason_d":qd,"recipient_click":ro,"reason_click":qo}
        every=sorted(x["start"] for x in byrec[c["rec"]] if x["role"]!=c["role"] and d+E<x["start"]<=d+10+E)
        in_gap=[s for s in every if s<=tc+E]
        item["all_other_role_starts_10s"]=every; item["all_other_role_starts_gap"]=in_gap
        stats["all_other_role_start_within_10"]+=len(every)
        stats["warning_with_any_other_role_start_within_10"]+=bool(every)
        stats["all_other_role_start_in_gap"]+=len(in_gap)
        stats["warning_with_any_start_in_gap"]+=bool(in_gap)
        if qd=="ok":
            starts=sorted(x["start"] for x in byrec[c["rec"]] if x["role"]==rd)
            item["tie_at_deadline"]=any(abs(s-d)<=E for s in starts)
            if item["tie_at_deadline"]:stats["recipient_tie_at_deadline"]+=1
            after=[s for s in starts if s>d+E]
            nxt=after[0] if after and after[0]<=d+10+E else None
            if nxt is None:stats["no_listed_start_unknown"]+=1
            else:
                item["first_start_after_d"]=nxt; stats["prospective_observed_start"]+=1
                if nxt<tc-E:item["preconfirmation_start"]=True;stats["preconfirmation_start"]+=1
                elif abs(nxt-tc)<=E:item["confirmation_tie"]=True;stats["confirmation_tie"]+=1
                else:stats["postconfirmation_start"]+=1
                if nxt<=tc+E:stats["filtered_recipient_start_in_gap"]+=1
        else:stats["prospective_assignment_excluded"]+=1
        if qo=="ok":
            aft=[x["start"] for x in byrec[c["rec"]] if x["role"]==ro and tc+E<x["start"]<=tc+10+E]
            if aft:item["first_start_after_click"]=min(aft);stats["retrospective_postclick_start"]+=1
            else:stats["retrospective_no_start_unknown"]+=1
        else:stats["retrospective_assignment_excluded"]+=1
        cases.append(item)
    return stats,byk,cases


def norm_counts(c): return {str(k):dict(v) for k,v in sorted(c.items())}
def main():
    p=argparse.ArgumentParser();p.add_argument("csv",type=Path);p.add_argument("cases",type=Path);a=p.parse_args()
    primary=json.loads(a.cases.read_text(encoding="utf-8"))
    for name, kwargs in (("summary",{}),("no_dedup_summary",{"drop_disputed":False}),
                         ("full_min_summary",{"full_min":True})):
        stats,gaps,cases=recount(a.csv,**kwargs)
        expected=Counter({k:int(v) for k,v in primary[name].items()})
        assert stats==expected,(name,stats,expected)
        key={"summary":"by_click","no_dedup_summary":"no_dedup_by_click","full_min_summary":"full_min_by_click"}[name]
        casekey={"summary":"cases","no_dedup_summary":"no_dedup_cases","full_min_summary":"full_min_cases"}[name]
        assert norm_counts(gaps)==primary[key]
        assert cases==primary[casekey]
    print("Independent check passed: prefix-only, no-dedup and full-coda-min panels agree on gaps, direct starts, recipient filters and ties.")

if __name__=="__main__":main()
