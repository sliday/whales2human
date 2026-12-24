"""Independent recount for w01_previous_template.py.

Written separately: it does not import closing.py or w01_count_hazard.py.
It re-implements the W01 selection, the R2 rival, the template features,
fits with SciPy L-BFGS, and recomputes losses, gains, a year bootstrap,
omit-one-year, block removals, a placebo and the verdict for splits A and B.

python3 -I experiments/w01_previous_template_check.py S01/sperm-whale-dialogues.csv S02/pacific_coda_data.csv [placebo_draws]
"""
import csv
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize

DEV = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
       "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
       "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
       "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
       "sw090b": "2015-03-31"}


def pace_of(g):
    q = g[:8]
    if len(q) < 8 or min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    win = q[k + 1:k + 7] if q[k] >= 0.1 - 1e-10 else q[:6]
    p = float(np.median(win))
    return p if 0.030 <= p <= 0.060 else None


def s01(path):
    raw = list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
    for r in raw:
        r["n"] = int(r["nClicks"]); r["t"] = float(r["TsTo"])
        r["g"] = [float(r[f"ICI{i}"]) for i in range(1, r["n"])]
    rec_rows = defaultdict(list)
    for r in raw:
        rec_rows[r["REC"]].append(r)
    kept, seen = [], defaultdict(list)
    for r in raw:
        tag = r["REC"][:6]
        if tag not in DEV or r["n"] < 9:
            continue
        times = np.concatenate([[0.0], np.cumsum(r["g"])]) + r["t"]
        g = list(np.diff(times))
        day = DEV[tag]
        prior = seen[(day, len(g))]
        if any(t2 != tag and max(abs(a - b) for a, b in zip(g, g2)) < 0.002 for t2, g2 in prior):
            continue
        prior.append((tag, g))
        if pace_of(g) is None or max(g[:2]) > 0.23 + 1e-10:
            continue
        g = [round(x, 7) for x in g]
        p = pace_of(g)
        if p is None:
            continue
        earlier = sorted((o for o in rec_rows[r["REC"]] if o["t"] < r["t"] - 1e-9), key=lambda o: o["t"])
        pool = [(o["n"], o["g"]) for o in earlier]
        kept.append(dict(day=day, year=day[:4], loc="", g=g, pace=p, pool=pool))
    return kept


def s02(path):
    raw = list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
    gs = []
    for r in raw:
        g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
        while g and g[-1] == 0:
            g.pop()
        gs.append(g)
    out = []
    for i, r in enumerate(raw):
        g = gs[i]
        if len(g) < 8:
            continue
        p = pace_of(g)
        if p is None:
            continue
        pool, j = [], i - 1
        while j >= 0 and raw[j]["date"] == r["date"]:
            pool.insert(0, (len(gs[j]) + 1, gs[j])); j -= 1
        out.append(dict(day=r["date"], year=r["year"], loc=r["loc"], g=g, pace=p, pool=pool))
    return out


def feats(c, prev, model):
    g = c["g"]; n = len(g) + 1
    X, Y = [], []
    for j in range(9, n + 1):
        cur = g[j - 2]
        eb = sum(g[:j - 2])
        row = [float(j == 9), float(j == 10), float(j == 11), float(j == 12),
               float(13 <= j <= 15), float(j >= 16),
               np.log(c["pace"]), np.log(eb), np.log(g[j - 3]),
               np.log(np.mean(g[j - 5:j - 2])), np.log(eb + cur)]
        # the scorer's bins start at 10 (9 is the reference); drop the j==9 column
        row = row[1:]
        if model in ("W", "PW"):
            row.append(float(cur >= 0.1))
        if model in ("R3", "P3"):
            lc = np.log(cur)
            row += [lc, lc * (j - 9), lc * lc]
        if model == "P0":
            h = a0 = e0 = 0.0
            if prev is not None:
                h = 1.0; a0 = float(j <= prev[0] <= j + 2); e0 = float(prev[0] < j)
            row += [h, a0, e0]
        if model in ("P", "PW", "P3"):
            m = a = e = 0.0
            if prev is not None:
                npv, gp = prev
                a = float(j <= npv <= j + 2); e = float(npv < j)
                if npv >= 9:
                    k = min(j - 1, npv - 1)
                    d = [abs(np.log(g[i] / gp[i])) for i in range(k) if gp[i] > 0]
                    m = float(bool(d) and np.median(d) <= 0.20)
            row += [m, a * m, e * m]
        X.append(row); Y.append(float(n - j <= 2))
        if cur >= 0.1:
            break
    return X, Y


def mats(codas, model, key):
    X, Y, O = [], [], []
    for i, c in enumerate(codas):
        x, y = feats(c, c[key], model)
        X += x; Y += y; O += [i] * len(y)
    return np.array(X), np.array(Y), np.array(O)


def fit_predict(tr, te, model, key):
    X, Y, _ = mats(tr, model, key)
    mu = X.mean(0); sd = X.std(0); sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])

    def f(w):
        s = Z @ w
        nll = np.sum(np.logaddexp(0, s) - Y * s) + 0.5 * np.sum(w[1:] ** 2)
        gr = Z.T @ (1 / (1 + np.exp(-s)) - Y); gr[1:] += w[1:]
        return nll, gr
    w = minimize(f, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options=dict(maxiter=5000, gtol=1e-10, ftol=1e-15)).x
    Xt, Yt, Ot = mats(te, model, key)
    p = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Xt)), (Xt - mu) / sd]) @ w)))
    p = np.clip(p, 1e-12, 1 - 1e-12)
    loss = -(Yt * np.log2(p) + (1 - Yt) * np.log2(1 - p))
    return np.bincount(Ot, weights=loss, minlength=len(te))


def split(name, dom, pac, model, key):
    if name == "A":
        return fit_predict(dom, pac, model, key)
    out = np.zeros(len(pac))
    for yr in sorted({c["year"] for c in pac}):
        idx = [i for i, c in enumerate(pac) if c["year"] == yr]
        out[idx] = fit_predict([c for c in pac if c["year"] != yr], [pac[i] for i in idx], model, key)
    return out


def per_date(pac, v):
    d = defaultdict(list)
    for c, x in zip(pac, v):
        d[c["day"]].append(x)
    return {k: np.mean(x) for k, x in d.items()}


def main():
    dom, pac = s01(sys.argv[1]), s02(sys.argv[2])
    draws = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    for c in dom + pac:
        c["prev"] = c["pool"][-1] if c["pool"] else None
    print(f"recount: Dominica {len(dom)} eligible, {sum(c['prev'] is not None for c in dom)} with previous; "
          f"Pacific {len(pac)} eligible, {sum(c['prev'] is not None for c in pac)} with previous")
    gal13 = {c["day"] for c in pac if c["loc"] == "GAL" and c["year"] == "2013"}
    oga = {c["day"] for c in pac if c["loc"] == "JPN_Og" and c["year"] in ("2007", "2008")}
    oks, fails, gains = [], [], {}
    for name in ("A", "B"):
        r2 = per_date(pac, split(name, dom, pac, "R2", "prev"))
        pp = per_date(pac, split(name, dom, pac, "P", "prev"))
        days = sorted(r2)
        diff = np.array([r2[d] - pp[d] for d in days])
        gain = diff.mean(); base = np.mean([r2[d] for d in days])
        years = sorted({d[:4] for d in days})
        yidx = [[i for i, d in enumerate(days) if d[:4] == y] for y in years]
        rng = np.random.default_rng(7)
        boot = [diff[np.concatenate([yidx[k] for k in rng.integers(0, len(years), len(years))])].mean()
                for _ in range(9999)]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        omit = [np.delete(diff, yidx[k]).mean() for k in range(len(years))]
        blocks = [diff[[i for i, d in enumerate(days) if d not in s]].mean() for s in (gal13, oga)]
        ok = gain > 0 and lo > 0 and min(omit) > 0 and gain >= 0.01 * base and min(blocks) > 0
        oks.append(ok); fails.append(gain <= 0); gains[name] = gain
        print(f"{name}: R2 {base:.5f} P {np.mean([pp[d] for d in days]):.5f} gain {gain:+.5f} "
              f"year-boot {lo:+.5f}..{hi:+.5f} omit-year {min(omit):+.5f}..{max(omit):+.5f} "
              f"blocks GAL13 {blocks[0]:+.5f} OGA {blocks[1]:+.5f}")
    rng = np.random.default_rng(11)
    for name in ("A", "B"):
        pg = []
        for _ in range(draws):
            for c in dom + pac:
                c["plac"] = c["pool"][rng.integers(len(c["pool"]))] if c["pool"] else None
            r2 = per_date(pac, split(name, dom, pac, "R2", "plac"))
            pp = per_date(pac, split(name, dom, pac, "P", "plac"))
            pg.append(np.mean([r2[d] - pp[d] for d in r2]))
        pg = np.array(pg)
        print(f"placebo {name} ({draws} draws): mean {pg.mean():+.5f}, share >= observed {np.mean(pg >= gains[name]):.3f}")
    v = "PASS" if all(oks) else "FAIL" if any(fails) else "INCONCLUSIVE"
    print("recount verdict:", v)
    if "--extra" in sys.argv:
        extra(dom, pac)


def extra(dom, pac):
    """Post hoc, added after the blind review: secondaries and diagnostics."""
    print("\n-- extra (post hoc after review) --")
    for name, codas in (("Dominica", dom), ("Pacific", pac)):
        st = defaultdict(lambda: [0, 0])
        for c in codas:
            prev = c["prev"]
            g = c["g"]; n = len(g) + 1
            for j in range(9, n + 1):
                if prev is None:
                    k = "none"
                else:
                    npv, gp = prev
                    m = False
                    if npv >= 9:
                        d = [abs(np.log(g[i] / gp[i])) for i in range(min(j - 1, npv - 1)) if gp[i] > 0]
                        m = bool(d) and np.median(d) <= 0.20
                    k = ("unmatched" if not m else "match-ahead" if j <= npv <= j + 2
                         else "match-exceeded" if npv < j else "match-more")
                st[k][0] += 1; st[k][1] += int(n - j <= 2)
                if g[j - 2] >= 0.1:
                    break
        print(f"{name} states:", ", ".join(f"{k} {v[1]}/{v[0]}" for k, v in sorted(st.items())))
    for name in ("A", "B"):
        L = {m: per_date(pac, split(name, dom, pac, m, "prev")) for m in ("R2", "P", "P0", "W", "PW", "R3", "P3")}
        days = sorted(L["R2"])
        mean = {m: np.mean([L[m][d] for d in days]) for m in L}
        print(f"{name}: " + ", ".join(f"{m} {mean[m]:.5f}" for m in L))
        for b, a in (("R2", "P0"), ("R2", "W"), ("P", "PW"), ("R3", "P3")):
            print(f"  {b}-{a} {mean[b] - mean[a]:+.5f}")
        diff = {d: L["R2"][d] - L["P"][d] for d in days}
        won = sum(v > 1e-12 for v in diff.values()); lost = sum(v < -1e-12 for v in diff.values())
        c89 = sum(v for d, v in diff.items() if d.startswith("1989")) / len(days)
        rest = np.mean([v for d, v in diff.items() if not d.startswith("1989")])
        print(f"  R2-P won/lost {won}/{lost}; 1989 contribution {c89:+.5f}; gain without 1989 {rest:+.5f}")


if __name__ == "__main__":
    main()
