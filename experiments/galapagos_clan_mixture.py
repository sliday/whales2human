"""T-203. Can a clan mixture explain the S03 Galapagos coda length distribution?

Builds on T-201 (#201, envelope check). Fits maximum-likelihood non-negative weights
over the seven S02 GAL clan length PMFs via EM (multinomial mixture, stdlib only),
then measures total-variation distance and a Pearson chi-square goodness-of-fit
against a parametric bootstrap. A date bootstrap gives TV uncertainty. Compares the
best single clan and pooled S02 GAL.

Caller-association only; no identity; no recipient claim. Reanalysis, not replication.

Usage (inputs outside the checkout, stdlib only):
    python3 -I experiments/galapagos_clan_mixture.py \
        --pacific "$D/S02/pacific_coda_data.csv" --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
        [--csv OUT.csv] [--pboot 2000] [--dboot 2000] [--seed 202]
"""
import argparse
import csv
import os
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import closing  # input check only

CLANS = ["REG", "PO", "PALI", "SH", "SI", "FP", "RI"]
K = 30  # bins 1..30


def nclicks(row):
    g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
    while g and g[-1] == 0:
        g.pop()
    return len(g) + 1


def parse(path, source, gal_only):
    closing.verify(closing.CSV_FILES[source], path)
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if gal_only and row.get("loc") != "GAL":
                continue
            n = nclicks(row)
            if n < 1:
                continue
            out.append((row.get("clan_name"), row["date"], min(n, K)))
    return out


def counts_to_pmf(counts):
    tot = sum(counts)
    return [c / tot for c in counts]


def em_fit(P, observed, iters=1000, tol=1e-7):
    """P: list of clan PMFs (each length K). observed: counts length K. Returns weights."""
    m = len(P)
    N = sum(observed)
    w = [1.0 / m] * m
    nz = [k for k in range(K) if observed[k] > 0]
    for _ in range(iters):
        mix = [sum(w[c] * P[c][k] for c in range(m)) for k in range(K)]
        new = [0.0] * m
        for k in nz:
            mk = mix[k]
            if mk <= 0:
                continue
            ok = observed[k]
            for c in range(m):
                new[c] += ok * (w[c] * P[c][k]) / mk
        new = [x / N for x in new]
        delta = max(abs(new[c] - w[c]) for c in range(m))
        w = new
        if delta < tol:
            break
    return w


def mix_pmf(P, w):
    return [sum(w[c] * P[c][k] for c in range(len(P))) for k in range(K)]


def tv_distance(pmf, observed):
    N = sum(observed)
    return 0.5 * sum(abs(pmf[k] - observed[k] / N) for k in range(K))


def tv_min_weights(P, observed):
    """Minimize TV over the simplex by a two-phase simplex on the L1 LP."""
    n_w = len(P)
    n_u = K
    n_struct = n_w + n_u
    target = [c / sum(observed) for c in observed]
    ineqs = []
    for k in range(K):
        row = [0.0] * n_struct
        for c in range(n_w):
            row[c] = P[c][k]
        row[n_w + k] = -1.0
        ineqs.append((row, target[k]))
        row = [0.0] * n_struct
        for c in range(n_w):
            row[c] = -P[c][k]
        row[n_w + k] = -1.0
        ineqs.append((row, -target[k]))

    extra = []
    built = []
    arts = []
    for row, rhs in ineqs:
        if rhs < 0:
            row = [-v for v in row]
            rhs = -rhs
            surplus = len(extra)
            extra.append("surplus")
            art = len(extra)
            extra.append("art")
            arts.append(art)
            built.append(("ge", row, surplus, art, rhs))
        else:
            slack = len(extra)
            extra.append("slack")
            built.append(("le", row, slack, rhs))
    eq_art = len(extra)
    extra.append("art")
    arts.append(eq_art)

    n_total = n_struct + len(extra)
    tableau = []
    basis = []
    for item in built:
        vec = [0.0] * (n_total + 1)
        if item[0] == "le":
            _, row, slack, rhs = item
            for j, v in enumerate(row):
                vec[j] = v
            vec[n_struct + slack] = 1.0
            vec[-1] = rhs
            basis.append(n_struct + slack)
        else:
            _, row, surplus, art, rhs = item
            for j, v in enumerate(row):
                vec[j] = v
            vec[n_struct + surplus] = -1.0
            vec[n_struct + art] = 1.0
            vec[-1] = rhs
            basis.append(n_struct + art)
        tableau.append(vec)
    vec = [0.0] * (n_total + 1)
    for c in range(n_w):
        vec[c] = 1.0
    vec[n_struct + eq_art] = 1.0
    vec[-1] = 1.0
    tableau.append(vec)
    basis.append(n_struct + eq_art)

    def pivot(row, col):
        piv = tableau[row][col]
        tableau[row] = [v / piv for v in tableau[row]]
        for i in range(len(tableau)):
            if i == row:
                continue
            factor = tableau[i][col]
            if abs(factor) < 1e-18:
                continue
            tableau[i] = [tableau[i][j] - factor * tableau[row][j]
                          for j in range(n_total + 1)]
        basis[row] = col

    def run_phase(cost):
        for _ in range(20000):
            obj = [cost[j] if j < n_total else 0.0 for j in range(n_total + 1)]
            for i, bcol in enumerate(basis):
                cb = cost[bcol]
                if abs(cb) < 1e-18:
                    continue
                for j in range(n_total + 1):
                    obj[j] -= cb * tableau[i][j]
            enter = None
            best = -1e-12
            for j in range(n_total):
                if obj[j] < best:
                    best = obj[j]
                    enter = j
            if enter is None:
                return
            leave = None
            best_ratio = None
            for i in range(len(tableau)):
                if tableau[i][enter] > 1e-12:
                    ratio = tableau[i][-1] / tableau[i][enter]
                    if best_ratio is None or ratio < best_ratio - 1e-15 or (
                        abs(ratio - best_ratio) <= 1e-15 and basis[i] < basis[leave]
                    ):
                        best_ratio = ratio
                        leave = i
            if leave is None:
                raise RuntimeError("TV LP unbounded")
            pivot(leave, enter)
        raise RuntimeError("TV LP iteration limit")

    cost1 = [0.0] * n_total
    for art in arts:
        cost1[n_struct + art] = 1.0
    run_phase(cost1)
    art_sum = sum(tableau[i][-1] for i, bcol in enumerate(basis)
                  if bcol >= n_struct and extra[bcol - n_struct] == "art")
    if art_sum > 1e-8:
        raise RuntimeError("TV LP phase 1 failed")
    for i, bcol in enumerate(basis):
        if bcol >= n_struct and extra[bcol - n_struct] == "art":
            enter = next((j for j in range(n_total)
                          if not (j >= n_struct and extra[j - n_struct] == "art")
                          and abs(tableau[i][j]) > 1e-10), None)
            if enter is not None:
                pivot(i, enter)

    cost2 = [0.0] * n_total
    for k in range(n_u):
        cost2[n_w + k] = 0.5
    for art in arts:
        cost2[n_struct + art] = 1e6
    run_phase(cost2)

    weights = [0.0] * n_w
    for i, bcol in enumerate(basis):
        if bcol < n_w:
            weights[bcol] = max(0.0, tableau[i][-1])
    total = sum(weights)
    return [w / total for w in weights]


def chi_square(pmf, observed):
    """Pearson chi-square, pooling bins with expected < 1 into a tail bin."""
    N = sum(observed)
    exp = [N * pmf[k] for k in range(K)]
    # accumulate bins with expected>=1 individually; pool the rest
    num = 0.0
    pool_o = 0.0
    pool_e = 0.0
    used = 0
    for k in range(K):
        if exp[k] >= 1:
            num += (observed[k] - exp[k]) ** 2 / exp[k]
            used += 1
        else:
            pool_o += observed[k]
            pool_e += exp[k]
    if pool_e > 0:
        num += (pool_o - pool_e) ** 2 / pool_e
        used += 1
    return num, used


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--galapagos", type=Path, required=True)
    ap.add_argument("--csv", type=Path)
    ap.add_argument("--pboot", type=int, default=2000)
    ap.add_argument("--dboot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=202)
    args = ap.parse_args()
    s02 = parse(args.pacific, "pacific", True)
    s03 = parse(args.galapagos, "galapagos", False)

    # Clan PMFs.
    clan_counts = {c: [0] * K for c in CLANS}
    for clan, date, n in s02:
        if clan in clan_counts:
            clan_counts[clan][n - 1] += 1
    P = [counts_to_pmf(clan_counts[c]) for c in CLANS]

    # S03 counts and per-date counts.
    obs = [0] * K
    by_date = defaultdict(lambda: [0] * K)
    for clan, date, n in s03:
        obs[n - 1] += 1
        by_date[date][n - 1] += 1
    N = sum(obs)
    dates = list(by_date)

    # Fit mixture.
    w = em_fit(P, obs)
    pmf = mix_pmf(P, w)
    tv = tv_distance(pmf, obs)
    chi, used = chi_square(pmf, obs)
    print("Fitted clan mixture weights:")
    for c, wc in sorted(zip(CLANS, w), key=lambda x: -x[1]):
        print(f"  {c:5} {wc:.4f}")
    print(f"TV distance = {tv:.5f}; chi-square = {chi:.3f} (bins used {used}); N={N}")

    # Single best clan and pooled S02 GAL.
    single = min((tv_distance(P[i], obs), CLANS[i]) for i in range(len(CLANS)))
    pooled_counts = [sum(clan_counts[c][k] for c in CLANS) for k in range(K)]
    pooled_pmf = counts_to_pmf(pooled_counts)
    pooled_tv = tv_distance(pooled_pmf, obs)
    print(f"Best single clan: {single[1]} TV={single[0]:.5f}; pooled S02 GAL TV={pooled_tv:.5f}")
    tv_min = tv_distance(mix_pmf(P, tv_min_weights(P, obs)), obs)
    print(f"Direct TV minimum = {tv_min:.5f}")

    # Parametric bootstrap chi-square null.
    rng = random.Random(args.seed)
    cum = []
    acc = 0.0
    for p in pmf:
        acc += p
        cum.append(acc)
    ge = 0
    for _ in range(args.pboot):
        sim = [0] * K
        for _ in range(N):
            u = rng.random()
            # binary search cum
            lo, hi = 0, K - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if u <= cum[mid]:
                    hi = mid
                else:
                    lo = mid + 1
            sim[lo] += 1
        wsim = em_fit(P, sim)
        chis, _ = chi_square(mix_pmf(P, wsim), sim)
        ge += chis >= chi - 1e-9
    pval = (1 + ge) / (args.pboot + 1)
    print(f"Parametric bootstrap ({args.pboot}): chi-square p = {pval:.4f}")

    # Date bootstrap TV (refit).
    tvs = []
    for _ in range(args.dboot):
        rs = [0] * K
        for _ in dates:
            d = by_date[dates[rng.randrange(len(dates))]]
            for k in range(K):
                rs[k] += d[k]
        wr = em_fit(P, rs)
        tvs.append(tv_distance(mix_pmf(P, wr), rs))
    tvs.sort()
    lo = tvs[int(.025 * args.dboot)]
    hi = tvs[int(.975 * args.dboot)]
    print(f"Date bootstrap ({args.dboot}, refit): TV 95% CI [{lo:.5f}, {hi:.5f}]")

    # Frozen verdict.
    if tv <= 0.05 and pval >= 0.05:
        v = "clan mix sufficient"
    elif tv > 0.10 or pval < 0.01:
        v = "clan mix insufficient"
    else:
        v = "inconclusive"
    print(f"\nPRIMARY verdict: {v}")

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            wtr = csv.writer(f)
            wtr.writerow(["clan", "weight"])
            for c, wc in zip(CLANS, w):
                wtr.writerow([c, f"{wc:.6f}"])
            wtr.writerow(["TV", f"{tv:.6f}"])
            wtr.writerow(["chi_square", f"{chi:.4f}"])
            wtr.writerow(["p_value", f"{pval:.4f}"])
        print(f"wrote {args.csv}")


if __name__ == "__main__":
    main()
