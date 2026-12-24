"""Score caller rules on cross-tag matched codas (plan: hear-who-cross-view-plan.md).

Usage: python3 -I experiments/hear_who_score.py RETAG_CSV MATCHES_CSV [CLOCK_TSV]
MATCHES_CSV comes from hear_who_match.py. CLOCK_TSV (optional) is written.
"""
import sys
import numpy as np
import pandas as pd

DEV = {("sw090a", "sw090b")}
HELD = {("sw119a", "sw119b"), ("sw091a", "sw091b"), ("sw078a", "sw078c"), ("sw078b", "sw078c")}
GRID = [0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.30]
WIN = 30.0   # s, arrival comparison window
TIE = 0.0001  # s, 0.1 ms
RNG = np.random.default_rng(1)


def view_ipi(r):
    n = int(r["nClicks"])
    v = np.array([r[f"IPI{k}"] for k in range(1, min(n, 40) + 1)], float)
    v = v[(v > 0) & (v < 60000) & np.isfinite(v)]
    return float(np.median(v)) if len(v) >= 3 else np.nan


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (c - h, c + h)


def boot_rate(df, flag, denom, B=2000):
    """bootstrap over excerpt pairs of sum(flag)/sum(denom)"""
    g = df.groupby(["recA", "recB"]).agg(k=(flag, "sum"), n=(denom, "sum")).reset_index()
    if len(g) == 0 or g.n.sum() == 0:
        return (np.nan, np.nan)
    idx = RNG.integers(0, len(g), size=(B, len(g)))
    k = g.k.to_numpy()[idx].sum(1); n = g.n.to_numpy()[idx].sum(1)
    r = np.where(n > 0, k / np.maximum(n, 1), np.nan)
    return tuple(np.nanpercentile(r, [2.5, 97.5]))


def r2_view(ipi, sx, sy, d):
    if not np.isfinite(ipi):
        return 0
    dx, dy = abs(ipi - sx), abs(ipi - sy)
    if dx <= d and dx < dy:
        return 1   # own wearer of this view's tag
    if dy <= d and dy < dx:
        return 2   # other tag's wearer
    return 0


def r2_joint(M, sig, d):
    """returns array: 'A','B','X' (contradiction),'U' (undecided)"""
    out = []
    for _, m in M.iterrows():
        sa, sb = sig.get(m.tagA, np.nan), sig.get(m.tagB, np.nan)
        va = r2_view(m.ipiA, sa, sb, d)   # 1 -> A, 2 -> B
        vb = r2_view(m.ipiB, sb, sa, d)   # 1 -> B, 2 -> A
        na = {1: "A", 2: "B", 0: None}[va]
        nb = {1: "B", 2: "A", 0: None}[vb]
        if na and nb and na != nb:
            out.append("X")
        elif na or nb:
            out.append(na or nb)
        else:
            out.append("U")
    return np.array(out)


def r2own_joint(M, sig, d):
    out = []
    for _, m in M.iterrows():
        sa, sb = sig.get(m.tagA, np.nan), sig.get(m.tagB, np.nan)
        oa = np.isfinite(m.ipiA) and abs(m.ipiA - sa) <= d
        ob = np.isfinite(m.ipiB) and abs(m.ipiB - sb) <= d
        out.append("X" if (oa and ob) else "A" if oa else "B" if ob else "U")
    return np.array(out)


def summarize(M, call, label):
    M = M.assign(call=call)
    M["dec"] = M.call.isin(["A", "B", "X"]).astype(int)
    M["con"] = (M.call == "X").astype(int)
    k, n = int(M.con.sum()), int(M.dec.sum())
    lo, hi = wilson(k, n)
    blo, bhi = boot_rate(M, "con", "dec")
    dates = M[M.dec == 1].date.nunique()
    print(f"  {label}: matched {len(M)} decided {n} (A {int((M.call=='A').sum())}, B {int((M.call=='B').sum())}, "
          f"contradiction {k}, undecided {int((M.call=='U').sum())}) rate {k/max(n,1):.3f} "
          f"Wilson [{lo:.3f},{hi:.3f}] excerpt-boot [{blo:.3f},{bhi:.3f}] dates-with-decided {dates} "
          f"excerpts {M[M.dec==1].groupby(['recA','recB']).ngroups}")
    return M, k, n, hi, dates


def arrival(M, label):
    conc = disc = tie = 0
    per = []
    for key, g in M.groupby(["tagA", "tagB", "recA", "recB"]):
        a = g[g.call == "A"]; b = g[g.call == "B"]
        c = d = t = 0
        for _, i in a.iterrows():
            for _, j in b.iterrows():
                if abs(i.tA - j.tA) > WIN:
                    continue
                if i.offset < j.offset - TIE:
                    c += 1
                elif i.offset > j.offset + TIE:
                    d += 1
                else:
                    t += 1
        if c + d + t:
            per.append((key, len(a), len(b), c, d, t))
        conc += c; disc += d; tie += t
    tot = conc + disc
    print(f"  arrival {label}: concordant {conc} discordant {disc} tie {tie} "
          f"concordance {conc/tot if tot else float('nan'):.3f} excerpts {len(per)}")
    for key, na, nb, c, d, t in per:
        print(f"    {key[0]}/{key[1]} {key[2]}~{key[3]} callsA {na} callsB {nb} conc {c} disc {d} tie {t}")
    return conc, disc, tie, len(per)


def main(retag, matches, clockout=None):
    df = pd.read_csv(retag, low_memory=False)
    df["row"] = df.index + 2
    df = df.set_index("row")
    M = pd.read_csv(matches)
    M["pair"] = list(zip(M.tagA, M.tagB))
    M["focA"] = df.loc[M.rowA, "Focal"].to_numpy()
    M["focB"] = df.loc[M.rowB, "Focal"].to_numpy()
    M["ipiA"] = [view_ipi(df.loc[r]) for r in M.rowA]
    M["ipiB"] = [view_ipi(df.loc[r]) for r in M.rowB]
    matched_rows = set(M.rowA) | set(M.rowB)
    # signatures from unmatched Focal==1 rows
    sig, sign = {}, {}
    for tag, g in df.groupby("Tag"):
        g = g[(g.Focal == 1) & (~g.index.isin(matched_rows))]
        v = np.array([view_ipi(r) for _, r in g.iterrows()])
        v = v[np.isfinite(v)]
        sign[tag] = len(v)
        if len(v) >= 10:
            sig[tag] = float(np.median(v))
    print("signatures (ms, n unmatched Focal rows with IPI):")
    for t in sorted(set(M.tagA) | set(M.tagB)):
        print(f"  {t} {sig.get(t, float('nan')):.4f} n={sign.get(t, 0)}")
    print("view IPI |A-B| on matched codas: median %.4f ms, q90 %.4f, n %d" % (
        np.nanmedian(np.abs(M.ipiA - M.ipiB)), np.nanpercentile(np.abs(M.ipiA - M.ipiB), 90),
        int(np.isfinite(M.ipiA - M.ipiB).sum())))
    print("view ICI max |A-B| on matched codas: median %.2f ms, q90 %.2f ms" % (
        1000 * M.maxdici.median(), 1000 * M.maxdici.quantile(.9)))

    # ---- R1
    def r1call(m):
        a, b = m.focA == 1, m.focB == 1
        return "X" if (a and b) else "A" if a else "B" if b else "U"
    M["r1"] = [r1call(m) for _, m in M.iterrows()]
    print("\nR1 Focal (recount; double credits partly known before plan)")
    for name, S in [("dev 090a/b", DEV), ("held-out", HELD)]:
        sub = M[M.pair.isin(S)]
        summarize(sub, sub.r1.to_numpy(), name)
        for p, g in sub.groupby("pair"):
            summarize(g, g.r1.to_numpy(), f"   {p[0]}/{p[1]}")
    for p, g in M[~M.pair.isin(DEV | HELD)].groupby("pair"):
        print(f"  other {p}: n {len(g)} Focal A {g.focA.tolist()} B {g.focB.tolist()}")

    # ---- R2 delta choice on dev
    dev = M[M.pair.isin(DEV)]
    print("\nR2 delta grid on development 090a/b")
    chosen = None
    rates = []
    for d in GRID:
        c = r2_joint(dev, sig, d)
        n = int(np.isin(c, ["A", "B", "X"]).sum()); k = int((c == "X").sum())
        rate = k / n if n else np.nan
        rates.append((d, rate))
        print(f"  delta {d:.3f}: decided {n} contradictions {k} rate {rate:.3f}")
    ok = [d for d, r in rates if np.isfinite(r) and r <= 0.05]
    chosen = max(ok) if ok else min(GRID)
    print(f"  FROZEN delta = {chosen} ms")

    print("\nR2 scored")
    held = M[M.pair.isin(HELD)]
    dsum = summarize(dev, r2_joint(dev, sig, chosen), "dev 090a/b")
    Hc = r2_joint(held, sig, chosen)
    Hm, k, n, hi, dates = summarize(held, Hc, "HELD-OUT")
    for p, g in held.groupby("pair"):
        summarize(g, r2_joint(g, sig, chosen), f"   {p[0]}/{p[1]}")
    print("\nR2-own (secondary)")
    summarize(dev, r2own_joint(dev, sig, chosen), "dev 090a/b")
    summarize(held, r2own_joint(held, sig, chosen), "held-out")

    print("\nArrival order (clock-free, within excerpt, |dt|<=30 s)")
    Mr1 = M.assign(call=M.r1)
    arrival(Mr1[Mr1.pair.isin(DEV)], "R1 dev")
    arrival(Mr1[Mr1.pair.isin(HELD)], "R1 held-out")
    arrival(dsum[0], "R2 dev")
    conc, disc, tie, nex = arrival(Hm, "R2 held-out")

    # ---- verdict
    print("\nVERDICT (R2 held-out, plan criteria)")
    rate = k / n if n else np.nan
    concord = conc / (conc + disc) if conc + disc else np.nan
    print(f"  decided {n} on {dates} dates; contradiction {k}/{n} = {rate:.3f}, Wilson upper {hi:.3f}; "
          f"arrival {conc}/{conc+disc} = {concord:.3f} over {nex} excerpts")
    if n >= 1 and (rate > 0.10 or (conc + disc >= 10 and concord <= 0.60)):
        v = "FAIL"
    elif (n >= 30 and dates >= 2 and rate <= 0.05 and hi <= 0.10 and conc + disc >= 10
          and nex >= 2 and concord >= 0.90):
        v = "PASS"
    else:
        v = "INCONCLUSIVE"
    print("  verdict:", v)

    if clockout:
        rows = []
        for (ta, tb), g in M.groupby(["tagA", "tagB"]):
            if len(g) >= 3:
                b, a = np.polyfit(g.tA, g.offset, 1)
                res = g.offset - (a + b * g.tA)
                slope_ppm, rsd = b * 1e6, res.std(ddof=1) * 1000
            else:
                slope_ppm, rsd = np.nan, np.nan
            rows.append(dict(tagA=ta, tagB=tb, recA="ALL", recB="ALL", n=len(g), tA_first=round(g.tA.min(), 4),
                             offset_median=round(g.offset.median(), 4), offset_min=round(g.offset.min(), 4),
                             offset_max=round(g.offset.max(), 4),
                             offset_sd_ms=round(g.offset.std(ddof=1) * 1000, 2) if len(g) > 1 else np.nan,
                             drift_ppm=round(slope_ppm, 3), drift_resid_sd_ms=round(rsd, 2)))
            for (ra, rb), h in g.groupby(["recA", "recB"]):
                rows.append(dict(tagA=ta, tagB=tb, recA=ra, recB=rb, n=len(h), tA_first=round(h.tA.min(), 4),
                                 offset_median=round(h.offset.median(), 4), offset_min=round(h.offset.min(), 4),
                                 offset_max=round(h.offset.max(), 4),
                                 offset_sd_ms=round(h.offset.std(ddof=1) * 1000, 2) if len(h) > 1 else np.nan,
                                 drift_ppm=np.nan, drift_resid_sd_ms=np.nan))
        pd.DataFrame(rows).to_csv(clockout, sep="\t", index=False)
        print("wrote clock table", len(rows), "rows")


if __name__ == "__main__":
    main(*sys.argv[1:])
