"""Independent recount of the S02 missed-click verdict (no code shared with closing.py).

Reads the Pacific CSV with pandas, uses nclicks for the number of gaps, and
rebuilds eligibility, trigger, peers, the missed-click flag and the date
bootstrap from the written rules in experiments/w01-missed-click-plan.md and
discoveries/closing.md.

Post hoc after the second independent review it also recomputes, with its own
code and its own random numbers, every figure of w01_missed_click.py
--sensitivity --posthoc and of w01_missed_click_review.py: variant intervals,
planted-omission recall and medians in four populations, the lattice check,
leave one date out both ways, the share ending on the trigger, the clan groups
and the full three-way decision rule. Saved output:
w01-missed-click-recount-output.txt.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def pace_of(g):
    q = g[:8]
    if len(q) < 8 or q.min() < 0.015 - 1e-9 or q[:2].max() > 0.23 + 1e-9:
        return None
    j = 1 if q[1] > q[0] else 0
    window = q[j + 1:j + 7] if q[j] >= 0.1 - 1e-9 else q[:6]
    p = float(np.median(window))
    return p if 0.03 <= p <= 0.06 else None


def first(g):
    """Number of gaps up to and including the first gap >= 0.1 s from gap 8 on."""
    idx = np.nonzero(g[7:] >= 0.1)[0]
    return int(idx[0]) + 8 if len(idx) else None


def flag_of(T, B, N):
    if N is None:
        return 0.8 <= T / (2 * B) <= 1.2
    return N <= 1.25 * B and 0.8 <= T / (B + N) <= 1.2


def loose_of(T, B, N):
    if N is None:
        return 0.7 <= T / (2 * B) <= 1.3
    return N <= 1.5 * B and 0.7 <= T / (B + N) <= 1.3


def matched_stats(sub):
    m = sub.dropna(subset=["ref"])
    o, e = int(m.hit.sum()), float(m.ref.sum())
    return o, len(m), e, (o - e) / len(m)


def boot_ci(sub, rng, draws):
    m = sub.dropna(subset=["ref"])
    vals = (m.hit - m.ref).groupby(m.date).sum().to_numpy()
    b = np.array([rng.choice(vals, len(vals)).sum() for _ in range(draws)])
    lo, hi = np.percentile(b, [2.5, 97.5])
    return lo, hi, len(vals)


def verdict(full, full_lo, kept, kept_lo):
    share = kept / full if full > 0 else float("nan")
    if full_lo <= 0:
        return "NO VERDICT (full-set interval includes 0)"
    if share >= 0.5 and kept_lo > 0:
        return "RIVAL DOES NOT ACCOUNT FOR THE ADVANTAGE"
    if kept <= 0 or (share < 0.5 and kept_lo <= 0):
        return "RIVAL ACCOUNTS FOR THE ADVANTAGE"
    return "NO VERDICT"


def main(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert digest == SHA, "S02 checksum differs"
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    ici = [c for c in df.columns if c.startswith("ICI")]
    calls = []
    for _, r in df.iterrows():
        n = int(r["nclicks"]) - 1
        g = r[ici].to_numpy(dtype=float)[:n]
        if n < 8:
            continue
        p = pace_of(g)
        if p is not None:
            calls.append((r["date"], g, p, f"{r['clan_name']} {r['loc']} {r['year']}"))
    print("eligible", len(calls))
    rows = []
    for d, g, p, grp in calls:
        k = first(g)
        if k is None:
            continue
        left = len(g) - k
        T, B = g[k - 1], g[k - 2]
        N = g[k] if left > 0 else None
        e0 = g[:k].sum()
        cand = []
        for d2, h, p2, _ in calls:
            if d2 != d or len(h) < k or h[7:k].max() >= 0.1:
                continue
            dt, dp = abs(h[:k].sum() - e0), abs(p2 - p)
            if dt <= 0.1 and dp <= 0.01:
                cand.append((dt + 4 * dp, len(h) - k <= 2))
        ref = None
        if cand:
            cand.sort(key=lambda c: c[0])
            ref = float(np.mean([c[1] for c in cand[:3]]))
        L = float(np.median(g[k - 4:k - 1]))
        rows.append((d, left <= 2, flag_of(T, B, N), ref, left, T / B,
                     N / B if N is not None else np.nan, T, B,
                     N if N is not None else np.nan, L, grp))
    t = pd.DataFrame(rows, columns=["date", "hit", "flag", "ref", "left", "tb", "nb",
                                    "trig", "bef", "nxt", "L", "group"])
    has_n = t.nb.notna()
    # Post hoc after the first review: breakdown, sensitivity variants, planted control.
    print("flagged by remaining (0,1,2,3+):",
          [f"{int(t.flag[t.left.clip(upper=3) == j].sum())}/{int((t.left.clip(upper=3) == j).sum())}"
           for j in range(4)])
    looser = np.where(has_n, (t.tb / (1 + t.nb)).between(0.7, 1.3) & (t.nb <= 1.5),
                      (t.tb / 2).between(0.7, 1.3))
    two = t.flag | np.where(has_n, (t.tb / (2 + t.nb)).between(0.8, 1.2) & (t.nb <= 1.25),
                            (t.tb / 3).between(0.8, 1.2))
    variants = (("looser", looser), ("two missed", two), ("T/B>=1.6", t.tb >= 1.6))
    base = matched_stats(t)[3]
    for name, drop in variants:
        m = t[~np.asarray(drop, dtype=bool)].dropna(subset=["ref"])
        adv = (m.hit.sum() - m.ref.sum()) / len(m)
        print(f"variant {name}: dropped {int(np.asarray(drop, dtype=bool).sum())}, "
              f"kept {int(m.hit.sum())}/{len(m)} vs {m.ref.sum():.2f}, share {adv / base:.2f}")
    fired = {True: [0, 0], False: [0, 0]}
    for d, g, p, _ in calls:
        if np.any(g[7:] >= 0.1):
            continue
        for i in range(8, len(g) - 1):
            h = np.concatenate([g[:i], [g[i] + g[i + 1]], g[i + 2:]])
            hit_idx = np.nonzero(h[7:] >= 0.1)[0]
            if not len(hit_idx) or int(hit_idx[0]) + 7 != i:
                continue
            T, B = h[i], h[i - 1]
            after = len(h) > i + 1
            f = (h[i + 1] <= 1.25 * B and 0.8 <= T / (B + h[i + 1]) <= 1.2) if after \
                else 0.8 <= T / (2 * B) <= 1.2
            fired[after][0] += int(f)
            fired[after][1] += 1
    print("planted control flag fires: click follows %d/%d, fused gap last %d/%d"
          % (*fired[True], *fired[False]))
    print("forecasts", len(t), "hits", int(t.hit.sum()), "flagged", int(t.flag.sum()))
    rng = np.random.default_rng(20261222)
    out = {}
    for name, sub in (("full", t), ("kept", t[~t.flag])):
        o, n, e, adv = matched_stats(sub)
        lo, hi, nd = boot_ci(sub, rng, 5000)
        out[name] = (adv, lo)
        print(f"{name}: matched {o}/{n} vs {e:.2f}, adv/case {adv:.4f}, "
              f"dates {nd}, bootstrap 95% [{lo:.2f}, {hi:.2f}]")
    share = out["kept"][0] / out["full"][0]
    print(f"retained share {share:.3f}; verdict {verdict(*out['full'], *out['kept'])}")

    # Post hoc after the second review. A second generator keeps the figures above unchanged.
    rng2 = np.random.default_rng(7)
    print("\nvariant intervals (own bootstrap, 5,000 draws):")
    for name, drop in variants:
        sub = t[~np.asarray(drop, dtype=bool)]
        lo, hi, nd = boot_ci(sub, rng2, 5000)
        print(f"  {name}: [{lo:.2f}, {hi:.2f}] on {nd} dates")
    m = t.dropna(subset=["ref"])
    excess = (m.hit - m.ref)
    z = m.left == 0
    print(f"matched ending on the trigger {int(z.sum())}/{len(m)}, O-E {excess[z].sum():.2f} "
          f"of {excess.sum():.2f}; removed by the flag {int(m.flag.sum())}, O-E {excess[m.flag].sum():.2f}")
    zs = z & (m.tb < 1.6)
    print(f"  ending on the trigger with T/B < 1.6: {int(zs.sum())}, O-E {excess[zs].sum():.2f}")
    s12 = t[t.left.isin([1, 2])]
    snap = s12[s12.nxt <= 1.25 * s12.bef]
    both = snap[(snap.trig / (snap.bef + snap.nxt)).between(0.8, 1.2)]
    print(f"one or two left {len(s12)}: snap back {len(snap)}, snap back and sum within 20% {len(both)}")
    a = t[has_n]
    ts = a.trig / (a.bef + a.nxt)
    print(f"real, click follows {len(a)}: median N/B {a.nb.median():.2f}, median T/(B+N) {ts.median():.2f}, "
          f"in [0.8, 1.2] {int(ts.between(0.8, 1.2).sum())}")

    pops = {}
    for d, g, p, _ in calls:
        k = first(g)
        if k is None:
            spots = [("untriggered", i) for i in range(8, len(g) - 1)]
        else:
            spots = [("before trigger", i) for i in range(8, k - 2)]
            if len(g) == k and k - 2 >= 8:
                spots.append(("last gap", k - 2))
        for name, i in spots:
            h = np.concatenate([g[:i], [g[i] + g[i + 1]], g[i + 2:]])
            if first(h) != i + 1:
                continue
            N = h[i + 1] if len(h) > i + 1 else None
            pops.setdefault((name, N is not None), []).append((h[i], h[i - 1], N))
    print("planted omissions (frozen / looser / T/B>=1.6 caught; medians):")
    for (name, after), xs in sorted(pops.items()):
        T, B = np.array([x[0] for x in xs]), np.array([x[1] for x in xs])
        line = (f"  {name}, {'click follows' if after else 'fused gap last'}: n {len(xs)}, "
                f"{sum(flag_of(*x) for x in xs)} / {sum(loose_of(*x) for x in xs)} / "
                f"{int((T / B >= 1.6).sum())}, median T/B {np.median(T / B):.2f}")
        if after:
            N = np.array([x[2] for x in xs])
            line += (f", N/B {np.median(N / B):.2f}, N<=1.25B {int((N <= 1.25 * B).sum())}, "
                     f"T/(B+N) {np.median(T / (B + N)):.2f}, in [0.8, 1.2] "
                     f"{int(((T / (B + N) >= 0.8) & (T / (B + N) <= 1.2)).sum())}")
        print(line)

    print("lattice (L = median of the three gaps before the trigger; own bootstrap, 5,000 draws):")
    for kind, col in (("T", t.trig), ("N", t.nxt)):
        r = (col / t.L).dropna()
        c = pd.Series(np.cos(2 * np.pi * r.to_numpy()), index=r.index)
        per = [c[t.loc[r.index, "date"] == d].to_numpy() for d in sorted(t.loc[r.index, "date"].unique())]
        b = [np.concatenate([per[j] for j in rng2.integers(0, len(per), len(per))]).mean()
             for _ in range(5000)]
        lo, hi = np.percentile(b, [2.5, 97.5])
        near = int((np.abs(r - np.round(r)) <= 0.1).sum())
        print(f"  {kind}/L n {len(r)}: mean cos {c.mean():+.3f} [{lo:+.3f}, {hi:+.3f}], within 0.1 {near}")

    kept = t[~t.flag]
    full_adv = matched_stats(t)[3]
    cross, like = [], []
    for d in sorted(m.date.unique()):
        k_adv = matched_stats(kept[kept.date != d])[3]
        f_adv = matched_stats(t[t.date != d])[3]
        cross.append((k_adv / full_adv, k_adv, d))
        like.append((k_adv / f_adv, k_adv, f_adv, d))
    c0, l0 = min(cross), min(like)
    print(f"leave one date out: lowest kept {c0[1]:.4f} without {c0[2]} = {c0[0]:.2f} of the all-dates full; "
          f"like for like lowest share {l0[0]:.2f} without {l0[3]} ({l0[1]:.4f} / {l0[2]:.4f})")
    d = l0[3]
    for name, sub in (("full", t), ("kept", kept)):
        o, n, e, adv = matched_stats(sub[sub.date != d])
        lo, hi, nd = boot_ci(sub[sub.date != d], rng2, 5000)
        print(f"  {name} without {d}: {o}/{n} vs {e:.2f}, adv/case {adv:.4f}, [{lo:.2f}, {hi:.2f}] on {nd} dates")
    print(f"  {d} alone: O-E {excess[m.date == d].sum():.2f}")
    print("clan, place, year with |O-E| >= 0.5 (matched, O-E, flagged, median T/B):")
    g = m.assign(ex=excess).groupby("group")
    tab = pd.DataFrame({"n": g.size(), "ex": g.ex.sum(), "flag": g.flag.sum(), "tb": g.tb.median()})
    for name, r in tab[tab.ex.abs() >= 0.5].sort_values("ex", ascending=False).iterrows():
        print(f"  {name}: {int(r.n)}, {r.ex:+.2f}, {int(r.flag)}, {r.tb:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
