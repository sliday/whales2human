"""Independent integer-microsecond recount of the signed/mirror comparison."""
import csv
import hashlib
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

SHA = "df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e"
DAYS = ("2017-07-16", "2017-07-31", "2017-09-18", "2017-10-28")


def us(value, scale):
    v = Decimal(value) * scale
    if v != v.to_integral_value():
        raise ValueError(f"input precision exceeds pinned integer scale: {value}")
    return int(v)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected near-join table SHA-256")
    groups = {day: [] for day in DAYS}
    with path.open(newline="", encoding="utf-8") as fh:
        for line, row in enumerate(csv.DictReader(fh), 2):
            gaps = [us(x, 1000) for x in row["gaps_ms"].split()]
            if len(gaps) < 2 or min(gaps) <= 0 or len(gaps) + 1 != int(row["clicks"]):
                raise ValueError(f"bad gaps/click count at CSV line {line}")
            start = us(row["start"], 1_000_000)
            marks = [start]
            for gap in gaps:
                marks.append(marks[-1] + gap)
            day = row["encounter"]
            if day not in groups:
                raise ValueError(f"unexpected encounter at CSV line {line}")
            groups[day].append({"line": line, "t": start, "d": us(row["delay_ms"], 1000), "m": marks})
    for rows in groups.values():
        rows.sort(key=lambda r: (r["t"], r["line"]))
    return groups


def copy_match(old, new):
    if abs(old["d"] - new["d"]) < 1000:
        return False
    offsets = sorted({later - earlier for later in new["m"] for earlier in old["m"]})
    for shift in offsets:
        covered = set()
        for index, later in enumerate(new["m"]):
            if any(abs(later - (earlier + shift)) <= 1500 for earlier in old["m"]):
                covered.add(index)
        if len(covered) >= 3 and 4 * len(covered) >= 3 * min(len(new["m"]), len(old["m"])):
            return True
    return False


def filter_echo(rows):
    copies, widest = set(), 0
    for pos, later in enumerate(rows):
        prior = []
        for earlier in rows[:pos]:
            if later["t"] - earlier["t"] > 8_000_000:
                continue
            prior.append(earlier)
        widest = max(widest, len(prior))
        for earlier in prior:
            if copy_match(earlier, later):
                copies.add(later["line"])
                break
    return [r for r in rows if r["line"] not in copies], copies, widest


def first_match(future, starts, a3, a_delay, lo, hi):
    for row in future:
        if not a3 < row["t"] <= a3 + 5_000_000:
            continue
        left, right = abs(row["d"] - lo), abs(row["d"] - hi)
        if left >= 1000 and right >= 1000:
            continue
        if starts[row["t"]] != 1 or max(left, right) > 150 or abs(row["d"] - a_delay) < 1000:
            return "ambiguous", row["line"]
        return "valid", row["line"]
    return "absent", None


def prefixes(rows):
    starts = Counter(row["t"] for row in rows)
    found = []
    for q in range(2, len(rows)):
        b0, b1, a = rows[q - 2], rows[q - 1], rows[q]
        if any(starts[r["t"]] != 1 for r in (b0, b1, a)):
            continue
        if not (0 < b1["t"] - b0["t"] <= 10_000_000 and 0 < a["t"] - b1["t"] <= 10_000_000):
            continue
        if b0["m"][2] >= b1["t"] or b1["m"][2] >= a["t"]:
            continue
        a3 = a["m"][2]
        if q + 1 < len(rows) and rows[q + 1]["t"] <= a3:
            continue
        if abs(b0["d"] - b1["d"]) > 150:
            continue
        if min(abs(a["d"] - b0["d"]), abs(a["d"] - b1["d"])) < 1000:
            continue
        observed, ol = first_match(rows[q + 1:], starts, a3, a["d"], b0["d"], b1["d"])
        mirror, ml = first_match(rows[q + 1:], starts, a3, a["d"], -b0["d"], -b1["d"])
        excluded = min(abs(b0["d"] + b0["d"]), abs(b0["d"] + b1["d"]),
                       abs(b1["d"] + b0["d"]), abs(b1["d"] + b1["d"])) < 2000
        found.append({"b0": b0["line"], "b1": b1["line"], "a": a["line"], "observed": observed,
                      "mirror": mirror, "observed_line": ol, "mirror_line": ml, "overlap": excluded})
    return found


def summarize(groups, filtered):
    daily, case_rows = {}, []
    for day in DAYS:
        raw = groups[day]
        if filtered:
            rows, echoes, widest = filter_echo(raw)
        else:
            rows, echoes, widest = raw, set(), 0
        cases = prefixes(rows)
        case_rows.extend((day, c) for c in cases)
        eligible = [c for c in cases if not c["overlap"]]
        pairs = Counter((c["observed"], c["mirror"]) for c in eligible)
        obs_only = pairs[("valid", "absent")] + pairs[("valid", "ambiguous")]
        mir_only = pairs[("absent", "valid")] + pairs[("ambiguous", "valid")]
        no, nm = sum(c["observed"] == "valid" for c in eligible), sum(c["mirror"] == "valid" for c in eligible)
        daily[day] = {"rows": len(raw), "echo_flags": len(echoes), "max_prior_rows_8s": widest,
                      "prefixes": len(cases), "overlap_excluded": len(cases) - len(eligible),
                      "eligible": len(eligible), "observed": dict(Counter(c["observed"] for c in eligible)),
                      "mirror": dict(Counter(c["mirror"] for c in eligible)),
                      "paired": {f"{a}/{b}": n for (a, b), n in sorted(pairs.items())},
                      "observed_only": obs_only, "mirror_only": mir_only,
                      "observed_rate": no / len(eligible) if eligible else None,
                      "mirror_rate": nm / len(eligible) if eligible else None}
    active = [d for d in DAYS if daily[d]["eligible"]]
    delta = [daily[d]["observed_rate"] - daily[d]["mirror_rate"] for d in active]
    loo = [sum(x for j, x in enumerate(delta) if j != i) / (len(delta) - 1)
           for i in range(len(delta)) if len(delta) > 1]
    pairs = Counter((c["observed"], c["mirror"]) for _, c in case_rows if not c["overlap"])
    obs_only = pairs[("valid", "absent")] + pairs[("valid", "ambiguous")]
    mir_only = pairs[("absent", "valid")] + pairs[("ambiguous", "valid")]
    n = sum(daily[d]["eligible"] for d in DAYS)
    net_excess = obs_only - mir_only
    largest_share = (max((daily[d]["observed_only"] - daily[d]["mirror_only"] for d in DAYS), default=0)
                     / net_excess if net_excess > 0 else None)
    support = n >= 10 and len(active) >= 3
    positives = sum(x > 0 for x in delta)
    avg = sum(delta) / len(delta) if delta else None
    pattern = bool(filtered and support and avg > 0 and obs_only > mir_only and positives >= 3)
    return {"screen": "echo-filtered" if filtered else "no-echo-filter", "dates": daily,
            "eligible_dates": len(active), "eligible_total": n,
            "date_equal_observed_minus_mirror": avg, "date_differences": dict(zip(active, delta)),
            "leave_one_date_out_range": [min(loo), max(loo)] if loo else None,
            "observed_only": obs_only, "mirror_only": mir_only, "positive_dates": positives,
            "largest_date_share_of_net_excess": largest_share,
            "pattern_gate": pattern,
            "verdict": "exploratory pattern present" if pattern else
            ("sensitivity only" if not filtered else
             "inconclusive" if not support else "specificity pattern not supported")}, case_rows


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check.py near-join-calls.csv")
    groups = read(Path(sys.argv[1]))
    out = [summarize(groups, True)[0], summarize(groups, False)[0]]
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
