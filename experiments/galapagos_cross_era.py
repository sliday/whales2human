"""T-201. Galapagos coda length summaries for S02 GAL and S03.

Compares S02 Galapagos (GAL, 1978-2014, Hersh et al.) with S03 Galapagos (2023,
Beguš). Reports length summaries, three marginal ranges against the S02 clan
envelope, date-bootstrap differences, and the unchanged W01 rule. Frozen gate
labels are sample summaries. They are not a stability test or a clan-mix claim.

Caller-association only; neither table has identity; no recipient claim. Both
collections reused elsewhere -> exploratory reanalysis, not replication.

Usage (inputs outside the checkout, stdlib only):
    python3 -I experiments/galapagos_cross_era.py \
        --pacific "$D/S02/pacific_coda_data.csv" --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
        [--csv OUT.csv] [--boot 10000] [--seed 201]
"""
import argparse
import csv
import hashlib
import os
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import closing  # opening rule (unchanged)

# Pin the same releases as galapagos_cross_era_check.py. closing.py no longer
# exports HASHES after #54.
PAC_HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
GAL_HASH = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
CLANS = ["REG", "PO", "PALI", "SH", "SI", "FP", "RI"]


def strip_gaps(row):
    g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
    while g and g[-1] == 0:
        g.pop()
    return g


def parse_s02_gal(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PAC_HASH:
        raise ValueError("S02 SHA-256 mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["loc"] != "GAL":
                continue
            g = strip_gaps(row)
            if not g:
                continue
            out.append((row["date"], row["clan_name"], len(g) + 1, g[0], g))
    return out


def parse_s03(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != GAL_HASH:
        raise ValueError("S03 SHA-256 mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            g = strip_gaps(row)
            if not g:
                continue
            out.append((row["date"], None, len(g) + 1, g[0], g))
    return out


def length_summary(items):
    ns = [it[2] for it in items]
    n = len(ns)
    return {
        "n": n, "median": median(ns), "mean": mean(ns),
        "le5": sum(x <= 5 for x in ns) / n,
        "le7": sum(x <= 7 for x in ns) / n,
        "ge9": sum(x >= 9 for x in ns) / n,
        "first_gap_ms": median(it[3] for it in items) * 1000,
    }


def by_date(items):
    d = defaultdict(list)
    for it in items:
        d[it[0]].append(it)
    return d


def boot_diff(items_a, items_b, stat, boot, seed):
    """Bootstrap 95% CI for stat(A) - stat(B), resampling dates within each."""
    da, db = by_date(items_a), by_date(items_b)
    ka, kb = list(da), list(db)
    rng = random.Random(seed)
    diffs = []
    for _ in range(boot):
        sa = [it for k in (ka[rng.randrange(len(ka))] for _ in ka) for it in da[k]]
        sb = [it for k in (kb[rng.randrange(len(kb))] for _ in kb) for it in db[k]]
        diffs.append(stat(sa) - stat(sb))
    diffs.sort()
    return diffs[int(.025 * boot)], diffs[int(.975 * boot)]


def w01_summary(items):
    elig = [it for it in items if closing.opening(it[4]) is not None]
    issued = hits = 0
    remaining = [0, 0, 0, 0]
    trivial = 0
    for it in elig:
        g = it[4]
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
        if it[2] <= 11:
            trivial += 1
        if k is None:
            continue
        issued += 1
        left = len(g) - k
        remaining[min(3, left)] += 1
        hits += left <= 2
    return {"eligible": len(elig), "issued": issued, "hits": hits,
            "remaining": remaining, "trivial_le11": trivial,
            "trivial_frac": trivial / len(elig) if elig else 0.0}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--galapagos", type=Path, required=True)
    ap.add_argument("--csv", type=Path)
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=201)
    args = ap.parse_args()
    s02 = parse_s02_gal(args.pacific)
    s03 = parse_s03(args.galapagos)

    print("== Length / opening-pace summaries ==")
    header = f"{'group':12} {'n':>6} {'med':>5} {'mean':>6} {'<=5':>6} {'<=7':>6} {'>=9':>6} {'gap1ms':>8}"
    print(header)
    rows_csv = []
    summaries = {}
    for name, items in [("S02_GAL", s02)] + [(c, [it for it in s02 if it[1] == c]) for c in CLANS] + [("S03", s03)]:
        s = length_summary(items)
        summaries[name] = s
        print(f"{name:12} {s['n']:6} {s['median']:5} {s['mean']:6.2f} "
              f"{s['le5']:6.3f} {s['le7']:6.3f} {s['ge9']:6.3f} {s['first_gap_ms']:8.1f}")
        rows_csv.append([name, s["n"], s["median"], f"{s['mean']:.3f}",
                         f"{s['le5']:.4f}", f"{s['le7']:.4f}", f"{s['ge9']:.4f}",
                         f"{s['first_gap_ms']:.2f}"])

    # Gate 1: frozen short-coda screen. Sample summary, not a stability test.
    g1 = all(summaries[c]["median"] <= 7 and summaries[c]["ge9"] <= 0.20
             for c in ["S02_GAL", "S03"])
    print(f"\nGate 1 short-coda signature stable (median<=7, >=9<=0.20 both): {g1}")
    print("  sample summary only; not a stability test")

    # Gate 2: clan envelope.
    clan_med = [summaries[c]["median"] for c in CLANS]
    clan_ge9 = [summaries[c]["ge9"] for c in CLANS]
    clan_gap = [summaries[c]["first_gap_ms"] for c in CLANS]
    s3 = summaries["S03"]
    in_med = min(clan_med) <= s3["median"] <= max(clan_med)
    in_ge9 = min(clan_ge9) <= s3["ge9"] <= max(clan_ge9)
    in_gap = min(clan_gap) <= s3["first_gap_ms"] <= max(clan_gap)
    print(f"\nGate 2 clan envelope: S03 median {s3['median']} in [{min(clan_med)},{max(clan_med)}]={in_med}; "
          f">=9 {s3['ge9']:.3f} in [{min(clan_ge9):.3f},{max(clan_ge9):.3f}]={in_ge9}; "
          f"gap1 {s3['first_gap_ms']:.1f} in [{min(clan_gap):.1f},{max(clan_gap):.1f}]={in_gap}")
    if in_med and in_ge9 and in_gap:
        v = "consistent with clan mix"
    elif not in_med and not in_gap:
        v = "clan mix insufficient"
    else:
        v = "inconclusive"
    print(f"  frozen verdict: {v}")
    print("  three marginal ranges only; not a common-mix or annotation claim")

    # Gate 3: date-bootstrap difference S03 - S02GAL.
    med_lo, med_hi = boot_diff(s03, s02, lambda x: median(it[2] for it in x),
                               args.boot, args.seed)
    ge9_lo, ge9_hi = boot_diff(s03, s02, lambda x: sum(it[2] >= 9 for it in x) / len(x),
                               args.boot, args.seed + 1)
    print(f"\nGate 3 date-bootstrap S03 - S02GAL: median nClicks diff "
          f"{s3['median']-summaries['S02_GAL']['median']:+.1f} 95% CI [{med_lo:+.2f}, {med_hi:+.2f}]; "
          f">=9 fraction diff {s3['ge9']-summaries['S02_GAL']['ge9']:+.3f} "
          f"95% CI [{ge9_lo:+.3f}, {ge9_hi:+.3f}]")

    # Gate 4: W01 cross-era ceiling share.
    print("\n== W01 cross-era (unchanged rule) ==")
    for name, items in [("S02_GAL", s02), ("S03", s03)]:
        w = w01_summary(items)
        print(f"  {name}: eligible {w['eligible']}, issued {w['issued']}, "
              f"within-two {w['hits']}/{w['issued']}, remaining {w['remaining']}, "
              f"<=11 ceiling pool {w['trivial_le11']}/{w['eligible']} "
              f"({w['trivial_frac']:.1%})")

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["group", "n", "median_nclicks", "mean_nclicks",
                        "frac_le5", "frac_le7", "frac_ge9", "median_first_gap_ms"])
            w.writerows(rows_csv)
        print(f"\nwrote {args.csv}")
    print(f"\nPRIMARY verdict: {v}")
    print("Frozen labels are sample summaries, not a stability or clan-mix finding.")


if __name__ == "__main__":
    main()
