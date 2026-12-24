"""T-1268: does the pause before a marked coda predict a change of local role
where both outcomes occur? Follows experiments/shared-pause-plan.md.

Standard library only. Usage:
    python3 -I experiments/shared_pause.py INPUTS [--perms N] [--details]
INPUTS holds S19A/dswp-2014-2016-retagged-maor-2025.csv (outside the repository).
"""
import argparse
import csv
import math
import random
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
S19A = ("S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
DEPLOY = HERE / "galapagos-ocean" / "extensions" / "dominica" / "deployments.csv"
# W02 release flags (s), as in surface_chorus.py; usable record ends 30 s earlier.
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
         "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470,
         "sw119b": 31620}
GAP, TIE, RIDGE, SEED, MIN_GAIN = 10.0, 0.010, 0.001, 20261222, 0.005
NAMES = ["focal_prev", "ln_clicks_prev", "ln_dur_prev", "same2", "same3", "ln1p_prev_pause"]


def verified(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise SystemExit(f"checksum mismatch: {path.name}")
    return data


def load(root):
    """Targets as dicts; also exclusion tallies."""
    dates = {r["tag"]: r["date"] for r in csv.DictReader(DEPLOY.open(encoding="utf-8"))}
    rows = list(csv.DictReader(verified(root / S19A[0], S19A[1]).decode("utf-8-sig").splitlines()))
    tally = {"rows": len(rows), "no role or focal": 0, "bad duration or count": 0,
             "after release": 0, "kept": 0, "tie rows": 0}
    seqs = {}
    for n, r in enumerate(rows, start=2):  # file line; header is line 1
        tag = r["Tag"]
        if not r["Whale"].strip() or r["Focal"] not in ("1.0", "0.0"):
            tally["no role or focal"] += 1
            continue
        try:
            dur, clicks = float(r["Duration"]), int(float(r["nClicks"]))
        except ValueError:
            dur, clicks = 0.0, 0
        if not dur > 0 or clicks < 2:
            tally["bad duration or count"] += 1
            continue
        start = float(r["TsTo"])
        if tag in FLAGS and start >= FLAGS[tag] - 30:
            tally["after release"] += 1
            continue
        tally["kept"] += 1
        seqs.setdefault((tag, r["REC"]), []).append(
            {"tag": tag, "date": dates[tag], "line": n, "start": start, "end": start + dur,
             "dur": dur, "clicks": clicks, "focal": r["Focal"] == "1.0", "role": r["Whale"].strip()})
    targets = []
    for key in sorted(seqs):
        seq = sorted(seqs[key], key=lambda c: (c["start"], c["line"]))
        bad = [False] * len(seq)
        for i in range(1, len(seq)):
            if seq[i]["start"] - seq[i - 1]["start"] <= TIE:
                bad[i] = bad[i - 1] = True
        tally["tie rows"] += sum(bad)
        run = []  # current unbroken series
        for i, c in enumerate(seq):
            if bad[i]:
                run = []
                continue
            if run and c["start"] - run[-1]["start"] > GAP:
                run = []
            run.append(c)
            if len(run) >= 4:
                a3, a2, a1, t = run[-4:]
                pauses = (a2["start"] - a3["end"], a1["start"] - a2["end"], t["start"] - a1["end"])
                if min(pauses) >= 0:
                    # Post hoc field (not in the plan): the last caller's own previous
                    # pause, from its latest earlier coda in this series, if any.
                    own = next((a1["start"] - c2["end"] for c2 in reversed(run[:-2])
                                if c2["role"] == a1["role"]), None)
                    targets.append({
                        "own": own,
                        "tag": t["tag"], "date": t["date"], "line": t["line"], "rec": key[1],
                        "y": int(t["role"] != a1["role"]), "p": pauses[2],
                        "x": [float(a1["focal"]), math.log(a1["clicks"]), math.log(a1["dur"]),
                              float(a1["role"] == a2["role"]),
                              float(a1["role"] == a2["role"] == a3["role"]),
                              math.log1p(pauses[1])]})
    tally["targets"] = len(targets)
    return targets, tally


def quantile(vals, q):
    v = sorted(vals)
    pos = q * (len(v) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[piv] = m[piv], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            if f:
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (m[r][n] - sum(m[r][k] * x[k] for k in range(r + 1, n))) / m[r][r]
    return x


def design(t, with_p, p=None):
    return t["x"] + ([math.log1p(t["p"] if p is None else p)] if with_p else [])


def fit(train, with_p, pvals=None, start=None):
    """Weighted ridge logistic regression; returns (beta, mean, sd) on raw features."""
    raw = [design(t, with_p, None if pvals is None else pvals[i]) for i, t in enumerate(train)]
    k = len(raw[0])
    mu = [sum(r[j] for r in raw) / len(raw) for j in range(k)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in raw) / len(raw)) or 1.0 for j in range(k)]
    xs = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(k)] for r in raw]
    per = {}
    for t in train:
        per[t["date"]] = per.get(t["date"], 0) + 1
    w = [1.0 / per[t["date"]] for t in train]
    y = [t["y"] for t in train]
    beta = list(start) if start else [0.0] * (k + 1)
    for _ in range(50):
        g = [0.0] * (k + 1)
        h = [[0.0] * (k + 1) for _ in range(k + 1)]
        for xi, yi, wi in zip(xs, y, w):
            z = sum(b * v for b, v in zip(beta, xi))
            pr = 1 / (1 + math.exp(-z)) if z > -700 else 0.0
            r, s = wi * (pr - yi), wi * pr * (1 - pr)
            for a in range(k + 1):
                g[a] += r * xi[a]
                sa = s * xi[a]
                ha = h[a]
                for b in range(a, k + 1):
                    ha[b] += sa * xi[b]
        for a in range(1, k + 1):
            g[a] += 2 * RIDGE * beta[a]
            h[a][a] += 2 * RIDGE
        for a in range(k + 1):
            for b in range(a):
                h[a][b] = h[b][a]
        step = solve(h, g)
        beta = [b - s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta, mu, sd


def predict(model, t, with_p, p=None):
    beta, mu, sd = model
    raw = design(t, with_p, p)
    z = beta[0] + sum(b * (v - m) / s for b, v, m, s in zip(beta[1:], raw, mu, sd))
    return 1 / (1 + math.exp(-z)) if z > -700 else 0.0


def scorable(test):
    n1 = sum(t["y"] for t in test)
    return len(test) >= 10 and n1 >= 3 and len(test) - n1 >= 3


def folds(targets, lo_q, support):
    """Per held-out date: (date, train, test) restricted to common support if asked."""
    out = []
    for date in sorted({t["date"] for t in targets}):
        train = [t for t in targets if t["date"] != date]
        test = [t for t in targets if t["date"] == date]
        lim = None
        if support:
            p0 = [t["p"] for t in train if t["y"] == 0]
            p1 = [t["p"] for t in train if t["y"] == 1]
            lo = max(quantile(p0, lo_q), quantile(p1, lo_q))
            hi = min(quantile(p0, 1 - lo_q), quantile(p1, 1 - lo_q))
            lim = (lo, hi)
            train = [t for t in train if lo <= t["p"] <= hi]
            test = [t for t in test if lo <= t["p"] <= hi]
        out.append((date, train, test, lim))
    return out


def brier(model, test, with_p, pvals=None):
    return sum((t["y"] - predict(model, t, with_p, None if pvals is None else pvals[i])) ** 2
               for i, t in enumerate(test)) / len(test)


def lodo(fl):
    """{date: (n, n_switch, B0, B1, pause coef or None, m1 model)} for scored dates."""
    res = {}
    for date, train, test, lim in fl:
        if not scorable(test):
            res[date] = (len(test), sum(t["y"] for t in test), None, None, None, None, lim)
            continue
        m0, m1 = fit(train, False), fit(train, True)
        res[date] = (len(test), sum(t["y"] for t in test), brier(m0, test, False),
                     brier(m1, test, True), m1[0][-1], (m0, m1), lim)
    return res


def gain(res, drop=None):
    s = [r[2] - r[3] for d, r in res.items() if r[2] is not None and d != drop]
    return sum(s) / len(s) if s else float("nan")


def show(label, res):
    print(f"\n{label}")
    print("date        n  switch  limits (s)        Brier M0   Brier M1   gain       pause coef")
    for d, (n, n1, b0, b1, c, _, lim) in res.items():
        lims = f"{lim[0]:6.3f}-{lim[1]:6.3f}" if lim else "      all     "
        if b0 is None:
            print(f"{d}  {n:4d}  {n1:4d}   {lims}   not scored")
        else:
            print(f"{d}  {n:4d}  {n1:4d}   {lims}   {b0:.6f}   {b1:.6f}   {b0 - b1:+.6f}  {c:+.4f}")
    sc = [r for r in res.values() if r[2] is not None]
    wins = sum(r[2] > r[3] for r in sc)
    print(f"scored dates {len(sc)}; G = {gain(res):+.6f}; M1 better on {wins}/{len(sc)}; "
          f"pause coef > 0 in {sum(r[4] > 0 for r in sc)}/{len(sc)}")
    return sc, wins


def one_perm(args):
    fl, res, seed = args
    rng = random.Random(seed)
    diffs = []
    for date, train, test, lim in fl:
        r = res[date]
        if r[2] is None:
            continue

        def shuffled(group):
            vals = [t["p"] for t in group]
            for d in sorted({t["date"] for t in group}):   # a bare set deals differently at every start
                for s2 in (0.0, 1.0):
                    idx = [i for i, t in enumerate(group) if t["date"] == d and t["x"][3] == s2]
                    pv = [vals[i] for i in idx]
                    rng.shuffle(pv)
                    for i, v in zip(idx, pv):
                        vals[i] = v
            return vals
        ptr, pte = shuffled(train), shuffled(test)
        m1 = fit(train, True, ptr)                          # from zero: from the real fit Newton's step can run away
        diffs.append(r[2] - brier(m1, test, True, pte))
    return sum(diffs) / len(diffs)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path)
    ap.add_argument("--perms", type=int, default=1000)
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(HERE.parent):
        ap.error("keep inputs outside the repository")
    targets, tally = load(root)
    print("rows and exclusions:", tally)
    by = {}
    for t in targets:
        d = by.setdefault(t["date"], {})
        d.setdefault(t["tag"], [0, 0])
        d[t["tag"]][0] += 1
        d[t["tag"]][1] += t["y"]
    print("targets (switches) by date and tag:")
    for d in sorted(by):
        print(f"  {d}: " + ", ".join(f"{g} {n} ({s})" for g, (n, s) in sorted(by[d].items())))

    full = lodo(folds(targets, .10, False))
    show("ALL TARGETS (not deciding): leave one date out, M1 = M0 + ln(1 + pause)", full)
    G_full = gain(full)
    # Share of the full-range gain carried by targets outside the common support.
    cs_fl = folds(targets, .10, True)
    outside = []
    for (date, _, _, lim), (_, r) in zip(cs_fl, full.items()):
        if r[2] is None:
            continue
        m0, m1 = r[5]
        test = [t for t in targets if t["date"] == date]
        e = sum(((t["y"] - predict(m0, t, False)) ** 2 - (t["y"] - predict(m1, t, True)) ** 2)
                for t in test if not lim[0] <= t["p"] <= lim[1])
        outside.append(e / len(test))
    print(f"share of the all-target gain carried by targets outside the common support: "
          f"{sum(outside) / len(outside):+.6f} of {G_full:+.6f}")

    prim = lodo(cs_fl)
    sc, wins = show("PRIMARY: common support (10th-90th percentiles of both outcomes, training only)", prim)
    G = gain(prim)
    drops = {d: gain(prim, d) for d, r in prim.items() if r[2] is not None}
    print("G without each scored date: " + ", ".join(f"{d} {g:+.6f}" for d, g in drops.items()))

    hits, null = 0, []
    if args.perms:
        work = [(cs_fl, prim, SEED + i) for i in range(args.perms)]
        with ProcessPoolExecutor() as ex:
            null = list(ex.map(one_perm, work, chunksize=10))
        hits = sum(g >= G for g in null)
        null.sort()
        print(f"\nPERMUTATION NULL: {args.perms} permutations within date and same-role stratum, "
              f"seed {SEED}; p = {hits}/{args.perms} = {hits / args.perms:.3f}; "
              f"null median {null[len(null) // 2]:+.6f}, 95th pct {null[int(.95 * len(null)) - 1]:+.6f}")

    print("\nSENSITIVITY (not deciding)")
    no061 = [t for t in targets if t["date"] != "2015-03-02"]
    show("without 2015-03-02", lodo(folds(no061, .10, True)))
    show("common support from 5th-95th percentiles", lodo(folds(targets, .05, True)))
    best = {}
    for d, tags in by.items():
        best[d] = max(tags, key=lambda g: (tags[g][0], g))
    one = [t for t in targets if t["tag"] == best[t["date"]]]
    show("one tag per date (most targets): " + ", ".join(sorted(best.values())), lodo(folds(one, .10, True)))

    checks = {
        "G >= 0.005": G >= MIN_GAIN,
        "M1 better on >= 2/3 of scored dates": 3 * wins >= 2 * len(sc),
        "permutation p <= 0.05": bool(args.perms) and hits / args.perms <= .05,
        "G > 0 without any single date": all(g > 0 for g in drops.values()),
    }
    print("\nDECISION RULE")
    for k, v in checks.items():
        print(f"  [{'x' if v else ' '}] {k}")
    if len(sc) < 6:
        verdict = "INCONCLUSIVE: fewer than 6 scored dates"
    elif all(checks.values()):
        verdict = "SUPPORTED (exploratory): the pause predicts the next role where both outcomes occur"
    else:
        verdict = "FAILED: no reliable pause gain inside the range both outcomes share"
    print("VERDICT:", verdict)

    if args.details:
        print("\nDETAILS: date tag S19A_line REC y pause_s " + " ".join(NAMES))
        for t in targets:
            print(t["date"], t["tag"], t["line"], t["rec"], t["y"], f"{t['p']:.4f}",
                  " ".join(f"{v:.4f}" for v in t["x"]))


if __name__ == "__main__":
    main()
