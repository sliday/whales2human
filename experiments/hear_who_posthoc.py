"""POST HOC checks (written after the frozen score was printed; not verdict gates).

Usage: python3 -I experiments/hear_who_posthoc.py RETAG_CSV MATCHES_CSV
"""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_who_score as S

RNG = np.random.default_rng(7)


def calls(M, sig, d):
    return M.assign(call=S.r2_joint(M, sig, d))


def concord(M):
    c = d = 0
    for _, g in M.groupby(["tagA", "tagB", "recA", "recB"]):
        a = g[g.call == "A"]; b = g[g.call == "B"]
        for _, i in a.iterrows():
            for _, j in b.iterrows():
                if abs(i.tA - j.tA) <= S.WIN:
                    if i.offset < j.offset - S.TIE: c += 1
                    elif i.offset > j.offset + S.TIE: d += 1
    return c, d


def perm_null(M, B=2000):
    """permute A/B calls among decided codas within each excerpt pair"""
    obs = concord(M)
    stat = obs[0] - obs[1]
    D = M[M.call.isin(["A", "B"])].copy()
    groups = [g.index for _, g in D.groupby(["tagA", "tagB", "recA", "recB"])]
    ge = 0
    for _ in range(B):
        P = D.copy()
        for ix in groups:
            P.loc[ix, "call"] = RNG.permutation(P.loc[ix, "call"].to_numpy())
        c, d = concord(P)
        ge += (c - d) >= stat
    return obs, (ge + 1) / (B + 1)


def main(retag, matches):
    df = pd.read_csv(retag, low_memory=False); df["row"] = df.index + 2; df = df.set_index("row")
    M = pd.read_csv(matches); M["pair"] = list(zip(M.tagA, M.tagB))
    M["focA"] = df.loc[M.rowA, "Focal"].to_numpy(); M["focB"] = df.loc[M.rowB, "Focal"].to_numpy()
    M["ipiA"] = [S.view_ipi(df.loc[r]) for r in M.rowA]; M["ipiB"] = [S.view_ipi(df.loc[r]) for r in M.rowB]
    mr = set(M.rowA) | set(M.rowB)
    sig = {}
    for tag, g in df.groupby("Tag"):
        g = g[(g.Focal == 1) & (~g.index.isin(mr))]
        v = np.array([S.view_ipi(r) for _, r in g.iterrows()]); v = v[np.isfinite(v)]
        if len(v) >= 10: sig[tag] = float(np.median(v))
    held = M[M.pair.isin(S.HELD)]
    dev = M[M.pair.isin(S.DEV)]

    print("P1 signature gaps |sigA-sigB| (ms):")
    for p in sorted(S.DEV | S.HELD):
        print(f"  {p}: {abs(sig.get(p[0], np.nan) - sig.get(p[1], np.nan)):.4f}")

    print("P2 delta sensitivity on held-out (R2 joint): decided / contradictions / arrival conc-disc")
    for d in S.GRID:
        H = calls(held, sig, d)
        n = int(H.call.isin(["A", "B", "X"]).sum()); k = int((H.call == "X").sum())
        print(f"  delta {d:.3f}: {n} / {k} / {concord(H)}  by pair:",
              {f"{p[0][-4:]}/{p[1][-4:]}": (int(g.call.isin(['A','B','X']).sum()), int((g.call=='X').sum()))
               for p, g in H.groupby('pair')})

    H = calls(held, sig, 0.025)
    print("P3 leave one held-out date out (delta 0.025):")
    for drop in ["01-04-2015", "19-03-2015", "29-04-2014"]:
        G = H[H.date != drop]
        n = int(G.call.isin(["A", "B", "X"]).sum()); k = int((G.call == "X").sum())
        print(f"  without {drop}: decided {n} on {G[G.call.isin(['A','B','X'])].date.nunique()} dates, "
              f"contradictions {k}, arrival {concord(G)}")

    print("P4 per-excerpt offset gap, median(B-call offsets) - median(A-call offsets), ms (expected > 0)")
    for lab, X in [("R2 held", H), ("R1 held", held.assign(call=[
            "X" if (a == 1 and b == 1) else "A" if a == 1 else "B" if b == 1 else "U"
            for a, b in zip(held.focA, held.focB)])), ("R2 dev", calls(dev, sig, 0.025))]:
        for key, g in X.groupby(["tagA", "tagB", "recA", "recB"]):
            a = g[g.call == "A"].offset; b = g[g.call == "B"].offset
            if len(a) and len(b):
                print(f"  {lab} {key[2]}~{key[3]} nA {len(a)} nB {len(b)} gap {1000*(b.median()-a.median()):+.2f} "
                      f"A-span {1000*(a.max()-a.min()):.2f} B-span {1000*(b.max()-b.min()):.2f} "
                      f"time A {a.index.size and g[g.call=='A'].tA.min():.0f}-{g[g.call=='A'].tA.max():.0f} "
                      f"B {g[g.call=='B'].tA.min():.0f}-{g[g.call=='B'].tA.max():.0f}")

    print("P5 within-excerpt call-permutation null for arrival (conc-disc), 2000 perms")
    for lab, X in [("R2 held", H), ("R2 dev", calls(dev, sig, 0.025))]:
        obs, p = perm_null(X)
        print(f"  {lab}: observed {obs}, one-sided p {p:.4f}")

    print("P6 R2 vs R1 on held-out codas decided by both")
    r1 = np.where((held.focA == 1) & (held.focB == 1), "X", np.where(held.focA == 1, "A", np.where(held.focB == 1, "B", "U")))
    both = (np.isin(H.call, ["A", "B"])) & (np.isin(r1, ["A", "B"]))
    print(f"  both single-decided {int(both.sum())}, agree {int((H.call.to_numpy()[both] == r1[both]).sum())}")
    xr = (H.call.to_numpy() != "U") & (r1 == "X")
    print(f"  R1 double credits that R2 decides: {int(xr.sum())} -> R2 calls {pd.Series(H.call.to_numpy()[xr]).value_counts().to_dict()}")
    print("  R1 double credits by held pair:", pd.Series(r1).groupby(held.pair.to_numpy()).apply(lambda s: int((s == 'X').sum())).to_dict())


if __name__ == "__main__":
    main(*sys.argv[1:])
