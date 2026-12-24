#!/usr/bin/env python3
"""Exploratory correction for PR #1322; see w03-regular-transition-plan.md.

Usage: python3 -I experiments/w03-regular-transition.py DIALOGUES DOMINICA_CODAS
The second input is hash-checked to pin the release; dates come from the
committed map whose derivation is replayed by w03-part5-date-split.py.
"""
import csv
import hashlib
import math
import os
import re
import sys
from collections import defaultdict

SHA = {
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
DEV_BOUNDARY = "2015-04-01"
MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "s01-recording-dates.tsv")

if len(sys.argv) != 3:
    raise SystemExit("usage: w03-regular-transition.py DIALOGUES_CSV DOMINICA_CODAS_CSV")
for path in sys.argv[1:]:
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    if SHA.get(os.path.basename(path)) != digest:
        raise SystemExit("SHA-256 mismatch for %s: %s" % (path, digest))


def gap(row, k):
    try:
        return float(row.get("ICI%d" % k, "") or 0)
    except ValueError:
        return 0.0


def ncl(row):
    return int(float(row["nClicks"]))


def onset(row):
    return float(row["TsTo"])


def end(row):
    return onset(row) + float(row["Duration"])


def tag(row):
    return re.match(r"sw\d+[a-z]", row["REC"]).group(0)


def regular(row):
    if ncl(row) < 5:
        return False
    gaps = [gap(row, i) for i in range(1, 5)]
    return (0.360 <= sum(gaps) <= 0.600 and min(gaps) > 0
            and max(gaps) <= 1.5 * min(gaps))


def split5(row):
    if ncl(row) != 5:
        return False
    g = [gap(row, i) for i in range(1, 5)]
    return (0.200 <= g[0] <= 0.320 and 0.200 <= g[1] <= 0.320
            and 0.100 <= g[2] <= 0.200 and 0.100 <= g[3] <= 0.200
            and g[0] + g[1] >= 1.4 * (g[2] + g[3]))


def previous(calls, t):
    return max((row for row in calls if end(row) <= t), key=onset, default=None)


def make_f2(rows):
    recs = defaultdict(list)
    for row in rows:
        recs[row["REC"]].append(row)
    opportunities = []
    for rec, calls in recs.items():
        calls.sort(key=onset)
        by_label = defaultdict(list)
        for row in calls:
            by_label[row["Whale"]].append(row)
        for a, b in zip(calls, calls[1:]):
            if a["Whale"] == b["Whale"] or abs(onset(a) - onset(b)) > 1.5:
                continue
            if ncl(a) < 2 or ncl(b) < 2:
                continue
            t0 = min(onset(a), onset(b))
            pa = previous(by_label[a["Whale"]], t0)
            pb = previous(by_label[b["Whale"]], t0)
            if pa is None or pb is None:
                continue
            if onset(a) - onset(pa) > 16.0 or onset(b) - onset(pb) > 16.0:
                continue
            opportunities.append({"a": a, "b": b, "pa": pa, "pb": pb})
    return opportunities


def close(opp):
    return abs(onset(opp["a"]) - onset(opp["b"])) <= 0.250


def static(opp, pred):
    return pred(opp["a"]) and pred(opp["b"])


def changes(opp, pred):
    if not static(opp, pred):
        return None
    return int(not pred(opp["pa"])) + int(not pred(opp["pb"]))


def transition(opp, pred):
    return changes(opp, pred) == 2


def one_change(opp, pred):
    return changes(opp, pred) == 1


def persistent(opp, pred):
    return changes(opp, pred) == 0


def load_dates():
    answer = {}
    with open(MAP, newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            answer[row["tag"]] = row["date"]
    return answer


DATE_OF_TAG = load_dates()


def date(opp):
    return DATE_OF_TAG[tag(opp["a"])]


def group(opp):
    return "development" if date(opp) < DEV_BOUNDARY else "already_scored"


def same_coda(x, y, tol):
    return ncl(x) == ncl(y) and all(abs(gap(x, i) - gap(y, i)) < tol
                                    for i in range(1, ncl(x)))


def dedup(pairs, tol):
    kept, dropped = [], []
    ordered = sorted(pairs, key=lambda o: (tag(o["a"]), o["a"]["REC"], onset(o["a"])))
    for opp in ordered:
        hit = next((old for old in kept
                    if date(old) == date(opp) and tag(old["a"]) != tag(opp["a"])
                    and same_coda(old["a"], opp["a"], tol)
                    and same_coda(old["b"], opp["b"], tol)), None)
        if hit is None:
            kept.append(opp)
        else:
            dropped.append((opp, hit))
    return kept, dropped


def fisher_gt(cj, cn, fj, fn):
    def logc(n, k):
        return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    total = cj + fj
    denominator = cn + fn
    lo, hi = max(0, total - fn), min(total, cn)
    probs = [math.exp(logc(cn, k) + logc(fn, total - k) - logc(denominator, total))
             for k in range(lo, hi + 1)]
    return sum(probs[cj - lo:]) / sum(probs)


def counts(pairs, predicate):
    c = sum(close(o) and predicate(o) for o in pairs)
    cn = sum(close(o) for o in pairs)
    f = sum((not close(o)) and predicate(o) for o in pairs)
    fn = sum(not close(o) for o in pairs)
    return c, cn, f, fn


def format_counts(pairs, predicate):
    c, cn, f, fn = counts(pairs, predicate)
    return "%d/%d close vs %d/%d farther" % (c, cn, f, fn)


def log_comb(n, k):
    if k < 0 or k > n:
        return None
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def exact_null(pairs, predicate):
    """Within-REC outcome permutation, conditional on close/joint margins."""
    by_rec = defaultdict(list)
    for opp in pairs:
        by_rec[opp["a"]["REC"]].append(opp)
    distribution = {0: 1.0}
    expected = 0.0
    for rec_pairs in by_rec.values():
        n = len(rec_pairs)
        k = sum(close(o) for o in rec_pairs)
        joint = sum(predicate(o) for o in rec_pairs)
        expected += k * joint / n
        local = {}
        norm = log_comb(n, joint)
        for x in range(max(0, joint - (n - k)), min(k, joint) + 1):
            local[x] = math.exp(log_comb(k, x) + log_comb(n - k, joint - x) - norm)
        combined = defaultdict(float)
        for old, p0 in distribution.items():
            for x, p1 in local.items():
                combined[old + x] += p0 * p1
        distribution = dict(combined)
    observed = sum(close(o) and predicate(o) for o in pairs)
    norm = sum(distribution.values())
    upper = sum(p for x, p in distribution.items() if x >= observed) / norm
    lower = sum(p for x, p in distribution.items() if x <= observed) / norm
    return observed, expected, upper, lower


def null_text(pairs, predicate):
    observed, expected, upper, lower = exact_null(pairs, predicate)
    return "observed=%d expected=%.6f upper=%.6f lower=%.6f" % (
        observed, expected, upper, lower)


def subset(pairs, which):
    if which == "all":
        return list(pairs)
    return [o for o in pairs if group(o) == which]


def components(pairs, predicate):
    """Count call-connected components containing at least one outcome."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        x, y = find(x), find(y)
        if x != y:
            parent[y] = x

    for opp in pairs:
        rec = opp["a"]["REC"]
        a = (rec, opp["a"]["_line"])
        b = (rec, opp["b"]["_line"])
        union(a, b)
    hits = defaultdict(list)
    for opp in pairs:
        if predicate(opp):
            hits[find((opp["a"]["REC"], opp["a"]["_line"]))].append(opp)
    return hits


def print_three_way(pairs, pred, label):
    print("%s: persistent %s | one-change %s | joint-transition %s" % (
        label,
        format_counts(pairs, lambda o: persistent(o, pred)),
        format_counts(pairs, lambda o: one_change(o, pred)),
        format_counts(pairs, lambda o: transition(o, pred))))


def print_group_reports(pairs, heading):
    print("== %s ==" % heading)
    for which in ("development", "already_scored", "all"):
        part = subset(pairs, which)
        print("%s n=%d" % (which, len(part)))
        print("  regular static:      %s" % format_counts(part, lambda o: static(o, regular)))
        print("  regular transition:  %s" % format_counts(part, lambda o: transition(o, regular)))
        print("  split5 transition:   %s" % format_counts(part, lambda o: transition(o, split5)))
        if part:
            print("  regular static within-REC null:      %s" % null_text(part, lambda o: static(o, regular)))
            print("  regular transition within-REC null:  %s" % null_text(part, lambda o: transition(o, regular)))
            print("  split5 transition within-REC null:   %s" % null_text(part, lambda o: transition(o, split5)))


def print_grouped_counts(pairs, key_function, label):
    print("== regular outcomes by %s (3 ms deduplicated) ==" % label)
    keys = sorted({key_function(o) for o in pairs})
    print("%s\tstatic close/far\ttransition close/far\tstatic pairs" % label)
    for key in keys:
        part = [o for o in pairs if key_function(o) == key]
        c, cn, f, fn = counts(part, lambda o: static(o, regular))
        tc, _, tf, _ = counts(part, lambda o: transition(o, regular))
        print("%s\t%d/%d vs %d/%d\t%d/%d vs %d/%d\t%d" % (
            key, c, cn, f, fn, tc, cn, tf, fn, c + f))


def print_locators(all_pairs, kept):
    kept_ids = {id(o) for o in kept}
    print("== every regular static pair in the original 907-view population ==")
    print("date\tREC\tnew CSV lines\tprevious CSV lines\tlag_ms\thistory\tkept_3ms")
    for opp in sorted((o for o in all_pairs if static(o, regular)),
                      key=lambda o: (date(o), o["a"]["REC"], onset(o["a"]))):
        history = {0: "persistent", 1: "one-change", 2: "joint-transition"}[changes(opp, regular)]
        lag_ms = 1000 * abs(onset(opp["a"]) - onset(opp["b"]))
        print("%s\t%s\t%d/%d\t%d/%d\t%.3f\t%s\t%s" % (
            date(opp), opp["a"]["REC"], opp["a"]["_line"], opp["b"]["_line"],
            opp["pa"]["_line"], opp["pb"]["_line"], lag_ms, history,
            "yes" if id(opp) in kept_ids else "no"))


def print_sensitivity(all_pairs, development, kept):
    print("== influence and sensitivity ==")
    for omitted in sorted({date(o) for o in development}):
        part = [o for o in development if date(o) != omitted]
        if not part:
            continue
        observed, expected, upper, lower = exact_null(part, lambda o: transition(o, regular))
        print("development omit date %s: regular transition observed=%d expected=%.6f difference=%+.6f upper=%.6f" % (
            omitted, observed, expected, observed - expected, upper))
    recs = sorted({o["a"]["REC"] for o in kept if static(o, regular)})
    for omitted in recs:
        part = [o for o in kept if o["a"]["REC"] != omitted]
        print("all omit REC %s: regular static %s | transition %s" % (
            omitted, format_counts(part, lambda o: static(o, regular)),
            format_counts(part, lambda o: transition(o, regular))))
    kept2, dropped2 = dedup(all_pairs, 0.002)
    print("2 ms dedup: kept=%d dropped=%d regular_static_dropped=%d regular_transition_dropped=%d" % (
        len(kept2), len(dropped2),
        sum(static(o, regular) for o, _ in dropped2),
        sum(transition(o, regular) for o, _ in dropped2)))
    print("2 ms development regular static: %s" % format_counts(
        subset(kept2, "development"), lambda o: static(o, regular)))
    print("2 ms development regular transition: %s" % format_counts(
        subset(kept2, "development"), lambda o: transition(o, regular)))


def verdict(development):
    predicate = lambda o: transition(o, regular)
    hits = components(development, predicate)
    dates = {date(o) for o in development if predicate(o)}
    recs = {o["a"]["REC"] for o in development if predicate(o)}
    observed, expected, upper, lower = exact_null(development, predicate)
    leave_date_positive = True
    for omitted in sorted({date(o) for o in development}):
        part = [o for o in development if date(o) != omitted]
        if part:
            obs, exp, _, _ = exact_null(part, predicate)
            leave_date_positive &= obs - exp > 0
    total_events = sum(predicate(o) for o in development)
    enough = total_events >= 10 and len(hits) >= 10 and len(dates) >= 3 and len(recs) >= 3
    support = enough and upper < 0.05 and leave_date_positive
    print("== verdict ==")
    print("regular transition events=%d close_events=%d components=%d dates=%d RECs=%d upper=%.6f leave-date-positive=%s" % (
        total_events, observed, len(hits), len(dates), len(recs), upper, leave_date_positive))
    if support:
        print("SUPPORT_GENERIC_SHARED_TRANSITION; split-five-specific reading fails this audit")
    else:
        print("INCONCLUSIVE; original shape-specific claim and rejection of shared-transition rival withdrawn")


def main():
    with open(sys.argv[1], newline="") as fh:
        rows = list(csv.DictReader(fh))
    for line, row in enumerate(rows, start=2):
        row["_line"] = line
    f2 = make_f2(rows)
    kept, dropped = dedup(f2, 0.003)
    development = subset(kept, "development")
    print("W03 regular-transition correction; EXPLORATORY reused S01; no held test")
    print("F2 all views=%d; 3 ms kept=%d dropped=%d" % (len(f2), len(kept), len(dropped)))
    print("dropped regular static=%d regular transition=%d split5 transition=%d" % (
        sum(static(o, regular) for o, _ in dropped),
        sum(transition(o, regular) for o, _ in dropped),
        sum(transition(o, split5) for o, _ in dropped)))
    print_three_way(f2, regular, "all views regular history")
    print_three_way(kept, regular, "3 ms dedup regular history")
    c, cn, f, fn = counts(f2, lambda o: static(o, regular))
    cs, csn, fs, fsn = counts(f2, lambda o: static(o, split5))
    print("original static regular Fisher upper=%.6f; split5 Fisher upper=%.6f" % (
        fisher_gt(c, cn, f, fn), fisher_gt(cs, csn, fs, fsn)))
    for pred, name in ((regular, "regular"), (split5, "split5")):
        rate_a = sum(pred(o["a"]) for o in f2) / len(f2)
        rate_b = sum(pred(o["b"]) for o in f2) / len(f2)
        print("original marginal product %s: close=%.6f farther=%.6f" % (
            name, cn * rate_a * rate_b if name == "regular" else csn * rate_a * rate_b,
            fn * rate_a * rate_b if name == "regular" else fsn * rate_a * rate_b))
    print_group_reports(f2, "all tag views")
    print_group_reports(kept, "two-tag copies removed at 3 ms")
    print_grouped_counts(kept, date, "date")
    print_grouped_counts(kept, lambda o: o["a"]["REC"], "REC")
    for which in ("development", "already_scored", "all"):
        part = subset(kept, which)
        for pred, name in ((regular, "regular"), (split5, "split5")):
            static_components = components(part, lambda o: static(o, pred))
            transition_components = components(part, lambda o: transition(o, pred))
            print("components %s %s: static=%d transition=%d" % (
                which, name, len(static_components), len(transition_components)))
    print_locators(f2, kept)
    print_sensitivity(f2, development, kept)
    verdict(development)


if __name__ == "__main__":
    main()
