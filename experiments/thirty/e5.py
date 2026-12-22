"""E5: two tags on one whale. Is a pause in a click list a pause by the whale?

Frozen plan: experiments/thirty/plans.md, section E5, and the shared rules in experiments/thirty-plan.md.
Reads S429C click times and listed depths of sw19_248a and sw19_248b (common.clicks).

  python -I e5.py D --selftest      synthetic data with a known answer (asserts)
  python -I e5.py D --calibrate     248a only: stand-in second list, planted fills, wrong-clock null
  python -I e5.py D --score         the real score, once, after code and calibration are pushed

--calibrate never matches 248a with 248b and never reads a fill of 248b; it counts 248b's own pauses only.

Choices made before scoring
- Clock: E2's rule (e2.scan, e2.cluster) on the raw lists, offset_hat = t_a - t_b. Matched runs inside
  the C1 window are grouped in 30-min windows of 248a's clock (floor(t_a / 1800)); a window with >= 5
  runs gives a knot (window centre, median offset); the clock is np.interp over the knots (constant
  beyond the end knots), read at t_b + offset_hat; offset_hat alone if no knot. All on 248a's clock.
- Lists: usual clicks (next_click.usual) of each raw list. A pause is found on its own tag's clock and
  then mapped; the map is nearly the identity on gaps (drift of ms per hour).
- Pause: usual gap g with 5 <= g <= 60 s; next_click.steady on the three gaps before; median of the
  three after in (0.25, 1.5) s; listed depth deeper than 100 m (z > 100; NaN fails) at the click that
  starts it (as the A5 review read 'above 20 m'). Both ends at least 60 s inside the other raw list's
  span; [start - 30, end + 30] does not overlap a gap over 300 s of the other raw list.
- FILLED: the other usual list has >= 3 clicks in (start + 0.5, end - 0.5) with >= 2 gaps between them
  in [0.25, 1.5] s.
- Dives: 248a raw bouts split at gaps >= 300 s; a pause belongs to the bout whose start is the last at
  or before its start (every eligible pause lies inside a bout by the 300-s rule). Dives counted for
  the abstain rule are those with an eligible pause.
- Bootstrap: 9,999 resamples of dives (default_rng(5)); p = (1 + #{F* <= 0.05}) / 10,000, the plan's
  share with a +1 so that p is never 0 (as every other p here); 95% upper bound = 95th percentile of
  F*. Calibration uses 999 resamples (rates of p <= .05 only).
- Validity: F at the 2,162 wrong clocks (common.WRONG added to the other list, both directions); the
  clock is valid if F < 1st percentile of those.
- No-vote: F per direction; F_ex without pauses whose [start - 10, end + 10] touches a buzz (>= 10
  consecutive raw gaps under 0.2 s) on either list; completeness = share of a list's usual clicks with
  a raw click of the other within 5 ms; foreign fills = share of filling clicks with a raw click of the
  pausing list within 5 ms; drift = least-squares slope of the knots (ms per hour) with a 999-resample
  dive-bootstrap 95% interval, and steps of >= 20 ms between neighbouring knots.
- RESULT: p = bootstrap p for F > 5%; lodo_max = NA (one date); direction = 1/1 if F > 0.05 else 0/1
  (the one-sided alternative, the counterexample); units = eligible pauses; abstain as the plan.
- Sensitivity (248a only): stand-in second list = 248a's usual list put on a clock 1,234.567 s + 20 ms
  per hour off, jitter sd 0.5 ms (default_rng([5, k, try])). Its clock is estimated once by the same
  code, then reused for every try (shortcut: a few deleted runs cannot move a median of hundreds). For
  k = 2, 5, 10, 20 %, deletions are made in both lists, n = round(k * n_real / (100 - k)) per list:
  steady stretches (every gap 0.25-1.5 s) after a click that can start a pause, length U(6, 50) s,
  three steady gaps kept on each side, apart from each other and from real pause candidates, clear of
  the joint-span rules (so that k is a share of eligible pauses, as the plan asks) and 70 s from the
  other list's deletions, so each planted pause is eligible and filled by the other list.
  100 tries per k. Pass: |100 F - k| <= 2.

Deviations from the plan
- The plan's wrong-clock null needs the 248a/b clock, i.e. matching 248b, which the plan forbids before
  the sensitivity. Calibration shows the wrong-clock F of the stand-in instead; --score computes the
  real one.
- The script is e5.py, not e5_onewhale.py, as the thirty scripts are named by ID.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import e2  # noqa: E402
import next_click as nc  # noqa: E402  (common puts experiments/ on the path)

ID = "E5"
A, B = "sw19_248a", "sw19_248b"
SHORT, LONG, TRIM, DEEP, EDGE, BIG, AROUND, DIVE, WIN, KNOT = 5., 60., .5, 100., 60., 300., 30., 300., 1800., 5
BOOT, LEVELS, TRIES = 9999, (2, 5, 10, 20), 100


# ---------- the estimator ----------

def usual(t, z):
    u = nc.usual(t)
    return u, z[np.searchsorted(t, u)]


def candidates(u, zu):
    """Single-list pause rules: start, end and gap index of each pause in a usual list."""
    g = np.diff(u)
    i = np.arange(3, len(g) - 3)
    ok, _ = nc.steady(g, i)
    after = np.median(np.stack([g[i + j] for j in (1, 2, 3)]), 0)
    with np.errstate(invalid="ignore"):
        i = i[ok & (g[i] >= SHORT) & (g[i] <= LONG) & (after > .25) & (after < 1.5) & (zu[i] > DEEP)]
    return u[i], u[i + 1], i


def intervals(t, rule):
    """(start, end) of runs of gaps meeting rule: 'big' (> 300 s) or 'buzz' (>= 10 gaps under 0.2 s)."""
    g = np.diff(t)
    if rule == "big":
        k = np.flatnonzero(g > BIG)
        return t[k], t[k + 1]
    s = np.r_[False, g < .2, False].astype(int)
    on, off = np.flatnonzero(np.diff(s) == 1), np.flatnonzero(np.diff(s) == -1)
    keep = off - on >= 10
    return t[on[keep]], t[off[keep]]


def touches(s, e, iv, margin):
    """[s - margin, e + margin] overlaps one of the sorted, disjoint intervals iv."""
    i0, i1 = iv
    k = np.searchsorted(i0, e + margin) - 1
    return (k >= 0) & (i1[np.maximum(k, 0)] > s - margin) if len(i0) else np.zeros(len(s), bool)


def other(raw, u):
    """What a pause is judged against: the other list's span, gaps over 300 s, usual clicks."""
    g = np.diff(u)
    good = (g >= .25) & (g <= 1.5)
    return dict(span=(raw[0], raw[-1]), big=intervals(raw, "big"), u=u, C=np.r_[0, np.cumsum(good), good.sum()])


def judge(s, e, O, w=0.):
    """Eligible (joint-span rules) and filled, for pauses (s, e) against the other list O shifted by w."""
    s, e = s - w, e - w
    ok = (s >= O["span"][0] + EDGE) & (e <= O["span"][1] - EDGE) & ~touches(s, e, O["big"], AROUND)
    lo, hi = np.searchsorted(O["u"], s + TRIM, "right"), np.searchsorted(O["u"], e - TRIM, "left")
    gaps = O["C"][np.maximum(hi - 1, 0)] - O["C"][lo]
    return ok, ok & (hi - lo >= 3) & (gaps >= 2)


def setup(ta, za, tb, zb, to_a):
    """Both lists on a's clock: raw, usual, single-list pause candidates, what each is judged against; bouts."""
    ua, zua = usual(ta, za)
    ub, zub = usual(tb, zb)
    pa, pb = candidates(ua, zua), candidates(ub, zub)
    tb, ub = to_a(tb), to_a(ub)
    cut = np.flatnonzero(np.diff(ta) >= DIVE)
    return dict(ta=ta, ua=ua, pa=pa[:2], tb=tb, ub=ub, pb=(to_a(pb[0]), to_a(pb[1])), Oa=other(ta, ua),
                Ob=other(tb, ub), bouts=ta[np.r_[0, cut + 1]], n_cand=(len(pa[0]), len(pb[0])))


def fills(S, w=0.):
    """Eligible and filled for a's pauses and b's pauses with b's list shifted by w."""
    ea, fa = judge(*S["pa"], S["Ob"], w)
    eb, fb = judge(S["pb"][0] + w, S["pb"][1] + w, S["Oa"])
    return ea, fa, eb, fb


def F_of(ea, fa, eb, fb):
    n = ea.sum() + eb.sum()
    return (fa.sum() + fb.sum()) / n if n else np.nan


def per_dive(S, ea, fa, eb, fb):
    """Eligible and filled counts per dive (bout of 248a)."""
    nd = len(S["bouts"])
    d = np.searchsorted(S["bouts"], np.r_[S["pa"][0][ea], S["pb"][0][eb]], "right") - 1
    f = np.r_[fa[ea], fb[eb]]
    return np.bincount(d, minlength=nd), np.bincount(d, f, minlength=nd)


def boot(n, f, reps, seed=5):
    """Dive-bootstrap F*: p = (1 + #{F* <= 0.05}) / (1 + reps), 95% upper bound."""
    live = n > 0
    n, f = n[live], f[live]
    idx = np.random.default_rng(seed).integers(0, len(n), (reps, len(n)))
    Fs = f[idx].sum(1) / n[idx].sum(1)
    return (1 + np.sum(Fs <= .05)) / (1 + reps), np.quantile(Fs, .95), Fs


def clock(RA, RB):
    """E2's offset_hat and the 30-min knots (window centre on a's clock, median offset of matched runs)."""
    off, ia, ib = e2.scan(RA, RB)
    c1, hat, c2, (w0, w1) = e2.cluster(off)
    w = (off >= w0) & (off <= w1)
    t, o = RA["t"][RA["i"][ia[w]]], off[w]
    return hat, c1, c2, knots(t, o), (t, o)


def knots(t, o):
    win = (t // WIN).astype(int)
    k = [x for x in np.unique(win) if (win == x).sum() >= KNOT]
    return np.array([((x + .5) * WIN, np.median(o[win == x])) for x in k]).reshape(-1, 2)


def mapper(hat, kn):
    return (lambda tb: tb + hat) if not len(kn) else (lambda tb: tb + np.interp(tb + hat, kn[:, 0], kn[:, 1]))


def slope(kn):
    return np.polyfit(kn[:, 0] / 3600, kn[:, 1] * 1000, 1)[0] if len(kn) >= 2 else np.nan


def near(x, y, tol=.005):
    """x has an element of sorted y within tol."""
    k = np.clip(np.searchsorted(y, x), 1, len(y) - 1)
    return np.minimum(np.abs(x - y[k - 1]), np.abs(x - y[k])) <= tol


def as_run(t):
    v, i = e2.runs(t)
    return dict(t=t, v=v, i=i)


# ---------- calibration ----------

def protect(n, idx):
    """Click indices [i - 3, i + 4] around each gap index i, as a boolean mask of length n."""
    m = np.zeros(n + 8, bool)
    for k in range(-3, 5):
        m[np.clip(idx + k, 0, n + 7)] = True
    return m[:n]


def delete(u, zu, n_want, used, avoid, rng):
    """Open intervals (u[j], u[j2]) to delete: each leaves an eligible pause over steady clicking.
    avoid: (intervals, margin) pairs the pause [u[j], u[j2]] must keep clear of."""
    g = np.diff(u)
    j = np.arange(3, len(g) - 3)
    steady, _ = nc.steady(g, j)
    with np.errstate(invalid="ignore"):
        pool = j[steady & (zu[j] > DEEP)]
    good = np.r_[0, np.cumsum((g >= .25) & (g <= 1.5))]
    out = []
    for j in rng.permutation(pool):
        if len(out) == n_want:
            break
        j2 = np.searchsorted(u, u[j] + rng.uniform(6, 50))
        if j2 + 3 >= len(u) or used[j - 3:j2 + 4].any() or good[j2] - good[j] < j2 - j:
            continue
        after = np.median(g[j2:j2 + 3])
        if not .25 < after < 1.5 or any(touches(np.array([u[j]]), np.array([u[j2]]), iv, m)[0] for iv, m in avoid):
            continue
        used[j - 3:j2 + 4] = True
        out.append((u[j], u[j2]))
    out = np.array(out).reshape(-1, 2)
    return out[np.argsort(out[:, 0])]                      # sorted, as touches() and drop() need


def drop(t, cuts):
    """t without the times strictly inside any cut interval."""
    if not len(cuts):
        return t
    k = np.searchsorted(cuts[:, 0], t, "left") - 1
    return t[~((k >= 0) & (t < cuts[np.maximum(k, 0), 1]))]


def calibrate(D):
    print(f"{ID} calibration: 248a only (stand-in second list); 248b is not matched and no fill of 248b is read")
    (ta, za), = c.clicks(D, {A}).values()
    ua, zua = usual(ta, za)
    O, rho = 1234.567, .020
    rng = np.random.default_rng(5)
    ub_own = ua - O - rho * ua / 3600 + rng.normal(0, .0005, len(ua))         # stand-in on its own clock
    hat, c1, c2, kn, _ = clock(as_run(ta), as_run(ub_own))
    to_a = mapper(hat, kn)
    err = to_a(ub_own) - ua
    print(f"stand-in clock: planted {O} s + {rho * 1000:.0f} ms/h; offset_hat {hat:.4f} s (C1 {c1}, C2 {c2}), "
          f"{len(kn)} knots, slope {slope(kn):.1f} ms/h; mapped-time error median {np.median(np.abs(err)) * 1000:.2f} ms, "
          f"max {np.abs(err).max() * 1000:.2f} ms")
    S = setup(ta, za, ub_own, zua, to_a)
    ea, fa, eb, fb = fills(S)
    n, f = per_dive(S, ea, fa, eb, fb)
    print(f"eligible counts (one date, sw19_248): 248a usual clicks {len(ua)}, pause candidates {S['n_cand'][0]}, "
          f"eligible with the stand-in {ea.sum()}; stand-in eligible {eb.sum()}; 248a bouts {len(S['bouts'])}, "
          f"with an eligible pause {np.sum(n > 0)}")
    print(f"stand-in at its clock, nothing planted: F {F_of(ea, fa, eb, fb):.4f} (expected 0)")
    Fw = np.array([F_of(*fills(S, w)) for w in c.WRONG])
    print(f"wrong-clock null of the stand-in ({len(c.WRONG)} clocks): F median {np.nanmedian(Fw):.3f}, "
          f"1% {np.nanquantile(Fw, .01):.3f}, min {np.nanmin(Fw):.3f}; a clock is valid if F is below the 1%")
    real = (ea.sum(), eb.sum())
    inf = np.array([1e12])

    def keep_clear(raw):                       # the joint-span rules against the other list
        return [(intervals(raw, "big"), AROUND), ((-inf, raw[:1] + EDGE), 0), ((raw[-1:] - EDGE, inf), 0)]
    base = (candidates(ua, zua)[2], candidates(ub_own, zua)[2])
    print(f"planted fills, {TRIES} tries per k (pass: |100 F - k| <= 2); bootstrap {999} dive resamples")
    ok_all = True
    for k in LEVELS:
        got = []
        for i in range(TRIES):
            g = np.random.default_rng([5, k, i])
            want = [int(round(k * r / (100 - k))) for r in real]
            yb = ua - O - rho * ua / 3600 + g.normal(0, .0005, len(ua))
            cx = delete(ua, zua, want[0], protect(len(ua), base[0]), keep_clear(to_a(yb)), g)
            back = lambda x: x - O - rho * x / 3600                                     # noqa: E731
            cy = delete(yb, zua, want[1], protect(len(yb), base[1]),
                        keep_clear(back(ta)) + [((back(cx[:, 0]), back(cx[:, 1])), 70)], g)
            ta2 = drop(ta, cx)
            yb2 = drop(yb, cy)
            S2 = setup(ta2, za[np.isin(ta, ta2)], yb2, zua[np.isin(yb, yb2)], to_a)
            e = fills(S2)
            nn, ff = per_dive(S2, *e)
            p, up, _ = boot(nn, ff, 999, seed=i)
            got.append((F_of(*e), p, up, len(cx) + len(cy)))
        F, p, up, m = np.array(got).T
        hit = np.abs(100 * F - k) <= 2
        ok_all &= hit.mean() >= .95
        print(f"  k {k:2d}%: planted pauses median {np.median(m):.0f}, F mean {100 * F.mean():.2f}%, sd {100 * F.std():.2f}, "
              f"within +-2 points {hit.mean():.0%}; counterexample (p <= .05) {np.mean(p <= .05):.0%}; "
              f"holds (upper <= 5%) {np.mean(up <= .05):.0%}")
    print(f"recovery within +-2 points in >= 95% of tries at every k: {'yes' if ok_all else 'NO'}")
    (tb, zb), = c.clicks(D, {B}).values()
    ub, zub = usual(tb, zb)
    print(f"248b own list (no clock, no fills): usual clicks {len(ub)}, pause candidates {len(candidates(ub, zub)[0])}")


# ---------- score ----------

def score(D, data=None, wrong=c.WRONG, reps=BOOT):
    (ta, za), (tb, zb) = data or (c.clicks(D, {A})[A], c.clicks(D, {B})[B])
    hat, c1, c2, kn, (rt, ro) = clock(as_run(ta), as_run(tb))
    to_a = mapper(hat, kn)
    print(f"{ID} score. Clock: offset_hat {hat:.4f} s, C1 {c1}, C2 {c2}, {len(kn)} knots of >= {KNOT} runs")
    S = setup(ta, za, tb, zb, to_a)
    ea, fa, eb, fb = fills(S)
    n, f = per_dive(S, ea, fa, eb, fb)
    F = F_of(ea, fa, eb, fb)
    dives = int(np.sum(n > 0))
    print(f"counts: pause candidates 248a {S['n_cand'][0]}, 248b {S['n_cand'][1]}; eligible {ea.sum()} / {eb.sum()} "
          f"(excluded by the joint-span rules {S['n_cand'][0] - ea.sum()} / {S['n_cand'][1] - eb.sum()}); filled "
          f"{fa.sum()} / {fb.sum()}; dives {len(S['bouts'])}, with an eligible pause {dives}")
    print(f"F {F:.4f} (248a pauses {F_of(ea, fa, ea[:0], fb[:0]):.4f}, 248b pauses {F_of(eb[:0], fa[:0], eb, fb):.4f})")
    Fw = np.array([F_of(*fills(S, w)) for w in wrong])
    q1 = np.nanquantile(Fw, .01)
    valid = F < q1
    print(f"wrong clocks ({len(wrong)}): F median {np.nanmedian(Fw):.4f}, 1% {q1:.4f}, min {np.nanmin(Fw):.4f}; "
          f"clock {'valid' if valid else 'INVALID'}")
    p, up, Fs = boot(n, f, reps)
    live = np.flatnonzero(n > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        lodo = [(f.sum() - f[d]) / (n.sum() - n[d]) for d in live]
    print(f"dive bootstrap ({reps}): p(F <= 0.05) {p:.4f}, 95% upper bound {up:.4f}; leave one dive out F "
          f"{min(lodo, default=np.nan):.4f} to {max(lodo, default=np.nan):.4f}")
    bz = [intervals(S["ta"], "buzz"), intervals(S["tb"], "buzz")]
    xa = ea & ~touches(*S["pa"], bz[0], 10) & ~touches(*S["pa"], bz[1], 10)
    xb = eb & ~touches(*S["pb"], bz[0], 10) & ~touches(*S["pb"], bz[1], 10)
    print(f"no vote: F_ex {F_of(xa, fa & xa, xb, fb & xb):.4f} ({xa.sum() + xb.sum()} pauses away from buzzes); "
          f"completeness 248a {near(S['ua'], S['tb']).mean():.3f}, 248b {near(S['ub'], S['ta']).mean():.3f}")
    foreign = []
    for (s, e), fl, filler, own in ((S["pa"], fa, S["ub"], S["ta"]), (S["pb"], fb, S["ua"], S["tb"])):
        for x, y in zip(s[fl], e[fl]):
            foreign.extend(near(filler[(filler > x + TRIM) & (filler < y - TRIM)], own))
    print(f"  filling clicks also listed by the pausing tag within 5 ms: {np.mean(foreign) if foreign else np.nan:.3f} "
          f"of {len(foreign)}")
    d = np.searchsorted(S["bouts"], rt, "right") - 1
    g, nb, sl = np.random.default_rng(6), len(S["bouts"]), []
    for _ in range(999):
        pick = np.concatenate([np.flatnonzero(d == x) for x in g.choice(nb, nb)])
        sl.append(slope(knots(rt[pick], ro[pick])))
    steps = np.abs(np.diff(kn[:, 1])) if len(kn) > 1 else np.zeros(0)
    print(f"  clock drift {slope(kn):.2f} ms/h (dive bootstrap 95% {np.nanquantile(sl, .025):.2f} to "
          f"{np.nanquantile(sl, .975):.2f}); largest step between knots {steps.max(initial=0) * 1000:.1f} ms, "
          f"steps >= 20 ms {int(np.sum(steps >= .02))}")
    abstain = ea.sum() + eb.sum() < 100 or dives < 10 or not valid
    verdict = ("ABSTAINS" if abstain else "FAILS: counterexample, F > 5%" if F > .05 and p <= .05
               else "HOLDS: list pauses are real" if up <= .05 else "UNDECIDED")
    print(f"PRIMARY: F {F:.4f} -> {verdict}")
    print(f"RESULT {ID} p={p:.4f} lodo_max=NA direction={int(F > .05)}/1 units={ea.sum() + eb.sum()} "
          f"abstain={'yes' if abstain else 'no'}")


# ---------- selftest ----------

def selftest():
    import contextlib
    import io
    import re
    # one train: 0.5-s clicks at 400 m, a 12-s pause at 1,000 s, a 400-s silence at 3,000 s
    rng = np.random.default_rng(1)
    t, x = [], 0.
    while x < 6000:
        t.append(x)
        x += 12. if abs(x - 1000) < .26 else 400. if abs(x - 3000) < .26 else .5 + rng.uniform(-.02, .02)
    t = np.array(t)
    z = np.full(len(t), 400.)
    u, zu = usual(t, z)
    s, e, i = candidates(u, zu)
    assert len(s) == 1 and abs(s[0] - 1000) < .3 and 11 < e[0] - s[0] < 13, (s, e)
    assert len(candidates(u, np.full(len(t), 50.))[0]) == 0           # too shallow
    ok, fl = judge(s, e, other(t, u))
    assert ok[0] and not fl[0]                                         # same list: the pause is not filled
    full = np.sort(np.r_[t, np.arange(1001, 1011, .6)])                # the other list clicks through it
    ok, fl = judge(s, e, other(full, nc.usual(full)))
    assert fl[0]
    assert judge(s, e, other(t, u), w=20.)[1][0]                       # its own list 20 s off fills it
    ok, fl = judge(s + 2000, e + 2000, other(t, u))                    # 3,000 s: within 30 s of the 400-s gap
    assert not ok[0]
    assert not judge(np.array([30.]), np.array([40.]), other(t, u))[0][0]   # within 60 s of the other's start
    # two lists on clocks 500 s + 30 ms/h apart; b misses 20 s at 2,000 s (a pause filled by a)
    rng = np.random.default_rng(2)
    g = np.clip(.8 + .3 * np.sin(np.arange(16000) / 40) + rng.normal(0, .05, 16000), .3, 1.4)
    ta = np.cumsum(g)
    ta = ta[ta < 12000]
    tb = ta - 500 - .03 * ta / 3600 + rng.normal(0, .0003, len(ta))
    tb = tb[(tb < 1500) | (tb > 1520)]
    za, zb = np.full(len(ta), 500.), np.full(len(tb), 500.)
    hat, c1, c2, kn, _ = clock(as_run(ta), as_run(tb))
    assert abs(hat - 500.1) < .1 and len(kn) >= 5 and abs(slope(kn) - 30) < 3, (hat, slope(kn))
    S = setup(ta, za, tb, zb, mapper(hat, kn))
    ea, fa, eb, fb = fills(S)
    assert (ea.sum(), fa.sum(), eb.sum(), fb.sum()) == (0, 0, 1, 1), (ea.sum(), fa.sum(), eb.sum(), fb.sum())
    # deletions plant pauses that the other list fills
    used = protect(len(ta), np.zeros(0, int))
    cut = delete(ta, za, 5, used, [((np.array([1990.]), np.array([2030.])), 70)], np.random.default_rng(3))
    assert len(cut) == 5 and np.all(np.diff(cut[:, 0]) > 0)
    S = setup(drop(ta, cut), za[:len(drop(ta, cut))], tb, zb, mapper(hat, kn))
    ea, fa, eb, fb = fills(S)
    assert (ea.sum(), fa.sum()) == (5, 5) and F_of(ea, fa, eb, fb) == 1, (ea.sum(), fa.sum())
    n, f = per_dive(S, ea, fa, eb, fb)
    assert n.sum() == 6 and f.sum() == 6
    p, up, _ = boot(np.array([10, 10, 10]), np.array([0, 0, 1]), 999)
    assert .65 < p < .83 and abs(up - 2 / 30) < 1e-9, (p, up)              # P(Bin(3, 1/3) <= 1) = 20/27
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score(None, ((ta, za), (tb, zb)), wrong=[-600., 600., 900.], reps=99)
    last = out.getvalue().strip().splitlines()[-1]
    assert re.fullmatch(rf"RESULT {ID} p=0\.0100 lodo_max=NA direction=1/1 units=1 abstain=yes", last), last
    print("  synthetic score:", last)


if __name__ == "__main__":
    D, mode = sys.argv[1], sys.argv[2]
    if mode == "--selftest":
        selftest()
        print(f"{ID} selftest ok")
    elif mode == "--calibrate":
        calibrate(D)
    elif mode == "--score":
        score(D)
    else:
        raise SystemExit(__doc__)
