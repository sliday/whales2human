"""A4 · Relay at depth: a companion's first echolocation clicks of a dive and the end of the
listener's foraging bout within 5 min. Frozen plan: thirty/plans.md (A4, with A-common C1-C11
under A1 and D3's bout rules); shared rules: ../thirty-plan.md.

  OMP_NUM_THREADS=1 python -I experiments/thirty/a4.py <D> --selftest | --calibrate | --score

--calibrate touches wrong clocks only (|w| >= 600 s). --score runs the true clock once.
This file also holds the A-common helpers (C2-C10) that a5.py and a6.py import.

Choices made before scoring
- Partner bout start as in the plan's Sound line: the first usual click after a usual gap of at
  least 480 s inside the partner's segment list, with 10 more usual clicks within 60 s. The
  partner bout need not be a foraging bout (that would need 600 s of partner future).
- 'Not climbing' needs at least 3 usual clicks in [T-80, T-60], as in D3.
- Bad times (C5) are per tag: usual clicks flagged by next_click.shared in both orders on every
  C2 segment the tag is in, mirrored to the other tag, plus both skips (common.SKIPS). One set,
  fixed from the true clock, used at every clock.
- e leaves out the current bout exactly (its own contribution is subtracted).
- Plant (C9): the moved end always falls in (T+10, T+300], so the plant sets Y = 1; the bad-time
  rule is not re-checked at the moved end. One uniform draw per event from default_rng([429, k])
  serves all levels, so the levels are nested.
- A pretend clock at which the test would abstain (under 5 dates with 3 events, or under 25
  events) counts as no pass in the power table.
- 'Dates with eligible units' for the direction count: primary dates with at least one eligible
  event at the true clock (the shared rule). Per-date p uses the date's finite null values; T uses
  the C8 fill.
- Decoy check: mean of (true x - decoy x) over events eligible at both anchors, primary dates
  pooled; a partner with a single gap has no decoy. Reported against the same wrong clocks too.
- Linked units (no vote): the dates of one S19A Name are averaged first, then units weigh equally.
- The calibration's summary of the null uses the primary dates whose median wrong-clock count is
  at least 3 (the true-clock qualification is not looked at before scoring).
Deviations from the plan
- None.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

nc = c.nc
NULL = np.array([w for w in c.WRONG if abs(w) >= 600], float)   # the 1,202 wrong clocks of A4 and A5 (C7)
PRE, POST = c.SKIP_078C - 30, c.SKIP_078C + 30                   # 078c lists: <= 16,316.25 s, or >= 16,376.25 s


# ---------------- A-common helpers (C2-C10), shared with a5.py and a6.py ----------------

def segments(D):
    """C2: the 11 measured-clock segments as (date, first, second, off, R_first, R_second), R = (t, z)."""
    cl = c.clicks(D, {x for p in c.PAIRS for x in p})
    out = []
    for (a, b), off in c.PAIRS.items():
        if "sw15_078d" in (a, b) and a != "sw15_078c":
            continue                                    # no 078a or 078b with 078d
        lists = []
        for k in a, b:
            t, z = cl[k]
            if k == "sw15_078c":
                keep = t >= POST if b == "sw15_078d" else t <= PRE
                t, z = t[keep], z[keep]
            lists.append((t, z))
        out.append((a[:8], a, b, off, *lists))
    return out


def bad_times(segs):
    """C5: per tag, usual clicks listed on both tags of a segment at the true clock (both orders,
    mirrored to the other tag), plus the skips of common.SKIPS."""
    bad = {}
    for _, a, b, off, ra, rb in segs:
        ua, ub = nc.usual(ra[0]), nc.usual(rb[0])
        x, y = ua[nc.shared(ua, ub + off)], ub[nc.shared(ub, ua - off)]
        bad.setdefault(a, []).extend([x, y + off])
        bad.setdefault(b, []).extend([x - off, y])
    for k, s in c.SKIPS.items():
        bad.setdefault(k, []).append([s])
    return {k: np.unique(np.concatenate(v)) for k, v in bad.items()}


def directions(segs):
    """C3: (date, listener, partner, R_L, R_P, m); a partner time x is x + m + w on the listener's clock."""
    return [x for date, a, b, off, ra, rb in segs for x in ((date, a, b, ra, rb, off), (date, b, a, rb, ra, -off))]


def joint(RL, RP, m, w):
    """C4: J(w) = [lo, hi] for an array of clocks w."""
    return np.maximum(RL[0][0], RP[0][0] + m + w), np.minimum(RL[0][-1], RP[0][-1] + m + w)


def any_in(bad, a, b):
    """Is there a bad time in [a, b]?"""
    bad = np.asarray(bad, float)
    return np.searchsorted(bad, a, "left") < np.searchsorted(bad, b, "right")


def by_date(k, d, x, nk, nd):
    """D[clock, date] = mean event score (nan without events), and n[clock, date]."""
    i = k * nd + d
    n = np.bincount(i, minlength=nk * nd).reshape(nk, nd)
    with np.errstate(invalid="ignore"):
        return np.bincount(i, x, nk * nd).reshape(nk, nd) / n, n


def pooled(D, Q, rows):
    """C8: T at every row = mean over dates Q; a date without events at a clock takes its mean over `rows`."""
    X = D[:, Q]
    f = np.isfinite(X[rows])
    with np.errstate(invalid="ignore"):
        fill = np.where(f, X[rows], 0).sum(0) / f.sum(0)
    return np.where(np.isnan(X), fill, X).mean(1)


def test(D, Q):
    """T at the true clock (row 0) and its one-sided p against the other rows."""
    if not Q.any():
        return np.nan, np.nan
    T = pooled(D, Q, slice(1, None))
    return T[0], c.p_upper(T[1:], T[0])


def fmt(v):
    return f"{v:.4f}" if np.isfinite(v) else "NA"


def power(k, d, y, x, nk, nd, min_n, min_dates, min_events, levels, plant, label=""):
    """C9: share of 40 pretend-true null clocks (default_rng(429)) where the planted score reaches
    p < .05 and p <= .0017 against the other null clocks. plant(x, y, u, level) -> planted x."""
    D, n = by_date(k, d, x, nk, nd)
    hits, quiet = np.zeros((len(levels), 2)), 0
    for j, i in enumerate(np.random.default_rng(429).choice(nk, 40, replace=False)):
        Q = n[i] >= min_n
        if Q.sum() < min_dates or n[i, Q].sum() < min_events:
            quiet += 1                                   # the test would abstain here: no pass
            continue
        null = pooled(D[np.arange(nk) != i], Q, slice(None))
        s = k == i
        u = np.random.default_rng([429, j]).random(s.sum())
        for li, level in enumerate(levels):
            P, _ = by_date(np.zeros(s.sum(), int), d[s], plant(x[s], y[s], u, level), 1, nd)
            p = c.p_upper(null, P[0, Q].mean())
            hits[li] += p < .05, p <= .0017
    for level, (a, b) in zip(levels, hits / 40):
        print(f"  {label}plant {level}: p < .05 at {a:.0%} of 40 pretend clocks, p <= .0017 at {b:.0%}")
    print(f"  {label}pretend clocks where the test would abstain (counted as no pass): {quiet}")
    return hits / 40


def flip(x, y, u, level):
    """Binary plant: Y = 0 becomes 1 with probability `level`."""
    return x + ((y == 0) & (u < level))


def null_summary(D, n, names, primary, min_n, min_dates, min_events):
    """Eligible counts per date at the wrong clocks, how often the test would have a verdict, and the
    spread of T over the dates whose median count qualifies."""
    print(f"{'date':10} {'median':>6} {'min':>4} {'max':>4}  share of clocks with >= {min_n}")
    for i, x in enumerate(names):
        print(f"{x:10} {np.median(n[:, i]):6.1f} {n[:, i].min():4d} {n[:, i].max():4d}  {np.mean(n[:, i] >= min_n):.2f}")
    q = primary & (n >= min_n)
    print(f"share of wrong clocks with a verdict (>= {min_dates} dates, >= {min_events} events): "
          f"{np.mean((q.sum(1) >= min_dates) & ((n * q).sum(1) >= min_events)):.3f}; median qualifying dates "
          f"{np.median(q.sum(1)):.0f}, median events on them {np.median((n * q).sum(1)):.0f}")
    Q = primary & (np.median(n, 0) >= min_n)
    if Q.any():
        T = pooled(D, Q, slice(None))
        print(f"null T over {', '.join(np.array(names)[Q])}: mean {T.mean():+.4f}, sd {T.std():.4f}, "
              f"95th {np.quantile(T, .95):+.4f}, 99.83th {np.quantile(T, .9983):+.4f}")


def verdict(tid, names, D, n, min_n, min_dates, min_events, primary=None):
    """C10 at row 0 (true clock) against the other rows. Prints the date table, returns (Q, RESULT line)."""
    nd = len(names)
    primary = np.ones(nd, bool) if primary is None else primary
    Q, has = primary & (n[0] >= min_n), primary & (n[0] > 0)
    T0, p = test(D, Q)
    lodo = {i: test(D, Q & (np.arange(nd) != i))[1] for i in np.flatnonzero(Q)} if Q.sum() > 1 else {}
    print(f"{'date':10} {'events':>6} {'D_date':>8} {'own p':>7} {'p without':>9}")
    for i, x in enumerate(names):
        fin = D[1:, i][np.isfinite(D[1:, i])]
        own = c.p_upper(fin, D[0, i]) if n[0, i] and len(fin) else np.nan
        print(f"{x:10} {n[0, i]:6d} {D[0, i]:+8.4f} {fmt(own):>7} {fmt(lodo.get(i, np.nan)):>9}"
              + ("" if Q[i] else "  not in the score" + ("" if primary[i] else " (reported alone)")))
    print(f"T = {T0:+.4f} over {Q.sum()} dates and {n[0, Q].sum()} events; p = {fmt(p)} against {D.shape[0] - 1} wrong clocks")
    abstain = Q.sum() < min_dates or n[0, Q].sum() < min_events
    return Q, (f"RESULT {tid} p={fmt(p)} lodo_max={fmt(max(lodo.values())) if lodo else 'NA'} "
               f"direction={int((D[0, has] > 0).sum())}/{has.sum()} units={n[0, Q].sum()} "
               f"abstain={'yes' if abstain else 'no'}")


# ---------------- A4 ----------------

RULES = ("follow-up [T-80, T+h+30] outside joint coverage", "listener not in a foraging bout with observed start and end",
         "bout under 300 s old", "bout ends within 10 s", "listener bad time within 60 s of T or of the bout end",
         "under 3 clicks, shallower than 200 m or climbing", "baseline from under 3 other bouts")


def side(R, silence=480):
    """Usual clicks with their depths and D3 bouts (gaps under `silence`): starts, ends and a flag for
    foraging bouts (>= 600 s, median depth >= 200 m) with observed start and end."""
    t, z = R
    u = nc.usual(t)
    z = z[np.searchsorted(t, u)]
    cut = np.flatnonzero(np.diff(u) >= silence)
    first, last = np.r_[0, cut + 1], np.r_[cut, len(u) - 1]
    med = np.array([np.median(z[i:j + 1]) for i, j in zip(first, last)])
    full = (u[last] - u[first] >= 600) & (med >= 200)
    full[[0, -1]] = False                                # start or end not observed inside the list
    return dict(u=u, z=z, first=first, start=u[first], end=u[last], full=full)


def bout_starts(P, bad):
    """Partner bout starts (observed, 10 usual clicks within 60 s, no partner bad time within 60 s)
    and their decoy anchors: previous bout end + median of the partner's other end-to-start gaps."""
    u, i = P["u"], P["first"][1:]
    ok = (i + 10 < len(u)) & ~any_in(bad, u[i] - 60, u[i] + 60)
    ok[ok] = u[i[ok] + 10] - u[i[ok]] <= 60
    gap = P["start"][1:] - P["end"][:-1]
    decoy = np.array([P["end"][j] + np.median(np.delete(gap, j)) if len(gap) > 1 else np.nan for j in range(len(gap))])
    return u[i][ok], decoy[ok]


def medians(z, a, b):
    """np.median(z[a[i]:b[i]]) for every i; no window is empty."""
    n = b - a
    idx = a[:, None] + np.arange(n.max())
    v = np.sort(np.where(idx < b[:, None], z[np.minimum(idx, len(z) - 1)], np.inf), 1)
    r = np.arange(len(a))
    return (v[r, (n - 1) // 2] + v[r, n // 2]) / 2


def listen(T, lo, hi, L, bad, horizon=300):
    """For listener times T: code (0 eligible, else 1 + first rule failed), Y, and x = Y - e."""
    start, end, full, u, z = (L[k] for k in ("start", "end", "full", "u", "z"))
    j = np.maximum(np.searchsorted(start, T, "right") - 1, 0)
    a, E = T - start[j], end[j]
    code = np.zeros(len(T), int)
    for r, ok in enumerate([(T - 80 >= lo) & (T + horizon + 30 <= hi), (T >= start[j]) & (T <= E) & full[j],
                            a >= 300, E > T + 10, ~any_in(bad, T - 60, T + 60) & ~any_in(bad, E - 60, E + 60)], 1):
        code[(code == 0) & ~ok] = r
    idx = np.flatnonzero(code == 0)
    a0, a1, b0, b1 = (np.searchsorted(u, T[idx] + s, how) for s, how in ((-20, "left"), (0, "right"), (-80, "left"), (-60, "right")))
    few = (a1 - a0 < 3) | (b1 - b0 < 3)
    code[idx[few]] = 6
    if (~few).any():
        idx, a0, a1, b0, b1 = (v[~few] for v in (idx, a0, a1, b0, b1))
        m = medians(z, a0, a1)
        code[idx[(m < 200) | (m - medians(z, b0, b1) < -30)]] = 6
    Lf = np.sort(end[full] - start[full])
    y = (E > T + 10) & (E <= T + horizon)
    above = np.searchsorted(Lf, a + 10, "right")
    num = np.searchsorted(Lf, a + horizon, "right") - above - y      # the current bout counts iff Y = 1
    den = len(Lf) - above - 1                                        # and always in the denominator
    code[(code == 0) & (den < 3)] = 7
    with np.errstate(invalid="ignore", divide="ignore"):
        return code, y, y - num / den


def evaluate(dirs, bad, clocks, names, horizon=300, silence=480):
    """Flat arrays over (direction, partner start, clock): clock index, date index, code, Y, x, and the
    decoy anchor's code, Y, x."""
    out = []
    for date, Ln, Pn, RL, RP, m in dirs:
        L, P = side(RL, silence), side(RP, silence)
        s, dec = bout_starts(P, bad.get(Pn, []))
        lo, hi = joint(RL, RP, m, clocks)
        k = np.tile(np.arange(len(clocks)), len(s))
        cols = [k, np.full(k.size, names.index(date))]
        for anchor in s, dec:
            cols += listen(((anchor + m)[:, None] + clocks).ravel(), lo[k], hi[k], L, bad.get(Ln, []), horizon)
        out.append(cols)
    return [np.concatenate(v) for v in zip(*out)]


def decoy(k, d, code, x, dcode, dx, nk, keep):
    """Per clock, mean of (true x - decoy x) over events eligible at both anchors on dates `keep`."""
    b = (code == 0) & (dcode == 0) & keep[d]
    with np.errstate(invalid="ignore"):
        return np.bincount(k[b], (x - dx)[b], nk) / np.bincount(k[b], minlength=nk), np.bincount(k[b], minlength=nk)


def calibrate(dirs, bad, names, primary):
    print("A4 calibration: the 1,202 wrong clocks only, nothing at the true clock.")
    for date, Ln, Pn, RL, RP, m in dirs:
        print(f"  {Pn} -> {Ln}: partner bout starts {len(bout_starts(side(RP), bad.get(Pn, []))[0])}, "
              f"listener foraging bouts with observed start and end {side(RL)['full'].sum()}")
    k, d, code, y, x, dcode, dy, dx = evaluate(dirs, bad, NULL, names)
    nk, ok = len(NULL), code == 0
    print("mean events per wrong clock dropped by rule: "
          + "; ".join(f"{r}: {np.sum(code == i + 1) / nk:.1f}" for i, r in enumerate(RULES)))
    D, n = by_date(k[ok], d[ok], x[ok], nk, len(names))
    null_summary(D, n, names, primary, 3, 5, 25)
    dd, dn = decoy(k, d, code, x, dcode, dx, nk, primary)
    print(f"decoy check (true x - decoy x) at wrong clocks: mean {np.nanmean(dd):+.4f}, sd {np.nanstd(dd):.4f}, "
          f"median pairs {np.median(dn):.0f}")
    print("planted relay, Y = 1 with probability f (power at .05 / .0017; f = 0 is the false-alarm share):")
    keep = ok & primary[d]
    got = power(k[keep], d[keep], y[keep], x[keep], nk, len(names), 3, 5, 25, (0, .10, .25, .50), flip)
    power(k[keep], d[keep], y[keep], x[keep], nk, len(names), 3, 1, 1, (0, .10, .25, .50), flip,
          "descriptive, abstention gate ignored: ")
    print(f"required: power at f = .25 >= 80% -> {'met' if got[2, 0] >= .8 else 'NOT met'}")
    return got


def score(dirs, bad, names, primary):
    clocks = np.r_[0., NULL]
    nk, nd = len(clocks), len(names)
    k, d, code, y, x, dcode, dy, dx = evaluate(dirs, bad, clocks, names)
    t0, ok = k == 0, code == 0
    print(f"A4 score. Partner bout starts x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; dropped: "
          + "; ".join(f"{r}: {np.sum(t0 & (code == i + 1))}" for i, r in enumerate(RULES)))
    D, n = by_date(k[ok], d[ok], x[ok], nk, nd)
    for i, name in enumerate(names):
        s = t0 & ok & (d == i)
        print(f"  {name}: share Y = 1 {y[s].mean() if s.any() else np.nan:.3f}, mean e {np.mean(y[s] - x[s]) if s.any() else np.nan:.3f}")
    Q, result = verdict("A4", names, D, n, 3, 5, 25, primary)
    dd, dn = decoy(k, d, code, x, dcode, dx, nk, primary)
    pd = c.p_upper(dd[1:][np.isfinite(dd[1:])], dd[0]) if np.isfinite(dd[0]) else np.nan
    print(f"decoy check (required > 0): mean true x - decoy x {dd[0]:+.4f} over {dn[0]} events, p against wrong clocks {fmt(pd)}")
    for i, name in enumerate(names):
        di, ni = decoy(k, d, code, x, dcode, dx, nk, np.arange(nd) == i)
        print(f"  decoy {name}: {di[0]:+.4f} over {ni[0]} events (no vote)")
    print("No vote:")
    i241 = names.index("sw19_241")
    print(f"  sw19_241 alone: {n[0, i241]} events, D {D[0, i241]:+.4f}")
    unit = {"sw14_119": "TBB", "sw15_091": "TBB", "sw15_078": "FORK", "sw15_090": "FORK"}
    groups = sorted({unit.get(x, x) for x in np.array(names)[Q]})
    if groups:
        U = np.column_stack([pooled(D, Q & np.array([unit.get(x, x) == g for x in names]), slice(1, None)) for g in groups])
        print(f"  linked units {groups}: T {U[0].mean():+.4f}, p {fmt(c.p_upper(U[1:].mean(1), U[0].mean()))}")
    for h, s in (120, 480), (600, 480), (300, 300):
        k2, d2, code2, y2, x2, *_ = evaluate(dirs, bad, clocks, names, h, s)
        D2, n2 = by_date(k2[code2 == 0], d2[code2 == 0], x2[code2 == 0], nk, nd)
        T2, p2 = test(D2, primary & (n2[0] >= 3))
        print(f"  horizon {h} s, silence {s} s: T {T2:+.4f}, p {fmt(p2)}, dates {np.sum(primary & (n2[0] >= 3))}")
    print(result)


# ---------------- self-test ----------------

SYN = ("sw14_119", "sw15_078", "sw15_090", "sw15_091", "sw18_140", "sw19_241")   # synthetic dates, real-looking names


def last_line(run, *args):
    """Run a --score function (on synthetic data) quietly and return its last line."""
    import contextlib
    import io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        run(*args)
    return out.getvalue().splitlines()[-1]


def train(rng, s, e, depth=500.):
    """Usual clicks about 0.8 s apart from s to e (both exact) at about `depth` m."""
    mid = np.arange(s + .8, e - .2, .8)
    t = np.r_[s, mid + rng.uniform(-.1, .1, len(mid)), e]
    return t, depth + rng.normal(0, 3, len(t))


def synth(rng, relay, span=40000.):
    """Dates with tags A (listener, 500 m) and B (partner at 150 m, B's clock + 1000 s = A's clock). B clicks in
    bouts; with `relay`, A ends a foraging bout 30-250 s after each B bout start, otherwise A cycles on its own."""
    segs = []
    for i in range(len(SYN)):
        S, a, b = [500.], [], []
        while S[-1] < span:
            S.append(S[-1] + rng.uniform(1500, 2500) + rng.uniform(600, 1000))
        b = [train(rng, s, s + rng.uniform(1500, 2500), 150.) for s in S[:-1]]   # shallow: B is never a foraging listener
        if relay:
            E = [s + rng.uniform(30, 250) for s in S[:-1]]
            a = [train(rng, e - min(rng.uniform(900, 2400), e - p - 600), e) for p, e in zip([-1e4] + E, E)]
        else:
            s = 300.
            while s < span:
                dur = rng.uniform(900, 2400)
                a.append(train(rng, s, s + dur))
                s += dur + rng.uniform(600, 1000)
        RA = tuple(np.concatenate(v) for v in zip(*a))
        RB = tuple(np.concatenate(v) for v in zip(*b))
        segs.append((SYN[i], f"A{i}", f"B{i}", 1000., RA, (RB[0] - 1000, RB[1])))
    return segs


def selftest():
    rng = np.random.default_rng(1)
    # baseline e leaves out the current bout: complete bouts of 1000, 1200, 1400 and 1600 s, event 950 s into the first
    bouts = [(0, 100)] + [(s, s + L) for s, L in zip((1000, 2600, 4400, 6400), (1000, 1200, 1400, 1600))] + [(8600, 8700)]
    L = side(tuple(np.concatenate(v) for v in zip(*[train(rng, s, e) for s, e in bouts])))
    assert L["full"].sum() == 4
    z = rng.normal(0, 1, 50)
    assert np.allclose(medians(z, np.array([0, 3, 10]), np.array([1, 7, 50])), [np.median(z[i:j]) for i, j in ((0, 1), (3, 7), (10, 50))])
    code, y, x = listen(np.array([1950.]), -np.inf, np.inf, L, [])
    assert code[0] == 0 and y[0] and abs(x[0] - (1 - 1 / 3)) < 1e-9, (code, y, x)
    assert listen(np.array([1950.]), -np.inf, np.inf, L, [2055.])[0][0] == 5        # bad time within 60 s of the end
    assert listen(np.array([1200.]), -np.inf, np.inf, L, [])[0][0] == 3             # bout under 300 s old
    clocks = np.r_[0., NULL]          # all of them: NULL[::6] holds only positive shifts, an empty null on some dates
    for relay, want in (True, lambda p: p <= .005), (False, lambda p: p > .05):
        segs = synth(np.random.default_rng(2 + relay), relay)
        names = sorted({s[0] for s in segs})
        k, d, code, y, x, *_ = evaluate(directions(segs), {}, clocks, names)
        ok = code == 0
        D, n = by_date(k[ok], d[ok], x[ok], len(clocks), len(names))
        Q, result = verdict("A4", names, D, n, 3, 5, 25)
        print(result)
        assert want(float(result.split("p=")[1].split()[0])), result
    line = last_line(score, directions(synth(np.random.default_rng(3), True)), {}, list(SYN),
                     np.array([x != "sw19_241" for x in SYN]))
    print("score path on synthetic data:", line)
    assert line.startswith("RESULT A4 p=0.00") and "direction=5/5" in line, line
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    segs = segments(D)
    names = sorted({s[0] for s in segs})
    {"--calibrate": calibrate, "--score": score}[mode](
        directions(segs), bad_times(segs), names, np.array([x != "sw19_241" for x in names]))


if __name__ == "__main__":
    main(*sys.argv[1:3])
