"""Does the previous coda say when a rapid coda ends, beyond counting?

Plan: experiments/w01-previous-template-plan.md (committed before any fit).
Reuses the W01 selection (closing.py, hash-checked) and the frozen T-1177
rival R2 (w01_count_hazard.py). Requires numpy. No downloads.

python3 -I experiments/w01_previous_template.py --dominica S01/sperm-whale-dialogues.csv --pacific S02/pacific_coda_data.csv
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
H = run_path(str(HERE / "w01_count_hazard.py"))
SEED = 20261222
MATCH = 0.20
N_PLACEBO = 200


# ---------- previous-coda linkage ----------

def raw_dominica(path):
    """All S01 rows: list of dict(rec, t, n, gaps); index = CSV data row order."""
    out = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            n = int(r["nClicks"])
            out.append(dict(rec=r["REC"], t=float(r["TsTo"]), n=n,
                            gaps=[float(r[f"ICI{i}"]) for i in range(1, n)],
                            tag=r["REC"][:6]))
    return out


def raw_pacific(path):
    out = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            out.append(dict(date=r["date"], n=len(g) + 1, gaps=g))
    return out


def link_dominica(codas, path):
    """Attach prev (immediately earlier coda in REC) and pool (all earlier)."""
    raw = raw_dominica(path)
    # closing.py numbers only rows with a development tag and >= 9 clicks, from 2
    num, k = {}, 2
    for i, r in enumerate(raw):
        if r["tag"] in H["W01"]["DATES"] and r["n"] >= 9:
            num[k] = i
            k += 1
    byrec = defaultdict(list)
    for i, r in enumerate(raw):
        byrec[r["rec"]].append(i)
    for c in codas:
        i = num[c["row"]]
        me = raw[i]
        earlier = [j for j in byrec[me["rec"]] if raw[j]["t"] < me["t"] - 1e-9]
        earlier.sort(key=lambda j: raw[j]["t"])
        c["pool"] = [(raw[j]["n"], raw[j]["gaps"]) for j in earlier]
        c["prev"] = c["pool"][-1] if c["pool"] else None
        c["group"] = me["rec"]


def link_pacific(codas, path):
    raw = raw_pacific(path)
    for c in codas:
        i = c["row"] - 2
        pool = []
        j = i - 1
        while j >= 0 and raw[j]["date"] == raw[i]["date"]:
            pool.append((raw[j]["n"], raw[j]["gaps"]))
            j -= 1
        pool.reverse()
        c["pool"] = pool
        c["prev"] = pool[-1] if pool else None
        c["group"] = c["day"]


# ---------- features ----------

def template(prev, gaps, j):
    """(has_prev, match, ahead, exceeded) for opportunity at click j."""
    if prev is None:
        return 0.0, 0.0, 0.0, 0.0
    n_prev, gp = prev
    ahead = 1.0 if j <= n_prev <= j + 2 else 0.0
    exceeded = 1.0 if n_prev < j else 0.0
    match = 0.0
    if n_prev >= 9:
        m = min(j - 1, n_prev - 1)
        d = sorted(abs(math.log(gaps[i] / gp[i])) for i in range(m) if gp[i] > 0)
        if d:
            med = d[len(d) // 2] if len(d) % 2 else (d[len(d) // 2 - 1] + d[len(d) // 2]) / 2
            match = 1.0 if med <= MATCH else 0.0
    return 1.0, match, ahead, exceeded


def rows(coda, model, prev_key="prev"):
    out = []
    prev = coda[prev_key]
    for j, f, y in H["opportunities"](coda):
        x =H["design"](f, "W" if model in ("W", "PW") else "R2")
        has, match, ahead, exc = template(prev, coda["gaps"], j)
        if model in ("R3", "P3"):
            x += [f["cur"], f["cur"] * (j - 9), f["cur"] ** 2]
        if model in ("P", "PW", "P3"):
            x += [match, ahead * match, exc * match]
        if model == "P0":
            x += [has, ahead, exc]
        out.append((x, y))
    return out


def matrix(codas, model, prev_key="prev"):
    X, y, own = [], [], []
    for ci, c in enumerate(codas):
        for x, yy in rows(c, model, prev_key):
            X.append(x); y.append(yy); own.append(ci)
    return np.array(X, float), np.array(y, float), np.array(own)


def coda_loss(train, test, model, prev_key="prev"):
    X, y, _ = matrix(train, model, prev_key)
    params = H["fit"](X, y)
    Xt, yt, own = matrix(test, model, prev_key)
    p = np.clip(H["predict"](params, Xt), 1e-12, 1 - 1e-12)
    ll = -(yt * np.log2(p) + (1 - yt) * np.log2(1 - p))
    out = np.zeros(len(test))
    np.add.at(out, own, ll)
    return out


# ---------- scoring ----------

def date_means(codas, v):
    d = defaultdict(list)
    for c, x in zip(codas, v):
        d[c["day"]].append(x)
    return {k: float(np.mean(x)) for k, x in sorted(d.items())}


def gain_stats(codas, base, alt):
    db, da = date_means(codas, base), date_means(codas, alt)
    days = sorted(db)
    diff = {d: db[d] - da[d] for d in days}
    gain = float(np.mean(list(diff.values())))
    years = sorted({d[:4] for d in days})
    byyear = {yr: [diff[d] for d in days if d[:4] == yr] for yr in years}
    rng = np.random.default_rng(SEED)
    boot = []
    for _ in range(9999):
        pick = rng.integers(0, len(years), len(years))
        vals = [v for k in pick for v in byyear[years[k]]]
        boot.append(np.mean(vals))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    omit = [float(np.mean([v for y2 in years if y2 != yr for v in byyear[y2]])) for yr in years]
    won = sum(v > 1e-12 for v in diff.values()); lost = sum(v < -1e-12 for v in diff.values())
    base_mean = float(np.mean(list(db.values())))
    return dict(gain=gain, lo=lo, hi=hi, omit=(min(omit), max(omit)), won=won, lost=lost,
                n_days=len(days), base=base_mean, alt=float(np.mean(list(da.values()))), diff=diff)


def block_gain(diff, drop):
    keep = [v for d, v in diff.items() if d not in drop]
    return float(np.mean(keep))


def split_losses(split, dom, pac, models, prev_key="prev"):
    if split == "A":
        return {m: coda_loss(dom, pac, m, prev_key) for m in models}
    out = {m: np.zeros(len(pac)) for m in models}
    for yr in sorted({c["year"] for c in pac}):
        tr = [c for c in pac if c["year"] != yr]
        idx = [i for i, c in enumerate(pac) if c["year"] == yr]
        te = [pac[i] for i in idx]
        for m in models:
            out[m][idx] = coda_loss(tr, te, m, prev_key)
    return out


def describe(name, codas):
    n_prev = sum(c["prev"] is not None for c in codas)
    cat = defaultdict(lambda: [0, 0])
    for c in codas:
        for j, f, y in H["opportunities"](c):
            has, match, ahead, exc = template(c["prev"], c["gaps"], j)
            k = ("none" if not has else "unmatched" if not match else
                 "match-ahead" if ahead else "match-exceeded" if exc else "match-more")
            cat[k][0] += 1; cat[k][1] += int(y)
    print(f"  {name}: {len(codas)} codas, {n_prev} with a previous coda; opportunities by template state "
          + ", ".join(f"{k} {v[1]}/{v[0]} end<=2" for k, v in sorted(cat.items())))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--placebo", type=int, default=N_PLACEBO)
    a = ap.parse_args()
    dom = H["load"]("dominica", a.dominica)
    pac = H["load"]("pacific", a.pacific)
    link_dominica(dom, a.dominica)
    link_pacific(pac, a.pacific)
    print(f"Eligible codas: Dominica {len(dom)} on {len({c['day'] for c in dom})} dates; "
          f"Pacific {len(pac)} on {len({c['day'] for c in pac})} dates, {len({c['year'] for c in pac})} years")
    describe("Dominica (training for A)", dom)
    describe("Pacific", pac)

    gal13 = {c["day"] for c in pac if c["loc"] == "GAL" and c["year"] == "2013"}
    oga = {c["day"] for c in pac if c["loc"] == "JPN_Og" and c["year"] in ("2007", "2008")}
    models = ("R2", "P", "P0", "W", "PW", "R3", "P3")
    verdict_ok, verdict_fail = [], []
    results = {}
    for split, title in (("A", "A. Train S01 development -> test S02"),
                         ("B", "B. S02 leave-one-year-out")):
        L = split_losses(split, dom, pac, models)
        s = gain_stats(pac, L["R2"], L["P"])
        results[split] = (L, s)
        means = {m: float(np.mean(list(date_means(pac, L[m]).values()))) for m in models}
        print(f"\n== {title}: {s['n_days']} dates")
        print("  loss (bits per coda, dates equal): " + ", ".join(f"{m} {means[m]:.5f}" for m in models))
        print(f"  PRIMARY gain R2-P {s['gain']:+.5f} ({100*s['gain']/s['base']:+.2f}% of R2); "
              f"95% year bootstrap {s['lo']:+.5f} to {s['hi']:+.5f}; omit one year {s['omit'][0]:+.5f} to {s['omit'][1]:+.5f}; "
              f"dates won/lost {s['won']}/{s['lost']}")
        bg = {"Galapagos 2013": block_gain(s["diff"], gal13), "Ogasawara 2007-2008": block_gain(s["diff"], oga)}
        for k, v in bg.items():
            print(f"  without {k}: gain {v:+.5f}")
        for lab, b, alt in (("R2-P0 (no rhythm gate)", "R2", "P0"), ("R2-W (W01 trigger)", "R2", "W"),
                            ("P-PW (trigger added to P)", "P", "PW"), ("R3-P3 (richer counter)", "R3", "P3")):
            t = gain_stats(pac, L[b], L[alt])
            print(f"  secondary {lab}: {t['gain']:+.5f}, year bootstrap {t['lo']:+.5f} to {t['hi']:+.5f}, won/lost {t['won']}/{t['lost']}")
        ok = (s["gain"] > 0 and s["lo"] > 0 and s["omit"][0] > 0 and s["gain"] >= 0.01 * s["base"]
              and all(v > 0 for v in bg.values()))
        verdict_ok.append(ok); verdict_fail.append(s["gain"] <= 0)

    # placebo: random earlier coda of the same recording, refit each draw
    if a.placebo:
        rng = np.random.default_rng(SEED + 1)
        pg = {"A": [], "B": []}
        for _ in range(a.placebo):
            for c in dom + pac:
                c["placebo"] = c["pool"][rng.integers(len(c["pool"]))] if c["pool"] else None
            for split in ("A", "B"):
                L = split_losses(split, dom, pac, ("R2", "P"), "placebo")
                b = date_means(pac, L["R2"]); p = date_means(pac, L["P"])
                pg[split].append(float(np.mean([b[d] - p[d] for d in b])))
        print(f"\n== Placebo: previous coda replaced by a random earlier coda of the same recording ({a.placebo} draws, refit)")
        for split in ("A", "B"):
            obs = results[split][1]["gain"]
            arr = np.array(pg[split])
            print(f"  {split}: observed {obs:+.5f}; placebo mean {arr.mean():+.5f}, 95th pct {np.percentile(arr, 95):+.5f}; "
                  f"share of draws >= observed {np.mean(arr >= obs):.3f}")

    if all(verdict_ok):
        v = "PASS: the previous coda adds held-out information beyond the counting + elapsed + tempo rival in both splits"
    elif any(verdict_fail):
        v = "FAIL: the previous coda does not beat the counting + elapsed + tempo rival in at least one split"
    else:
        v = "INCONCLUSIVE: positive gain without every planned safeguard"
    print("\nVERDICT:", v)


if __name__ == "__main__":
    main()
