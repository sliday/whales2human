"""Slot 91: pairwise catalogue overlap vs acoustic similarity between Dominica units.
usage: python calc.py DATA_FOLDER"""
import csv, json, math, os, random, re, sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
import numpy as np
from scipy.stats import rankdata

SEED, NPERM = 91091, 9999


def parse_date(s):
    s = s.strip()
    m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
    if m:
        return date(int(m[3]), int(m[2]), int(m[1]))
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    return date(int(m[1]), int(m[2]), int(m[3]))


def load(path):
    rows, seen, dup = [], set(), 0
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        unit, typ = r["Unit"].strip(), r["CodaType"].strip()
        if r["Clan"].strip() != "EC1" or not re.fullmatch(r"[A-Za-z]", unit):
            continue
        if float(r["nClicks"]) != 5 or not typ or "NOISE" in typ.upper():
            continue
        ici = [float(r[f"ICI{k}"]) for k in range(1, 5)]
        if not all(math.isfinite(x) and x > 0 for x in ici):
            continue
        if r["codaNUM2018"] in seen:
            dup += 1
            continue
        seen.add(r["codaNUM2018"])
        rows.append((parse_date(r["Date"]), unit, typ, ici))
    return rows, dup


def scale(ici):
    x = np.log(np.array(ici))
    q25, med, q75 = np.percentile(x, [25, 50, 75], axis=0)
    s = q75 - q25
    sd = x.std(axis=0)
    s = np.where(s == 0, sd, s)
    if (s == 0).any():
        sys.exit("not estimable")
    return (x - med) / s


def pearson_ranks(a, b):
    ra, rb = rankdata(a), rankdata(b)
    ra, rb = ra - ra.mean(), rb - rb.mean()
    d = math.sqrt((ra @ ra) * (rb @ rb))
    return float(ra @ rb / d) if d else float("nan")


def pair_scores(unit, typ, z, nu, nt, pairs):
    """unit, typ: integer codes per row. Returns Jaccard and similarity per pair."""
    has = np.zeros((nu, nt), bool)
    has[unit, typ] = True
    med = np.array([np.median(z[unit == u], axis=0) for u in range(nu)])
    i, j = pairs
    inter = (has[i] & has[j]).sum(1)
    union = (has[i] | has[j]).sum(1)
    return inter / union, -np.sqrt(((med[i] - med[j]) ** 2).sum(1))


def main():
    rows, dup = load(os.path.join(sys.argv[1], "S01", "DominicaCodas.csv"))
    dates = [r[0] for r in rows]
    units = sorted({r[1] for r in rows})
    types = sorted({r[2] for r in rows})
    U = np.array([units.index(r[1]) for r in rows])
    T = np.array([types.index(r[2]) for r in rows])
    z = scale([r[3] for r in rows])
    prs = list(combinations(range(len(units)), 2))
    I, J = np.array(prs).T
    by_date = defaultdict(list)
    for k, d in enumerate(dates):
        by_date[d].append(k)
    mix = [d for d in sorted(by_date) if len({U[k] for k in by_date[d]}) > 1]
    counts = dict(
        eligible_rows=len(rows), duplicates_removed=dup, units=len(units),
        min_rows_per_unit=min(Counter(U.tolist()).values()), dates=len(by_date),
        mixable_dates=len(mix), fixed_dates=len(by_date) - len(mix),
        mixable_dates_two_units=sum(len({U[k] for k in by_date[d]}) == 2 for d in mix),
        mixable_dates_three_units=sum(len({U[k] for k in by_date[d]}) == 3 for d in mix),
        rows_on_mixable_dates=sum(len(by_date[d]) for d in mix),
        units_on_mixable_dates=len({U[k] for d in mix for k in by_date[d]}),
        unit_pairs=len(prs), coda_types=len(types))
    print("rows per unit", {units[u]: n for u, n in sorted(Counter(U.tolist()).items())})
    print("mixable dates", {str(d): dict(Counter(units[U[k]] for k in by_date[d])) for d in mix})

    jac, sim = pair_scores(U, T, z, len(units), len(types), (I, J))
    rho = pearson_ranks(jac, sim)
    for (a, b), x, y in zip(prs, jac, sim):
        print(f"pair {units[a]}-{units[b]} jaccard {x:.6f} similarity {y:.6f}")

    loo, loo_rescaled = {}, {}
    for u in range(len(units)):
        keep = (I != u) & (J != u)
        loo[units[u]] = pearson_ranks(jac[keep], sim[keep])
        m = U != u
        code = {v: n for n, v in enumerate(sorted(set(U[m].tolist())))}
        U2 = np.array([code[v] for v in U[m].tolist()])
        z2 = scale([r[3] for r, k in zip(rows, m) if k])
        p2 = np.array(list(combinations(range(len(code)), 2))).T
        a, b = pair_scores(U2, T[m], z2, len(code), len(types), p2)
        loo_rescaled[units[u]] = pearson_ranks(a, b)

    rng = random.Random(SEED)
    null, redraws = np.empty(NPERM), 0
    groups = [(np.array(by_date[d]), [int(U[k]) for k in by_date[d]]) for d in mix]
    for p in range(NPERM):
        V = U.copy()
        for idx, lab in groups:
            while True:
                new = lab[:]
                rng.shuffle(new)
                if new != lab:
                    break
                redraws += 1
            V[idx] = new
        a, b = pair_scores(V, T, z, len(units), len(types), (I, J))
        null[p] = pearson_ranks(a, b)
    if np.isnan(null).any():
        sys.exit("undefined null rho")
    ge = int((null >= rho - 1e-12).sum())
    pval = (1 + ge) / (NPERM + 1)
    counts.update(permutations=NPERM, null_ge_observed=ge, redraws=redraws,
                  unit_deletions_not_positive=sum(v <= 0 for v in loo.values()))
    scores = dict(rho=rho, p_one_sided=pval, null_mean=float(null.mean()),
                  null_sd=float(null.std(ddof=1)), null_min=float(null.min()),
                  null_q05=float(np.quantile(null, .05)), null_median=float(np.median(null)),
                  null_q95=float(np.quantile(null, .95)), null_max=float(null.max()),
                  min_leave_one_unit_out_rho=min(loo.values()),
                  **{f"rho_without_{u}": v for u, v in loo.items()},
                  **{f"rho_without_{u}_rescaled_control": v for u, v in loo_rescaled.items()})
    fails = []
    if rho <= 0: fails.append("rho nonpositive")
    if pval >= .05: fails.append("permutation p at least .05")
    if min(loo.values()) <= 0: fails.append("a unit deletion reverses the sign")
    if len(units) < 8 or len(prs) < 28 or len(mix) < 8:
        verdict = "inconclusive"
    elif fails:
        verdict = "fails"
    else:
        verdict = "does not fail"
    print(json.dumps(dict(counts=counts, scores=scores, verdict=verdict, fails=fails), indent=1))


main()
