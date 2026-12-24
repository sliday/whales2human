"""Independent recount of experiments/unanswered_turn.py, plus post hoc diagnostics.

Written separately (pandas, own loops, no import of the scorer). Recomputes the
eligibility counts, F, P, D, the episode bootstrap, the leave-one-date-out error
and the verdict of the frozen plan. Sections marked POST HOC were added after the
primary result was seen.

Usage: python3 -I experiments/unanswered_turn_check.py RETAG_CSV S06_DIR
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

PAIRS = (("119a", "119b", "14", -1870.161, "2014-04-29"), ("078a", "078c", "15", -2466.838, "2015-03-19"),
         ("090a", "090b", "15", -1449.715, "2015-03-31"), ("091a", "091b", "15", -2000.202, "2015-04-01"))
RIVAL = ["prior", "dB", "vB", "rB", "pB", "aB", "nownB", "nhrdB", "dA", "vA", "tA_", "nownA", "dd", "s", "c"]
HASHES = set(Path(__file__).with_name("inputs.sha256").read_text().split())


def sha_ok(p):
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest() in HASHES, p


def motion(s06, yy, code):
    f = Path(s06) / f"sw{yy}_{code}prh10.mat"
    sha_ok(f)
    m = loadmat(f, squeeze_me=True)
    acc = np.asarray(m["A"], float)
    run = pd.DataFrame(acc).rolling(10, center=True, min_periods=1).mean().to_numpy()
    return {"p": m["p"].astype(float), "pitch": np.degrees(m["pitch"].astype(float)),
            "roll": np.degrees(m["roll"].astype(float)), "h": m["head"].astype(float),
            "dyn": np.sqrt(((acc - run) ** 2).sum(1))}


def at(sec):
    return int(round(sec * 10))


def hdg(m, a, b):
    seg = m["h"][at(a):at(b) + 1]
    return np.arctan2(np.sin(seg).mean(), np.cos(seg).mean())


def change(m, a, b):
    for lo, hi in ((a, a + 2), (b - 2, b)):
        if np.abs(m["pitch"][at(lo):at(hi) + 1]).max() > 70:
            return np.nan
    d = hdg(m, b - 2, b) - hdg(m, a, a + 2)
    return np.degrees(abs(np.angle(np.exp(1j * d))))


def codas(csvpath):
    sha_ok(csvpath)
    df = pd.read_csv(csvpath, low_memory=False)
    ici = df[[f"ICI{k}" for k in range(1, 41)]].to_numpy(float)
    n = df.nClicks.astype(int).to_numpy()
    mask = np.arange(40)[None, :] < (n - 1)[:, None]
    good = (np.where(mask, ici, 1.0) > 0).all(1) & (n >= 2)
    df = df[good].copy()
    df["dur"] = np.where(mask, ici, 0)[good].sum(1)
    df["end"] = df.TsTo + df.dur
    df["wear"] = df.Focal == 1.0
    df["key"] = [tuple(np.round(r[:k - 1], 6)) for r, k in zip(ici[good], n[good])]
    df = df.sort_values(["Tag", "TsTo"])
    df["lastrec"] = ~df.duplicated(["Tag", "REC"], keep="last")
    return df


def same(k1, k2):
    return len(k1) == len(k2) and max(abs(x - y) for x, y in zip(k1, k2)) <= 0.002


class PerTag(dict):
    """POST HOC: a tally that also keeps the counts of each wearer tag."""
    tag = None

    def __setitem__(self, k, v):
        super().__setitem__(k, v)
        per = self.setdefault("_per", {}).setdefault(self.tag, {})
        per[k] = per.get(k, 0) + 1


def moments(df, s06, W=3.0, H=30.0, gate=5.0, droplast=False, byA=False, tally=None, dbl=False):
    recs = []
    for x, y, yy, off, date in PAIRS:
        mot = {x: motion(s06, yy, x), y: motion(s06, yy, y)}
        for B, A, sh in ((x, y, off), (y, x, -off)):
            cb = df[df.Tag == "sw" + B]
            ca = df[df.Tag == "sw" + A]
            mB, mA = mot[B], mot[A]
            other_b = cb[~cb.wear].TsTo.to_numpy()
            own_b = cb[cb.wear].TsTo.to_numpy()
            ownA = ca[ca.wear]
            ownA_t = ownA.TsTo.to_numpy()
            lo_b, hi_b = cb.TsTo.min(), cb.TsTo.max()
            lo_a, hi_a = ca.TsTo.min(), ca.TsTo.max()
            tagon = cb.TagOnTime.iloc[0]
            if isinstance(tally, PerTag):
                tally.tag = B
            for _, c in cb[cb.wear].iterrows():
                tally["wearer codas"] = tally.get("wearer codas", 0) + 1
                s, t = c.TsTo, c.end + W
                close = ownA[(ownA.TsTo - (s + sh)).abs() <= 2]
                if any(same(c.key, k) for k in close.key):
                    tally["both"] = tally.get("both", 0) + 1
                    continue
                if not ((other_b >= s - 60) & (other_b < s)).any():
                    tally["noprior"] = tally.get("noprior", 0) + 1
                    continue
                end_need = t + max(H, 30)
                inside = (s - 60 >= 0 and at(end_need) < len(mB["p"]) and s - 60 + sh >= 0
                          and at(end_need + sh) < len(mA["p"]) and lo_b <= s and t + H <= hi_b
                          and lo_a <= s + sh and t + H + sh <= hi_a)
                if not inside:
                    tally["span"] = tally.get("span", 0) + 1
                    continue
                if mB["p"][at(s)] < gate or mB["p"][at(t)] < gate:
                    tally["shallow"] = tally.get("shallow", 0) + 1
                    continue
                if droplast and c.lastrec:
                    tally["lastrec"] = tally.get("lastrec", 0) + 1
                    continue
                ans = cb[(~cb.wear) & (cb.TsTo > s) & (cb.TsTo <= t)]
                if dbl:  # POST HOC 6: a coda credited to both wearers also counts as an answer
                    win = cb[cb.wear & (cb.TsTo > s) & (cb.TsTo <= t)]
                    twice = [any(same(k, kk) for kk in ownA[(ownA.TsTo - (ts + sh)).abs() <= 2].key)
                             for ts, k in zip(win.TsTo, win.key)]
                    ans = pd.concat([ans, win[twice]]) if len(win) else ans
                if byA:
                    hit = [any(same(k, kk) for kk in ownA[(ownA.TsTo - (ts + sh)).abs() <= 2].key)
                           for ts, k in zip(ans.TsTo, ans.key)]
                    if len(ans) and not any(hit):
                        tally["othersonly"] = tally.get("othersonly", 0) + 1
                        continue
                    ans = ans[hit] if len(ans) else ans
                out = change(mB, t, t + H)
                pr = change(mB, t - 30, t)
                ta = change(mA, t - 30 + sh, t + sh)
                if np.isnan(out) or np.isnan(pr) or np.isnan(ta):
                    tally["pitch"] = tally.get("pitch", 0) + 1
                    continue
                tally["used"] = tally.get("used", 0) + 1
                hh, mm, ss = map(int, tagon.split(":"))
                hour = ((hh * 3600 + mm * 60 + ss + t) / 3600) % 24
                kB, kA = at(t), at(t + sh)
                recs.append(dict(
                    date=date, B=B, clock=t if B == x else t + sh, out=out, cue=int(len(ans) == 0),
                    plac=change(mB, s - 30, s), plac_prior=change(mB, s - 60, s - 30), prior=pr,
                    dB=mB["p"][kB], vB=(mB["p"][kB] - mB["p"][kB - 100]) / 10,
                    rB=np.abs(mB["roll"][kB - 100:kB + 1]).mean(), pB=np.abs(mB["pitch"][kB - 100:kB + 1]).mean(),
                    aB=mB["dyn"][kB - 100:kB + 1].mean(),
                    nownB=((own_b >= t - 60) & (own_b < t)).sum(), nhrdB=((other_b >= t - 60) & (other_b < t)).sum(),
                    dA=mA["p"][kA], vA=(mA["p"][kA] - mA["p"][kA - 100]) / 10, tA_=ta,
                    nownA=((ownA_t >= t + sh - 60) & (ownA_t < t + sh)).sum(),
                    dd=abs(mA["p"][kA] - mB["p"][kB]), s=np.sin(2 * np.pi * hour / 24), c=np.cos(2 * np.pi * hour / 24),
                    # POST HOC 7-8: the same quantities measured before the coda starts (window ending at s)
                    nownB_s=((own_b >= s - 60) & (own_b < s)).sum(), nhrdB_s=((other_b >= s - 60) & (other_b < s)).sum(),
                    nownA_s=((ownA_t >= s + sh - 60) & (ownA_t < s + sh)).sum(),
                    dB_s=mB["p"][at(s)], vB_s=(mB["p"][at(s)] - mB["p"][at(s) - 100]) / 10,
                    rB_s=np.abs(mB["roll"][at(s) - 100:at(s) + 1]).mean(),
                    pB_s=np.abs(mB["pitch"][at(s) - 100:at(s) + 1]).mean(),
                    aB_s=mB["dyn"][at(s) - 100:at(s) + 1].mean(),
                    dA_s=mA["p"][at(s + sh)], vA_s=(mA["p"][at(s + sh)] - mA["p"][at(s + sh) - 100]) / 10,
                    tA_s=change(mA, s - 30 + sh, s + sh), dd_s=abs(mA["p"][at(s + sh)] - mB["p"][at(s)])))
    r = pd.DataFrame(recs).sort_values(["date", "clock"]).reset_index(drop=True)
    newep = (r.date != r.date.shift()) | (r.clock.diff() > 120)
    r["ep"] = newep.cumsum()
    return r


RIVAL_LEAKFIX = [k if k not in ("nownB", "nhrdB", "nownA") else k + "_s" for k in RIVAL]
RIVAL_PRE = ["plac", "dB_s", "vB_s", "rB_s", "pB_s", "aB_s", "nownB_s", "nhrdB_s", "dA_s", "vA_s", "tA_s",
             "nownA_s", "dd_s", "s", "c"]
RIVAL_SMALL = ["prior", "dB", "vB", "nownB_s", "nhrdB_s"]


def fit(r, placebo=False, fe=True, cols=None):
    cols = cols or RIVAL
    if cols is RIVAL_PRE:  # POST HOC 8: forward prior = turn over [s-30, s]; placebo prior = [s-60, s-30]
        r = r.dropna(subset=["plac", "plac_prior", "tA_s"]).copy()
        if placebo:
            r["out"] = r["plac"]
            r["plac"] = r["plac_prior"]
        placebo = False
    if placebo:
        r = r.dropna(subset=["plac", "plac_prior"]).copy()
        r["prior"] = r["plac_prior"]
    if len(r) < len(cols) + 6 or r.cue.nunique() < 2:
        return np.nan
    X = r[cols].astype(float)
    if fe:
        X = pd.concat([X, pd.get_dummies(r.date, drop_first=True, dtype=float)], axis=1)
    X.insert(0, "one", 1.0)
    X["cue"] = r.cue.astype(float)
    yv = r["plac" if placebo else "out"].to_numpy(float)
    return np.linalg.lstsq(X.to_numpy(), yv, rcond=None)[0][-1]


def boot(r, reps, seed, cols=None, report=False):
    g = np.random.default_rng(seed)
    F, P = [], []
    groups = {d: [e for _, e in sub.groupby("ep")] for d, sub in r.groupby("date")}
    for _ in range(reps):
        parts = []
        for d, eps in groups.items():
            parts += [eps[i] for i in g.integers(0, len(eps), len(eps))]
        b = pd.concat(parts)
        F.append(fit(b, cols=cols))
        P.append(fit(b, placebo=True, cols=cols))
    F, P = np.array(F), np.array(P)
    if report:  # POST HOC: how many resamples gave no fit (dropped by nanpercentile)
        print(f"  bootstrap fits failed: F {np.isnan(F).sum()}/{reps}, D {np.isnan(F - P).sum()}/{reps}")
    return np.nanpercentile(F, [2.5, 97.5]), np.nanpercentile(F - P, [2.5, 97.5])


def main():
    df = codas(sys.argv[1])
    s06 = sys.argv[2]
    print("(The RECOUNT lines repeat the frozen rule with separate code. POST HOC 1-6 were added after the\n"
          "primary result was seen.)\n")
    tally = {}
    r = moments(df, s06, tally=tally)
    print("RECOUNT eligibility:", tally)
    print("RECOUNT n", len(r), "unanswered", int(r.cue.sum()), "episodes", r.ep.nunique())
    F, P = fit(r), fit(r, placebo=True)
    Fci, Dci = boot(r, 2000, 7)
    print(f"RECOUNT F {F:+.2f} CI [{Fci[0]:+.2f}, {Fci[1]:+.2f}]  P {P:+.2f}  D {F - P:+.2f} CI [{Dci[0]:+.2f}, {Dci[1]:+.2f}]")
    pos, cnt = 0, 0
    for d, sub in r.groupby("date"):
        f = fit(sub, fe=False)
        ok = sub.cue.sum() >= 5 and not np.isnan(f)
        cnt += ok
        pos += ok and f > 0
        print(f"  {d}: n {len(sub)} unanswered {int(sub.cue.sum())} F {f:+.2f}")
    se0 = se1 = 0.0
    for d in r.date.unique():
        tr, te = r[r.date != d], r[r.date == d]
        for cue, acc in ((False, 0), (True, 1)):
            cols = RIVAL + (["cue"] if cue else [])
            Xtr = np.column_stack([np.ones(len(tr)), tr[cols].to_numpy(float)])
            Xte = np.column_stack([np.ones(len(te)), te[cols].to_numpy(float)])
            b = np.linalg.lstsq(Xtr, tr.out.to_numpy(float), rcond=None)[0]
            e = ((Xte @ b - te.out.to_numpy(float)) ** 2).sum()
            if cue:
                se1 += e
            else:
                se0 += e
    print(f"RECOUNT pooled held-out MSE {se0 / len(r):.2f} -> {se1 / len(r):.2f}")
    a = F > 0 and Fci[0] > 0
    b = Dci[0] > 0
    c = se1 < se0
    d = pos >= 3
    print("RECOUNT criteria a b c d:", a, b, c, d, f"(positive dates {pos}/{cnt})")
    print("RECOUNT VERDICT:", "FOUND" if (a and b and c and d) else "NOT SUPPORTED")

    print("\nPOST HOC 1: exclusions per wearer tag (same rule, rerun with a per-tag tally)")
    per = PerTag()
    moments(df, s06, tally=per)
    for tag, counts in per["_per"].items():
        print(f"  sw{tag}: {counts}")

    print("\nPOST HOC 2: annotated spans on the first tag's clock, per pair")
    for x, y, yy, off, date in PAIRS:
        cx, cy = df[df.Tag == "sw" + x].TsTo, df[df.Tag == "sw" + y].TsTo
        print(f"  {date} sw{x}: {cx.min():.0f}-{cx.max():.0f}  sw{y} (shifted): {cy.min() - off:.0f}-{cy.max() - off:.0f}")

    print("\nPOST HOC 3: covariate ranges by date (held-out blow-up check)")
    tab = r.groupby("date")[["dd", "dB", "dA", "s", "c", "aB"]].agg(["min", "max"]).round(2).to_string()
    print("\n".join(line.rstrip() for line in tab.splitlines()))

    print("\nPOST HOC 4: cue vs outcome without any rival, by episode (raw mean deg)")
    for (d, e), sub in r.groupby(["date", "ep"]):
        u = sub[sub.cue == 1].out
        a_ = sub[sub.cue == 0].out
        print(f"  {d} ep {e}: unanswered {len(u)} mean {u.mean() if len(u) else float('nan'):.1f}; "
              f"answered {len(a_)} mean {a_.mean() if len(a_) else float('nan'):.1f}")

    print("\nPOST HOC 5: power. Residual SD of the rival model, and the bootstrap half-width")
    X = np.column_stack([np.ones(len(r)), r[RIVAL].to_numpy(float),
                         pd.get_dummies(r.date, drop_first=True, dtype=float).to_numpy()])
    res = r.out.to_numpy(float) - X @ np.linalg.lstsq(X, r.out.to_numpy(float), rcond=None)[0]
    print(f"  residual SD {res.std(ddof=X.shape[1]):.1f} deg; F CI half-width {(Fci[1] - Fci[0]) / 2:.1f} deg;"
          f" raw outcome mean {r.out.mean():.1f}, SD {r.out.std():.1f} deg")

    print("\nPOST HOC 6: codas credited to both wearers also count as answers")
    r6 = moments(df, s06, tally={}, dbl=True)
    F6 = fit(r6)
    F6ci, D6ci = boot(r6, 2000, 7)
    moved = (r6.cue.to_numpy() != r.cue.to_numpy()).sum()
    print(f"  n {len(r6)}, unanswered {int(r6.cue.sum())} ({moved} moments change label); "
          f"F {F6:+.2f} CI [{F6ci[0]:+.2f}, {F6ci[1]:+.2f}]; P {fit(r6, placebo=True):+.2f}; "
          f"D CI [{D6ci[0]:+.2f}, {D6ci[1]:+.2f}]")
    for d, sub in r6.groupby("date"):
        print(f"  {d}: unanswered {int(sub.cue.sum())}/{len(sub)}, raw mean unanswered "
              f"{sub[sub.cue == 1].out.mean():.1f} vs answered {sub[sub.cue == 0].out.mean():.1f}")

    # ---- Added after the pre-publication review (all POST HOC) ----
    print("\n(Sections 0 and 7-12 below were added after the pre-publication review. POST HOC 13 is in\n"
          "unanswered_turn_latency.py, added after the independent review.)")
    print("\nPOST HOC 0: bootstrap failures of the primary recount (seed 7)")
    boot(r, 2000, 7, report=True)

    def show(label, rr, cols, reps=2000):
        f, p = fit(rr, cols=cols), fit(rr, placebo=True, cols=cols)
        fci, dci = boot(rr, reps, 7, cols=cols, report=True)
        print(f"  {label}: F {f:+.2f} CI [{fci[0]:+.2f}, {fci[1]:+.2f}]; P {p:+.2f}; D {f - p:+.2f} "
              f"CI [{dci[0]:+.2f}, {dci[1]:+.2f}]")

    print("\nPOST HOC 7: leak removed. Own, heard and partner coda counts over the 60 s before the coda starts")
    show("leak-free rival", r, RIVAL_LEAKFIX)
    print("\nPOST HOC 8: every covariate measured before the coda (window ending at its start), for both the"
          " forward outcome and the placebo")
    show("pre-coda rival", r, RIVAL_PRE)
    print("\nPOST HOC 9: small rival (own prior turn, depth, vertical speed, pre-coda own and heard counts, date)")
    show("small rival", r, RIVAL_SMALL)

    print("\nPOST HOC 10: planned sensitivities recomputed here (frozen rival, then leak-free rival), 500 resamples")
    for label, kw in [("answer window 2 s", dict(W=2.0)), ("answer window 5 s", dict(W=5.0)),
                      ("horizon 15 s", dict(H=15.0)), ("horizon 60 s", dict(H=60.0)),
                      ("depth gate 10 m", dict(gate=10.0)), ("drop last row of REC", dict(droplast=True)),
                      ("answers by co-tagged A only", dict(byA=True))]:
        rr = moments(df, s06, tally={}, **kw)
        print(f"  {label}: n {len(rr)}, unanswered {int(rr.cue.sum())}")
        show("    frozen", rr, RIVAL, reps=500)
        show("    leak-free", rr, RIVAL_LEAKFIX, reps=500)

    print("\nPOST HOC 11: pair clock offsets re-estimated here (median start difference of identical-interval codas)")
    for x, y, yy, off, date in PAIRS:
        a, b = df[df.Tag == "sw" + x], df[df.Tag == "sw" + y]
        bylen = {}
        for k, ts in zip(b.key, b.TsTo):
            bylen.setdefault((len(k), int(k[0] * 100)), []).append((k, ts))
        diffs = [tb - ta for k, ta in zip(a.key, a.TsTo) if len(k) >= 3
                 for j in (-1, 0, 1)
                 for kb, tb in bylen.get((len(k), int(k[0] * 100) + j), []) if same(k, kb)]
        diffs = np.array(diffs)
        near = diffs[np.abs(diffs - np.median(diffs)) < 5] if len(diffs) else diffs
        print(f"  {date}: {np.median(near):+.3f} s from {len(near)} exact-interval matches (published {off:+.3f})")

    print("\nPOST HOC 12: within-episode raw difference (unanswered minus answered), episodes with both labels")
    signs = []
    for e, sub in r.groupby("ep"):
        if sub.cue.nunique() == 2:
            signs.append(sub[sub.cue == 1].out.mean() - sub[sub.cue == 0].out.mean())
    print(f"  {sum(v > 0 for v in signs)} of {len(signs)} positive; median {np.median(signs):+.1f} deg")


if __name__ == "__main__":
    main()
