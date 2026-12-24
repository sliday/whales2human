#!/usr/bin/env python3
"""T-463 follow-up: W01 prospective gap-boundary and selector audit."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19",
    "sw085a": "2015-03-26", "sw090b": "2015-03-31",
}
DAY_TAGS = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114a", "sw114b"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090a", "sw090b"),
}
ALL_TAGS = {tag: date for date, tags in DAY_TAGS.items() for tag in tags}
EPS = 1e-12


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("S01 SHA-256 mismatch")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][:6]
            if tag not in ALL_TAGS:
                continue
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{i}"]) for i in range(1, n)]
            times = [float(r["TsTo"])]
            for gap in gaps:
                times.append(times[-1] + gap)
            rows.append({"line": line, "tag": tag, "date": ALL_TAGS[tag],
                         "rec": r["REC"], "role": r["Whale"], "n": n,
                         "gaps": gaps, "times": times, "start": times[0],
                         "end": times[-1]})
    return rows


def pace(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .230 + 1e-7:
        return None
    j = 1 if q[1] > q[0] else 0
    sample = q[j + 1:j + 7] if q[j] >= .100 - 1e-10 else q[:6]
    value = median(sample)
    return value if .030 <= value <= .060 else None


def disputed(call, pool):
    for other in pool:
        if other["tag"] == call["tag"] or other["n"] != call["n"]:
            continue
        if call["n"] >= 2 and max(abs(a-b) for a,b in zip(call["gaps"], other["gaps"])) < .002:
            return True
    return False


def first_trigger(g):
    for i in range(7, len(g)):
        if g[i] >= .100:
            return i + 2
    return None


def recipient(call, t0, byrec):
    others = defaultdict(list)
    for c in byrec[call["rec"]]:
        if c["role"] != call["role"]:
            others[c["role"]].append(c)
    finished = {}
    for role, calls in others.items():
        done = [c for c in calls if c["end"] <= t0 + EPS]
        if done:
            finished[role] = done
    if not finished:
        return None, "no_recipient"
    role = max(finished, key=lambda r: max(c["end"] for c in finished[r]))
    done = sorted(finished[role], key=lambda c:(c["end"],c["start"],c["line"]))
    last = done[-1]
    age = t0 - last["end"]
    if age > 10 + EPS:
        return None, "inactive"
    if age <= 0:
        return None, "recency"
    if len(done) < 2:
        return None, "history"
    isi = last["start"] - done[-2]["start"]
    if isi <= 0 or isi > 30 + EPS:
        return None, "history"
    role_calls = others[role]
    if any(c["start"] <= t0 + EPS and c["end"] > t0 + EPS for c in role_calls):
        return None, "active"
    if any(call["start"] < c["start"] <= t0 + EPS for c in role_calls):
        return None, "already_calling"
    return role, "ok"


def next_start(call, role, t0, byrec, horizon):
    starts = [c["start"] for c in byrec[call["rec"]]
              if c["role"] == role and t0 + EPS < c["start"] <= t0 + horizon + EPS]
    return min(starts) if starts else None


def audit(path, drop_disputed=True, full_coda_min=False):
    rows = load(path)
    bydaytag = defaultdict(list)
    byrec = defaultdict(list)
    for r in rows:
        bydaytag[r["date"], r["tag"]].append(r)
        if r["tag"] in TAGS:
            byrec[r["rec"]].append(r)
    summary = Counter()
    byk = defaultdict(Counter)
    cases = []
    for call in rows:
        if call["tag"] not in TAGS:
            continue
        pool = []
        for tag in DAY_TAGS[call["date"]]:
            pool.extend(bydaytag[call["date"], tag])
        if disputed(call, pool) and drop_disputed:
            summary["disputed"] += 1
            continue
        p = pace(call["gaps"])
        if call["n"] < 9 or p is None:
            summary["ineligible"] += 1
            continue
        if full_coda_min and min(call["gaps"]) < .015 - 1e-8:
            summary["whole_coda_short_gap_excluded"] += 1
            continue
        summary["eligible"] += 1
        g, t = call["gaps"], call["times"]
        if min(g) < .015 - 1e-8:
            summary["whole_coda_short_gap_excluded"] += 1
            fk = first_trigger(g)
            if fk is not None and any(x < .015 - 1e-8 for x in g[fk-1:]):
                summary["postwarning_short_tail_excluded"] += 1
            elif fk is not None and any(x < .015 - 1e-8 for x in g[8:fk-1]):
                summary["prewarning_short_gap_excluded"] += 1
            elif fk is None:
                summary["no_warning_short_gap_excluded"] += 1
        trig = first_trigger(g)
        if trig is None:
            summary["no_completed_trigger"] += 1
        else:
            summary["retrospective_triggers"] += 1
        # The gap ending at click 9 is the only eligibility-boundary stratum.
        if g[7] >= .100:
            summary["k9_boundary_trigger"] += 1
            byk[9]["boundary_trigger"] += 1
            cases.append({"line":call["line"],"date":call["date"],"tag":call["tag"],
                          "rec":call["rec"],"role":call["role"],"kind":"k9_boundary_trigger"})
            continue
        byk[9]["below_threshold_boundary"] += 1
        found = None
        # g[8] ends at click 10. Every preceding short gap is a separate at-risk position.
        for idx in range(8, len(g)):
            k = idx + 2
            if g[idx] >= .100:
                found = (k, idx)
                byk[k]["first_warning"] += 1
                summary["prospective_triggers"] += 1
                break
            byk[k]["below_threshold"] += 1
        if found is None:
            summary["no_prospective_trigger"] += 1
            summary["terminal_censored"] += 1
            byk[call["n"] + 1]["terminal_censored"] += 1
            cases.append({"line":call["line"],"date":call["date"],"tag":call["tag"],
                          "rec":call["rec"],"role":call["role"],"kind":"terminal_censored"})
            continue
        k, idx = found
        d, tclick = t[k-2] + .100, t[k-1]
        r_d, reason_d = recipient(call, d, byrec)
        r_click, reason_click = recipient(call, tclick, byrec)
        item = {"line":call["line"],"date":call["date"],"tag":call["tag"],
                "rec":call["rec"],"role":call["role"],"kind":"first_warning",
                "k":k,"deadline":d,"click_time":tclick,"recipient_d":r_d,
                "reason_d":reason_d,"recipient_click":r_click,"reason_click":reason_click}
        all_role_starts = sorted(c["start"] for c in byrec[call["rec"]]
                                 if c["role"] != call["role"] and d + EPS < c["start"] <= d + 10 + EPS)
        gap_starts = [s for s in all_role_starts if s <= tclick + EPS]
        item["all_other_role_starts_10s"] = all_role_starts
        item["all_other_role_starts_gap"] = gap_starts
        summary["all_other_role_start_within_10"] += len(all_role_starts)
        summary["warning_with_any_other_role_start_within_10"] += bool(all_role_starts)
        summary["all_other_role_start_in_gap"] += len(gap_starts)
        summary["warning_with_any_start_in_gap"] += bool(gap_starts)
        if reason_d == "ok":
            starts = [c["start"] for c in byrec[call["rec"]] if c["role"] == r_d]
            ties = [s for s in starts if abs(s-d) <= EPS]
            item["tie_at_deadline"] = bool(ties)
            if ties:
                summary["recipient_tie_at_deadline"] += 1
            after_d = sorted(s for s in starts if s > d + EPS)
            nxt = after_d[0] if after_d and after_d[0] <= d + 10 + EPS else None
            if nxt is not None:
                item["first_start_after_d"] = nxt
                summary["prospective_observed_start"] += 1
                if nxt < tclick - EPS:
                    item["preconfirmation_start"] = True
                    summary["preconfirmation_start"] += 1
                elif abs(nxt-tclick) <= EPS:
                    item["confirmation_tie"] = True
                    summary["confirmation_tie"] += 1
                else:
                    summary["postconfirmation_start"] += 1
                if nxt <= tclick + EPS:
                    summary["filtered_recipient_start_in_gap"] += 1
            else:
                summary["no_listed_start_unknown"] += 1
        else:
            summary["prospective_assignment_excluded"] += 1
        if reason_click == "ok":
            nxt_old = next_start(call, r_click, tclick, byrec, 10)
            if nxt_old is None:
                summary["retrospective_no_start_unknown"] += 1
            else:
                summary["retrospective_postclick_start"] += 1
                item["first_start_after_click"] = nxt_old
        else:
            summary["retrospective_assignment_excluded"] += 1
        cases.append(item)
    return summary, byk, cases


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("csv",type=Path)
    ap.add_argument("--cases",type=Path,help="private path for detailed case JSON")
    args=ap.parse_args()
    summary, byk, cases = audit(args.csv, True)
    full_summary, full_byk, full_cases = audit(args.csv, True, True)
    raw_summary, raw_byk, raw_cases = audit(args.csv, False)
    print("S01 hash: "+PIN)
    for key in sorted(summary): print(f"{key}: {summary[key]}")
    print("by gap-ending click:")
    for k in sorted(byk): print(f"  {k}: "+", ".join(f"{x}={byk[k][x]}" for x in sorted(byk[k])))
    pre=[c for c in cases if c.get("preconfirmation_start")]
    print("pre-confirmation source locators: "+(", ".join(str(c["line"]) for c in pre) if pre else "none"))
    print("no retrospective duplicate screen:")
    for key in ("eligible", "retrospective_triggers", "k9_boundary_trigger", "prospective_triggers",
                "all_other_role_start_in_gap", "warning_with_any_start_in_gap",
                "all_other_role_start_within_10", "warning_with_any_other_role_start_within_10"):
        print(f"  {key}: {raw_summary[key]}")
    print("whole-coda 15 ms guard (exact T-463 selector sensitivity):")
    for key in ("eligible", "retrospective_triggers", "k9_boundary_trigger", "prospective_triggers",
                "all_other_role_start_in_gap", "warning_with_any_start_in_gap",
                "warning_with_any_other_role_start_within_10"):
        print(f"  {key}: {full_summary[key]}")
    full_lines = {c["line"] for c in full_cases}
    excluded = [c for c in cases if c["line"] not in full_lines]
    print("rows excluded only by whole-coda guard: "+
          (", ".join(f'{c["date"]} line {c["line"]} ({c["kind"]})' for c in excluded) if excluded else "none"))
    print("prefix-only rows that global guard would remove:")
    for key in ("whole_coda_short_gap_excluded", "postwarning_short_tail_excluded",
                "prewarning_short_gap_excluded", "no_warning_short_gap_excluded"):
        print(f"  {key}: {summary[key]}")
    if args.cases:
        artifact = {"summary": dict(summary), "no_dedup_summary": dict(raw_summary),
                    "full_min_summary": dict(full_summary),
                    "by_click": {str(k): dict(v) for k, v in sorted(byk.items())},
                    "cases": cases,
                    "no_dedup_by_click": {str(k): dict(v) for k, v in sorted(raw_byk.items())},
                    "no_dedup_cases": raw_cases,
                    "full_min_by_click": {str(k): dict(v) for k, v in sorted(full_byk.items())},
                    "full_min_cases": full_cases}
        args.cases.write_text(json.dumps(artifact,indent=2)+"\n",encoding="utf-8",newline="\n")

if __name__ == "__main__": main()
