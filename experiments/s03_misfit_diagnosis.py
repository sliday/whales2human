"""T-229. Where does the S03 clan-mixture misfit live?

Builds on T-203 (#203): a clan mixture does not explain the full S03 length
distribution. Tests whether the misfit is driven by the unclassified '?' codas
(annotation hypothesis) or by the classified vowel repertoire. Fits the same EM clan
mixture to subsets (all, a/i, ?, a, i), reports TV and weights, vowel summaries, and
date-bootstrap TV intervals.

Caller-association only; no identity; no recipient claim. Reanalysis, not replication.

Usage (inputs outside the checkout, stdlib only):
    python3 -I experiments/s03_misfit_diagnosis.py \
        --pacific "$D/S02/pacific_coda_data.csv" --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
        [--csv OUT.csv] [--boot 300] [--seed 229]
"""
import argparse
import csv
import os
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import closing  # input check only

CLANS = ["REG", "PO", "PALI", "SH", "SI", "FP", "RI"]
K = 30


def length(row):
    g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
    while g and g[-1] == 0:
        g.pop()
    return len(g) + 1, (g[0] if g else None)


def parse(path, source, gal_only):
    closing.verify(closing.CSV_FILES[source], path)
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if gal_only and row.get("loc") != "GAL":
                continue
            n, g1 = length(row)
            if n < 1:
                continue
            out.append((row.get("clan_name"), row.get("autovbycoda"),
                        row["date"], min(n, K), g1))
    return out


def em(P, obs, iters=1000, tol=1e-7):
    m = len(P)
    N = sum(obs)
    w = [1.0 / m] * m
    for _ in range(iters):
        mix = [sum(w[c] * P[c][k] for c in range(m)) for k in range(K)]
        new = [0.0] * m
        for k in range(K):
            if obs[k] and mix[k] > 0:
                for c in range(m):
                    new[c] += obs[k] * w[c] * P[c][k] / mix[k]
        new = [x / N for x in new]
        if max(abs(new[c] - w[c]) for c in range(m)) < tol:
            return new
        w = new
    return w


def tv(P, w, obs):
    N = sum(obs)
    mix = [sum(w[c] * P[c][k] for c in range(len(P))) for k in range(K)]
    return 0.5 * sum(abs(mix[k] - obs[k] / N) for k in range(K))


def counts(items):
    obs = [0] * K
    for it in items:
        obs[it[3] - 1] += 1
    return obs


def boot_tv(P, items, boot, seed):
    by_date = defaultdict(list)
    for it in items:
        by_date[it[2]].append(it)
    dates = list(by_date)
    if len(dates) < 2:
        return None
    rng = random.Random(seed)
    tvs = []
    for _ in range(boot):
        rs = []
        for _ in dates:
            rs.extend(by_date[dates[rng.randrange(len(dates))]])
        obs = counts(rs)
        w = em(P, obs)
        tvs.append(tv(P, w, obs))
    tvs.sort()
    return tvs[int(.025 * boot)], tvs[int(.975 * boot)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--galapagos", type=Path, required=True)
    ap.add_argument("--csv", type=Path)
    ap.add_argument("--boot", type=int, default=300)
    ap.add_argument("--seed", type=int, default=229)
    args = ap.parse_args()
    s02 = parse(args.pacific, "pacific", True)
    s03 = parse(args.galapagos, "galapagos", False)

    cc = {c: [0] * K for c in CLANS}
    for clan, vowel, date, n, g1 in s02:
        if clan in cc:
            cc[clan][n - 1] += 1
    P = [[x / sum(cc[c]) for x in cc[c]] for c in CLANS]

    subsets = {
        "all": lambda it: True,
        "a/i": lambda it: it[1] in ("a", "i"),
        "?": lambda it: it[1] == "?",
        "a": lambda it: it[1] == "a",
        "i": lambda it: it[1] == "i",
    }
    print("Vowel summaries (S03):")
    for v in ("a", "i", "?"):
        sub = [it for it in s03 if it[1] == v]
        ns = [it[3] for it in sub]
        g1 = [it[4] for it in sub if it[4] is not None]
        print(f"  {v}: n={len(ns)} median={median(ns)} mean={sum(ns)/len(ns):.2f} "
              f"first-gap={median(g1)*1000:.1f} ms")

    print("\nPer-subset clan-mixture fit:")
    csv_rows = []
    res = {}
    for name, filt in subsets.items():
        items = [it for it in s03 if filt(it)]
        obs = counts(items)
        w = em(P, obs)
        t = tv(P, w, obs)
        # Fixed offsets keep the date bootstrap stable across processes.
        seed_offset = {"all": 0, "a/i": 1, "?": 2, "a": 3, "i": 4}[name]
        ci = boot_tv(P, items, args.boot, args.seed + seed_offset)
        top = sorted(zip(CLANS, w), key=lambda x: -x[1])[:3]
        res[name] = t
        cis = f"[{ci[0]:.4f}, {ci[1]:.4f}]" if ci else "n/a"
        print(f"  {name:5} n={sum(obs):4} TV={t:.4f} boot95={cis} "
              f"top:{[(c, round(x, 2)) for c, x in top]}")
        csv_rows.append([name, sum(obs), f"{t:.6f}",
                         f"{ci[0]:.6f}" if ci else "", f"{ci[1]:.6f}" if ci else ""])

    print("\nFrozen comparison:")
    print(f"  TV(a/i)={res['a/i']:.4f} vs TV(?)={res['?']:.4f}")
    if res["?"] > res["a/i"]:
        v = "annotation-driven (unclassified worse)"
    elif res["a/i"] > res["?"]:
        v = "classified TV higher than unclassified TV; separate fits do not partition the pooled error"
    else:
        v = "inconclusive"
    print(f"  DESCRIPTIVE verdict: {v}")
    print(f"  worst vowel: a TV={res['a']:.4f}; i TV={res['i']:.4f}")
    print("  cause (annotation vs repertoire vs era) not fully resolvable without clan-labelled S03")

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["subset", "n", "TV", "boot_lo", "boot_hi"])
            w.writerows(csv_rows)
        print(f"\nwrote {args.csv}")


if __name__ == "__main__":
    main()
