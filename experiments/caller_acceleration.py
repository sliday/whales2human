"""T-NEW caller acceleration: does a caller speeding up its own codas
predict that another role starts within 10 s?

Plan: experiments/caller-acceleration-plan.md (frozen before scoring).
Standard library only. Usage from the repository root:

    python3 -I experiments/caller_acceleration.py D [--details] [--shuffles N]

D holds S01/sperm-whale-dialogues.csv and S19A/roles.csv (the S19A CSV
under any name given with --s19a). Inputs are checked by SHA-256.
"""
import argparse
import csv
import hashlib
import math
import os
import random
import sys

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
TRANSFER = ["sw103a"]
WINDOW = 10.0
LAM = 1.0
SEED = 20261220
FAST = math.log(1.25)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(path, tags):
    """Return {tag: {rec: [coda dicts sorted by start]}} and row numbers."""
    out = {t: {} for t in tags}
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        for i, r in enumerate(rd, start=2):  # header is line 1
            rec = r["REC"]
            tag = r.get("Tag") or rec[:6]
            if tag not in out:
                continue
            try:
                s = float(r["TsTo"])
                n = int(float(r["nClicks"]))
                role = r["Whale"].strip()
            except (ValueError, KeyError):
                continue
            icis = []
            for k in range(1, n):
                v = r.get("ICI%d" % k, "")
                try:
                    icis.append(float(v))
                except ValueError:
                    icis.append(0.0)
            dur = sum(icis)
            out[tag].setdefault(rec, []).append(
                dict(s=s, e=s + dur, dur=dur, n=n, role=role, row=i))
    for t in out:
        for rec in out[t]:
            out[t][rec].sort(key=lambda c: (c["s"], c["row"]))
    return out


def cases_for(tag, recs, window=WINDOW):
    cases, skip = [], {}

    def no(k):
        skip[k] = skip.get(k, 0) + 1

    for rec, cs in sorted(recs.items()):
        for j in range(3, len(cs)):
            run = cs[j - 3:j + 1]
            a = run[0]["role"]
            if any(c["role"] != a for c in run):
                no("not four codas by one role")
                continue
            s1, e4 = run[0]["s"], run[3]["e"]
            if run[3]["s"] - s1 > 60:
                no("run longer than 60 s")
                continue
            if any(c["role"] != a and s1 <= c["s"] <= e4 for c in cs):
                no("other role started inside run")
                continue
            iv = [run[k + 1]["s"] - run[k]["s"] for k in range(3)]
            if any(not (0.3 <= x <= 30) for x in iv):
                no("interval outside 0.3-30 s")
                continue
            if not any(c["s"] > e4 + window for c in cs):
                no("window reaches end of annotated segment")
                continue
            others = [c["s"] for c in cs if c["role"] != a and c["s"] < s1]
            tb = min(300.0, e4 - max(others)) if others else 300.0
            n60 = sum(1 for x in others if x >= s1 - 60)
            y = int(any(c["role"] != a and e4 < c["s"] <= e4 + window
                        for c in cs))
            c4 = run[3]
            base = [math.log(iv[2]), math.log(tb), float(n60),
                    math.log(max(c4["dur"], 0.01)), float(min(c4["n"], 12))]
            cases.append(dict(tag=tag, rec=rec, rows=[c["row"] for c in run],
                              role=a, iv=iv, cue=math.log(iv[2]) - math.log(iv[0]),
                              lnI1=math.log(iv[0]), base=base, y=y))
    return cases, skip


# ---- logistic ridge, plain Python -------------------------------------

def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c] / piv
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def standardize(X):
    m = len(X[0])
    mu = [sum(r[j] for r in X) / len(X) for j in range(m)]
    sd = []
    for j in range(m):
        v = sum((r[j] - mu[j]) ** 2 for r in X) / len(X)
        sd.append(math.sqrt(v) if v > 1e-12 else 1.0)
    return mu, sd


def fit(X, y, lam=LAM):
    mu, sd = standardize(X)
    Z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(len(r))] for r in X]
    m = len(Z[0])
    w = [0.0] * m
    for _ in range(50):
        g = [0.0] * m
        H = [[0.0] * m for _ in range(m)]
        for z, t in zip(Z, y):
            eta = sum(a * b for a, b in zip(w, z))
            p = 1.0 / (1.0 + math.exp(-max(min(eta, 35), -35)))
            d = p - t
            q = p * (1 - p)
            for i in range(m):
                g[i] += d * z[i]
                qi = q * z[i]
                Hi = H[i]
                for k in range(i, m):
                    Hi[k] += qi * z[k]
        for i in range(m):
            for k in range(i):
                H[i][k] = H[k][i]
        for i in range(1, m):
            g[i] += lam * w[i]
            H[i][i] += lam
        step = solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(x) for x in step) < 1e-9:
            break
    return w, mu, sd


def predict(model, x):
    w, mu, sd = model
    eta = w[0] + sum(w[j + 1] * (x[j] - mu[j]) / sd[j] for j in range(len(x)))
    return 1.0 / (1.0 + math.exp(-max(min(eta, 35), -35)))


def logloss(model, X, y):
    tot = 0.0
    for x, t in zip(X, y):
        p = min(max(predict(model, x), 1e-12), 1 - 1e-12)
        tot -= t * math.log(p) + (1 - t) * math.log(1 - p)
    return tot / len(y)


def feats(cs, cue_key="cue", cues=None):
    B = [c["base"] for c in cs]
    if cue_key is None:
        return B
    vals = cues if cues is not None else [c[cue_key] for c in cs]
    return [b + [v] for b, v in zip(B, vals)]


def lodo(by, dates, cue_key="cue", cuemap=None):
    """Leave-one-date-out gains. Returns {date: (n, base_ll, test_ll)}."""
    res = {}
    for d in dates:
        tr = [c for k in dates if k != d for c in by[k]]
        te = by[d]
        if not te:
            continue
        ytr = [c["y"] for c in tr]
        yte = [c["y"] for c in te]
        mb = fit(feats(tr, None), ytr)
        trc = None if cuemap is None else [v for k in dates if k != d for v in cuemap[k]]
        tec = None if cuemap is None else cuemap[d]
        mt = fit(feats(tr, cue_key, trc), ytr)
        res[d] = (len(te), logloss(mb, feats(te, None), yte),
                  logloss(mt, feats(te, cue_key, tec), yte))
    return res


def eq_gain(res):
    g = [b - t for (_, b, t) in res.values()]
    return sum(g) / len(g)


def rates(cs):
    out = {"accelerating": [0, 0], "steady": [0, 0], "slowing": [0, 0]}
    for c in cs:
        k = ("accelerating" if c["cue"] < -FAST else
             "slowing" if c["cue"] > FAST else "steady")
        out[k][0] += c["y"]
        out[k][1] += 1
    return out


def fmt_rates(r):
    return "  ".join("%s %d/%d" % (k, v[0], v[1]) for k, v in r.items())


def report(title, res):
    print("\n## %s" % title)
    print("tag     n   base_ll   test_ll    gain")
    for d, (n, b, t) in res.items():
        print("%s %4d  %.5f  %.5f  %+.5f" % (d, n, b, t, b - t))
    g = eq_gain(res)
    pos = sum(1 for (_, b, t) in res.values() if b - t > 0)
    print("equal-date gain %+.5f; positive on %d/%d dates" % (g, pos, len(res)))
    return g, pos


def frozen_score(by_dev, dates_dev, cases):
    tr = [c for d in dates_dev for c in by_dev[d]]
    y = [c["y"] for c in tr]
    mb, mt = fit(feats(tr, None), y), fit(feats(tr, "cue"), y)
    yy = [c["y"] for c in cases]
    return logloss(mb, feats(cases, None), yy), logloss(mt, feats(cases, "cue"), yy)


def power(by, cutoff=0.01994, sims=100, seed=SEED):
    """POST HOC (added after the primary result). Plant a logit effect of
    beta per SD of the cue on top of the pooled baseline fit, redraw every
    outcome and apply the decision rule with the shuffle test replaced by
    a fixed cutoff, the observed 95th percentile of the shuffled gains."""
    rng = random.Random(seed + 1)
    dev = [c for d in DEV for c in by[d]]
    mb = fit(feats(dev, None), [c["y"] for c in dev])
    cues = [c["cue"] for c in dev]
    mu = sum(cues) / len(cues)
    sd = math.sqrt(sum((v - mu) ** 2 for v in cues) / len(cues))
    print("\n## POST HOC power (planted effect, %d simulations per size)" % sims)
    for beta in (0.0, -0.5, -1.0):
        support = 0
        for _ in range(sims):
            sim = {}
            for d in DEV:
                sim[d] = []
                for c in by[d]:
                    w, m, s_ = mb
                    eta = w[0] + sum(w[j + 1] * (c["base"][j] - m[j]) / s_[j]
                                     for j in range(5)) + beta * (c["cue"] - mu) / sd
                    q = dict(c)
                    q["y"] = int(rng.random() < 1 / (1 + math.exp(-eta)))
                    sim[d].append(q)
            try:
                res = lodo(sim, DEV)
            except (ZeroDivisionError, OverflowError):
                continue
            gs = eq_gain(res)
            pos = sum(1 for (_, b, t) in res.values() if b - t > 0)
            dv = [c for d in DEV for c in sim[d]]
            coef = fit(feats(dv, "cue"), [c["y"] for c in dv])[0][-1]
            support += gs > cutoff and pos >= 5 and coef < 0
        print("planted %+.1f logit per SD of cue -> SUPPORT in %d/%d"
              % (beta, support, sims))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("D")
    ap.add_argument("--s19a", default="S19A/roles.csv")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--power", action="store_true",
                    help="post hoc: planted-effect simulation (added after scoring)")
    a = ap.parse_args()
    p01 = os.path.join(a.D, "S01", "sperm-whale-dialogues.csv")
    p19 = os.path.join(a.D, a.s19a)
    if sha256(p01) != S01_SHA:
        sys.exit("S01 SHA-256 mismatch")
    got = sha256(p19)
    if got != S19A_SHA:
        sys.exit("S19A SHA-256 mismatch: %s" % got)
    print("inputs: S01 %s; S19A %s" % (S01_SHA[:12], got[:12]))

    d01 = load(p01, DEV + LATER)
    d19 = load(p19, TRANSFER)
    by, skips = {}, {}
    for t in DEV + LATER:
        by[t], skips[t] = cases_for(t, d01[t])
    by19, sk19 = cases_for("sw103a", d19["sw103a"])

    print("\n## Counts (cases = eligible cue codas)")
    for t in DEV + LATER:
        cs = by[t]
        print("%s cases %d, outcome %d; %s" % (t, len(cs), sum(c["y"] for c in cs),
                                              fmt_rates(rates(cs))))
        print("   skipped:", dict(sorted(skips[t].items())))
    print("sw103a cases %d, outcome %d; %s" % (len(by19), sum(c["y"] for c in by19),
                                              fmt_rates(rates(by19))))
    print("   skipped:", dict(sorted(sk19.items())))
    dev_all = [c for t in DEV for c in by[t]]
    print("development pooled: %s" % fmt_rates(rates(dev_all)))

    res = lodo(by, DEV)
    g, pos = report("Primary: leave one development date out, 10 s window", res)
    pooled = fit(feats(dev_all, "cue"), [c["y"] for c in dev_all])
    coef = pooled[0][-1]
    print("pooled cue coefficient (per SD) %+.4f; per unit ln-ratio %+.4f"
          % (coef, coef / pooled[2][-1]))
    drops = []
    for d in DEV:
        rest = {k: v for k, v in res.items() if k != d}
        drops.append(eq_gain(rest))
    print("drop-each-date range %+.5f to %+.5f" % (min(drops), max(drops)))

    rng = random.Random(SEED)
    hits, null = 0, []
    for i in range(a.shuffles):
        cm = {}
        for d in DEV:
            v = [c["cue"] for c in by[d]]
            rng.shuffle(v)
            cm[d] = v
        gs = eq_gain(lodo(by, DEV, "cue", cm))
        null.append(gs)
        hits += gs >= g
    if a.shuffles:
        null.sort()
        pval = (1 + hits) / (1 + a.shuffles)
        print("shuffled cue: median %+.5f, 95th pct %+.5f; p = %.4f"
              % (null[len(null) // 2], null[int(0.95 * len(null))], pval))
    else:
        pval = float("nan")

    if g <= 0 or coef >= 0:
        verdict = "FAIL"
        if g > 0 and coef > 0:
            verdict += " (gain positive in the floor-holding direction)"
    elif pos >= 5 and pval <= 0.05:
        verdict = "SUPPORT"
    else:
        verdict = "INCONCLUSIVE"
    print("VERDICT (planned rule): %s" % verdict)

    print("\n## Planned sensitivity checks (do not decide)")
    rest = [d for d in DEV if d != "sw061b"]
    report("(a) without 2 March 2015 (sw061b)", lodo(by, rest))
    report("(b) level-only rival: ln(I1) in place of the cue", lodo(by, DEV, "lnI1"))
    by5 = {t: cases_for(t, d01[t], 5.0)[0] for t in DEV}
    report("(c) 5 s outcome window", lodo(by5, DEV))

    print("\n## Frozen rule on spent later dates (reuse) and sw103a (transfer)")
    print("tag     n  y   base_ll   test_ll    gain")
    lg = []
    for t in LATER + ["sw103a"]:
        cs = by[t] if t in by else by19
        if not cs:
            print("%s    0  -" % t)
            continue
        b, te = frozen_score(by, DEV, cs)
        if t != "sw103a":
            lg.append(b - te)
        print("%s %4d %2d  %.5f  %.5f  %+.5f" % (t, len(cs), sum(c["y"] for c in cs),
                                                b, te, b - te))
    if lg:
        print("later equal-date gain %+.5f; positive on %d/%d"
              % (sum(lg) / len(lg), sum(x > 0 for x in lg), len(lg)))

    if a.power:
        power(by)

    if a.details:
        print("\n## Cases: tag,REC,rows(c1..c4; header=1),role,I1,I2,I3,cue,y")
        for t in DEV + LATER + ["sw103a"]:
            for c in (by[t] if t in by else by19):
                print("%s,%s,%s,%s,%.4f,%.4f,%.4f,%+.4f,%d" % (
                    c["tag"], c["rec"], "/".join(map(str, c["rows"])), c["role"],
                    c["iv"][0], c["iv"][1], c["iv"][2], c["cue"], c["y"]))


if __name__ == "__main__":
    main()
