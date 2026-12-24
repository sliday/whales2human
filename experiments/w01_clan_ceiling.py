"""T-193. W01 clan difference as a coda-length-mix difference.

Synthesizes #46 (W01 within clans) and #184 (pooled Pacific length decomposition).
For each Pacific clan, decompose the W01 matched advantage by the forecast's length
class (<=11 ceiling-trivial vs >=12 could-fail), keeping the launch matching (same
clan, same date). Reports the length split of each clan's matched rows. The
frozen point-estimate labels are not a causal claim.

Caller-association timing only; S02 has no identity; no recipient claim. Every S02
date was already used by launch and #46, so this is an exploratory reanalysis.

Usage (inputs outside the checkout, stdlib only):
    python3 -I experiments/w01_clan_ceiling.py --pacific "$D/S02/pacific_coda_data.csv" \
        [--csv OUT.csv] [--boot 10000] [--seed 193]
"""
import argparse
import csv
import os
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import closing  # published opening rule and input check

QUALIFY = {"PALI", "SH", "RI"}  # >=15 matched on >=4 dates in #46


def pacific_clan_calls(path):
    closing.verify(closing.CSV_FILES["pacific"], path)
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 8:
                continue
            pace = closing.opening(g)
            if pace is not None:
                out.append((row["clan_name"], row["date"], g, pace))
    return out


def trigger(g):
    return next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)


def matched_rows(group, dt_tol=.100, dp_tol=.010, cap=3):
    """Yield (forecast_nclicks, obs, ref) per matched forecast within one group."""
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
            if dt <= dt_tol and dp <= dp_tol:
                peers.append((dt + 4 * dp, len(h) - k))
        if peers:
            near = sorted(peers, key=lambda x: x[0])[:cap]
            yield len(g) + 1, (len(g) - k) <= 2, mean(l <= 2 for _, l in near)


def clan_decompose(calls, **kw):
    """Per clan: eligible, issued, hits, and length decomposition with per-date rows.

    Returns dict clan -> {eligible, issued, hits, trivial:(O,E,n), long:(O,E,n),
    dates:[(date, tO,tE,tn, lO,lE,ln)]}.
    """
    by_clan_date = defaultdict(list)
    eligible = defaultdict(int)
    issued = defaultdict(int)
    hits = defaultdict(int)
    for clan, date, g, pace in calls:
        eligible[clan] += 1
        by_clan_date[clan, date].append((g, pace))
    res = {}
    for clan in eligible:
        dates = []
        tO = tE = lO = lE = 0.0
        tn = ln = 0
        for (c, date), group in sorted(by_clan_date.items()):
            if c != clan:
                continue
            dtO = dtE = dlO = dlE = 0.0
            dtn = dln = 0
            for g, pace in group:
                k = trigger(g)
                if k is None:
                    continue
                issued[clan] += 1
                hits[clan] += (len(g) - k) <= 2
            for flen, obs, ref in matched_rows(group, **kw):
                if flen <= 11:
                    dtO += obs; dtE += ref; dtn += 1
                else:
                    dlO += obs; dlE += ref; dln += 1
            if dtn or dln:
                dates.append((date, dtO, dtE, dtn, dlO, dlE, dln))
            tO += dtO; tE += dtE; tn += dtn
            lO += dlO; lE += dlE; ln += dln
        res[clan] = {
            "eligible": eligible[clan], "issued": issued[clan], "hits": hits[clan],
            "trivial": (tO, tE, tn), "long": (lO, lE, ln), "dates": dates,
        }
    return res


def verdict(r):
    tO, tE, tn = r["trivial"]
    lO, lE, ln = r["long"]
    Dlong = lO - lE
    Dtriv = tO - tE
    if ln < 5:
        return "inconclusive (long matched < 5)", Dlong
    # leave-largest-date-out on long
    biggest = max(r["dates"], key=lambda d: d[6]) if r["dates"] else None
    Dwo = Dlong - (biggest[4] - biggest[5]) if biggest else Dlong
    if Dlong <= 0 and Dtriv >= 5:
        return "ceiling-only", Dlong
    if Dlong >= 3 and Dwo > 0:
        return "genuine long-coda signal", Dlong
    return "inconclusive", Dlong


def boot_long_ci(r, boot, seed):
    rows = [(d[4], d[5]) for d in r["dates"] if d[6]]
    if len(rows) < 2:
        return None
    rng = random.Random(seed)
    m = len(rows)
    diffs = []
    for _ in range(boot):
        s = [rows[rng.randrange(m)] for _ in range(m)]
        diffs.append(sum(o for o, e in s) - sum(e for o, e in s))
    diffs.sort()
    return diffs[int(.025 * boot)], diffs[int(.975 * boot)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--csv", type=Path)
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=193)
    args = ap.parse_args()
    calls = pacific_clan_calls(args.pacific)

    # Guard: pooled #184 decomposition (123/129 vs 105.17; trivial +15.17, long +2.67).
    pooled = clan_decompose([( "ALL", d, g, p) for _, d, g, p in calls])["ALL"]
    tO, tE, tn = pooled["trivial"]; lO, lE, ln = pooled["long"]
    assert tn + ln == 129 and tO + lO == 123, "pooled matched guard failed"
    assert abs((tE + lE) - 105.1666667) < 1e-4, "pooled expected guard failed"
    print(f"pooled guard PASS: matched {tO+lO}/{tn+ln} vs {tE+lE:.4f}; "
          f"trivial O-E={tO-tE:+.4f}, long O-E={lO-lE:+.4f}")

    res = clan_decompose(calls)
    print("\nPer-clan W01 length decomposition (full peer pool, same clan+date):")
    print(f"{'clan':7} {'elig':>5} {'within2':>9} | {'trivial O/n vs E':>22} "
          f"{'O-E':>7} | {'long O/n vs E':>20} {'O-E':>7}  verdict")
    csv_rows = []
    for clan in ["PALI", "SH", "RI", "REG", "FP", "PO", "SI", "#N/A"]:
        if clan not in res:
            continue
        r = res[clan]
        tO, tE, tn = r["trivial"]; lO, lE, ln = r["long"]
        v, Dlong = verdict(r) if clan in QUALIFY else ("descriptive", lO - lE)
        w2 = f"{r['hits']}/{r['issued']}"
        print(f"{clan:7} {r['eligible']:5} {w2:>9} | "
              f"{tO:.0f}/{tn} vs {tE:6.2f}      {tO-tE:+7.2f} | "
              f"{lO:.0f}/{ln} vs {lE:5.2f}     {lO-lE:+7.2f}  {v}")
        if clan in QUALIFY:
            seed_offset = {"PALI": 0, "SH": 1, "RI": 2}[clan]
            ci = boot_long_ci(r, args.boot, args.seed + seed_offset)
            if ci:
                print(f"        long date-bootstrap 95% CI: [{ci[0]:+.2f}, {ci[1]:+.2f}]")
            for date, dtO, dtE, dtn, dlO, dlE, dln in r["dates"]:
                if dln:
                    print(f"        {date}: long {dlO:.0f}/{dln} vs {dlE:.4f} "
                          f"(O-E={dlO-dlE:+.4f}); trivial {dtO:.0f}/{dtn} vs {dtE:.4f}")
                csv_rows.append([clan, date, dtn, f"{dtO:.0f}", f"{dtE:.6f}",
                                 dln, f"{dlO:.0f}", f"{dlE:.6f}"])

    # Matching sensitivity for PALI and SH long O-E.
    print("\nMatching sensitivity (long O-E for PALI / SH):")
    for dt in (.050, .100, .150, .200):
        for dp in (.005, .010, .020):
            r2 = clan_decompose(calls, dt_tol=dt, dp_tol=dp)
            pl = r2["PALI"]["long"]; sh = r2["SH"]["long"]
            print(f"  dt={dt*1000:.0f}ms dp={dp*1000:.0f}ms: "
                  f"PALI {pl[0]-pl[1]:+.2f} (n={pl[2]}) / SH {sh[0]-sh[1]:+.2f} (n={sh[2]})")

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["clan", "date", "trivial_n", "trivial_O", "trivial_E",
                        "long_n", "long_O", "long_E"])
            w.writerows(csv_rows)
        print(f"\nwrote {args.csv}")


if __name__ == "__main__":
    main()
