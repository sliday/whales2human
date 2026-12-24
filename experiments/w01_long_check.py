"""Independent check for T-184 (w01_long.py). Second implementation.

Does NOT import closing.py or w01_long.py. Re-parses the raw CSVs and re-derives
the W01 opening, trigger and launch matching from the documented rule, then
asserts the decisive Pacific and Dominica counts. Same analyst, same data: this
is a calculation check, not a biological replication.

Usage:
    python3 -I experiments/w01_long_check.py --pacific "$D/S02/pacific_coda_data.csv" \
        --dominica "$D/S01/sperm-whale-dialogues.csv" \
        --birth "$D/S05/Haifa_annotations.csv"
Without --birth the Pacific and Dominica counts are checked and birth counts
are reported as skipped. Standard library only.
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise
from statistics import mean, median

PAC_HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
DOM_HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
BIRTH_HASH = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
DEV = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}


def opening(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None


def pacific_calls(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PAC_HASH:
        raise ValueError("Pacific SHA-256 mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 8:
                continue
            p = opening(g)
            if p is not None:
                out.append((row["date"], g, p))
    return out


def dominica_calls(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DOM_HASH:
        raise ValueError("Dominica SHA-256 mismatch")
    seen = defaultdict(list)
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag = row["REC"][:6]
            if tag not in DEV or int(row["nClicks"]) < 9:
                continue
            g = [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
            times = [float(row["TsTo"]) + t for t in accumulate(g, initial=0)]
            g = [b - a for a, b in pairwise(times)]
            if len(g) < 8:
                continue
            day = DEV[tag]
            prev = seen[day, len(g)]
            if any(tag != o and max(abs(a - b) for a, b in zip(g, old)) < .002
                   for o, old in prev):
                continue
            prev.append((tag, g))
            if opening(g) is None or max(g[:2]) > .23 + 1e-10:
                continue
            g = [round(x, 7) for x in g]
            p = opening(g)
            if p is not None:
                out.append((day, g, p))
    return out


def birth_calls(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != BIRTH_HASH:
        raise ValueError("Birth SHA-256 mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            g = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 8:
                continue
            if opening(g) is None or max(g[:2]) > .23 + 1e-10:
                continue
            g = [round(x, 7) for x in g]
            p = opening(g)
            if p is not None:
                out.append(("2023-07-08", g, p))
    return out


def trigger(g):
    return next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)


def matched_pairs(group):
    """Yield (forecast_len_clicks, obs, ref) for each matched forecast, full peers."""
    for g, pace in group:
        k = trigger(g)
        if k is None:
            continue
        elapsed = sum(g[:k])
        peers = []
        for h, op in group:
            if len(h) < k or max(h[7:k]) >= .100:
                continue
            dt = abs(sum(h[:k]) - elapsed)
            dp = abs(op - pace)
            if dt <= .100 and dp <= .010:
                peers.append((dt + 4 * dp, len(h) - k))
        if peers:
            near = sorted(peers, key=lambda x: x[0])[:3]
            yield len(g) + 1, (len(g) - k) <= 2, mean(l <= 2 for _, l in near)


def summarize(calls, minlen=0, maxlen=10**9):
    by_day = defaultdict(list)
    for day, g, p in calls:
        if minlen <= len(g) + 1 <= maxlen:
            by_day[day].append((g, p))
    eligible = sum(len(v) for v in by_day.values())
    issued = hits = 0
    O = E = 0.0
    n = 0
    for day, group in sorted(by_day.items()):
        for g, p in group:
            k = trigger(g)
            if k is None:
                continue
            issued += 1
            hits += (len(g) - k) <= 2
        for flen, obs, ref in matched_pairs(group):
            O += obs
            E += ref
            n += 1
    return eligible, issued, hits, n, O, E


def trigger_split(calls):
    """Matched forecasts grouped by published trigger click."""
    by_day = defaultdict(list)
    for day, g, p in calls:
        by_day[day].append((g, p))
    out = {
        "9_11": [0, 0.0, 0, 0, 0],
        "12_plus": [0, 0.0, 0, 0, 0],
    }
    for day, group in sorted(by_day.items()):
        for g, pace in group:
            k = trigger(g)
            if k is None:
                continue
            click = k + 1
            key = "9_11" if click <= 11 else "12_plus"
            hit = (len(g) - k) <= 2
            out[key][3] += 1
            out[key][4] += not hit
            elapsed = sum(g[:k])
            peers = []
            for h, op in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(op - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if not peers:
                continue
            near = sorted(peers, key=lambda x: x[0])[:3]
            out[key][0] += hit
            out[key][1] += mean(left <= 2 for _, left in near)
            out[key][2] += 1
    return out


def decompose(calls):
    by_day = defaultdict(list)
    for day, g, p in calls:
        by_day[day].append((g, p))
    cls = {"trivial": [0, 0.0, 0], "long": [0, 0.0, 0]}
    for day, group in sorted(by_day.items()):
        for flen, obs, ref in matched_pairs(group):
            c = "trivial" if flen <= 11 else "long"
            cls[c][0] += obs
            cls[c][1] += ref
            cls[c][2] += 1
    return cls


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--dominica", required=True)
    ap.add_argument("--birth")
    args = ap.parse_args()
    from pathlib import Path
    pac = pacific_calls(Path(args.pacific))
    dom = dominica_calls(Path(args.dominica))
    fails = []

    def check(label, got, want):
        ok = got == want if isinstance(want, (int, bool)) else close(got, want)
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    # Ceiling algebra: every <=11-click forecast must be a guaranteed hit and
    # every trigger must fire at click >= 9 (the structural confound of PR #93).
    n_triv = n_triv_hit = 0
    earliest = 10**9
    for day, g, p in pac:
        k = trigger(g)
        if k is None:
            continue
        earliest = min(earliest, k + 1)
        if len(g) + 1 <= 11:
            n_triv += 1
            n_triv_hit += (len(g) - k) <= 2
    print("Ceiling algebra:")
    check("<=11-click forecasts all hit", n_triv_hit, n_triv)
    check("earliest trigger click >= 9", earliest >= 9, True)

    print("Pacific full (launch guard):")
    e, i, h, n, O, E = summarize(pac)
    check("eligible", e, 354); check("issued", i, 285); check("hits", h, 268)
    check("matched n", n, 129); check("matched O", O, 123); check("matched E", E, 105.1666667)

    print("Pacific LONG >=12 (restricted pool, PRIMARY):")
    e, i, h, n, O, E = summarize(pac, minlen=12)
    check("eligible", e, 96); check("issued", i, 63); check("hits", h, 46)
    check("matched n", n, 22); check("matched O", O, 18); check("matched E", E, 13.3333333)

    print("Pacific TRIVIAL <=11 (restricted pool):")
    e, i, h, n, O, E = summarize(pac, maxlen=11)
    check("eligible", e, 258); check("issued", i, 222); check("hits", h, 222)
    check("matched n", n, 89); check("matched O", O, 89); check("matched E", E, 89.0)

    print("Pacific decomposition (full peer pool):")
    d = decompose(pac)
    check("trivial n", d["trivial"][2], 105); check("trivial O", d["trivial"][0], 105)
    check("trivial E", d["trivial"][1], 89.8333333)
    check("long n", d["long"][2], 24); check("long O", d["long"][0], 18)
    check("long E", d["long"][1], 15.3333333)

    print("Pacific trigger-click split (full peer pool):")
    t = trigger_split(pac)
    check("9-11 issued", t["9_11"][3], 237); check("9-11 misses", t["9_11"][4], 11)
    check("9-11 n", t["9_11"][2], 112); check("9-11 O", t["9_11"][0], 109)
    check("9-11 E", t["9_11"][1], 95.8333333)
    check("12+ issued", t["12_plus"][3], 48); check("12+ misses", t["12_plus"][4], 6)
    check("12+ n", t["12_plus"][2], 17); check("12+ O", t["12_plus"][0], 14)
    check("12+ E", t["12_plus"][1], 9.3333333)

    print("Dominica dev LONG >=12 (restricted pool):")
    e, i, h, n, O, E = summarize(dom, minlen=12)
    check("eligible", e, 80); check("issued", i, 71); check("hits", h, 68)
    check("matched n", n, 51); check("matched O", O, 49); check("matched E", E, 30.0)

    print("Dominica dev decomposition (full peer pool):")
    d = decompose(dom)
    check("long n", d["long"][2], 51); check("long O", d["long"][0], 49)
    check("long E", d["long"][1], 30.0)
    check("trivial n", d["trivial"][2], 3); check("trivial O", d["trivial"][0], 3)

    print("Dominica trigger-click split (full peer pool):")
    t = trigger_split(dom)
    check("9-11 issued", t["9_11"][3], 3); check("9-11 misses", t["9_11"][4], 0)
    check("9-11 n", t["9_11"][2], 3); check("9-11 O", t["9_11"][0], 3)
    check("9-11 E", t["9_11"][1], 2.6666667)
    check("12+ issued", t["12_plus"][3], 71); check("12+ misses", t["12_plus"][4], 3)
    check("12+ n", t["12_plus"][2], 51); check("12+ O", t["12_plus"][0], 49)
    check("12+ E", t["12_plus"][1], 30.0)

    if args.birth:
        bir = birth_calls(Path(args.birth))
        print("Birth full (launch guard):")
        e, i, h, n, O, E = summarize(bir)
        check("eligible", e, 96); check("issued", i, 84); check("hits", h, 79)
        check("matched n", n, 76); check("matched O", O, 72); check("matched E", E, 42.1666667)
        print("Birth LONG >=12 (restricted pool):")
        e, i, h, n, O, E = summarize(bir, minlen=12)
        check("eligible", e, 87); check("issued", i, 83); check("hits", h, 78)
        check("matched n", n, 75); check("matched O", O, 71); check("matched E", E, 42.1666667)
        print("Birth decomposition (full peer pool):")
        d = decompose(bir)
        check("long n", d["long"][2], 75); check("long O", d["long"][0], 71)
        check("long E", d["long"][1], 42.1666667)
        check("trivial n", d["trivial"][2], 1); check("trivial O", d["trivial"][0], 1)
        print("Birth trigger-click split (full peer pool):")
        t = trigger_split(bir)
        check("9-11 issued", t["9_11"][3], 2); check("9-11 misses", t["9_11"][4], 1)
        check("9-11 n", t["9_11"][2], 2); check("9-11 O", t["9_11"][0], 1)
        check("9-11 E", t["9_11"][1], 0.0)
        check("12+ issued", t["12_plus"][3], 82); check("12+ misses", t["12_plus"][4], 4)
        check("12+ n", t["12_plus"][2], 74); check("12+ O", t["12_plus"][0], 71)
        check("12+ E", t["12_plus"][1], 42.1666667)
    else:
        print("Birth counts skipped: pass --birth to check S05.")

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    if args.birth:
        print("\nOK: independent recount agrees on every decisive count.")
    else:
        print("\nOK: Pacific and Dominica counts agree. Birth counts were not checked.")


if __name__ == "__main__":
    main()
