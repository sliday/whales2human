"""A6 · Moving toward a companion's depth after it interrupts its search clicking. Frozen plan:
thirty/plans.md (A6, with A-common C1-C11 under A1); shared rules: ../thirty-plan.md. A-common
helpers come from a4.py.

  OMP_NUM_THREADS=1 python -I experiments/thirty/a6.py <D> --selftest | --calibrate | --score

--calibrate touches the 2,162 wrong clocks only. --score runs the true clock once.

Choices made before scoring
- Partner interruptions and pseudo-events within 30 s of a partner bad time (shared clicks and
  skips, the C5 set of a4.bad_times) are dropped at every clock: the shared rule leaves shared
  clicks out with 30 s on either side, and this keeps the event set the same at every clock.
- Pseudo-events: on the partner's U list, the click nearest each multiple of 30 s of the partner
  clock, kept if no U gap of 3 s or more starts or ends within 30 s of it, its 5 preceding U gaps
  have a median in [0.25, 1.5] s and its depth is at least 100 m (as d_p); t = click + 3 s + m + w,
  then scored exactly as the interruptions. The contrast uses the dates that qualify for T.
- d_L(x): depth of the listener's raw click nearest x, if within 2 s (inclusive); on 091a the S06
  depth at round(10 x sensor_time(x)). d_p on 091a likewise.
- Plant (C9): delta added to every eligible Y at the pretend clock. A pretend clock at which the
  test would abstain (under 5 dates with 30 events) counts as no pass.
- No-vote variants in --score: horizons 30 s and 120 s (Y rescaled to m per min, the bad-time
  span is [t-h-30, t+h+30], coverage [t-h, t+h]), distance band 50-150 m, without sw19_241, the
  buzz dates (140, 241, 215) and the 2014-2015 dates apart. The withdrawn draft D4 design on the
  buzz dates is not implemented here.
- 'Dates with eligible units' and per-date p as in a4.py.
Deviations from the plan
- None.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a4 import (SYN, any_in, bad_times, by_date, c, directions, fmt, joint, last_line, nc, null_summary,  # noqa: E402
                pooled, power, segments, test, verdict)

NULL = np.array(c.WRONG, float)
RULES = ("[t-h, t+h] outside joint coverage", "listener under 5 U clicks in [t-10, t)",
         "listener bad time in [t-h-30, t+h+30]", "listener depth missing at t-h, t or t+h", "distance outside 50-300 m")


def depth_of(tag, R, p091):
    """d(x): depth listed with the raw click nearest x if within 2 s, else nan; on 091a the S06 depth."""
    if tag == "sw15_091a":
        def f(x):
            i = np.rint(10 * c.sensor_time(tag, x))
            ok = (i >= 0) & (i < len(p091))
            return np.where(ok, p091[np.clip(i, 0, len(p091) - 1).astype(int)], np.nan)
        return f
    t, z = R

    def f(x):
        i = np.clip(np.searchsorted(t, x), 1, len(t) - 1)
        j = np.where(x - t[i - 1] <= t[i] - x, i - 1, i)
        return np.where(np.abs(t[j] - x) <= 2, z[j], np.nan)
    return f


def steady(U, j):
    """The 5 U gaps before click j have a median in [0.25, 1.5] s."""
    j = j[j >= 5]
    g = np.diff(U)
    med = np.median(np.stack([g[j - i] for i in range(1, 6)]), 0) if len(j) else np.array([])
    return j[(med >= .25) & (med <= 1.5)]


def interruptions(U):
    """Last U click before a U gap of 3 s or more, after steady clicking."""
    return U[steady(U, np.flatnonzero(np.diff(U) >= 3))]


def pseudo(U):
    """U clicks nearest each multiple of 30 s, at least 30 s from every U gap of 3 s or more, after steady clicking."""
    gs = np.flatnonzero(np.diff(U) >= 3)
    grid = np.arange(np.ceil(U[0] / 30) * 30, U[-1], 30)
    j = np.clip(np.searchsorted(U, grid), 1, len(U) - 1)
    j = np.unique(np.where(grid - U[j - 1] <= U[j] - grid, j - 1, j))
    a, b = np.r_[U[gs], np.inf], np.r_[-np.inf, U[gs + 1]]     # gap starts and ends, padded
    after = a[np.searchsorted(a, U[j], "left")] - U[j]        # to the next gap start
    before = U[j] - b[np.searchsorted(b, U[j], "right") - 1]   # since the last gap end
    return U[steady(U, j[(after >= 30) & (before >= 30)])]


def evaluate(dirs, bad, clocks, names, p091, events=interruptions, h=60, band=(50, 300)):
    """Eligible (partner event, clock) pairs: clock index, date index, Y, v0 (m per min), distance |d_L(t) - d_p|;
    and the number dropped by each rule over all clocks."""
    out, drop = [], np.zeros(len(RULES), int)
    for date, Ln, Pn, RL, RP, m in dirs:
        dP, dL, UL = depth_of(Pn, RP, p091), depth_of(Ln, RL, p091), nc.usual(RL[0])
        s = events(nc.usual(RP[0]))
        dp = dP(s)
        keep = (dp >= 100) & ~any_in(bad.get(Pn, []), s - 30, s + 30)
        s, dp = s[keep], dp[keep]
        lo, hi = joint(RL, RP, m, clocks)
        badL = bad.get(Ln, [])
        for c0 in range(0, len(clocks), 256):
            k = np.tile(np.arange(c0, min(c0 + 256, len(clocks))), len(s))
            e = np.repeat(np.arange(len(s)), len(k) // max(len(s), 1))
            t = s[e] + 3 + m + clocks[k]
            d0, d1, dm = dL(t), dL(t + h), dL(t - h)
            dist = np.abs(d0 - dp[e])
            code = np.zeros(len(t), int)
            for r, ok in enumerate([(t - h >= lo[k]) & (t + h <= hi[k]),
                                    np.searchsorted(UL, t, "left") - np.searchsorted(UL, t - 10, "left") >= 5,
                                    ~any_in(badL, t - h - 30, t + h + 30), np.isfinite(d0 + d1 + dm),
                                    (dist >= band[0]) & (dist <= band[1])], 1):
                code[(code == 0) & ~ok] = r
            drop += np.bincount(code, minlength=len(RULES) + 1)[1:]
            ok = code == 0
            sg = np.sign(dp[e] - d0)[ok] * 60 / h
            v, v0 = sg * (d1 - d0)[ok], sg * (d0 - dm)[ok]
            out.append((k[ok], np.full(ok.sum(), names.index(date)), np.clip(v - v0, -100, 100), v0, dist[ok]))
    return [np.concatenate(v) for v in zip(*out)], drop


def table(res, nk, nd, keep=None):
    (k, d, y, v0, dist), _ = res
    keep = np.ones(len(k), bool) if keep is None else keep(dist)
    return by_date(k[keep], d[keep], y[keep], nk, nd)


def calibrate(dirs, bad, names, p091):
    print("A6 calibration: the 2,162 wrong clocks only, nothing at the true clock.")
    for date, Ln, Pn, RL, RP, m in dirs:
        U = nc.usual(RP[0])
        print(f"  {Pn} -> {Ln}: partner interruptions {len(interruptions(U))}, pseudo-events {len(pseudo(U))} (before the depth filter)")
    nk, nd, every = len(NULL), len(names), np.ones(len(names), bool)
    res = evaluate(dirs, bad, NULL, names, p091)
    (k, d, y, v0, dist), drop = res
    print("mean events per wrong clock dropped by rule: " + "; ".join(f"{r}: {x / nk:.1f}" for r, x in zip(RULES, drop)))
    D, n = table(res, nk, nd)
    null_summary(D, n, names, every, 30, 5, 0)
    Dp, npse = table(evaluate(dirs, bad, NULL, names, p091, pseudo), nk, nd)
    print("pseudo-events:")
    null_summary(Dp, npse, names, every, 30, 5, 0)
    Q = np.median(n, 0) >= 30
    C = pooled(D, Q, slice(None)) - pooled(Dp, Q, slice(None))
    print(f"contrast T - T_pseudo at wrong clocks: mean {C.mean():+.3f}, sd {C.std():.3f}, 95th {np.quantile(C, .95):+.3f}")
    picks = np.random.default_rng(429).choice(nk, 40, replace=False)
    print("descriptive: contrast p < .05 when delta is added to the interruptions only: " + ", ".join(
        f"delta {x}: {np.mean([c.p_upper(np.delete(C, i), C[i] + x) < .05 for i in picks]):.0%}" for x in (3, 6, 12)))
    V, _ = by_date(k, d, v0, nk, nd)
    print("mean v0 per date at wrong clocks (m per min): " + ", ".join(f"{x} {np.nanmean(V[:, i]):+.2f}" for i, x in enumerate(names)))
    print("planted approach, delta m per min added to every eligible Y (power at .05 / .0017):")
    got = power(k, d, y, y, nk, nd, 30, 5, 0, (0, 3, 6, 12), lambda x, y, u, delta: x + delta)
    print(f"required: power at delta = 6 >= 80% -> {'met' if got[2, 0] >= .8 else 'NOT met'}")


def score(dirs, bad, names, p091):
    nk, nd = len(NULL) + 1, len(names)
    run = {}
    for key, events, h in ("real", interruptions, 60), ("pseudo", pseudo, 60), ("h30", interruptions, 30), ("h120", interruptions, 120):
        (true, drop), (null, _) = (evaluate(dirs, bad, w, names, p091, events, h) for w in (np.r_[0.], NULL))
        null[0] = null[0] + 1                          # row 0 is the true clock, rows 1.. the wrong clocks
        run[key] = [np.r_[x, z] for x, z in zip(true, null)], drop
    (k, d, y, v0, dist), drop0 = run["real"]
    t0 = k == 0
    print(f"A6 score. Eligible partner interruptions x listeners at the true clock: {t0.sum()}; dropped: "
          + "; ".join(f"{r}: {x}" for r, x in zip(RULES, drop0)))
    D, n = table(run["real"], nk, nd)
    Q, result = verdict("A6", names, D, n, 30, 5, 0)
    Dp, npse = table(run["pseudo"], nk, nd)
    C = pooled(D, Q, slice(1, None)) - pooled(Dp, Q, slice(1, None)) if Q.any() else np.full(nk, np.nan)
    print(f"pseudo-event contrast (required p < .05): T - T_pseudo {C[0]:+.3f}, "
          f"p {fmt(c.p_upper(C[1:], C[0]) if np.isfinite(C[0]) else np.nan)}; "
          f"pseudo-events at the true clock {npse[0, Q].sum()}")
    V, _ = by_date(k, d, v0, nk, nd)
    print("mean v0 per date, true clock vs wrong clocks (descriptive): " + ", ".join(
        f"{x} {V[0, i]:+.2f} ({np.nanmean(V[1:, i]):+.2f} +- {np.nanstd(V[1:, i]):.2f})" for i, x in enumerate(names)))
    print("No vote:")
    for label, (Dx, nx) in (("horizon 30 s", table(run["h30"], nk, nd)), ("horizon 120 s", table(run["h120"], nk, nd)),
                            ("distance 50-150 m", table(run["real"], nk, nd, lambda x: x <= 150))):
        T2, p2 = test(Dx, nx[0] >= 30)
        print(f"  {label}: T {T2:+.3f}, p {fmt(p2)}, dates {np.sum(nx[0] >= 30)}")
    for label, keep in (("without sw19_241", lambda x: x != "sw19_241"), ("buzz dates 140, 241, 215", lambda x: x[2:4] in ("18", "19", "21")),
                        ("2014-2015 dates", lambda x: x[2:4] in ("14", "15"))):
        T2, p2 = test(D, Q & np.array([keep(x) for x in names]))
        print(f"  {label}: T {T2:+.3f}, p {fmt(p2)}")
    print(result)


def synth(rng, follow, span=10000.):
    """Dates with tags A (listener, about 400 m) and B (partner, 600 m; B's clock + 1000 s = A's clock).
    B clicks every 0.8 s with 4-s gaps about once a minute. With `follow`, A moves 12 m toward B over
    the 60 s after each gap has lasted 3 s, and drifts back over the next minutes (time constant 300 s)."""
    segs = []
    for i in range(len(SYN)):
        gb = np.where(rng.random(int(span / .8)) < 1 / 75, 4., .8)
        tb = np.cumsum(gb)
        ta = np.arange(0, span + 1000, .7)
        za = 400 + 60 * np.sin(2 * np.pi * ta / 2400)
        if follow:
            for t in tb[:-1][gb[1:] > 3] + 3 + 1000:
                za += 12 * np.clip((ta - t) / 60, 0, 1) * np.exp(-np.maximum(ta - t - 60, 0) / 300)
        segs.append((SYN[i], f"A{i}", f"B{i}", 1000., (ta, za), (tb, np.full(len(tb), 600.))))
    return segs


def selftest():
    U = np.r_[np.arange(0, 100, .8), np.arange(105, 200, .8)]
    assert np.allclose(interruptions(U), [U[np.argmax(np.diff(U) > 3)]])
    ps = pseudo(U)
    assert len(ps) and np.all((ps < 99.2 - 30) | (ps > 135)), ps
    f = depth_of("x", (np.array([10., 20.]), np.array([1., 2.])), None)
    assert np.allclose(f(np.array([11.9, 16., 21.])), [1., np.nan, 2.], equal_nan=True)
    clocks = np.r_[0., NULL[::6]]
    for follow, want in (True, lambda p: p <= .005), (False, lambda p: p > .05):
        segs = synth(np.random.default_rng(7), follow)
        names = sorted({s[0] for s in segs})
        res = evaluate(directions(segs), {}, clocks, names, None)
        _, result = verdict("A6", names, *table(res, len(clocks), len(names)), 30, 5, 0)
        print(result)
        assert want(float(result.split("p=")[1].split()[0])), result
    line = last_line(score, directions(synth(np.random.default_rng(7), True)), {}, list(SYN), None)
    print("score path on synthetic data:", line)
    assert line.startswith("RESULT A6 p=0.00") and "abstain=no" in line, line
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    segs = segments(D)
    names = sorted({s[0] for s in segs})
    args = directions(segs), bad_times(segs), names, c.sensors(D, "sw15_091a")["p"]
    {"--calibrate": calibrate, "--score": score}[mode](*args)


if __name__ == "__main__":
    main(*sys.argv[1:3])
