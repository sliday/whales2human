"""POST HOC, after independent review (not a gate; the frozen scorer is unchanged).

What can the two frozen gates of hear-who-cross-view-plan.md tell apart?
  Q1  swap test: give each pair's two wearers each other's signature, so R2
      always names the other whale, and score it with the frozen criteria.
  Q2  random signature pairs on 091a/b at the frozen delta.
  Q3  anatomy of the arrival gate: codas, excerpts, bouts, the motion
      allowance of #81 (2 ms + 6 ms per s), a per-excerpt linear trend.
  Q4  clock-table spans, drift per 24 h and shares of double credits.

Usage: python3 -I experiments/hear_who_review.py RETAG_CSV MATCHES_CSV CLOCK_TSV
Expected output: experiments/hear-who-review-output.txt
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_who_score as S  # noqa: E402  (frozen functions, reused unchanged)

M_PER_MS = 1.5          # sound speed, about 1500 m/s
ALLOW_MS, ALLOW_PER_S = 2.0, 6.0   # motion allowance of #81, as applied by T-395
BOUT_GAP = 300.0        # s; excerpts closer than this form one bout
MIRROR = {"A": "B", "B": "A", "X": "X", "U": "U"}


def load(retag, matches):
    df = pd.read_csv(retag, low_memory=False)
    df["row"] = df.index + 2
    df = df.set_index("row")
    M = pd.read_csv(matches)
    M["pair"] = list(zip(M.tagA, M.tagB))
    M["focA"] = df.loc[M.rowA, "Focal"].to_numpy()
    M["focB"] = df.loc[M.rowB, "Focal"].to_numpy()
    M["ipiA"] = [S.view_ipi(df.loc[r]) for r in M.rowA]
    M["ipiB"] = [S.view_ipi(df.loc[r]) for r in M.rowB]
    used = set(M.rowA) | set(M.rowB)
    sig = {}
    for tag, g in df.groupby("Tag"):
        g = g[(g.Focal == 1) & (~g.index.isin(used))]
        v = np.array([S.view_ipi(r) for _, r in g.iterrows()])
        v = v[np.isfinite(v)]
        if len(v) >= 10:
            sig[tag] = float(np.median(v))
    M["r1"] = np.where((M.focA == 1) & (M.focB == 1), "X",
                       np.where(M.focA == 1, "A", np.where(M.focB == 1, "B", "U")))
    return M, sig


def frozen_delta(dev, sig):
    rates = []
    for d in S.GRID:
        c = S.r2_joint(dev, sig, d)
        n = int(np.isin(c, ["A", "B", "X"]).sum())
        k = int((c == "X").sum())
        rates.append((d, k / n if n else np.nan))
    ok = [d for d, r in rates if np.isfinite(r) and r <= 0.05]
    return (max(ok) if ok else min(S.GRID)), rates


def calls_by_pair(M, sig, d, swap=False):
    out = pd.Series("U", index=M.index, dtype=object)
    for (a, b), g in M.groupby("pair"):
        s = dict(sig)
        if swap and a in sig and b in sig:
            s[a], s[b] = sig[b], sig[a]
        out.loc[g.index] = S.r2_joint(g, s, d)
    return out.to_numpy()


def comparisons(M, call, win=S.WIN):
    """every (A-call i, B-call j) pair in one excerpt pair with |tA_i - tA_j| <= win"""
    M = M.assign(call=call)
    rows = []
    for key, g in M.groupby(["tagA", "tagB", "recA", "recB"]):
        a = g[g.call == "A"]
        b = g[g.call == "B"]
        for _, i in a.iterrows():
            for _, j in b.iterrows():
                if abs(i.tA - j.tA) > win:
                    continue
                rows.append(dict(key=key, date=i.date, rowAi=i.rowA, rowBi=i.rowB, rowAj=j.rowA, rowBj=j.rowB,
                                 ti=i.tA, tj=j.tA, gap_ms=1000 * (j.offset - i.offset),
                                 lag=max(abs(i.tA - j.tA), abs(i.tB - j.tB))))
    return pd.DataFrame(rows)


def tally(P, tie_ms=1000 * S.TIE):
    if len(P) == 0:
        return dict(conc=0, disc=0, tie=0, codas=0, excerpts=0, conc_clear=0, disc_clear=0)
    conc = P.gap_ms > tie_ms
    disc = P.gap_ms < -tie_ms
    clear = P.gap_ms.abs() > ALLOW_MS + ALLOW_PER_S * P.lag
    codas = set(P.rowAi) | set(P.rowAj)
    return dict(conc=int(conc.sum()), disc=int(disc.sum()), tie=int((~conc & ~disc).sum()), codas=len(codas),
                excerpts=P.key.nunique(), conc_clear=int((conc & clear).sum()), disc_clear=int((disc & clear).sum()))


def detrend(M):
    """label-free: subtract an OLS line offset ~ tA fitted on all matched codas of each excerpt pair"""
    M = M.copy()
    for _, g in M.groupby(["tagA", "tagB", "recA", "recB"]):
        if len(g) >= 3 and g.tA.max() > g.tA.min():
            b, a = np.polyfit(g.tA, g.offset, 1)
            M.loc[g.index, "offset"] = g.offset - (a + b * g.tA)
        else:
            M.loc[g.index, "offset"] = g.offset - g.offset.median()
    return M


def verdict(n, k, dates, conc, disc, nex):
    rate = k / n if n else np.nan
    hi = S.wilson(k, n)[1]
    cc = conc / (conc + disc) if conc + disc else np.nan
    if n >= 1 and (rate > 0.10 or (conc + disc >= 10 and cc <= 0.60)):
        v = "FAIL"
    elif n >= 30 and dates >= 2 and rate <= 0.05 and hi <= 0.10 and conc + disc >= 10 and nex >= 2 and cc >= 0.90:
        v = "PASS"
    else:
        v = "INCONCLUSIVE"
    return rate, hi, cc, v


def score_line(label, M, call):
    dec = np.isin(call, ["A", "B", "X"])
    n, k = int(dec.sum()), int((call == "X").sum())
    dates = M[dec].date.nunique()
    t = tally(comparisons(M, call))
    rate, hi, cc, v = verdict(n, k, dates, t["conc"], t["disc"], t["excerpts"])
    print(f"  {label}: decided {n} (A {int((call == 'A').sum())}, B {int((call == 'B').sum())}) contradictions {k} "
          f"Wilson upper {hi:.3f} dates {dates} | arrival conc {t['conc']} disc {t['disc']} tie {t['tie']} "
          f"over {t['excerpts']} excerpts, concordance {cc:.3f} | frozen criteria -> {v}")


def main(retag, matches, clocks):
    M, sig = load(retag, matches)
    dev = M[M.pair.isin(S.DEV)]
    held = M[M.pair.isin(S.HELD)]
    d, rates = frozen_delta(dev, sig)
    print("delta grid on 090a/b (contradiction rate):", ", ".join(f"{x:.3f}: {r:.3f}" for x, r in rates))
    why = "largest grid value with rate <= 0.05" if any(r <= 0.05 for _, r in rates) else "no grid value <= 0.05, so the smallest"
    print(f"frozen delta recomputed: {d} ms ({why})")

    print("\nQ1 swap test (each pair's wearers get each other's signature: R2 always names the other whale)")
    for lab, X in [("dev 090a/b", dev), ("held-out", held)]:
        c0 = calls_by_pair(X, sig, d)
        c1 = calls_by_pair(X, sig, d, swap=True)
        mirror = int(sum(MIRROR[a] == b for a, b in zip(c0, c1)))
        score_line(f"{lab} as frozen", X, c0)
        score_line(f"{lab} swapped  ", X, c1)
        print(f"    swapped call is the mirror (A<->B) of the frozen call on {mirror} of {len(X)} matched codas")

    print("\nQ2 random signature pairs on 091a/b, delta as frozen")
    g = M[M.pair == ("sw091a", "sw091b")]
    dv = (g.ipiA - g.ipiB).abs()
    gap91 = abs(sig["sw091a"] - sig["sw091b"])
    print(f"  view IPI |A-B| on 091a/b: n {int(dv.notna().sum())}, median {dv.median():.4f} ms, "
          f"max {dv.max():.4f} ms; view IPIs {np.nanmin(g[['ipiA', 'ipiB']].to_numpy()):.4f}"
          f"-{np.nanmax(g[['ipiA', 'ipiB']].to_numpy()):.4f} ms")
    print(f"  actual signature gap {gap91:.4f} ms. A contradiction needs |ipiA - ipiB| >= gap - 2*delta = "
          f"{gap91 - 2 * d:.4f} ms: {int((dv >= gap91 - 2 * d).sum())} of {len(g)} codas")
    print(f"  any signature pair at least 0.19 ms apart needs |ipiA - ipiB| >= {0.19 - 2 * d:.2f} ms: "
          f"{int((dv >= 0.19 - 2 * d).sum())} of {len(g)} codas")
    rng = np.random.default_rng(11)
    draws = dec_tot = con_tot = any_con = any_dec = 0
    while draws < 2000:
        sa, sb = rng.uniform(2.7, 3.5, 2)
        if abs(sa - sb) < 0.19:
            continue
        draws += 1
        c = S.r2_joint(g, {"sw091a": sa, "sw091b": sb}, d)
        n = int(np.isin(c, ["A", "B", "X"]).sum())
        k = int((c == "X").sum())
        dec_tot += n
        con_tot += k
        any_dec += n > 0
        any_con += k > 0
    print(f"  2000 draws (each signature uniform on 2.7-3.5 ms, gap >= 0.19 ms, seed 11): "
          f"{any_dec} draws decide at least one coda; contradictions {con_tot} in {dec_tot} decisions "
          f"({con_tot / max(dec_tot, 1):.4f}); draws with any contradiction {any_con}")

    print("\nQ3 the arrival gate, R2 held-out as frozen")
    call = calls_by_pair(held, sig, d)
    P = comparisons(held, call)
    t = tally(P)
    print(f"  {t['conc']} concordant, {t['disc']} discordant, {t['tie']} ties; {t['codas']} codas in "
          f"{t['excerpts']} excerpts; dates {sorted(P.date.unique())}")
    ex = P.groupby("key").agg(first=("ti", "min"), last=("ti", "max"),
                              first_j=("tj", "min"), last_j=("tj", "max"), n=("gap_ms", "size")).reset_index()
    H = held.assign(call=call).set_index(["tagA", "tagB", "recA", "recB"])
    # same gap as P4 of hear_who_posthoc.py: median offset of B calls minus that of A calls in the excerpt
    ex["gap"] = [1000 * (H.loc[k][H.loc[k].call == "B"].offset.median() - H.loc[k][H.loc[k].call == "A"].offset.median())
                 for k in ex.key]
    ex["start"] = ex[["first", "first_j"]].min(axis=1)
    ex["end"] = ex[["last", "last_j"]].max(axis=1)
    ex = ex.sort_values("start").reset_index(drop=True)
    bout, prev_end = 0, -np.inf
    for i, r in ex.iterrows():
        if r.start - prev_end > BOUT_GAP:
            bout += 1
        ex.loc[i, "bout"] = bout
        prev_end = max(prev_end, r.end)
    for _, r in ex.iterrows():
        print(f"    bout {int(r.bout)} {r.key[2]}~{r.key[3]} tA {r.start:.0f}-{r.end:.0f} s, {int(r.n)} comparisons, "
              f"median B minus median A offset {r.gap:+.2f} ms (two-way path {r.gap * M_PER_MS:+.2f} m)")
    print(f"  bouts (excerpts less than {BOUT_GAP:.0f} s apart): {int(ex.bout.max())}")
    print(f"  clearing the #81 allowance ({ALLOW_MS:.0f} ms + {ALLOW_PER_S:.0f} ms per s, larger of the two tags' "
          f"lags): concordant {t['conc_clear']} of {t['conc']}, discordant {t['disc_clear']} of {t['disc']}")
    clr = P[(P.gap_ms.abs() > ALLOW_MS + ALLOW_PER_S * P.lag)]
    for _, r in clr.iterrows():
        print(f"    rows {int(r.rowAi)}/{int(r.rowBi)} (A call) and {int(r.rowAj)}/{int(r.rowBj)} (B call), "
              f"{r['lag']:.2f} s apart, gap {r.gap_ms:+.2f} ms, allowance {ALLOW_MS + ALLOW_PER_S * r['lag']:.2f} ms")
    for lab, tt in [("per-excerpt linear trend removed (label-free)", tally(comparisons(detrend(held), call))),
                    ("only pairs <= 5 s apart", tally(comparisons(held, call, win=5.0)))]:
        print(f"  {lab}: conc {tt['conc']} disc {tt['disc']} tie {tt['tie']} ({tt['codas']} codas)")
    r1 = held.r1.to_numpy()
    t1 = tally(comparisons(held, r1))
    t1d = tally(comparisons(detrend(held), r1))
    print(f"  R1 held-out single credits: conc {t1['conc']} disc {t1['disc']}, clearing the allowance "
          f"{t1['conc_clear']} / {t1['disc_clear']}; trend removed conc {t1d['conc']} disc {t1d['disc']}")

    print("\nQ4 clocks and double credits")
    C = pd.read_csv(clocks, sep="\t")
    E = C[(C.recA != "ALL") & (C.n >= 2)].copy()
    E["span_ms"] = 1000 * (E.offset_max - E.offset_min)
    big = E[E.span_ms > 2.0].sort_values("span_ms", ascending=False)
    print(f"  excerpt pairs with >= 2 matches: {len(E)}; offset span > 2 ms in {len(big)}, max {E.span_ms.max():.1f} ms")
    for _, r in big.iterrows():
        print(f"    {r.recA}~{r.recB} n {r.n} span {r.span_ms:.1f} ms")
    g90 = M[M.pair == ("sw090a", "sw090b")]
    row = C[(C.tagA == "sw090a") & (C.recA == "ALL")].iloc[0]
    hours = (g90.tA.max() - g90.tA.min()) / 3600
    print(f"  090a/b: offsets span {1000 * (g90.offset.max() - g90.offset.min()):.0f} ms over {hours:.2f} h; "
          f"drift {row.drift_ppm} ppm = {abs(row.drift_ppm) * 86400e-6:.2f} s per 24 h; "
          f"sign: offset = TsTo(090a) - TsTo(090b), median {g90.offset.median():+.4f} s")
    scored = M[M.pair.isin(S.DEV | S.HELD)]
    nx = int((M.r1 == "X").sum())
    print(f"  double credits {nx}: of all {len(M)} matched codas {nx / len(M):.3f}; of {int((scored.r1 != 'U').sum())} "
          f"credited on the scored pairs {nx / (scored.r1 != 'U').sum():.3f}; of {int((M.r1 != 'U').sum())} credited "
          f"on all pairs {nx / (M.r1 != 'U').sum():.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
