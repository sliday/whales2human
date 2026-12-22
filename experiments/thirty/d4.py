"""D4 · Strike following at depth: does a listener make a sudden acceleration burst within 30 s
after its partner does? Frozen plan: thirty/plans.md (D4, with D1's pairs, clock map, valid data
and 078c rule); shared rules: ../thirty-plan.md.

  OMP_NUM_THREADS=1 python -I experiments/thirty/d4.py <D> --selftest | --calibrate | --score

--calibrate touches the 2,162 wrong clocks only, never the true clock. --score runs the true clock once.
This file also holds the D1 helpers (pairs, clock map, valid data, date score, pretend clocks,
verdict) that d5.py and d6.py import.

Choices made before scoring
- Pairs and clock map as D1: the 7 S06 pairs of common.PAIRS. A partner sensor time goes to its
  click clock (091a: u + 11.23 s when u > 6,432 s; S06 = click clock on the other tags), through
  PAIRS to the listener's click clock, then to its sensor clock with common.sensor_time. A wrong
  clock s is added on the listener's clock.
- Valid data: S06 cut 30 s before a listed heard_call.RELEASE (as CD3); zc on the cut record.
- 078c rule: every 078c time used across tags (partner event, listener window [T-330, T+90]) at
  or below 16,316.25 s (the skip minus 30 s). Single-tag quantities (the burst threshold) use the
  whole valid record.
- 091a: sensor times in [6,402, 6,462] s are left out (30 s around the skip on both its sensor
  and click clock): partner events there are dropped, listener windows may not touch it.
- j(k) = 10 x Euclidean norm of A(k+1) - A(k). Threshold: 99.5th percentile of finite j at
  zc >= 300 m over the valid record. Exceedance: j > threshold at any depth. Fresh: no exceedance
  in the 300 samples before. Burst time k/10 s. zc at T is read at sample floor(10 T).
- A 'listener burst' (the hit and the [T-10, T] rule) is a fresh burst at any depth, as the
  plan's behaviour line defines it; the baseline counts fresh bursts at zc >= 300 m, as its
  baseline line says. Windows on sample times: hit (T+3, T+30], far (T+63, T+90], [T-10, T],
  baseline [T-330, T-30).
- e = 1 - exp(-27 r) serves both windows, so the near-minus-far contrast per event is
  hit_near - hit_far; it is scored like S (same qualifying dates, same wrong clocks).
- S(s) is undefined with fewer than 4 qualifying dates (as D5; D4 states the 4 dates only at s = 0).
- Leave-one-date-out: each of the 5 dates left out in turn at every clock; S(s) then needs 3
  qualifying dates. An undefined one counts as 1 in lodo_max (as d1.py); NA only when p is NA.
- Per-date p: m_d(0) against m_d(s) at the wrong clocks where that date has >= 20 events.
  Direction: over dates with an eligible event at s = 0, m_d(0) above the median of that date's
  m_d(s) at the wrong clocks. The plan's expected direction is 'higher at the true clock than at
  wrong clocks', and the excess has a non-zero null mean (the 30-s freshness rule and the
  already-started rule lift hits above e), so 'positive' is read against the wrong clocks; the
  count of m_d(0) > 0 is printed too.
- Pretend clocks: default_rng(20261222).choice(WRONG offsets with |s| >= 300, 200, replace=False).
  At pretend clock i one uniform u per eligible event (run order) from default_rng([20261222, i]);
  planted hit = hit or u < f, so the levels are nested. p against the unplanted S(s) at wrong
  clocks with |s - s*| > 300. A pretend clock where the test would abstain counts as no pass;
  power among the pretend clocks with a verdict is printed as well. --score warns when S is
  defined at fewer than 999 wrong clocks (the shared minimum of null draws).
- Descriptive after the score (no vote): date-bootstrap interval (9,999 resamples of the
  qualifying dates, default_rng(20261222)); linked units {119+091}, {078+090}, {061} (date means
  averaged within a unit, units equal, at clocks where S(s) is defined); lag profile of x in 10-s
  bins (T+b, T+b+10], b = -60..50, e = 1 - exp(-10 r), over the eligible events (bins touching
  [T-10, T] are 0 by the eligibility rule); thresholds 99th and 99.8th percentile; depth 200 m
  (replaces 300 m in the threshold set, partner events, listener depth and baseline); windows
  (3, 15] and (3, 60] (e with 12 s and 57 s); without 19 March 2015 (its leave-one-out).
- Clock gate: click_clock.py <D> --score, rerun for D1 (d_clock_gate.txt beside the calibration
  outputs): the 11 tags lie within 0.9 s, apart from 091a, whose 11.23 s the clock map handles.
  This script does not rerun it. No click list is used, so the shared-click rule does not apply.
Deviations from the plan
- None.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from heard_call import RELEASE  # noqa: E402  (common puts experiments/ on the path)

TAGS = tuple("sw" + x for x in "14_119a 14_119b 15_061b 15_061c 15_078a 15_078b 15_078c 15_090a 15_090b "
             "15_091a 15_091b".split())
PAIRS = {k: v for k, v in c.PAIRS.items() if set(k) <= set(TAGS)}        # the 7 D1 pairs (click clocks)
DIRS = [(a[:8], L, P) for a, b in PAIRS for L, P in ((a, b), (b, a))]      # (date, listener, partner)
NAMES = sorted({d for d, _, _ in DIRS})
UNIT = {"sw14_119": "TBB", "sw15_091": "TBB", "sw15_078": "FORK", "sw15_090": "FORK", "sw15_061": "061"}
CUT = c.SKIP_078C - 30                          # 078c times used with 078a or 078b
GAP = (c.SKIP_091A - 30, c.SKIP_091A + 30)      # 091a sensor times left out
NULL = np.array(c.WRONG, float)
PRETEND = np.random.default_rng(20261222).choice(np.array([w for w in c.WRONG if abs(w) >= 300], float), 200,
                                                 replace=False)


# ---------------- D1 helpers, shared with d5.py and d6.py ----------------

def checksums(D):
    """Compare the 11 S06 files with <D>/S06.sha256 (061c is not in heard-call.sha256)."""
    listed = dict(line.split()[::-1] for line in Path(D, "S06.sha256").read_text().splitlines() if line.strip())
    bad = [t for t in TAGS if hashlib.sha256(Path(D, "S06", f"{t}prh10.mat").read_bytes()).hexdigest()
           != listed.get(f"{t}prh10.mat")]
    print(f"S06 checksums against S06.sha256: {'all 11 match' if not bad else 'MISMATCH ' + ', '.join(bad)}"
          f" (sw15_061c {listed.get('sw15_061cprh10.mat', 'not listed')})")


def load(D, tag):
    """S06 p, pitch and A at 10 Hz, cut 30 s before a listed release (CD3)."""
    x = c.sensors(D, tag)
    n = min(len(x["p"]), 10 * (RELEASE[tag[5:]] - 30)) if tag[5:] in RELEASE else len(x["p"])
    return {k: x[k][:n] for k in ("p", "pitch", "A")}


def to_listener(P, L, t):
    """D1 clock map: partner sensor time -> listener sensor time."""
    t = np.asarray(t, float)
    if P == "sw15_091a":
        t = t + c.LOST_091A * (t > c.SKIP_091A)
    t = t - PAIRS[P, L] if (P, L) in PAIRS else t + PAIRS[L, P]
    return c.sensor_time(L, t)


def clocked(tag, lo, hi, end):
    """[lo, hi] lies in the tag's valid record [0, end], at or before CUT on 078c and clear of GAP on 091a."""
    ok = (lo >= 0) & (hi <= end)
    if tag == "sw15_078c":
        ok = ok & (hi <= CUT)
    if tag == "sw15_091a":
        ok = ok & ((hi < GAP[0]) | (lo > GAP[1]))
    return ok


def n_in(x, a, b, closed="right"):
    """Number of sorted times x in (a, b] ('right'), [a, b) ('left') or [a, b] ('both')."""
    return (np.searchsorted(x, b, "left" if closed == "left" else "right")
            - np.searchsorted(x, a, "right" if closed == "right" else "left"))


def run(feat, events, listen, clocks, labels=None, **kw):
    """Flat arrays over (direction, partner event, clock): clock index, date index, direction index, T,
    then listen(feat[L], T[, label], **kw). events[P] = partner event times on P's clock."""
    out = []
    for g, (date, L, P) in enumerate(DIRS):
        T0 = to_listener(P, L, events[P])
        T = (T0[:, None] + clocks).ravel()
        k = np.tile(np.arange(len(clocks)), len(T0))
        extra = () if labels is None else (np.repeat(labels[P], len(clocks)),)
        out.append((k, np.full(k.size, NAMES.index(date)), np.full(k.size, g), T, *listen(feat[L], T, *extra, **kw)))
    return [np.concatenate(v) for v in zip(*out)]


def by_date(k, d, x, nk, nd=len(NAMES)):
    """D[clock, date] = mean x (nan without events), and n[clock, date]."""
    i = k * nd + d
    n = np.bincount(i, minlength=nk * nd).reshape(nk, nd)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.bincount(i, x, nk * nd).reshape(nk, nd) / n, n


def S_of(D, n, min_n, min_dates, keep=True):
    """S per clock: mean of the date means over dates with >= min_n events; nan with fewer than min_dates."""
    Q = (n >= min_n) & keep
    with np.errstate(invalid="ignore", divide="ignore"):
        S = np.where(Q, D, 0).sum(1) / Q.sum(1)
    return np.where(Q.sum(1) >= min_dates, S, np.nan)


def p_true(S):
    """One-sided p of row 0 (true clock) against the finite other rows."""
    null = S[1:][np.isfinite(S[1:])]
    return c.p_upper(null, S[0]) if np.isfinite(S[0]) and len(null) else np.nan


def fmt(v):
    return f"{v:.4f}" if np.isfinite(v) else "NA"


def dropped(k, code, rules, nk, at=None):
    """Events dropped by each rule: mean per clock, or the count at clock `at`."""
    sel = np.ones(len(k), bool) if at is None else k == at
    return "; ".join(f"{r}: {np.sum(sel & (code == i + 1)) / (nk if at is None else 1):.1f}" for i, r in enumerate(rules))


def null_report(D, n, need):
    """Eligible counts per date at the wrong clocks, the null of S and each date's null mean."""
    min_n, min_dates, min_events = need
    print(f"{'date':9} {'median':>6} {'min':>4} {'max':>4} {'share >= ' + str(min_n):>12} {'null m_d mean':>13} {'sd':>6}")
    for i, x in enumerate(NAMES):
        q = n[:, i] >= min_n
        m = D[q, i]
        print(f"{x:9} {np.median(n[:, i]):6.1f} {n[:, i].min():4d} {n[:, i].max():4d} {q.mean():12.2f} "
              f"{m.mean() if q.any() else np.nan:+13.4f} {m.std() if q.any() else np.nan:6.4f}")
    S = S_of(D, n, min_n, min_dates)
    ev = np.where(n >= min_n, n, 0).sum(1)
    f = np.isfinite(S)
    print(f"wrong clocks with a verdict (>= {min_dates} dates with >= {min_n} events, >= {min_events} events): "
          f"{np.mean(f & (ev >= min_events)):.3f}; S defined at {f.sum()} of {len(S)}")
    print(f"null S: mean {S[f].mean():+.4f}, sd {S[f].std():.4f}, 95th {np.quantile(S[f], .95):+.4f}, "
          f"99.83th {np.quantile(S[f], .9983):+.4f}")
    return S


def power(k, d, hit, e, need, levels, S, far=None, C=None):
    """Planted hits at the 200 pretend clocks against S(s) with |s - s*| > 300. With `far` and its null C,
    the near-minus-far contrast too. Prints and returns power at p <= .05 (rows: levels)."""
    min_n, min_dates, min_events = need
    nd, order = len(NAMES), np.argsort(k, kind="stable")
    bounds = np.searchsorted(k[order], np.arange(len(NULL) + 1))
    got, gotc, quiet = np.zeros((len(levels), 2)), np.zeros((len(levels), 2)), 0
    for i, s in enumerate(PRETEND):
        j = int(np.flatnonzero(NULL == s)[0])
        sel = order[bounds[j]:bounds[j + 1]]
        dd, nn = d[sel], np.bincount(d[sel], minlength=nd)
        Q = nn >= min_n
        if Q.sum() < min_dates or nn[Q].sum() < min_events:
            quiet += 1
            continue
        away = np.abs(NULL - s) > 300
        u = np.random.default_rng([20261222, i]).random(len(sel))
        for li, f in enumerate(levels):
            h = hit[sel] | (u < f)
            for x, null, out in ((h - e[sel], S, got), (h.astype(float) - (far[sel] if far is not None else 0), C, gotc)):
                if null is None:
                    continue
                p = c.p_upper(null[away & np.isfinite(null)], (np.bincount(dd, x, nd)[Q] / nn[Q]).mean())
                out[li] += p <= .05, p <= .0017
    for li, f in enumerate(levels):
        print(f"  f = {f:.2f}: p <= .05 at {got[li, 0] / 200:.1%}, p <= .0017 at {got[li, 1] / 200:.1%} of 200 pretend clocks"
              + (f"; near-minus-far contrast p <= .05 at {gotc[li, 0] / 200:.1%}" if C is not None else ""))
    print(f"  pretend clocks where the test would abstain (no pass): {quiet}; power at .05 among the "
          f"{200 - quiet} with a verdict: " + ", ".join(f"f = {f:.2f} {g / max(200 - quiet, 1):.1%}" for f, g in zip(levels, got[:, 0])))
    return got[:, 0] / 200


def verdict(tid, D, n, need):
    """Date table, S(0), p, leave-one-date-out p and the RESULT line; returns (S, Q0, line)."""
    min_n, min_dates, min_events = need
    nd = len(NAMES)
    S = S_of(D, n, min_n, min_dates)
    p = p_true(S)
    lodo = np.array([p_true(S_of(D, n, min_n, min_dates - 1, np.arange(nd) != i)) for i in range(nd)])
    Q0, has = n[0] >= min_n, n[0] > 0
    med = np.full(nd, np.nan)
    print(f"{'date':9} {'events':>6} {'m_d':>8} {'null median':>11} {'own p':>7} {'p without':>9}")
    for i, x in enumerate(NAMES):
        q = n[1:, i] >= min_n
        med[i] = np.median(D[1:, i][q]) if q.any() else np.nan
        own = c.p_upper(D[1:, i][q], D[0, i]) if has[i] and q.any() else np.nan
        print(f"{x:9} {n[0, i]:6d} {D[0, i]:+8.4f} {med[i]:+11.4f} {fmt(own):>7} {fmt(lodo[i]):>9}"
              + ("" if Q0[i] else "  does not qualify"))
    print(f"S = {S[0]:+.4f} over {Q0.sum()} dates and {n[0, Q0].sum()} events; p = {fmt(p)} against "
          f"{np.isfinite(S[1:]).sum()} wrong clocks; null mean {np.nanmean(S[1:]):+.4f}")
    if np.isfinite(S[1:]).sum() < 999:
        print("WARNING: S is defined at fewer than 999 wrong clocks, below the shared minimum of 999 null draws")
    print(f"dates with m_d > 0 (descriptive): {int((D[0, has] > 0).sum())}/{int(has.sum())}")
    units = int(n[0, Q0].sum())
    abstain = Q0.sum() < min_dates or units < min_events
    line = (f"RESULT {tid} p={fmt(p)} lodo_max={fmt(np.nan_to_num(lodo, nan=1).max()) if np.isfinite(p) else 'NA'} "
            f"direction={int((D[0, has] > med[has]).sum())}/{int(has.sum())} units={units} "
            f"abstain={'yes' if abstain else 'no'}")
    return S, Q0, line


def linked(D, n, min_n, S):
    """Linked units: date means averaged within a unit, units weigh equally; nan where S is."""
    Q = n >= min_n
    with np.errstate(invalid="ignore", divide="ignore"):
        cols = [np.where(Q & m, D, 0).sum(1) / (Q & m).sum(1)
                for m in (np.array([UNIT[x] == u for x in NAMES]) for u in sorted(set(UNIT.values())))]
    L = np.nanmean(np.column_stack(cols), 1)
    return np.where(np.isfinite(S), L, np.nan)


def descriptive(D, n, S, Q0, need):
    """Date-bootstrap interval of S(0) and the linked-unit score (no vote)."""
    m = D[0, Q0]
    if len(m):
        boot = m[np.random.default_rng(20261222).integers(len(m), size=(9999, len(m)))].mean(1)
        print(f"date-bootstrap 95% interval of S(0): [{np.quantile(boot, .025):+.4f}, {np.quantile(boot, .975):+.4f}]")
    Lk = linked(D, n, need[0], S)
    print(f"linked units {{119+091}}, {{078+090}}, {{061}}: {Lk[0]:+.4f}, p {fmt(p_true(Lk))}")


def variant(label, D, n, need, keep=True):
    S = S_of(D, n, need[0], need[1] - (keep is not True), keep)
    print(f"  {label}: S {S[0]:+.4f}, p {fmt(p_true(S))}, dates {np.sum((n[0] >= need[0]) & keep)}")


def last_line(f, *args):
    """Run a --score function quietly (synthetic data) and return its last line."""
    import contextlib
    import io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        f(*args)
    return out.getvalue().splitlines()[-1]


# ---------------- D4 ----------------

NEED = (20, 4, 150)                       # events per qualifying date, dates, events
LEVELS = (0, .05, .10, .20)
RULES = ("[T-330, T] outside the listener's valid, clocked record", "missing follow-up: [T-330, T+90] not all valid",
         "listener shallower than 300 m at T", "listener burst in [T-10, T]", "under 150 s at 300 m or deeper in [T-330, T-30)")


def bursts(p, A, q=99.5, depth=300):
    """zc, all fresh bursts (s) and those at zc >= depth, of one tag's valid record."""
    zc = np.convolve(p, np.ones(51) / 51, "same")
    j = 10 * np.linalg.norm(np.diff(A, axis=0), axis=1)
    deep = (zc[:-1] >= depth) & np.isfinite(j)
    over = np.flatnonzero(j > np.percentile(j[deep], q))
    k = over[np.diff(over, prepend=-301) > 300]
    return zc, k / 10, k[zc[k] >= depth] / 10


def features(D, q=99.5, depth=300):
    out = {}
    for tag in TAGS:
        x = load(D, tag)
        zc, fresh, deep = bursts(x["p"], x["A"], q, depth)
        out[tag] = dict(tag=tag, end=(len(zc) - 1) / 10, zc=zc, fresh=fresh, deep=deep, depth=depth,
                        cz=np.r_[0, np.cumsum(zc >= depth)])
    return out


def events(feat):
    """Partner events: fresh bursts at zc >= depth, in its valid, clocked record."""
    return {t: x["deep"][clocked(t, x["deep"], x["deep"], x["end"])] for t, x in feat.items()}


def listen(x, T, near=(3, 30)):
    """D4 rules at listener times T: code (0 eligible, else 1 + first rule broken), hit, e, far hit, r."""
    zc, cz = x["zc"], x["cz"]
    i = np.clip(np.floor(10 * T).astype(int), 0, len(zc) - 1)
    a, b = (np.clip(np.ceil(10 * (T - w)).astype(int), 0, len(cz) - 1) for w in (330, 30))
    secs = (cz[b] - cz[a]) / 10
    code = np.zeros(len(T), int)
    for r, ok in enumerate([clocked(x["tag"], T - 330, T, x["end"]), clocked(x["tag"], T - 330, T + 90, x["end"]),
                            zc[i] >= x["depth"], n_in(x["fresh"], T - 10, T, "both") == 0, secs >= 150], 1):
        code[(code == 0) & ~ok] = r
    with np.errstate(invalid="ignore", divide="ignore"):
        rate = n_in(x["deep"], T - 330, T - 30, "left") / secs
    return (code, n_in(x["fresh"], T + near[0], T + near[1]) > 0, 1 - np.exp(-(near[1] - near[0]) * rate),
            n_in(x["fresh"], T + 63, T + 90) > 0, rate)


def calibrate(make):
    print("D4 calibration: the 2,162 wrong clocks only, nothing at the true clock.")
    feat = make()
    ev = events(feat)
    print("per tag: fresh bursts at zc >= 300 m over the valid record / of them usable as partner events "
          "(078c rule, 091a gap)")
    print("  " + ", ".join(f"{t[5:]} {len(x['deep'])}/{len(ev[t])}" for t, x in feat.items()))
    k, d, g, T, code, hit, e, far, rate = run(feat, ev, listen, NULL)
    ok = code == 0
    print("mean events per wrong clock dropped by rule: " + dropped(k, code, RULES, len(NULL)))
    print("eligible events per direction, median over wrong clocks: " + ", ".join(
        f"{P[5:]}->{L[5:]} {np.median(np.bincount(k[ok & (g == i)], minlength=len(NULL))):.0f}"
        for i, (_, L, P) in enumerate(DIRS)))
    D, n = by_date(k[ok], d[ok], (hit - e)[ok], len(NULL))
    S = null_report(D, n, NEED)
    Dc, _ = by_date(k[ok], d[ok], (hit.astype(float) - far)[ok], len(NULL))
    C = S_of(Dc, n, NEED[0], NEED[1])
    print(f"null of the near-minus-far contrast: mean {np.nanmean(C):+.4f}, sd {np.nanstd(C):.4f}, "
          f"95th {np.nanquantile(C, .95):+.4f}")
    print("planted hits (hit = 1 with probability f per eligible event; f = 0 is the false-alarm share):")
    got = power(k[ok], d[ok], hit[ok], e[ok], NEED, LEVELS, S, far[ok], C)
    print(f"declared plant f = .10: power at .05 {got[2]:.1%} -> retirement possible (>= 80%): "
          f"{'yes' if got[2] >= .8 else 'no'}; informative (>= 50%): {'yes' if got[2] >= .5 else 'no'}")


def score(make, null=NULL):
    feat = make()
    clocks = np.r_[0., null]
    nk = len(clocks)
    ev = events(feat)
    k, d, g, T, code, hit, e, far, rate = run(feat, ev, listen, clocks)
    ok, t0 = code == 0, k == 0
    print(f"D4 score. Partner bursts x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; dropped: "
          + dropped(k, code, RULES, nk, 0))
    print("partner bursts at depth outside the valid, clocked record (dropped at every clock): "
          + ", ".join(f"{t[5:]} {len(x['deep']) - len(ev[t])}" for t, x in feat.items()))
    D, n = by_date(k[ok], d[ok], (hit - e)[ok], nk)
    for i, x in enumerate(NAMES):
        s = t0 & ok & (d == i)
        print(f"  {x}: share hit {hit[s].mean() if s.any() else np.nan:.3f}, mean e {e[s].mean() if s.any() else np.nan:.3f}")
    S, Q0, line = verdict("D4", D, n, NEED)
    print(f"events on dates that do not qualify (abstained): {n[0, ~Q0].sum()}")
    Dc, _ = by_date(k[ok], d[ok], (hit.astype(float) - far)[ok], nk)
    C = S_of(Dc, n, NEED[0], NEED[1])
    print(f"near-minus-far contrast (required p < .05): {C[0]:+.4f}, p {fmt(p_true(C))}")
    descriptive(D, n, S, Q0, NEED)
    print("lag profile of x by 10-s bin (true clock / mean of wrong clocks):")
    for b in range(-60, 60, 10):
        x = np.zeros(len(T))
        for i, (_, L, _) in enumerate(DIRS):
            s = ok & (g == i)
            x[s] = (n_in(feat[L]["fresh"], T[s] + b, T[s] + b + 10) > 0) - (1 - np.exp(-10 * rate[s]))
        Sb = S_of(*by_date(k[ok], d[ok], x[ok], nk), NEED[0], NEED[1])
        print(f"  ({b:+d}, {b + 10:+d}]: {Sb[0]:+.4f} / {np.nanmean(Sb[1:]):+.4f}")
    print("No vote:")
    for label, f, kw in (("99th percentile", make, dict(q=99)), ("99.8th percentile", make, dict(q=99.8)),
                         ("depth 200 m", make, dict(depth=200))):
        fx = f(**kw)
        k2, d2, _, _, code2, hit2, e2, *_ = run(fx, events(fx), listen, clocks)
        variant(label, *by_date(k2[code2 == 0], d2[code2 == 0], (hit2 - e2)[code2 == 0], nk), NEED)
    for near in (3, 15), (3, 60):
        k2, d2, _, _, code2, hit2, e2, *_ = run(feat, ev, listen, clocks, near=near)
        variant(f"window {near}", *by_date(k2[code2 == 0], d2[code2 == 0], (hit2 - e2)[code2 == 0], nk), NEED)
    variant("without 19 March 2015", D, n, NEED, np.array([x != "sw15_078" for x in NAMES]))
    print(line)


# ---------------- self-test ----------------

def synthetic_clock(tag, t):
    """Times on the first tag of the tag's date (the synthetic timeline) -> the tag's own sensor clock."""
    first = min(a for a, b in PAIRS if a[:8] == tag[:8])
    return np.asarray(t, float) if tag == first else to_listener(first, tag, t)


def synth(rng, follow, span=20000., rate=1 / 150):
    """Every tag deep (500 m) all the time with Poisson bursts on a shared timeline; with `follow`, each
    partner burst draws a listener burst 5-25 s later with probability 0.5 (direction a -> b of each pair)."""
    own = {}
    for t in TAGS:
        x = np.sort(rng.uniform(0, span, rng.poisson(span * rate)))
        own[t] = x[np.diff(x, prepend=-99) > 30]
    timeline = {t: v.copy() for t, v in own.items()}
    if follow:
        for a, b in PAIRS:
            hit = own[a][rng.random(len(own[a])) < .5]
            timeline[b] = np.sort(np.r_[timeline[b], hit + rng.uniform(5, 25, len(hit))])
    feat = {}
    for t in TAGS:
        x = np.sort(synthetic_clock(t, timeline[t]))
        x = x[(x > 0) & (x < span - 1)]
        fresh = x[np.diff(x, prepend=-99) > 30]
        zc = np.full(int(span * 10), 500.)
        feat[t] = dict(tag=t, end=span - .1, zc=zc, fresh=fresh, deep=fresh, depth=300, cz=np.r_[0, np.arange(1, len(zc) + 1)])
    return feat


def selftest():
    # burst rule: exceedances of the 99.5th percentile at depth, fresh after 30 s
    p, A = np.full(20000, 400.), np.zeros((20000, 3))
    for k in (1000, 1100, 1500, 5000):
        A[k + 1:, 0] += 5                       # a step makes one large j at sample k
    zc, fresh, deep = bursts(p, A)
    assert np.allclose(fresh, [100, 150, 500]) and np.allclose(deep, fresh), fresh
    # clock map: 091b -> 091a crosses the skip; 078c -> 078a uses the PAIRS offset
    assert np.allclose(to_listener("sw15_091b", "sw15_091a", [1000., 6000.]), [3011.47, 8000.24])
    assert np.allclose(to_listener("sw15_091a", "sw15_091b", [3011.47, 8000.24]), [1000., 6000.])
    assert np.allclose(to_listener("sw15_078c", "sw15_078a", 100.), 100 + 2466.84)
    assert not clocked("sw15_078c", np.array([16000.]), np.array([16400.]), 4e4)[0]
    assert not clocked("sw15_091a", np.array([6300.]), np.array([6410.]), 4e4)[0]
    clocks = np.r_[0., NULL[::6]]
    for follow, seed, want in (True, 5, lambda p: p <= .01), (False, 0, lambda p: p > .05):
        feat = synth(np.random.default_rng(seed), follow)
        k, d, g, T, code, hit, e, far, rate = run(feat, events(feat), listen, clocks)
        ok = code == 0
        S, Q0, line = verdict("D4", *by_date(k[ok], d[ok], (hit - e)[ok], len(clocks)), NEED)
        print(line)
        assert want(float(line.split("p=")[1].split()[0])), line
    line = last_line(score, lambda **kw: synth(np.random.default_rng(5), True), NULL[::3])
    print("score path on synthetic data:", line)
    assert line.startswith("RESULT D4 p=0.00") and line.endswith("abstain=no"), line
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    if mode == "--calibrate":
        checksums(D)
    {"--calibrate": calibrate, "--score": score}[mode](lambda **kw: features(D, **kw))


if __name__ == "__main__":
    main(*sys.argv[1:3])
