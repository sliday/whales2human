"""Post-review geometric, duration-redraw, and T-1886 bridge audits (exploratory)."""
import argparse
import csv
import hashlib
import math
import random
import statistics
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from pathlib import Path

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EPS = D("0.0001")
TAGS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw091a": "2015-04-01", "sw097a": "2015-04-07",
    "sw100a": "2015-04-10", "sw103a": "2016-04-12", "sw115b": "2016-04-24",
    "sw133a": "2016-05-12", "sw134a": "2016-05-13",
}
MONTH = {"1": 1, "01": 1, "jan": 1, "january": 1,
         "2": 2, "02": 2, "feb": 2, "february": 2,
         "3": 3, "03": 3, "mar": 3, "march": 3, "מרץ": 3,
         "4": 4, "04": 4, "apr": 4, "april": 4, "אפריל": 4,
         "5": 5, "05": 5, "may": 5, "מאי": 5,
         "6": 6, "06": 6, "jun": 6, "june": 6,
         "7": 7, "07": 7, "jul": 7, "july": 7,
         "8": 8, "08": 8, "aug": 8, "august": 8,
         "9": 9, "09": 9, "sep": 9, "sept": 9, "september": 9,
         "10": 10, "oct": 10, "october": 10,
         "11": 11, "nov": 11, "november": 11,
         "12": 12, "dec": 12, "december": 12}


def dec(value):
    try:
        x = D(str(value).strip())
        return x if x.is_finite() else None
    except Exception:
        return None


def norm_date(value):
    parts = str(value or "").strip().lower().split("-")
    if len(parts) != 3 or parts[1] not in MONTH:
        return None
    try:
        return date(int(parts[2]), MONTH[parts[1]], int(parts[0])).isoformat()
    except ValueError:
        return None


def load(path):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA:
        raise ValueError(f"unexpected S19A hash: {digest}")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def union_length(domain, cuts):
    lo, hi = domain
    spans = sorted((max(lo, a), min(hi, b)) for a, b in cuts
                   if min(hi, b) > max(lo, a))
    total = 0
    end = None
    start = None
    for a, b in spans:
        if start is None:
            start, end = a, b
        elif a <= end:
            end = max(end, b)
        else:
            total += end - start
            start, end = a, b
    if start is not None:
        total += end - start
    return total


def quantile(xs, p):
    values = sorted(xs)
    position = (len(values) - 1) * p
    lower, upper = math.floor(position), math.ceil(position)
    return values[lower] + (values[upper] - values[lower]) * (position - lower)


def geometric_probability(d1, d2, eps):
    # Offset is delta=start2-start1. Overlap requires -d2+eps < delta < d1-eps.
    domain = (-d2 + eps, d1 - eps)
    if domain[1] <= domain[0]:
        return D(0)
    delta = d1 - d2
    ties = [(-eps, eps), (delta - eps, delta + eps)]
    eligible = domain[1] - domain[0] - union_length(domain, ties)
    lo, hi = min(D(0), delta), max(D(0), delta)
    reversal_domain = (max(domain[0], lo), min(domain[1], hi))
    if reversal_domain[1] <= reversal_domain[0] or eligible <= 0:
        return D(0)
    reversible = reversal_domain[1] - reversal_domain[0] - union_length(reversal_domain, ties)
    return reversible / eligible


def pairs_from_rows(rows, eps):
    excluded = Counter()
    records = []
    seen = set()
    pointer_quality = Counter()
    for i, row in enumerate(rows):
        kind = (row.get("pair_category") or "").strip()
        if kind not in ("overlap_pair", "reverse_overlap_pair"):
            continue
        pointer_quality["candidate"] += 1
        p = dec(row.get(kind))
        if p is None or p != p.to_integral_value():
            excluded["invalid_pointer"] += 1
            continue
        j = int(p)
        if j < 0 or j >= len(rows) or j == i:
            excluded["invalid_index"] += 1
            continue
        identity = tuple(sorted((i, j)))
        if identity in seen:
            excluded["duplicate_link"] += 1
            continue
        seen.add(identity)
        if j != i + 1:
            excluded["not_next_row"] += 1
            pointer_quality["not_next_row"] += 1
            continue
        other = rows[j]
        if not row.get("Tag", "").strip() or row["Tag"] != other.get("Tag"):
            excluded["tag_mismatch"] += 1
            pointer_quality["tag_mismatch"] += 1
            continue
        if not row.get("REC", "").strip() or row["REC"] != other.get("REC"):
            excluded["REC_mismatch"] += 1
            pointer_quality["REC_mismatch"] += 1
            continue
        if {row.get("Focal"), other.get("Focal")} != {"0.0", "1.0"}:
            excluded["role_mismatch"] += 1
            continue
        day1, day2 = norm_date(row.get("Date")), norm_date(other.get("Date"))
        if day1 is None or day1 != day2:
            excluded["date_mismatch"] += 1
            pointer_quality["date_mismatch"] += 1
            continue
        a, b = dec(row.get("TsTo")), dec(other.get("TsTo"))
        da, db = dec(row.get("Duration")), dec(other.get("Duration"))
        if None in (a, b, da, db):
            excluded["missing_time"] += 1
            continue
        if da <= 0 or db <= 0:
            excluded["nonpositive_duration"] += 1
            continue
        ea, eb = a + da, b + db
        overlap = min(ea, eb) - max(a, b)
        if overlap <= eps:
            excluded["labelled_not_strict_overlap"] += 1
            continue
        if abs(a - b) <= eps:
            excluded["start_tie"] += 1
            continue
        if abs(ea - eb) <= eps:
            excluded["end_tie"] += 1
            continue
        records.append({"i": i, "j": j, "tag": row["Tag"], "rec": row["REC"],
                        "date": day1, "s1": a, "s2": b, "d1": da, "d2": db,
                        "end1": ea, "end2": eb, "flip": (a-b)*(ea-eb) < 0})
    return records, excluded, pointer_quality


def cluster_date_mean(records, values):
    clusters = defaultdict(list)
    for r, value in zip(records, values):
        clusters[(r["date"], r["tag"])].append(value)
    dates = defaultdict(list)
    for (day, tag), vals in clusters.items():
        dates[day].append(statistics.mean(vals))
    return statistics.mean(statistics.mean(v) for v in dates.values()), dates, clusters


def duration_redraw(records, seed=20261224, draws=10_000):
    by_day = defaultdict(list)
    for p in records:
        by_day[p["date"]].append(p)
    expected_flips = D(0)
    expected_eligible = D(0)
    for slots in by_day.values():
        donors = [(p["d1"], p["d2"]) for p in slots]
        m = D(len(slots))
        for slot in slots:
            for d1, d2 in donors:
                e1, e2 = slot["s1"] + d1, slot["s2"] + d2
                if min(e1, e2) - max(slot["s1"], slot["s2"]) <= EPS or abs(e1-e2) <= EPS:
                    continue
                expected_eligible += D(1) / m
                if (slot["s1"]-slot["s2"]) * (e1-e2) < 0:
                    expected_flips += D(1) / m
    rng = random.Random(seed)
    pool, date_balanced, denominators, flip_totals = [], [], [], []
    for _ in range(draws):
        simulated = []
        for day, slots in by_day.items():
            donors = [(p["d1"], p["d2"]) for p in slots]
            rng.shuffle(donors)
            for slot, (d1, d2) in zip(slots, donors):
                e1, e2 = slot["s1"] + d1, slot["s2"] + d2
                if min(e1, e2) - max(slot["s1"], slot["s2"]) <= EPS:
                    continue
                if abs(e1 - e2) <= EPS:
                    continue
                flip = (slot["s1"] - slot["s2"]) * (e1 - e2) < 0
                simulated.append((slot, flip))
        if not simulated:
            continue
        denominators.append(len(simulated))
        flip_totals.append(sum(f for _, f in simulated))
        pool.append(sum(f for _, f in simulated) / len(simulated))
        per_cluster = defaultdict(list)
        for p, flip in simulated:
            per_cluster[(p["date"], p["tag"])].append(float(flip))
        per_day = defaultdict(list)
        for (day, tag), vals in per_cluster.items():
            per_day[day].append(statistics.mean(vals))
        date_balanced.append(statistics.mean(statistics.mean(v) for v in per_day.values()))
    return (statistics.mean(pool), statistics.mean(date_balanced),
            (min(pool), max(pool)), (min(date_balanced), max(date_balanced)),
            (statistics.mean(denominators), min(denominators), max(denominators)),
            sum(flip_totals) / sum(denominators),
            (float(expected_flips), float(expected_eligible), float(expected_flips/expected_eligible)))


def t1886_bridge(rows):
    blocks = defaultdict(list)
    totals = Counter()
    for i, r in enumerate(rows):
        day = TAGS.get(r.get("Tag"))
        if not day:
            continue
        role, start, key, dur = r.get("Focal", ""), dec(r.get("TsTo")), dec(r.get("codaNUM2018")), dec(r.get("Duration"))
        if role not in ("0.0", "1.0") or start is None or key is None or key <= 0 or key != key.to_integral_value():
            totals["invalid"] += 1
            continue
        if dur is None or dur <= 0:
            totals["missing_positive_duration"] += 1
            continue
        blocks[day].append((start, key, role, dur, i))
    all_daily = {}
    for day, events in blocks.items():
        events.sort(key=lambda x: (x[0], x[4]))
        chunks = []
        for event in events:
            if not chunks or event[0] - chunks[-1][-1][0] > D(10):
                chunks.append([])
            chunks[-1].append(event)
        daily = Counter()
        for block in chunks:
            totals["blocks"] += 1
            n = len(block)
            if len({e[0] for e in block}) != n or len({e[1] for e in block}) != n:
                totals["ambiguous_rows"] += n
                continue
            if n < 3 or len({e[2] for e in block}) < 2:
                totals["short_or_uniform_rows"] += n
                continue
            orders = {
                "start": sorted(block, key=lambda x: (x[0], x[4])),
                "end": sorted(block, key=lambda x: (x[0] + x[3], x[0], x[4])),
                "key": sorted(block, key=lambda x: (x[1], x[4])),
            }
            for label, ordered in orders.items():
                daily[label] += sum(a[2] != b[2] for a, b in zip(ordered, ordered[1:]))
            daily["opportunities"] += n - 1
            ends = [e[0] + e[3] for e in block]
            totals["end_tied_blocks"] += int(len(set(ends)) < n)
        if daily["opportunities"]:
            all_daily[day] = daily
    opportunities = sum(v["opportunities"] for v in all_daily.values())
    rates = {}
    for label in ("start", "end", "key"):
        rates[label] = statistics.mean(v[label] / v["opportunities"] for v in all_daily.values())
    totals["opportunities"] = opportunities
    totals.update({f"{k}_changes": sum(v[k] for v in all_daily.values()) for k in ("start", "end", "key")})
    return totals, rates, all_daily


def copy_candidates(records, tol=D("0.002")):
    groups = defaultdict(list)
    for p in records:
        groups[p["date"]].append(p)
    by_tags = defaultdict(list)
    for day, group in groups.items():
        for ai in range(len(group)):
            a = group[ai]
            for b in group[ai+1:]:
                if a["tag"] == b["tag"]:
                    continue
                t1, t2 = sorted((a["tag"], b["tag"]))
                # Pairwise duration matching, either correspondence. Do not infer identity.
                direct = abs(a["d1"]-b["d1"]) <= tol and abs(a["d2"]-b["d2"]) <= tol
                swapped = abs(a["d1"]-b["d2"]) <= tol and abs(a["d2"]-b["d1"]) <= tol
                if direct or swapped:
                    by_tags[(day,t1,t2)].append((a,b) if a["tag"] == t1 else (b,a))
    return by_tags


def sensitivity(records):
    print("tolerance_s eligible reversals pooled_rate date_balanced_rate dates tag_date_clusters")
    for eps in (D("0"), D("0.00005"), EPS):
        eligible, _, _ = pairs_from_rows(rows_global, eps)
        rev = [p["flip"] for p in eligible]
        by_cluster = defaultdict(list)
        by_day = defaultdict(list)
        for p in eligible:
            by_cluster[(p["date"],p["tag"])].append(p["flip"])
        for (day,tag), vals in by_cluster.items():
            by_day[day].append(statistics.mean(vals))
        pooled = statistics.mean(rev) if rev else float("nan")
        equal = statistics.mean(statistics.mean(v) for v in by_day.values()) if by_day else float("nan")
        print(eps, len(eligible), sum(rev), f"{pooled:.8f}", f"{equal:.8f}", len(by_day), len(by_cluster))


rows_global = []


def run(path):
    global rows_global
    rows = load(path)
    rows_global = rows
    ps, exclusions, pointer_quality = pairs_from_rows(rows, EPS)
    observed = [p["flip"] for p in ps]
    obs_pool = statistics.mean(observed)
    obs_equal, date_obs, clusters = cluster_date_mean(ps, observed)
    date_scores = {day: statistics.mean(cluster_values) for day, cluster_values in date_obs.items()}
    zero_expect = [abs(p["d1"]-p["d2"])/(p["d1"]+p["d2"]) for p in ps]
    zero_pool = statistics.mean(zero_expect)
    zero_equal, _, _ = cluster_date_mean(ps, zero_expect)
    exact_expect = [geometric_probability(p["d1"], p["d2"], EPS) for p in ps]
    exact_pool = statistics.mean(exact_expect)
    exact_equal, _, _ = cluster_date_mean(ps, exact_expect)
    print("POSTHOC ONLY after review 6484958118; frozen primary result remains unchanged")
    print(f"input_sha256={SHA} candidates={len(ps)+sum(exclusions.values())} eligible={len(ps)} excluded={dict(exclusions)}")
    print(f"observed reversal: pooled={obs_pool:.8%} equal_date={obs_equal:.8%} reversals/eligible={sum(observed)}/{len(observed)}")
    print(f"analytic geometric null (epsilon=0 simple formula): pooled={zero_pool:.8%} equal_date={zero_equal:.8%}")
    print(f"analytic geometric null (epsilon={EPS} and tie exclusions): pooled={exact_pool:.8%} equal_date={exact_equal:.8%}")
    redraw = duration_redraw(ps)
    print(f"within-date duration-pair redraw 10000 draws seed=20261224: mean pooled fraction={redraw[0]:.8%} mean equal-date fraction={redraw[1]:.8%} Monte Carlo ratio={redraw[5]:.8%} exact assignment expectation flips/eligible={redraw[6][0]:.4f}/{redraw[6][1]:.4f}={redraw[6][2]:.8%} MC eligible count mean/min/max={redraw[4]}")
    date_order = sorted(date_scores)
    rng = random.Random(20261223)
    alternative_boot = [statistics.mean(date_scores[d] for d in rng.choices(date_order, k=len(date_order))) for _ in range(10_000)]
    print(f"bootstrap API sensitivity random.choices(seed=20261223,k={len(date_order)}): 95pct=[{quantile(alternative_boot,.025):.8%},{quantile(alternative_boot,.975):.8%}]; original per-choice interval=[9.530916%,27.529936%]")
    print(f"pointer QC: {dict(pointer_quality)} (extra same-date/REC/next-row filters remove {sum(pointer_quality.values())-pointer_quality['candidate']} links after candidate counting)")
    one_view = [p for p in ps if p["tag"] in TAGS]
    one_view_dates = defaultdict(list)
    for p in one_view:
        one_view_dates[p["date"]].append(p["flip"])
    print(f"one-view-per-date exactly as T-1886 plan, no cluster-size filter (posthoc): records={len(one_view)} reversals={sum(p['flip'] for p in one_view)} pooled={statistics.mean(p['flip'] for p in one_view):.8%} equal_date={statistics.mean(statistics.mean(v) for v in one_view_dates.values()):.8%} dates={len(one_view_dates)}")
    all_view_n = Counter((p["date"], p["tag"]) for p in ps)
    large_clusters = [p for p in ps if all_view_n[(p["date"],p["tag"])] >= 10]
    large_dates = defaultdict(list)
    large_by_cluster = defaultdict(list)
    for p in large_clusters:
        large_dates[p["date"]].append(p["flip"])
        large_by_cluster[(p["date"],p["tag"])].append(p["flip"])
    rates_per_cluster = defaultdict(list)
    for (day, tag), flips in large_by_cluster.items():
        rates_per_cluster[day].append(statistics.mean(flips))
    tag_date_equal = statistics.mean(statistics.mean(v) for v in rates_per_cluster.values())
    date_pair_equal = statistics.mean(statistics.mean(v) for v in large_dates.values())
    print(f"all views, only Tag-date n>=10 (posthoc; n=eligible links): records={len(large_clusters)} reversals={sum(p['flip'] for p in large_clusters)} pooled={statistics.mean(p['flip'] for p in large_clusters):.8%} Tag-date-balanced={tag_date_equal:.8%} date-pair-pooled={date_pair_equal:.8%} dates={len(large_dates)} source_clusters={len(all_view_n)} retained_clusters={len(large_by_cluster)}")
    bridge, bridge_rates, daily = t1886_bridge(rows)
    print(f"T-1886 bridge fixed blocks: {dict(bridge)}")
    print(f"T-1886 date-balanced fractions: start={bridge_rates['start']:.8%} completion={bridge_rates['end']:.8%} catalogue={bridge_rates['key']:.8%}")
    for day, v in sorted(daily.items()):
        print(f"T-1886 date={day} opp={v['opportunities']} start={v['start']} completion={v['end']} catalogue={v['key']}")
    matches = copy_candidates(ps)
    print(f"tentative duration-copy matches (same date, both duration errors <=0.002s, either correspondence): candidate_link_pairs={sum(map(len,matches.values()))}")
    for (day, ta, tb), links in sorted(matches.items()):
        left = {a["i"] for a,b in links}
        right = {b["i"] for a,b in links}
        print(f"tentative duration match tags={ta}/{tb} date={day}: candidate_link_pairs={len(links)} distinct_records={len(left)}/{len(right)}")
    sensitivity(ps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    run(ap.parse_args().csv)


if __name__ == "__main__":
    main()
