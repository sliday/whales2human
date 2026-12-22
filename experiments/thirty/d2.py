"""D2 · Click onset: does a listener still at the surface leave within 100 s after its partner starts
echolocating below? Frozen plan: thirty/plans.md (D2, with D1's definitions); shared rules:
../thirty-plan.md. D-common helpers come from d1.py.

  OMP_NUM_THREADS=1 python -I experiments/thirty/d2.py <D> --selftest | --calibrate | --score

--calibrate evaluates the 2,162 wrong clocks of common.WRONG only; the true clock is never touched.
--score evaluates the true clock once, against the same wrong clocks.

Choices made before scoring
- Everything D1 defines (pairs, clock map, S06 intervals, listener rules, baseline, score, null,
  plant, reports, clock gate, skips) is taken from d1.py unchanged.
- Partner clicks: common.clicks then next_click.usual, on the click-file clock. An onset is
  placed on the partner's sensor clock with common.sensor_time (for lambda and its depth) and
  goes to the listener from its click time: + PAIRS offset, then common.sensor_time.
- Onset search: the first usual click whose sensor time lies in (D_P, U_P), U_P the arrival
  after this dive (the end of the dive's run if that arrival is undefined), and whose next 10
  gaps are all under 5 s. If that click is under 110 s after D_P the dive drops; no later click
  is tried.
- Coverage: the partner's click list must begin at or before D_P (click clock); otherwise its
  first listed click would be the start of the list, not an onset.
- Doubtful times per tag: the union over the tag's D1 pairs of usual clicks in shared runs at
  the true offset (first tag next_click.shared(x, y + off), second next_click.shared(y, x - off)),
  plus 30 s around common.SKIPS. 'A doubtful time within 60 s' is a shared click within 60 s or a
  skip within 90 s (click clock).
- Partner rules, fixed at every clock: D_P defined; coverage; an onset found; lambda >= 110 s;
  partner depth P[floor(onset)] <= 400 m; no doubtful time within 60 s of the onset; 078c onset
  at or before 16,316.25 s; 091a D_P not within 30 s of 6,432 s.
- Decoys: the other dives of the same partner with an onset found by the same search and
  lambda_i >= 110 s, |lambda_i - lambda_j| >= 30 s, without further partner rules. Anchors
  D_P(j) + s + lambda_i on the listener clock, D1 listener rules at each. The check is the mean
  over events (pooled) with at least one eligible anchor of (x - mean anchor x), at the true clock.
- No-vote checks after the score as the plan lists them: lambda >= 60 s with window (10, 50];
  onset by 5 clicks; linked units.
- The calibration also prints the plant's power with the 12-event gate ignored (descriptive): no
  wrong clock reaches 12 eligible events, so the plan's power cannot rise above 0.
Deviations from the plan
- A date qualifies with at least 1 eligible event instead of 3 (PER below), at the true clock and
  at every wrong clock alike. As planned, not one of the 2,162 wrong clocks has 3 dates with 3
  eligible events (see the calibration), so S(s) is undefined at every wrong clock and no p can
  be computed. S(s) still needs 3 qualifying dates, dates still weigh equally, and the gate at
  s = 0 (3 dates, 12 events) is unchanged. The plan's version is printed beside the score (no vote).
Reviewer fix (before scoring)
- The s = 0 gate and the plant's abstain gate had counted dates with >= 1 event (PER), which
  relaxed the plan's 'fewer than 3 dates or 12 events qualify' (a date qualifies with >= 3).
  Both now count dates with >= 3 events (d1.verdict, d1.power); only S(s) uses PER.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1  # noqa: E402
from d1 import PER_DATE, PRE, S06_PAIRS, WRONG, c, fmt, p_of, rule_counts, score, table  # noqa: E402

PER = 1                                                  # events for a date to qualify (plan: 3, see Deviations)
PARTNER = ("no departure at 5 m before the dive", "click list starts after D_P", "no listed onset in the dive",
           "lambda under 110 s", "deeper than 400 m at the onset", "doubtful time within 60 s of the onset",
           "078c after 16,316 s or 091a departure within 30 s of the skip")


def usual_clicks(D, tags):
    return {k: c.nc.usual(t) for k, (t, _) in c.clicks(D, tags).items()}


def doubtful(U, pairs):
    """Per tag: usual clicks in runs listed on both tags of a pair at the true offset."""
    bad = {}
    for (a, b), off in pairs.items():
        bad.setdefault(a, []).append(U[a][c.nc.shared(U[a], U[b] + off)])
        bad.setdefault(b, []).append(U[b][c.nc.shared(U[b], U[a] - off)])
    return {k: np.unique(np.concatenate(v)) for k, v in bad.items()}


def near_doubt(tag, bad, t):
    b = bad.get(tag, np.array([]))
    return (np.searchsorted(b, t - 60, "left") < np.searchsorted(b, t + 60, "right")) | c.near_skip(tag, t, 90)


def onsets(R, u, tag, bad, min_lag=110, nclick=10):
    """Per partner foraging dive: D_P (sensor), onset (click clock, nan if none), lambda and the partner rule code."""
    s = c.sensor_time(tag, u)
    good = np.zeros(len(u), bool)
    if len(u) > nclick:
        good[:len(u) - nclick] = np.lib.stride_tricks.sliding_window_view(np.diff(u), nclick).max(1) < 5
    gi = np.flatnonzero(good)
    dep, end = R["dep"], np.where(np.isfinite(R["arr"]), R["arr"], R["b"])
    on, code = np.full(len(dep), np.nan), np.zeros(len(dep), int)
    for j, (D, E) in enumerate(zip(dep, end)):
        i = np.searchsorted(s[gi], D, "right") if np.isfinite(D) else len(gi)
        if i < len(gi) and s[gi[i]] < E:
            on[j] = u[gi[i]]
        clicked = len(u) and np.isfinite(D) and u[0] <= (D + c.LOST_091A * (D > c.SKIP_091A) if tag == "sw15_091a" else D)
        f = np.floor(c.sensor_time(tag, on[j])) if np.isfinite(on[j]) else -1
        for r, ok in enumerate([np.isfinite(D), clicked, np.isfinite(on[j]),
                                np.isfinite(on[j]) and c.sensor_time(tag, on[j]) - D >= min_lag,
                                0 <= f < len(R["P"]) and R["P"][int(f)] <= 400,
                                not near_doubt(tag, bad, np.array([on[j]]))[0],
                                (on[j] <= PRE) if tag == "sw15_078c" else not c.near_skip(tag, D)], 1):
            if not ok:
                code[j] = r
                break
    lam = c.sensor_time(tag, on) - dep
    return dep, on, lam, code


def evaluate(R, U, bad, pairs, clocks, names, hi=100, min_lag=110, nclick=10):
    """Flat arrays over (direction, partner onset, clock): k, d, code, hit, x, decoy x (nan without an eligible
    anchor), T, U_L, D_L and the direction index."""
    out = []
    for di, (date, L, P) in enumerate(d1.directions(pairs)):
        dep, on, lam, pc = onsets(R[P], U[P], P, bad, min_lag, nclick)
        ev = np.flatnonzero(pc == 0)
        m = pairs[L, P] if (L, P) in pairs else -pairs[P, L]
        k = np.tile(np.arange(len(clocks)), len(ev))
        T = (c.sensor_time(L, on[ev] + m)[:, None] + clocks).ravel()
        code, hit, x, UL, DL = d1.listen(T, R[L], L, hi)
        # decoy anchors: (event, other lag) pairs, each at every clock
        pool = lam[np.isfinite(lam) & (lam >= min_lag)]
        e, g = np.nonzero(np.abs(pool[None, :] - lam[ev][:, None]) >= 30)
        A = ((d1.move(P, L, dep[ev][e], pairs) + pool[g])[:, None] + clocks).ravel()
        ac, _, ax, *_ = d1.listen(A, R[L], L, hi)
        row = (np.repeat(e, len(clocks)) * len(clocks) + np.tile(np.arange(len(clocks)), len(e)))[ac == 0]
        with np.errstate(invalid="ignore", divide="ignore"):
            dec = np.bincount(row, ax[ac == 0], k.size) / np.bincount(row, minlength=k.size)
        out.append((k, np.full(k.size, names.index(date)), code, hit, x, dec, T, UL, DL, np.full(k.size, di)))
    return [np.concatenate(v) for v in zip(*out)]


def decoy(k, code, x, dec, nk):
    """Per clock: mean of (x - decoy x) over eligible events with an eligible anchor, and their number."""
    b = (code == 0) & np.isfinite(dec)
    n = np.bincount(k[b], minlength=nk)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.bincount(k[b], (x - dec)[b], nk) / n, n


def partner_table(R, U, bad, pairs):
    for P in sorted(R):
        dep, on, lam, pc = onsets(R[P], U[P], P, bad)
        print(f"  {P}: foraging dives {len(dep)}, onsets kept {np.sum(pc == 0)}; dropped: "
              + "; ".join(f"{r} {np.sum(pc == i + 1)}" for i, r in enumerate(PARTNER) if np.sum(pc == i + 1))
              + (f"; kept lambda {np.min(lam[pc == 0]):.0f}-{np.max(lam[pc == 0]):.0f} s" if np.any(pc == 0) else ""))


def calibrate(R, U, bad, pairs, names):
    print("D2 calibration: the 2,162 wrong clocks only (common.WRONG), nothing at the true clock.")
    print("partner onsets (single tag, fixed at every clock):")
    partner_table(R, U, bad, pairs)
    k, d, code, hit, x, dec, *_ = evaluate(R, U, bad, pairs, WRONG, names)
    ok = code == 0
    print("mean events per wrong clock dropped by rule: "
          + "; ".join(f"{r}: {np.sum(code == i + 1) / len(WRONG):.1f}" for i, r in enumerate(d1.RULES)))
    print("as planned, a date needs 3 eligible events:")
    d1.null_report(names, k[ok], d[ok], x[ok], 3, 12)
    print(f"deviation, a date needs {PER} eligible event:")
    d1.null_report(names, k[ok], d[ok], x[ok], 3, 12, PER)
    dd, dn = decoy(k, code, x, dec, len(WRONG))
    print(f"decoy check (x - decoy x) at wrong clocks: mean {np.nanmean(dd):+.4f}, sd {np.nanstd(dd):.4f}, "
          f"median events with a decoy {np.median(dn):.0f}")
    print("planted following (miss -> hit with probability f; power at p <= .05 / .0017):")
    got = d1.power(k[ok], d[ok], hit[ok], x[ok], names, 3, 12, per=PER)
    d1.power(k[ok], d[ok], hit[ok], x[ok], names, 3, 0, label="descriptive, gate relaxed to 3 dates with an event: ",
             per=PER, gate=PER)
    a = got[2, 0]
    print(f"declared plant f = 0.5: power at .05 = {a:.2f} -> "
          + ("retirement possible if p > .05" if a >= .8 else "uninformative if p > .05" if a < .5 else "'not shown' if p > .05"))


def score_run(R, U, bad, pairs, names, wrong=WRONG):
    clocks = np.r_[0., wrong]
    nk = len(clocks)
    print("partner onsets (fixed at every clock):")
    partner_table(R, U, bad, pairs)
    k, d, code, hit, x, dec, T, UL, DL, di = evaluate(R, U, bad, pairs, clocks, names)
    t0, ok = k == 0, code == 0
    dirs = d1.directions(pairs)
    miss = np.zeros(len(T), bool)
    for i, (_, L, _) in enumerate(dirs):
        m = t0 & (di == i) & (code == 2)
        miss[m] = d1.no_followup(T[m], R[L])
    print(f"D2 score. Partner onsets x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; "
          f"missing follow-up (at the surface, no observed departure) {miss.sum()}; dropped by rule: " + rule_counts(code, d1.RULES, t0))
    print("every eligible event at the true clock: date, partner -> listener, T, surface age, D_L - T, hit, e, x, decoy x")
    for i in np.flatnonzero(t0 & ok):
        date, L, P = dirs[di[i]]
        print(f"  {date} {P}->{L} T {T[i]:8.1f} a {T[i] - UL[i]:6.0f} D_L-T {DL[i] - T[i]:6.0f} hit {int(hit[i])} "
              f"e {hit[i] - x[i]:.3f} x {x[i]:+.3f} decoy {dec[i]:+.3f}")
    M, n = table(k[ok], d[ok], x[ok], nk, len(names))
    print(f"eligible events on dates with under {PER} (abstained): {int(n[0, n[0] < PER].sum())}")
    result = d1.verdict("D2", names, k[ok], d[ok], x[ok], nk, 3, 12, PER)
    dd, dn = decoy(k, code, x, dec, nk)
    print(f"decoy check (required > 0): mean x - decoy x {dd[0]:+.4f} over {dn[0]} events; "
          f"p against wrong clocks {fmt(p_of(dd[1:], dd[0]))} (descriptive)")
    print("No vote:")
    S2 = score(M, n, 3, per=PER_DATE)
    print(f"  as planned (a date needs 3 events): S {S2[0]:+.4f} over {np.sum(n[0] >= PER_DATE)} dates, p {fmt(p_of(S2[1:], S2[0]))}")
    for lag, hi, n_ in (60, 50, 10), (110, 100, 5):
        k2, d2, code2, _, x2, *_ = evaluate(R, U, bad, pairs, clocks, names, hi, lag, n_)
        M2, n2 = table(k2[code2 == 0], d2[code2 == 0], x2[code2 == 0], nk, len(names))
        S2 = score(M2, n2, 3, per=PER)
        print(f"  lambda >= {lag} s, window (10, {hi}], onset by {n_} clicks: S {S2[0]:+.4f}, p {fmt(p_of(S2[1:], S2[0]))}")
    print(result)
    return result


# ---------------- self-test ----------------

def train(rng, s, e):
    """Clicks about 0.8 s apart from s (exact) to e."""
    t = np.arange(s, e, .8)
    return t + np.r_[0, rng.uniform(-.1, .1, len(t) - 1)]


def synth(rng, follow, dates=5, span=60000, off=500.):
    """Dates with tags a and b (b's clock + off = a's clock). b starts clicking 130-250 s after it leaves; with
    `follow`, a leaves 20-80 s after that onset, otherwise a dives on its own cycle."""
    R, U, pairs = {}, {}, {}
    for i in range(dates):
        A, B = f"syn_{i:04d}a", f"syn_{i:04d}b"
        pa, sa, pb, sb = np.ones(span * 10), np.zeros(span * 10), np.ones(span * 10), np.zeros(span * 10)
        ca, cb, t, ta = [], [], 1000., 1500.
        while t + 4000 < span:
            dur, gap, lam = rng.uniform(1800, 2700), rng.uniform(600, 900), rng.uniform(130, 250)
            d1.write_dive(pb, sb, t - off, dur)
            cb.append(train(rng, t - off + lam, t - off + dur - 300))
            if follow:
                d1.write_dive(pa, sa, t + lam + rng.uniform(20, 80), dur - rng.uniform(400, 600))
            t += dur + gap
        while not follow and ta + 4000 < span:
            dur = rng.uniform(1800, 2700)
            d1.write_dive(pa, sa, ta, dur)
            ca.append(train(rng, ta + 200, ta + dur - 300))
            ta += dur + rng.uniform(600, 900)
        R[A], R[B] = d1.record(pa, sa, span), d1.record(pb, sb, span)
        U[A], U[B] = np.sort(np.r_[0., *ca]), np.sort(np.r_[0., *cb])      # a click at 0: the list covers D_P
        pairs[A, B] = off
    return R, U, pairs


def selftest():
    p, s = np.ones(30000), np.zeros(30000)
    d1.write_dive(p, s, 100, 1500)
    R = d1.record(p, s, 3000)
    u = np.r_[50., 160., np.arange(250, 257, .8), np.arange(330, 400, 1.)]   # 160 s: isolated; 250 s: 8 gaps only
    dep, on, lam, code = onsets(R, u, "x", {})
    assert dep[0] == 102 and on[0] == 330 and lam[0] == 228 and code[0] == 0, (dep, on, lam, code)
    assert onsets(R, u[1:], "x", {})[3][0] == 2                                # list starts after D_P
    assert onsets(R, u, "x", {"x": np.array([300.])})[3][0] == 6               # doubtful click within 60 s
    assert onsets(R, np.r_[50., np.arange(150, 200, 1.)], "x", {})[3][0] == 4   # onset 48 s after D_P
    # s = 0 gate as planned: events 6, 4, 1, 1 on four dates are only 2 dates with >= 3 events -> abstain
    line = d1.verdict("D2", ["n0", "n1", "n2", "n3"], np.zeros(12, int), np.repeat([0, 1, 2, 3], [6, 4, 1, 1]),
                      np.zeros(12), 1, 3, 12, PER)
    assert line.endswith("abstain=yes"), line
    clocks = np.r_[0., WRONG[::3]]                                              # both signs (WRONG alternates them)
    for follow, want in (True, lambda p: p <= .005), (False, lambda p: p > .05):
        R, U, pairs = synth(np.random.default_rng(4), follow)
        names = sorted({a[:8] for a, _ in pairs})
        k, d, code, hit, x, dec, *_ = evaluate(R, U, doubtful(U, pairs), pairs, clocks, names)
        ok = code == 0
        result = d1.verdict("D2", names, k[ok], d[ok], x[ok], len(clocks), 3, 12, PER)
        dd, dn = decoy(k, code, x, dec, len(clocks))
        print(result, f"decoy check {dd[0]:+.3f} over {dn[0]}")
        assert want(float(result.split("p=")[1].split()[0])), result
        assert not follow or dd[0] > 0, dd[0]
    result = score_run(R, U, doubtful(U, pairs), pairs, names, WRONG[::3])     # the --score path, on synthetic data
    assert result.startswith("RESULT D2 p=") and float(result.split("p=")[1].split()[0]) > .05, result
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    tags = {t for p in S06_PAIRS for t in p}
    R, U = d1.records(D, tags), usual_clicks(D, tags)
    names = sorted({a[:8] for a, _ in S06_PAIRS})
    if mode == "--calibrate":
        calibrate(R, U, doubtful(U, S06_PAIRS), S06_PAIRS, names)
    elif mode == "--score":
        score_run(R, U, doubtful(U, S06_PAIRS), S06_PAIRS, names)


if __name__ == "__main__":
    main(*sys.argv[1:3])
