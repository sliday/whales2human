"""A1: a companion's buzz start and the listener's own next buzz start, 3 to 30 s later.

Frozen plan: experiments/thirty/plans.md, section A1, with the A-common rules C1-C11 there, and the
shared rules in experiments/thirty-plan.md. Reads only S429C click times, through common.clicks.

  python -I a1.py D --selftest    synthetic data with a known answer (asserts)
  python -I a1.py D --calibrate   wrong clocks only: eligible counts, null spread, planted effect
  python -I a1.py D --score       the real score, once, after code and calibration are pushed

The machinery shared by A1-A3 (pair segments, shared-click mask, tables over all clocks, null,
plant, report) lives in this file; a2.py and a3.py import it.

Choices made before scoring
- Pair segments (C2): 078c is split into its own lists before (<= 16,316.25 s) and after
  (>= 16,376.25 s) its skip; usual(), buzzes and bouts are found on each segment's own list.
  The four 078 segments pool into one date.
- Bad times (C5): usual clicks flagged by next_click.shared in both orders at the true offset of each
  C2 pair, mirrored to the other tag, plus 6,432 s on 091a (on its own clock only).
- Caller side of C5: an event is also dropped, at every clock, if the partner has a bad time of its
  own (shared clicks, the 091a skip) inside the event's exclusion span on the partner's clock
  ([b-40, b+120] for a buzz start b). At the true clock this repeats the listener rule, because bad
  times are mirrored; at wrong clocks it keeps the same caller events out, so the null compares like
  with like. It also leaves out 30 s around the 091a skip when 091a is the caller.
- Listener buzz starts (outcome) are all C6 buzz starts; only the caller's buzz must be fresh.
- Buzz-qualified listeners are computed from the lists (C6 buzzes per bout-hour >= 10; bout-hours =
  summed spans of bouts with all gaps under 300 s) and printed; the plan's list is 140a, 140b,
  241a, 241b, 215a.
- "Partner lists at least 20 buzzes inside J(0)": all its C6 buzz starts, moved to the listener's
  clock, inside the overlap of the two lists at the true offset (coverage only, no listener data).
- Time since the listener's last buzz end uses the last buzz ending at or before t; if that end lies
  before the start of the bout holding the last click before t, the group is "none" (with >= 300 s).
- Null (C7, C8): T over the dates that qualify at w = 0; a qualifying date without events at a wrong
  clock takes its mean over the wrong clocks. Per-date p: D_date(0) against D_date over the wrong
  clocks. Leave one date out: T without that date against the null T without it (with two dates,
  the other date alone). units = eligible events at w = 0 on qualifying dates. A qualifying date
  without events at the scored clock (only possible for A3's subset) takes its mean over the other
  clocks there too (review fix: before, its NaN gave the smallest p).
- Plant (C9): 40 pretend-true clocks from WRONG (default_rng(429), without replacement). At each, one
  generator default_rng([429, k]) draws one uniform per event in direction order; Y = 0 flips to 1
  where the draw < pi, so the three levels are nested. Dates qualify at the pretend clock (>= 20
  events); fewer than 2 qualifying dates counts as no detection. p is against the other 2,161 clocks.
  Also printed: the share of tries in which every leave-one-date-out p is <= .05 (the thirty-test rule).
- The near-minus-far contrast is T_near - T_far per clock, with the same filling and dates.
- The no-vote sensitivities after the score (windows (3,15] and (3,60], first buzz per 30-s block,
  duplicate-listing diagnostic) are not in this script; 140 alone is printed as its per-date p.

Deviations from the plan
- None.
"""
import contextlib
import io
import re
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

nc, ss = c.nc, np.searchsorted
ID, MIN_EVENTS, MIN_DATES = "A1", 20, 2
CUT = c.SKIP_078C - 30, c.SKIP_078C + 30
SEGMENTS = [("sw14_119a", "sw14_119b"), ("sw15_061b", "sw15_061c"), ("sw15_078a", "sw15_078b"),
            ("sw15_078a", "sw15_078c"), ("sw15_078b", "sw15_078c"), ("sw15_078c+", "sw15_078d"),
            ("sw15_090a", "sw15_090b"), ("sw15_091a", "sw15_091b"), ("sw18_140a", "sw18_140b"),
            ("sw19_241a", "sw19_241b"), ("sw21_215a", "sw21_215b")]
FLIPS, HOLM = (.05, .10, .20), .0017


# ---------- shared by A1-A3 ----------

def load(D):
    """C1, C2: raw lists of the pair segments, and pairs (first, second, off): second + off = first clock."""
    cl = c.clicks(D, {x.rstrip("+") for p in SEGMENTS for x in p})
    R = {k: t for k, (t, _) in cl.items()}
    t = R["sw15_078c"]
    R["sw15_078c"], R["sw15_078c+"] = t[t <= CUT[0]], t[t >= CUT[1]]
    return R, [(a, b, c.PAIRS[a.rstrip("+"), b]) for a, b in SEGMENTS]


def bad_times(R, pairs):
    """C5: usual clicks listed on both tags of a pair at the true clock, mirrored, and the 091a skip."""
    U = {k: nc.usual(t) for k, t in R.items()}
    bad = {k: [[]] for k in R}
    for a, b, off in pairs:
        for x, y, o in (a, b, off), (b, a, -off):
            both = U[x][nc.shared(U[x], U[y] + o)]
            bad[x].append(both)
            bad[y].append(both - o)
    if "sw15_091a" in bad:
        bad["sw15_091a"].append([c.SKIP_091A])
    return {k: np.unique(np.concatenate(v)) for k, v in bad.items()}


def tables(R, pairs, test, ws):
    """Every caller event of every qualifying direction at every clock w: listener state, outcome, e."""
    bad, ears, rows = bad_times(R, pairs), {}, []
    for L, P, m in [(a, b, o) for a, b, o in pairs] + [(b, a, -o) for a, b, o in pairs]:
        if not test.qualifies(R, L, P, m):
            continue
        if L not in ears:
            ears[L] = test.listener(R[L], bad[L])
        ev = test.events(R[P])
        free = ss(bad[P], ev["hi"], "right") == ss(bad[P], ev["lo"])
        shift = m + ws
        t = ev["p"][:, None] + shift
        J0, J1 = np.maximum(R[L][0], R[P][0] + shift), np.minimum(R[L][-1], R[P][-1] + shift)
        s = test.state(ears[L], t, J0, J1, ev, shift, R[P])
        for k in ("ok", "clean"):
            s[k] = s[k] & free[:, None]
        rows.append(dict(date=L[:8], L=L, P=P, free=free, **s))
    return rows, ears


def evaluate(R, pairs, test, ws):
    """Per date and clock: eligible events N and the per-date means D of each score."""
    rows, ears = tables(R, pairs, test, ws)
    dates = sorted({r["date"] for r in rows})
    S = {k: np.zeros((len(dates), len(ws))) for k in ("N", "y", "e", "yf", "ef", "NS", "XS", "dup")}
    for r in rows:
        d, ok = dates.index(r["date"]), r["ok"]
        S["N"][d] += ok.sum(0)
        for k in ("y", "e", "yf", "ef", "dup"):
            if k in r:
                S[k][d] += np.where(ok, r[k], 0).sum(0)
        if "sub" in r:
            S["NS"][d] += (ok & r["sub"]).sum(0)
            S["XS"][d] += np.where(ok & r["sub"], r["y"] - r["e"], 0).sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        D = {"near": (S["y"] - S["e"]) / S["N"], "far": (S["yf"] - S["ef"]) / S["N"], "sub": S["XS"] / S["NS"]}
    D["contrast"] = D["near"] - D["far"]
    return rows, ears, dates, S, D


def fill(x):
    """C8: a date without events at a clock takes its mean over the other clocks."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.where(np.isnan(x), np.nanmean(x, 1, keepdims=True), x)


def p_at(x, q, j):
    """T at clock j (mean over dates q) and its upper p against all other clocks. A date without events
    at clock j (possible for A3's subset) takes its mean over the other clocks, as C8 does for the null;
    a NaN T would otherwise give the smallest p."""
    nul = fill(np.delete(x[q], j, 1))
    t = np.where(np.isnan(x[q, j]), nul.mean(1), x[q, j]).mean()
    return t, c.p_upper(nul.mean(0), t)


def plant(rows, dates, S, D, test):
    """C9: flip Y = 0 to 1 with probability pi at 40 pretend-true clocks. Per try: p against the other
    clocks, and the largest p with one qualifying date left out (1 when too few dates qualify)."""
    W = S["N"].shape[1]
    pick = np.random.default_rng(429).choice(W, 40, replace=False)
    out = {pi: [] for pi in FLIPS}
    for k, j in enumerate(pick):
        rng = np.random.default_rng([429, k])
        draws = [rng.random(len(r["ok"])) for r in rows]
        q = S["N"][:, j] >= test.MIN_EVENTS
        for pi in FLIPS:
            x = D["near"].copy()
            num = np.zeros(len(dates))
            for r, u in zip(rows, draws):
                ok = r["ok"][:, j]
                num[dates.index(r["date"])] += ((r["y"][ok, j] | (u[ok] < pi)) - r["e"][ok, j]).sum()
            with np.errstate(invalid="ignore", divide="ignore"):
                x[:, j] = num / S["N"][:, j]
            if q.sum() < test.MIN_DATES:
                out[pi].append((1., 1.))
                continue
            lodo = [p_at(x, q & (np.arange(len(q)) != i), j)[1] for i in np.flatnonzero(q)]
            out[pi].append((p_at(x, q, j)[1], max(lodo)))
    return {pi: np.array(v) for pi, v in out.items()}


def calibrate(test, R, pairs):
    ws = np.array(c.WRONG, float)
    assert len(ws) == 2162 and not (ws == 0).any()      # the true clock is never computed here
    rows, ears, dates, S, D = evaluate(R, pairs, test, ws)
    print(f"{test.ID} calibration on {len(ws)} wrong clocks (2 to 20 min off); the true clock is not computed")
    test.describe(R)
    print("directions (listener <- caller): caller events, free of caller bad times")
    for r in rows:
        print(f"  {r['L']} <- {r['P']}: {len(r['free'])}, {r['free'].sum()}")
    for L, e in sorted(ears.items()):
        print(f"  listener {L}: " + test.expectation(e))
    N = S["N"]
    print("eligible events per date at the wrong clocks: median [min, 5%, 95%, max], clocks qualifying")
    for d, x in zip(dates, N):
        print(f"  {d}: {np.median(x):.0f} [{x.min():.0f}, {np.quantile(x, .05):.0f}, {np.quantile(x, .95):.0f}, "
              f"{x.max():.0f}], {np.mean(x >= test.MIN_EVENTS):.0%} of clocks >= {test.MIN_EVENTS}")
    q = np.median(N, 1) >= test.MIN_EVENTS
    print(f"dates expected to qualify (median >= {test.MIN_EVENTS}): {[d for d, k in zip(dates, q) if k]}"
          f"{'' if q.sum() >= test.MIN_DATES else f'  -> fewer than {test.MIN_DATES}: the test would abstain'}")
    for name in test.SCORES:
        x = fill(D[name][q])
        T = x.mean(0)
        print(f"null T ({name}): mean {T.mean():+.4f} sd {T.std():.4f}, 95% {np.quantile(T, .95):+.4f}, "
              f"99% {np.quantile(T, .99):+.4f}, {1 - HOLM:.2%} {np.quantile(T, 1 - HOLM):+.4f}, max {T.max():+.4f}")
        for d, xd in zip(np.array(dates)[q], x):
            print(f"  {d} alone: sd {xd.std():.4f}, 95% {np.quantile(xd, .95):+.4f}")
    if q.sum():
        print("mean share Y = 1 and mean e over eligible events at the wrong clocks: "
              f"{S['y'][q].sum() / S['N'][q].sum():.3f}, {S['e'][q].sum() / S['N'][q].sum():.3f}")
        if S["dup"].any():
            print(f"restart within 10 ms of a caller click, share of Y = 1 at the wrong clocks (chance level of the "
                  f"contamination check): {S['dup'][q].sum() / S['y'][q].sum():.1%}; per date "
                  + ", ".join(f"{d} {a / b:.1%}" for d, a, b in zip(dates, S["dup"].sum(1), S["y"].sum(1))))
    got = plant(rows, dates, S, D, test)
    print("planted effect, 40 pretend-true wrong clocks: flip Y = 0 to 1 with probability pi")
    for pi, (p, lodo) in ((pi, v.T) for pi, v in got.items()):
        print(f"  pi {pi:.2f}: p < .05 in {np.mean(p < .05):.0%}, p <= {HOLM} in {np.mean(p <= HOLM):.0%}, "
              f"median p {np.median(p):.4f}; every leave-one-date-out p <= .05 in {np.mean(lodo <= .05):.0%}")
    ok = np.mean(got[.10][:, 0] < .05) >= .8
    print(f"power at pi .10: {'reaches' if ok else 'below'} the 80% the plan requires to call a non-pass a failure")
    return got


def score(test, R, pairs):
    ws = np.r_[0., c.WRONG]
    rows, ears, dates, S, D = evaluate(R, pairs, test, ws)
    N = S["N"][:, 0]
    q = N >= test.MIN_EVENTS
    print(f"{test.ID} score: true clock against {len(ws) - 1} wrong clocks")
    print("counts per direction at the true clock: events, caller bad times, missing history or follow-up,"
          " listener bad times, listener not in state, eligible")
    for r in rows:
        free, cover, clean, ok = r["free"], r["cover"][:, 0] & r["free"], r["clean"][:, 0], r["ok"][:, 0]
        print(f"  {r['L']} <- {r['P']}: {len(free)}, {len(free) - free.sum()}, {free.sum() - cover.sum()}, "
              f"{cover.sum() - (cover & clean).sum()}, {(cover & clean).sum() - ok.sum()}, {ok.sum()}")
    print("per date: events, share Y = 1, mean e, D_date, own p, qualifies")
    for i, d in enumerate(dates):
        one = np.arange(len(dates)) == i
        p = p_at(D["near"], one, 0)[1] if N[i] else np.nan
        print(f"  {d}: {N[i]:.0f}, {S['y'][i, 0] / max(N[i], 1):.3f}, {S['e'][i, 0] / max(N[i], 1):.3f}, "
              f"{D['near'][i, 0]:+.4f}, p {p:.4f}, {'yes' if q[i] else 'abstains'}")
    abstain = q.sum() < test.MIN_DATES
    if not q.any():
        print(f"RESULT {test.ID} p=NA lodo_max=NA direction=0/0 units=0 abstain=yes")
        return
    T, p = p_at(D["near"], q, 0)
    print(f"T = {T:+.4f}, p = {p:.4f} ({q.sum()} qualifying dates)")
    lodo = []
    for i in np.flatnonzero(q):
        if q.sum() > 1:
            lodo.append(p_at(D["near"], q & (np.arange(len(dates)) != i), 0)[1])
            print(f"  without {dates[i]}: p {lodo[-1]:.4f}")
    test.extra(S, D, q)
    k = int((D["near"][q, 0] > 0).sum())
    print(f"RESULT {test.ID} p={p:.4f} lodo_max={f'{max(lodo):.4f}' if lodo else 'NA'} direction={k}/{q.sum()} "
          f"units={int(N[q].sum())} abstain={'yes' if abstain else 'no'}")


def main(test, D, mode):
    if mode == "--selftest":
        test.selftest()
        print(f"{test.ID} selftest ok")
        return
    R, pairs = load(D)
    if mode == "--calibrate":
        calibrate(test, R, pairs)
    elif mode == "--score":
        score(test, R, pairs)
    else:
        raise SystemExit(__doc__)


# ---------- buzzes, bouts and the A1 listener ----------

def buzzes(R):
    """C6: runs of >= 3 gaps under 0.2 s, joined when < 0.5 s apart, kept with >= 10 such gaps: starts, ends."""
    s = np.diff(R) < .2
    d = np.diff(np.r_[0, s.astype(np.int8), 0])
    a, b = np.flatnonzero(d == 1), np.flatnonzero(d == -1)        # short gaps a..b-1 join clicks a..b
    a, b = a[b - a >= 3], b[b - a >= 3]
    if not len(a):
        return np.array([]), np.array([])
    first = np.r_[True, R[a[1:]] - R[b[:-1]] >= .5]
    a, b = a[first], b[np.r_[first[1:], True]]
    n = np.r_[0, np.cumsum(s)]
    keep = n[b] - n[a] >= 10
    return R[a[keep]], R[b[keep]]


def bout_start(R):
    """Start of the bout (all gaps under 300 s) holding each click."""
    new = np.r_[True, np.diff(R) >= 300]
    return R[new][np.cumsum(new) - 1]


def buzz_rate(R):
    new = np.r_[True, np.diff(R) >= 300]
    return len(buzzes(R)[0]) / max((R[np.r_[new[1:], True]] - R[new]).sum(), 1) * 3600


def base(R, bad):
    bs, be = buzzes(R)
    return dict(R=R, U=nc.usual(R), bad=bad, bs=np.r_[-np.inf, bs], be=np.r_[-np.inf, be], bout=bout_start(R))


def clicking(ear, t):
    """A1 listener state: >= 5 usual clicks in [t-10, t), a raw click in [t-2, t), no own buzz click in [t-10, t]."""
    R, U, bs, be = ear["R"], ear["U"], ear["bs"], ear["be"]
    return (be[ss(bs, t, "right") - 1] < t - 10) & (ss(U, t) - ss(U, t - 10) >= 5) & (ss(R, t) > ss(R, t - 2))


def since_buzz(ear, t):
    """Group of the time since the last own buzz end in the current bout: [0,30), [30,90), [90,300), else."""
    be, i = ear["be"], np.maximum(ss(ear["R"], t) - 1, 0)
    j = ss(be, t, "right") - 1
    return np.digitize(np.where(be[j] >= ear["bout"][i], t - be[j], np.inf), [30, 90, 300])


def shares(ok, y, g, n):
    """Share of y among eligible moments per group; groups under 20 moments take the pooled share."""
    cnt, hit = np.bincount(g[ok], minlength=n), np.bincount(g[ok], y[ok], minlength=n)
    return np.where(cnt >= 20, hit / np.maximum(cnt, 1), y[ok].mean() if ok.any() else np.nan), cnt


def expect(ear, state, n):
    """Listener-only expectation from its own whole-second moments meeting the same conditions (own record)."""
    R = ear["R"]
    m = np.arange(np.ceil(R[0]), np.floor(R[-1]) + 1)
    s = state(ear, m, R[0], R[-1])
    ear["moments"] = int(s["ok"].sum())
    ear["e"], ear["count"] = shares(s["ok"], s["y"], s["g"], n)
    ear["ef"], _ = shares(s["ok"], s["yf"], s["g"], n)
    return ear


def finish(ear, s):
    """Add e from the listener's tables; drop all events of a listener with < 100 eligible moments."""
    if "e" in ear:
        s["e"], s["ef"] = ear["e"][s["g"]], ear["ef"][s["g"]]
        s["ok"] &= ear["moments"] >= 100
    return s


def expectation(ear):
    return (f"{ear['moments']} eligible moments, per group n {ear['count'].tolist()}, "
            f"e near {np.round(ear['e'], 3).tolist()}, e far {np.round(ear['ef'], 3).tolist()}")


def buzz_qualified(R, L, P, m):
    """Listener with >= 10 buzzes per bout-hour; caller listing >= 20 buzzes inside J(0)."""
    if buzz_rate(R[L]) < 10:
        return False
    b = buzzes(R[P])[0] + m
    return ((b >= max(R[L][0], R[P][0] + m)) & (b <= min(R[L][-1], R[P][-1] + m))).sum() >= 20


def fresh_buzzes(R, before, after):
    """Caller buzz starts with no buzz click of its own in the 10 s before; exclusion span on its clock."""
    bs, be = buzzes(R)
    p = bs[np.r_[True, bs[1:] - be[:-1] > 10]]
    return dict(p=p, lo=p - before, hi=p + after)


# ---------- A1 ----------

SCORES = ("near", "contrast")
qualifies = buzz_qualified


def events(R):
    return fresh_buzzes(R, 40, 120)


def state(ear, t, J0, J1, *_):
    bs = ear["bs"]
    cover = (t - 10 >= J0) & (t + 90 <= J1)
    clean = ss(ear["bad"], t + 120, "right") == ss(ear["bad"], t - 40)
    return finish(ear, dict(ok=cover & clean & clicking(ear, t), cover=cover, clean=clean, g=since_buzz(ear, t),
                            y=ss(bs, t + 30, "right") > ss(bs, t + 3, "right"),
                            yf=ss(bs, t + 90, "right") > ss(bs, t + 63, "right")))


def listener(R, bad):
    return expect(base(R, bad), state, 4)


def extra(S, D, q):
    T, p = p_at(D["contrast"], q, 0)
    print(f"near-minus-far contrast (far window (t+63, t+90]): C = {T:+.4f}, p = {p:.4f} (pass needs p < .05)")
    print(f"far window alone: T_far = {p_at(D['far'], q, 0)[0]:+.4f}")


def describe(R):
    """C6 buzzes per segment that lists any; a listener needs >= 10 per bout-hour."""
    print("C6 buzzes per list (count, per bout-hour):")
    for k in sorted(R):
        n = len(buzzes(R[k])[0])
        if n:
            print(f"  {k}: {n}, {buzz_rate(R[k]):.1f}{'  buzz-qualified' if buzz_rate(R[k]) >= 10 else ''}")


def synth(rng, t0, t1, buzz=(), quiet=()):
    """Clicks about 0.5 s apart in 40-min dives with 8-min breaks; 40-click buzzes at `buzz`; silences `quiet`."""
    t = t0 + np.cumsum(rng.uniform(.45, .55, int((t1 - t0) / .5)))
    t = t[(t - t0) % 2880 < 2400]
    for a, b in quiet:
        t = t[(t <= a) | (t >= b)]
    b = np.asarray(buzz, float)
    b = b[(b - t0) % 2880 < 2380]
    for x in b:
        t = t[(t < x - .1) | (t > x + 1.2)]
    return np.sort(np.r_[t, (b[:, None] + .025 * np.arange(40)).ravel()]), b


def selftest():
    rng = np.random.default_rng(1)
    t, b = synth(rng, 0, 3000, buzz=[100, 101.3, 200, 400])
    bs, be = buzzes(t)
    assert np.allclose(bs, [100, 200, 400]) and np.allclose(be, [101.3 + .975, 200.975, 400.975]), (bs, be)
    assert len(buzzes(np.r_[np.arange(0, 10, .5), 10 + .1 * np.arange(8), np.arange(11, 20, .5)])[0]) == 0
    assert np.allclose(fresh_buzzes(t, 40, 120)["p"], [100, 200, 400])
    assert np.allclose(p_at(np.array([[np.nan, 0, 1, 2], [1, 0, 0, 0]]), np.array([True, True]), 0), (1, .5))
    run_synthetic(sys.modules[__name__], make_buzz_date, low=.1)


def make_buzz_date(rng, name, couple, off=500., hours=4):
    """Caller b buzzes about once a minute; listener a buzzes on its own and, if coupled, 10 s after b's buzzes."""
    pb = rng.uniform(-off, hours * 3600 - off, hours * 60)
    P, pb = synth(rng, -off, hours * 3600 - off, pb)
    lb = np.r_[rng.uniform(0, hours * 3600, hours * 20), (pb + off + 10)[rng.random(len(pb)) < couple]]
    return {name + "a": synth(rng, 0, hours * 3600, lb)[0], name + "b": P}, (name + "a", name + "b", off)


def run_synthetic(mod, make, low):
    """Two synthetic dates: coupled -> T > low and p <= .002; uncoupled -> p > .05; plant at .20 detected."""
    for couple in (.5, 0):
        R, pairs = {}, []
        for i in range(max(2, mod.MIN_DATES)):
            name = f"sw99_{i:03d}"
            r, p = make(np.random.default_rng([int(couple > 0), i]), name, couple)
            R.update(r)
            pairs.append(p)
        rows, ears, dates, S, D = evaluate(R, pairs, mod, np.r_[0., c.WRONG])
        q = S["N"][:, 0] >= mod.MIN_EVENTS
        assert q.sum() >= 2, S["N"][:, 0]
        T, p = p_at(D["near"], q, 0)
        print(f"  synthetic, coupling {couple}: T {T:+.3f}, p {p:.4f}, events {S['N'][:, 0]}")
        assert (p <= .002 and T > low) if couple else p > .05
    rows, ears, dates, S, D = evaluate(R, pairs, mod, np.array(c.WRONG, float))
    got = plant(rows, dates, S, D, mod)
    print("  plant on the uncoupled synthetic data, share p < .05:",
          {k: float(np.mean(v[:, 0] < .05)) for k, v in got.items()})
    assert np.mean(got[.20][:, 0] < .05) >= .8
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score(mod, R, pairs)
    line = out.getvalue().strip().splitlines()[-1]
    assert re.fullmatch(rf"RESULT {mod.ID} p=[0-9.]+ lodo_max=([0-9.]+|NA) direction=\d+/\d+ units=\d+ abstain=no", line)
    print("  score report on the uncoupled synthetic data:", line)


if __name__ == "__main__":
    main(sys.modules[__name__], *sys.argv[1:])
