"""Independent check for T-201 (galapagos_cross_era.py). Second implementation.

Does NOT import galapagos_cross_era.py or closing.py. Re-parses S02 GAL and S03 with
its own readers and re-derives the length/pace summaries, the W01 cross-era counts
and the clan-envelope verdict, then asserts the decisive values. Same analyst, same
data: a calculation check, not replication.

Usage:
    python3 -I experiments/galapagos_cross_era_check.py \
        --pacific "$D/S02/pacific_coda_data.csv" --galapagos "$D/S03/codasp.galapagos.20260423.csv"
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

PAC = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
GAL = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
CLANS = ["REG", "PO", "PALI", "SH", "SI", "FP", "RI"]


def gaps(row):
    g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
    while g and g[-1] == 0:
        g.pop()
    return g


def opening(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None


def load(path, sha, gal_only):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError("SHA-256 mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if gal_only and row.get("loc") != "GAL":
                continue
            g = gaps(row)
            if not g:
                continue
            out.append((row.get("clan_name"), len(g) + 1, g[0], g))
    return out


def summ(items):
    ns = [it[1] for it in items]
    n = len(ns)
    return (n, median(ns), mean(ns), sum(x <= 5 for x in ns) / n,
            sum(x >= 9 for x in ns) / n, median(it[2] for it in items) * 1000)


def w01(items):
    elig = [it for it in items if opening(it[3]) is not None]
    issued = hits = trivial = 0
    for it in elig:
        g = it[3]
        if it[1] <= 11:
            trivial += 1
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
        if k is None:
            continue
        issued += 1
        hits += (len(g) - k) <= 2
    return len(elig), issued, hits, trivial


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--galapagos", required=True)
    args = ap.parse_args()
    s02 = load(Path(args.pacific), PAC, True)
    s03 = load(Path(args.galapagos), GAL, False)
    fails = []

    def check(label, got, want):
        ok = got == want if isinstance(want, int) else close(got, want)
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    print("S02 GAL summary:")
    n, med, mn, le5, ge9, gap = summ(s02)
    check("n", n, 10959); check("median", med, 6)
    check("mean", round(mn, 2), 6.20)
    check("frac_le5", round(le5, 3), 0.457); check("frac_ge9", round(ge9, 3), 0.136)
    check("gap1_ms", round(gap, 1), 195.3)

    print("S03 summary:")
    n, med, mn, le5, ge9, gap = summ(s03)
    check("n", n, 687); check("median", med, 5)
    check("mean", round(mn, 2), 5.24)
    check("frac_le5", round(le5, 3), 0.699); check("frac_ge9", round(ge9, 3), 0.083)
    check("gap1_ms", round(gap, 1), 114.4)

    print("Per-clan medians:")
    clan_med = {}
    clan_ge9 = {}
    clan_gap = {}
    expect_med = {"REG": 7, "PO": 6, "PALI": 5, "SH": 5, "SI": 4, "FP": 5, "RI": 4}
    for c in CLANS:
        items = [it for it in s02 if it[0] == c]
        cn, cmed, cmn, cle5, cge9, cgap = summ(items)
        clan_med[c] = cmed; clan_ge9[c] = cge9; clan_gap[c] = cgap
        check(f"{c} median", cmed, expect_med[c])

    print("W01 cross-era:")
    e, i, h, t = w01(s02)
    check("S02GAL eligible", e, 164); check("S02GAL issued", i, 121)
    check("S02GAL hits", h, 113); check("S02GAL trivial", t, 122)
    e, i, h, t = w01(s03)
    check("S03 eligible", e, 18); check("S03 issued", i, 13)
    check("S03 hits", h, 10); check("S03 trivial", t, 13)

    print("Clan envelope:")
    s3med = median(it[1] for it in s03)
    s3ge9 = sum(it[1] >= 9 for it in s03) / len(s03)
    s3gap = median(it[2] for it in s03) * 1000
    in_med = min(clan_med.values()) <= s3med <= max(clan_med.values())
    in_ge9 = min(clan_ge9.values()) <= s3ge9 <= max(clan_ge9.values())
    in_gap = min(clan_gap.values()) <= s3gap <= max(clan_gap.values())
    check("S03 median in clan range", in_med, True)
    check("S03 ge9 in clan range", in_ge9, True)
    check("S03 gap1 in clan range", in_gap, True)

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent recount agrees on every decisive count.")


if __name__ == "__main__":
    main()
