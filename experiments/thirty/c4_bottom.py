"""Post-score, exploratory: does C4's bottom-only subset survive its own synchrony control?

Written after the frozen score (commit 79cf7d2a) showed the no-vote 'bottom only' line at p .0008
on four units. It reuses c4.py unchanged and asks the question C4 asked of the whole score:
do A's own phase changes predict the end of B's bottom phase as well as A's codas do? Then, after
seeing that three of the four callers were descending, the middle of A's descents as events; a
null over the real dates only; and a null with as many units per date as the real data (a wrong
clock gives several bottom units per date, the real data one or two, and their mean varies less).

    python3 -I experiments/thirty/c4_bottom.py "$D"
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import c4  # noqa: E402

BOTTOM = lambda u: u["phase"] == "bottom"  # noqa: E731


def descents(P):
    """Rival events, chosen after seeing that 3 of the 4 callers were descending: the midpoint in time of
    each of A's descents, with C4's own exclusions (078c cut, 30 s around skips)."""
    out = []
    for A, B, d, off, _ in P["move"]:
        ra = P["recv"][A]
        m = ra["phase"] == 1
        tA = c4.click_time(A, (ra["start"][m] + ra["end"][m]) // 2)
        ok = [t for t in tA if not (A == "sw15_078c" and t > c4.CUT_078C or B == "sw15_078c" and t + d * off > c4.CUT_078C
                                    or c4.c.near_skip(A, t) or c4.c.near_skip(B, t + d * off))]
        out.append((A, B, d, off, np.array(ok)))
    return out


def main(root):
    P = c4.prepare(root)
    recv, dates = P["recv"], sorted({A[:8] for A, *_ in P["coda"]})
    shifts = c4.SHIFT
    real = [u for u in c4.units(0, P["coda"], recv)[0] if BOTTOM(u)]
    mv = [u for u in c4.units(0, P["move"], recv)[0] if BOTTOM(u)]
    T = c4.table([c4.units(k, P["coda"], recv)[0] for k in shifts], dates, keep=BOTTOM)
    M = c4.table([c4.units(k, P["move"], recv)[0] for k in shifts], dates, keep=BOTTOM)
    obs, mo = c4.per_date(real, dates, c4.U4), c4.per_date(mv, dates, c4.U4)
    s, sm = c4.S(obs)[0], c4.S(mo)[0]
    n = np.array([np.isfinite(r).sum() for r in T])
    print(f"bottom units: coda {len(real)}, A phase change {len(mv)}; wrong clocks with a bottom unit {np.mean(n > 0):.1%}")
    for u in real:
        print(f"  {u['tag']} <- {u['A']}: R {u['ev']:.0f} s, comparisons {np.round(u['comps']).astype(int).tolist()}, U {c4.U4(u):.3f}")
    print(f"S_coda {s:.4f}, p {c4.p_of(c4.S(T), s):.4f}; S_move {sm:.4f}, p {c4.p_of(c4.S(M), sm):.4f}")
    d, dn = s - sm, c4.S(T) - c4.S(M)
    q95 = np.nanquantile(dn, .95)
    print(f"S_coda - S_move {d:+.4f}, 95th null {q95:.4f}, p {c4.p_of(dn, d):.4f}: "
          f"{'specific to the coda' if d > q95 else 'synchrony, not coda'}")
    for u in real:                                  # what the caller was doing at its coda
        A, B, d, off, _ = next(e for e in P["coda"] if e[0] == u["A"] and e[1] == u["tag"])
        ia = int(np.floor(10 * c4.c.sensor_time(A, c4.click_time(B, u["i"]) - d * off)))
        ra, rb = recv[A], recv[B]
        ja = np.searchsorted(ra["start"], ia, "right") - 1
        ph = c4.PHASES[ra["phase"][ja]] if ja >= 0 and ia < ra["end"][ja] else "outside an episode"
        print(f"  caller {A} at its coda: {ph}, depth {ra['d0'][ia]:.0f} m, v {ra['v'][ia]:+.2f} m/s; "
              f"listener {B} depth {rb['d0'][u['i']]:.0f} m, {u['el'] / 10:.0f} s into its bottom phase")
    have = [j for j, x in enumerate(obs) if np.isfinite(x)]    # C6 lesson: wrong clocks may average other dates
    for j in have:
        col = T[:, j]
        print(f"  {dates[j]}: S {obs[j]:.4f}, bottom unit at {np.isfinite(col).mean():.1%} of wrong clocks, "
              f"null mean {np.nanmean(col):.4f}, own p {c4.p_of(col, obs[j]):.4f}")
    same = np.nanmean(T[:, have], 1)                          # null over the real dates only
    print(f"composition-matched: draws with all {len(have)} dates {np.isfinite(T[:, have]).all(1).mean():.1%}, "
          f"null mean {np.nanmean(same):.4f}, p {c4.p_of(same, s):.4f}")
    # Count-matched null: a wrong clock gives many bottom units per date, the real data one or two, so draw
    # as many null units per date as the real data has, from all wrong clocks pooled.
    nulls = [c4.units(k, P["coda"], recv)[0] for k in shifts]
    pool = {dates[j]: np.array([c4.U4(u) for us in nulls for u in us if BOTTOM(u) and u["date"] == dates[j]]) for j in have}
    want = {dates[j]: sum(u["date"] == dates[j] for u in real) for j in have}
    rng = np.random.default_rng(429)
    draws = np.mean([[rng.choice(pool[d], want[d]).mean() for _ in range(9999)] for d in pool], 0)
    print("count-matched: null units per wrong clock " +
          ", ".join(f"{d} {len(pool[d]) / len(shifts):.1f} (real {want[d]})" for d in pool) +
          f"; null mean {draws.mean():.4f}, p {c4.p_of(draws, s):.4f}")
    for d in pool:
        print(f"  {d}: share of single null units with U at least the real ones: " +
              ", ".join(f"{np.mean(pool[d] >= c4.U4(u)):.3f}" for u in real if u["date"] == d))
    P["desc"] = descents(P)
    dv = [u for u in c4.units(0, P["desc"], recv)[0] if BOTTOM(u)]
    Dn = c4.table([c4.units(k, P["desc"], recv)[0] for k in shifts], dates, keep=BOTTOM)
    sd = c4.S(c4.per_date(dv, dates, c4.U4))[0]
    dd, ddn = s - sd, c4.S(T) - c4.S(Dn)
    print(f"rival, A's mid-descent ({len(dv)} bottom units): S {sd:.4f}, p {c4.p_of(c4.S(Dn), sd):.4f}; "
          f"S_coda - S_desc {dd:+.4f}, 95th null {np.nanquantile(ddn, .95):.4f}, p {c4.p_of(ddn, dd):.4f}")
    print(f"null S_coda: median {np.nanmedian(c4.S(T)):.4f}, share of draws at 1.0 {np.nanmean(c4.S(T) >= 1):.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
