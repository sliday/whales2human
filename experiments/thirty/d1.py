"""D1 · Departure following: does a listener at the surface leave within 100 s after its partner
leaves? Frozen plan: thirty/plans.md (D1); shared rules: ../thirty-plan.md.

  OMP_NUM_THREADS=1 python -I experiments/thirty/d1.py <D> --selftest | --calibrate | --score

--calibrate evaluates the 2,162 wrong clocks of common.WRONG only; the true clock is never touched.
--score evaluates the true clock once, against the same wrong clocks.
This file also holds the D-common helpers (S06 surface intervals, listener rules, the per-date
score, its null, the plant and the reports) that d2.py and d3.py import.

Choices made before scoring
- Clock gate: experiments/click_clock.py <D> --score was rerun before this calibration (output
  kept beside it as d_clock_gate.txt): the 11 tags lie within 0.7 s, apart from 091a at -12.4 s,
  the 11.23 s that the clock map handles. No tag is dropped. The script does not rerun it.
- 1-Hz depth P[k] is the plain mean of the ten 10-Hz samples in [k, k+1) (no NaN in these
  files); the valid record is the whole seconds below RELEASE - 30 (heard_call.RELEASE).
- S06 pitch is in radians and is turned into degrees; 'mean pitch over [T-5, T)' is the mean of
  the 10-Hz samples whose time lies in [T-5, T).
- A closed surface interval also needs U < D. Dives are foraging runs as written; shallow runs
  (maximum under 100 m) between two foraging dives stay inside the surface interval.
- Skips. On 091a (sensor 6,432 s, where S06 misses 11.23 s) and 078c (16,346.25 s), every
  closed interval that touches 30 s around the skip is left out everywhere (as the current
  interval and from baselines), and partner departures within 30 s of it are dropped. 078c:
  partner departures after 16,316.25 s are dropped and a 078c listener needs D_L <= 16,316.25 s
  (then T and U are earlier too). Its baseline uses all its other closed intervals: they are
  durations on one tag and need no clock between tags.
- Wrong clocks: T(s) = T(0) + s on the listener's sensor clock, after the 091a map. The partner
  side (its departures and their rules) is fixed; the listener rules and baselines are rerun.
- The baseline leaves out the current interval exactly (its own contribution is subtracted).
- Required subset: U_P is the partner's arrival that ended its previous foraging dive, moved to
  the listener's clock with the same s; events without it are not in the subset. The subset
  check is the mean x over its events (pooled) at the true clock.
- 'Dates with eligible units' for the direction count: dates with at least one eligible event
  at the true clock; a date points the stated way when its mean x is above 0.
- Per-date p: the date's mean x against its finite wrong-clock means.
- Leave-one-date-out: the date is dropped, the 3-event date rule kept and the minimum number of
  qualifying dates lowered by one (3 -> 2; D3: 4 -> 3); p over the finite wrong clocks.
  lodo_max is the largest of these p; an undefined one counts as 1.
- Plant: one uniform per eligible event at pretend clock j from default_rng([20261222, j]); the
  same draws serve f = .25 and .5 (nested). Any D_L = T + U(15, 90) is a hit, so the plant turns
  a miss into a hit (x + 1, baseline unchanged) and the U(15, 90) value itself is not needed. A
  pretend clock at which the test would abstain counts as no pass (this is the power the plan's
  rules use); the share among pretend clocks with a verdict is printed beside it, descriptive.
  f = 0 gives the false alarms.
- p uses the finite S(s) only, as the plan says; how many there are is printed with the score.
- --selftest also runs the whole --score path on synthetic data (every third wrong clock).
- Linked units (no vote): qualifying dates of one S19A Name are averaged first, then units weigh
  equally; S is undefined at a clock with fewer than 3 qualifying dates, as for the main score.
- 078b as listener abstains through the n >= 3 baseline rule; nothing else singles it out.
- sw15_061cprh10.mat SHA-256 (from <D>/S06.sha256), checked on every real run:
  be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2.
Deviations from the plan
- None.
Reviewer fixes (before scoring)
- Pitch means use finite samples only: 078b has NaN pitch at 3,524.8-3,526.8 s, and the cumulative
  sum had turned every later 078b pitch mean into NaN (no eligibility change: 078b as listener
  abstains on its baseline; only the dropped-by-rule counts move).
- The s = 0 abstain gate (verdict) and the plant's gate (power) count dates with >= 3 events, as
  in all three plans, also when a caller scores dates with fewer (D2).
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from heard_call import RELEASE  # noqa: E402  (experiments/ is on sys.path through common)

SEED, PER_DATE = 20261222, 3
WRONG = np.array(c.WRONG, float)
PRE = c.SKIP_078C - 30                                   # 078c times used must be at or below this
S06_PAIRS = {p: c.PAIRS[p] for p in [("sw14_119a", "sw14_119b"), ("sw15_061b", "sw15_061c"), ("sw15_078a", "sw15_078b"),
                                     ("sw15_078a", "sw15_078c"), ("sw15_078b", "sw15_078c"), ("sw15_090a", "sw15_090b"),
                                     ("sw15_091a", "sw15_091b")]}
UNITS = {"sw14_119": "TBB", "sw15_091": "TBB", "sw15_078": "FORK", "sw15_090": "FORK"}   # S19A Name links
SHA_061C = "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2"


# ---------------- D-common: S06 surface intervals and the listener at the surface ----------------

def record(p10, pitch10, valid, skip=None, level=5):
    """1-Hz depth over the valid record, foraging dives (runs [a, b) with P > 20 m reaching 100 m), their
    departures and arrivals at `level` m (nan if undefined) and the closed surface intervals [U, D)."""
    n = min(len(p10) // 10, int(valid))
    P = p10[:10 * n].reshape(n, 10).mean(1)
    edge = np.diff(np.r_[0, (P > 20).astype(int), 0])
    a, b = np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)
    keep = np.array([P[i:j].max() >= 100 for i, j in zip(a, b)], bool)
    a, b = a[keep], b[keep]
    sh = np.r_[-1e12, np.flatnonzero(P <= level), 1e12]
    dep = sh[np.searchsorted(sh, a) - 1]
    dep = np.where(dep >= a - 300, dep, np.nan)
    arr = sh[np.searchsorted(sh, b)]
    arr = np.where(arr <= b + 299, arr, np.nan)
    U, D = arr[:-1], dep[1:]
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(U) & np.isfinite(D) & (U < D)
        if skip is not None:
            ok &= (D < skip - 30) | (U > skip + 30)       # touches 30 s around a skip: left out everywhere
    U, D = U[ok], D[ok]
    deg = np.degrees(pitch10[:10 * n])
    fin = np.isfinite(deg)                                 # 078b has 2 s of NaN pitch: mean over finite samples
    return dict(P=P, cs=np.r_[0, np.cumsum(np.where(fin, deg, 0))], cn=np.r_[0, np.cumsum(fin)], a=a, b=b,
                dep=dep, arr=arr, U=U, D=D, Ls=np.sort(D - U))


def records(D, tags, level=5):
    if any(t == "sw15_061c" for t in tags):
        assert hashlib.sha256(Path(D, "S06/sw15_061cprh10.mat").read_bytes()).hexdigest() == SHA_061C
    out = {}
    for tag in sorted(tags):
        x = c.sensors(D, tag)
        out[tag] = record(x["p"], x["pitch"], RELEASE.get(tag[5:], 10 ** 9) - 30, c.SKIPS.get(tag), level)
    return out


def move(P, L, u, pairs):
    """Partner sensor times u -> listener sensor clock: partner click clock, PAIRS, back to sensor time."""
    u = np.asarray(u, float)
    t = u + c.LOST_091A * (u > c.SKIP_091A) if P == "sw15_091a" else u
    t = t + pairs[L, P] if (L, P) in pairs else t - pairs[P, L]
    return c.sensor_time(L, t)


RULES = ("not at the surface (deeper than 10 m or outside the valid record)",
         "not in a closed surface interval (no observed departure or arrival, or beside a skip)",
         "surface age under 60 s", "nose down more than 30 degrees in [T-5, T)", "leaves within 10 s",
         "078c departure after 16,316 s", "baseline from under 3 other intervals")


def listen(T, R, tag, hi=100, lo=10):
    """Listener times T (its sensor clock) -> code (0 eligible, else 1 + first failed rule), hit, x = hit - e,
    and the current interval's U and D."""
    P, U, Dn, Ls, cs = R["P"], R["U"], R["D"], R["Ls"], R["cs"]
    if not len(U):
        U, Dn = np.array([np.inf]), np.array([np.inf])
    f = np.floor(T).astype(int)
    at = (f >= 0) & (f < len(P)) & (P[np.clip(f, 0, len(P) - 1)] <= 10)
    j = np.maximum(np.searchsorted(U, T, "right") - 1, 0)
    inside = (T >= U[j]) & (T < Dn[j])
    with np.errstate(invalid="ignore"):
        a, Lc = T - U[j], Dn[j] - U[j]
    i0 = np.clip(np.ceil(10 * (T - 5)).astype(int), 0, len(cs) - 1)
    i1 = np.clip(np.ceil(10 * T).astype(int), 0, len(cs) - 1)
    late = Dn[j] > PRE if tag == "sw15_078c" else np.zeros(len(T), bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        pitch = (cs[i1] - cs[i0]) / (R["cn"][i1] - R["cn"][i0])
        stay = Lc > a + lo                                 # current interval in the baseline denominator
        hit = stay & (Lc <= a + hi)                        # and in the numerator
        above = np.searchsorted(Ls, a + lo, "right")
        num = np.searchsorted(Ls, a + hi, "right") - above - hit
        den = len(Ls) - above - stay
        code = np.zeros(len(T), int)
        for r, ok in enumerate([at, inside, a >= 60, pitch >= -30, stay, ~late, den >= 3], 1):
            code[(code == 0) & ~ok] = r
        return code, hit, hit - num / den, U[j], Dn[j]


def no_followup(T, R):
    """At the surface but without an observed departure ending the stay (missing follow-up)."""
    k = np.searchsorted(R["a"], T)
    return (k >= len(R["a"])) | ~np.isfinite(R["dep"][np.minimum(k, len(R["a"]) - 1)])


# ---------------- D-common: per-date score, null, plant and reports ----------------

def table(k, d, x, nk, nd):
    """M[clock, date] = mean x (nan without events) and n[clock, date]."""
    i = k * nd + d
    n = np.bincount(i, minlength=nk * nd).reshape(nk, nd)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.bincount(i, x, nk * nd).reshape(nk, nd) / n, n


def score(M, n, need, keep=True, per=PER_DATE):
    """S per clock: mean of the date means over dates with >= `per` events; nan with fewer than `need` such dates."""
    q = (n >= per) & keep
    with np.errstate(invalid="ignore", divide="ignore"):
        S = np.where(q, M, 0).sum(1) / q.sum(1)
    return np.where(q.sum(1) >= need, S, np.nan)


def p_of(null, obs):
    null = np.asarray(null)[np.isfinite(null)]
    return c.p_upper(null, obs) if np.isfinite(obs) and len(null) else np.nan


def fmt(v):
    return f"{v:.4f}" if np.isfinite(v) else "NA"


def linked(M, n, names, need, per=PER_DATE):
    """S per clock over linked units: qualifying dates of one unit averaged first, then units equally."""
    q, units = n >= per, [UNITS.get(x, x) for x in names]
    cols = []
    for g in sorted(set(units)):
        m = q & np.array([u == g for u in units])
        with np.errstate(invalid="ignore", divide="ignore"):
            cols.append(np.where(m, M, 0).sum(1) / m.sum(1))
    C = np.column_stack(cols)
    f = np.isfinite(C)
    with np.errstate(invalid="ignore", divide="ignore"):
        S = np.where(f, C, 0).sum(1) / f.sum(1)
    return np.where(q.sum(1) >= need, S, np.nan)


def null_report(names, k, d, x, need, events, per=PER_DATE):
    """Calibration: eligible events per date over the wrong clocks and the spread of S(s)."""
    M, n = table(k, d, x, len(WRONG), len(names))
    print(f"{'date':10} {'median':>6} {'min':>4} {'max':>4}  share of wrong clocks with >= {per} eligible events")
    for i, x_ in enumerate(names):
        print(f"{x_:10} {np.median(n[:, i]):6.1f} {n[:, i].min():4d} {n[:, i].max():4d}  {np.mean(n[:, i] >= per):.2f}")
    q = n >= per
    ok = (q.sum(1) >= need) & ((n * q).sum(1) >= events)
    S = score(M, n, need, per=per)
    f = S[np.isfinite(S)]
    print(f"wrong clocks with a verdict (>= {need} dates, >= {events} events): {ok.mean():.3f}; median qualifying dates "
          f"{np.median(q.sum(1)):.0f}, median events on them {np.median((n * q).sum(1)):.0f}")
    if len(f):
        print(f"null S(s) over {len(f)} finite wrong clocks: mean {f.mean():+.4f}, sd {f.std():.4f}, 5th {np.quantile(f, .05):+.4f}, "
              f"95th {np.quantile(f, .95):+.4f}, 99.83th {np.quantile(f, .9983):+.4f}, max {f.max():+.4f}")
    print("null by shift (s > 0 places the partner event later on the listener's clock): finite S, verdicts, mean S")
    for lo, hi in (120, 300), (300, 600), (600, 900), (900, 1201):
        cells = []
        for sg in 1, -1:
            m = (np.abs(WRONG) >= lo) & (np.abs(WRONG) < hi) & (np.sign(WRONG) == sg)
            fin = m & np.isfinite(S)
            cells.append(f"s {'+' if sg > 0 else '-'}: {fin.sum():4d}, {np.sum(m & ok):4d}, "
                         + (f"{S[fin].mean():+.4f}" if fin.any() else "NA"))
        print(f"  |s| {lo}-{min(hi, 1200)}: " + "; ".join(cells))
    return M, n, S


def power(k, d, hit, x, names, need, events, levels=(0, .25, .5), label="", per=PER_DATE, gate=PER_DATE):
    """Plant on 200 pretend clocks (|s*| >= 300 s): miss -> hit with probability f; p against S(s), |s - s*| > 300.
    The abstain gate counts dates with >= `gate` events, as verdict() does at s = 0."""
    nd = len(names)
    M, n = table(k, d, x, len(WRONG), nd)
    S = score(M, n, need, per=per)
    star = np.random.default_rng(SEED).choice(WRONG[np.abs(WRONG) >= 300], 200, replace=False)
    got, quiet = np.zeros((len(levels), 2)), 0
    for j, s in enumerate(star):
        i = int(np.flatnonzero(WRONG == s)[0])
        q, g = n[i] >= per, n[i] >= gate
        if g.sum() < need or n[i, g].sum() < events:
            quiet += 1                                   # the test would abstain here: no pass
            continue
        null, e = S[np.abs(WRONG - s) > 300], k == i
        u = np.random.default_rng([SEED, j]).random(e.sum())
        for li, f in enumerate(levels):
            Mp, _ = table(np.zeros(e.sum(), int), d[e], x[e] + (~hit[e] & (u < f)), 1, nd)
            p = p_of(null, Mp[0, q].mean())
            got[li] += p <= .05, p <= .0017
    live = max(len(star) - quiet, 1)
    for f, (a, b) in zip(levels, got):
        print(f"  {label}f = {f}: p <= .05 at {a / len(star):.0%} of 200 pretend clocks, p <= .0017 at {b / len(star):.0%}"
              f" (descriptive, of the {len(star) - quiet} with a verdict: {a / live:.0%} and {b / live:.0%})"
              + ("  (false alarms)" if f == 0 else ""))
    print(f"  {label}pretend clocks where the test would abstain (counted as no pass): {quiet}")
    return got / len(star)


def verdict(tid, names, k, d, x, nk, need, events, per=PER_DATE):
    """Row 0 is the true clock. Date table, leave-one-date-out, bootstrap, linked units; returns the RESULT line."""
    nd = len(names)
    M, n = table(k, d, x, nk, nd)
    S = score(M, n, need, per=per)
    p, q = p_of(S[1:], S[0]), n[0] >= per
    lodo = {}
    for i in np.flatnonzero(q) if q.sum() > 1 else []:
        Si = score(M, n, need - 1, np.arange(nd) != i, per)
        lodo[i] = p_of(Si[1:], Si[0])
    print(f"{'date':10} {'events':>6} {'mean x':>8} {'own p':>7} {'p without':>9}")
    for i, name in enumerate(names):
        own = p_of(M[1:, i], M[0, i]) if n[0, i] else np.nan
        print(f"{name:10} {n[0, i]:6d} {M[0, i]:+8.4f} {fmt(own):>7} {fmt(lodo.get(i, np.nan)):>9}"
              + ("" if q[i] else f"  (under {per} events: not in the score)"))
    units, f = int(n[0, q].sum()), S[1:][np.isfinite(S[1:])]
    print(f"S(0) = {S[0]:+.4f} over {q.sum()} dates and {units} events; p = {fmt(p)} against {len(f)} finite wrong clocks"
          + (f" (null mean {f.mean():+.4f}, sd {f.std():.4f})" if len(f) else ""))
    if q.any():
        m = M[0, q]
        B = m[np.random.default_rng(SEED).integers(len(m), size=(9999, len(m)))].mean(1)
        print(f"date-bootstrap 95% interval of S(0) (descriptive): {np.quantile(B, .025):+.4f} to {np.quantile(B, .975):+.4f}")
    SL = linked(M, n, names, need, per)
    print(f"linked units (no vote): S {SL[0]:+.4f}, p {fmt(p_of(SL[1:], SL[0]))}")
    has, g = n[0] > 0, n[0] >= PER_DATE                 # the s = 0 gate counts dates with >= 3 events (D1-D3 plans)
    abstain = g.sum() < need or n[0, g].sum() < events
    lmax = max(1.0 if not np.isfinite(v) else v for v in lodo.values()) if lodo else np.nan
    return (f"RESULT {tid} p={fmt(p)} lodo_max={fmt(lmax)} direction={int((M[0, has] > 0).sum())}/{int(has.sum())} "
            f"units={units} abstain={'yes' if abstain else 'no'}")


def rule_counts(code, rules, t0):
    return "; ".join(f"{r}: {np.sum(t0 & (code == i + 1))}" for i, r in enumerate(rules))


# ---------------- D1 ----------------

def departures(R, tag):
    """Partner departures with the partner-side rules, the arrival before each (nan if none), and dropped counts."""
    dep, prev = R["dep"], np.r_[np.nan, R["arr"][:-1]]
    ok = np.isfinite(dep)
    drop = {"no departure at 5 m in the 300 s before the dive": int((~ok).sum())}
    with np.errstate(invalid="ignore"):
        bad = ok & ((dep > PRE) if tag == "sw15_078c" else c.near_skip(tag, dep))
    drop["078c after 16,316 s or within 30 s of a skip"] = int(bad.sum())
    ok &= ~bad
    return dep[ok], prev[ok], drop


def directions(pairs):
    return [(a[:8], L, P) for a, b in pairs for L, P in ((a, b), (b, a))]


def evaluate(R, pairs, clocks, names, hi=100):
    """Flat arrays over (direction, partner departure, clock): k, d, code, hit, x, far (arrivals >= 120 s apart),
    T, U_L, D_L and the direction index."""
    out = []
    for di, (date, L, P) in enumerate(directions(pairs)):
        dp, up, _ = departures(R[P], P)
        k = np.tile(np.arange(len(clocks)), len(dp))
        T = (move(P, L, dp, pairs)[:, None] + clocks).ravel()
        UP = (move(P, L, up, pairs)[:, None] + clocks).ravel()
        code, hit, x, UL, DL = listen(T, R[L], L, hi)
        with np.errstate(invalid="ignore"):
            far = np.abs(UL - UP) >= 120
        out.append((k, np.full(k.size, names.index(date)), code, hit, x, far, T, UL, DL, np.full(k.size, di)))
    return [np.concatenate(v) for v in zip(*out)]


def calibrate(R, pairs, names):
    print("D1 calibration: the 2,162 wrong clocks only (common.WRONG), nothing at the true clock.")
    for tag, r in sorted(R.items()):
        dp, _, drop = departures(r, tag)
        print(f"  {tag}: foraging dives {len(r['a'])}, partner departures kept {len(dp)} (dropped: "
              + "; ".join(f"{a} {b}" for a, b in drop.items()) + f"), closed intervals {len(r['U'])}")
    k, d, code, hit, x, far, *_ = evaluate(R, pairs, WRONG, names)
    ok = code == 0
    print("mean events per wrong clock dropped by rule: "
          + "; ".join(f"{r}: {np.sum(code == i + 1) / len(WRONG):.1f}" for i, r in enumerate(RULES)))
    null_report(names, k[ok], d[ok], x[ok], 3, 15)
    s = ok & far
    sub = np.bincount(k[s], x[s], len(WRONG)) / np.maximum(np.bincount(k[s], minlength=len(WRONG)), 1)
    print(f"required subset (arrivals >= 120 s apart) at wrong clocks: mean x {sub.mean():+.4f}, sd {sub.std():.4f}, "
          f"median events {np.median(np.bincount(k[s], minlength=len(WRONG))):.0f}")
    print("planted following (miss -> hit with probability f; power at p <= .05 / .0017):")
    got = power(k[ok], d[ok], hit[ok], x[ok], names, 3, 15)
    a = got[2, 0]
    print(f"declared plant f = 0.5: power at .05 = {a:.2f} -> "
          + ("retirement possible if p > .05" if a >= .8 else "uninformative if p > .05" if a < .5 else "'not shown' if p > .05"))


def score_run(R, pairs, names, D=None, wrong=WRONG):
    clocks = np.r_[0., wrong]
    nk = len(clocks)
    k, d, code, hit, x, far, T, UL, DL, di = evaluate(R, pairs, clocks, names)
    t0, ok = k == 0, code == 0
    dirs = directions(pairs)
    for tag, r in sorted(R.items()):
        dp, _, drop = departures(r, tag)
        print(f"  {tag}: foraging dives {len(r['a'])}, partner departures kept {len(dp)}, dropped " + str(drop))
    miss = np.zeros(len(T), bool)
    for i, (_, L, _) in enumerate(dirs):
        m = t0 & (di == i) & (code == 2)
        miss[m] = no_followup(T[m], R[L])
    print(f"D1 score. Partner departures x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; "
          f"missing follow-up (at the surface, no observed departure) {miss.sum()}; dropped by rule: " + rule_counts(code, RULES, t0))
    print("every eligible event at the true clock: date, partner -> listener, T, surface age, D_L - T, hit, e, x, |U_L - U_P| >= 120")
    for i in np.flatnonzero(t0 & ok):
        date, L, P = dirs[di[i]]
        print(f"  {date} {P}->{L} T {T[i]:8.1f} a {T[i] - UL[i]:6.0f} D_L-T {DL[i] - T[i]:6.0f} hit {int(hit[i])} "
              f"e {hit[i] - x[i]:.3f} x {x[i]:+.3f} far {bool(far[i])}")
    M, n = table(k[ok], d[ok], x[ok], nk, len(names))
    q = n[0] >= PER_DATE
    print(f"eligible events on dates with under 3 (abstained): {int(n[0, ~q].sum())}")
    result = verdict("D1", names, k[ok], d[ok], x[ok], nk, 3, 15)
    s = t0 & ok & far
    print(f"required subset, arrivals >= 120 s apart (mean x > 0 required): {x[s].mean() if s.any() else np.nan:+.4f} over {s.sum()} events")
    print("No vote:")
    for hi in 60, 180:
        k2, d2, code2, _, x2, *_ = evaluate(R, pairs, clocks, names, hi)
        M2, n2 = table(k2[code2 == 0], d2[code2 == 0], x2[code2 == 0], nk, len(names))
        S2 = score(M2, n2, 3)
        print(f"  window (10, {hi}]: S {S2[0]:+.4f}, p {fmt(p_of(S2[1:], S2[0]))}")
    keep = np.array([x_ != "sw15_078" for x_ in names])
    S2 = score(M, n, 3, keep)
    print(f"  without 19 Mar 2015: S {S2[0]:+.4f}, p {fmt(p_of(S2[1:], S2[0]))}")
    if D is not None:
        R10 = records(D, R.keys(), level=10)
        k2, d2, code2, _, x2, *_ = evaluate(R10, pairs, clocks, names)
        M2, n2 = table(k2[code2 == 0], d2[code2 == 0], x2[code2 == 0], nk, len(names))
        S2 = score(M2, n2, 3)
        print(f"  departures and arrivals at 10 m: S {S2[0]:+.4f}, p {fmt(p_of(S2[1:], S2[0]))}")
    print(result)
    return result


# ---------------- self-test ----------------

def write_dive(p, pitch, t0, dur, depth=600.):
    """A dive from second t0 into 10-Hz arrays: 1.5 m/s down to `depth`, bottom, 1.5 m/s up."""
    t = np.arange(int(dur * 10)) / 10
    p[int(t0 * 10):int(t0 * 10) + len(t)] = np.minimum.reduce([1 + 1.5 * t, np.full(len(t), depth), 1 + 1.5 * (dur - t)])
    pitch[int(t0 * 10):int(t0 * 10) + len(t)] = np.where(t < depth / 1.5, -.8, np.where(t > dur - depth / 1.5, .8, 0))


def synth(rng, follow, dates=5, span=60000, off=500.):
    """Dates with tags a and b (b's clock + off = a's clock). With `follow`, a leaves 20-80 s after b each time."""
    R, pairs = {}, {}
    for i in range(dates):
        A, B = f"syn_{i:04d}a", f"syn_{i:04d}b"
        pa, sa, pb, sb = np.ones(span * 10), np.zeros(span * 10), np.ones(span * 10), np.zeros(span * 10)
        t, ta = 1000., 1500.
        while t + 4000 < span:
            dur, gap = rng.uniform(1800, 2700), rng.uniform(600, 900)
            write_dive(pb, sb, t - off, dur)
            if follow:
                write_dive(pa, sa, t + rng.uniform(20, 80), dur - rng.uniform(100, 300))
            t += dur + gap
        while not follow and ta + 4000 < span:
            dur = rng.uniform(1800, 2700)
            write_dive(pa, sa, ta, dur)
            ta += dur + rng.uniform(600, 900)
        R[A], R[B] = record(pa, sa, span), record(pb, sb, span)
        pairs[A, B] = off
    return R, pairs


def selftest():
    p, s = np.ones(30000), np.zeros(30000)
    write_dive(p, s, 100, 1000)
    write_dive(p, s, 1500, 1000)
    R = record(p, s, 3000)
    assert np.array_equal(R["dep"], [102, 1502]) and R["arr"][0] == 1097 and len(R["U"]) == 1, (R["dep"], R["arr"])
    assert np.array_equal(record(p, s, 3000, skip=1300.)["U"], [])           # interval touches 30 s around a skip
    s2 = s.copy()
    s2[50] = np.nan                                     # an early NaN pitch sample spoils no later pitch mean
    assert listen(np.array([1200.]), record(p, s2, 3000), "x")[0][0] == 7    # fails only the baseline rule
    # intervals of 250, 300, 400, 500 and 600 s; e = #{a+10 < L <= a+100} / #{L > a+10} over the others
    R = dict(P=np.ones(5000), cs=np.zeros(50001), cn=np.arange(50001), a=np.array([]), dep=np.array([]),
             U=np.array([0., 1000, 2000, 3000, 4000]), D=np.array([250., 1300, 2400, 3500, 4600]))
    R["Ls"] = np.sort(R["D"] - R["U"])
    code, hit, x, *_ = listen(np.array([4150., 1100., 1210., 1030.]), R, "x")
    # a = 150 in 600 s: no hit, e = 1/4 (250); a = 100 in 300 s: no hit, e = 0/4; a = 210 in 300 s: hit, e = 1/4 (250)
    assert np.array_equal(code, [0, 0, 0, 3]) and np.array_equal(hit[:3], [False, False, True]), (code, hit)
    assert np.allclose(x[:3], [-1 / 4, 0, 3 / 4]), x
    pairs = {("sw15_091a", "sw15_091b"): 2011.47}
    assert np.allclose(move("sw15_091b", "sw15_091a", [3000., 6000.], pairs), [5011.47, 8000.24])
    assert np.allclose(move("sw15_091a", "sw15_091b", [6000., 7000.], pairs), [3988.53, 4999.76])
    clocks = np.r_[0., WRONG[::3]]                       # both signs (WRONG alternates them)
    for follow, want in (True, lambda p: p <= .005), (False, lambda p: p > .05):
        R, pairs = synth(np.random.default_rng(3), follow)
        names = sorted({a[:8] for a, _ in pairs})
        k, d, code, hit, x, *_ = evaluate(R, pairs, clocks, names)
        ok = code == 0
        result = verdict("D1", names, k[ok], d[ok], x[ok], len(clocks), 3, 15)
        print(result)
        assert want(float(result.split("p=")[1].split()[0])), result
    result = score_run(R, pairs, names, wrong=WRONG[::3])                     # the --score path, on synthetic data
    assert result.startswith("RESULT D1 p=") and float(result.split("p=")[1].split()[0]) > .05, result
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    R = records(D, {t for p in S06_PAIRS for t in p})
    names = sorted({a[:8] for a, _ in S06_PAIRS})
    if mode == "--calibrate":
        calibrate(R, S06_PAIRS, names)
    elif mode == "--score":
        score_run(R, S06_PAIRS, names, D)


if __name__ == "__main__":
    main(*sys.argv[1:3])
