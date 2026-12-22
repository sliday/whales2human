"""E3: how long is the 078c skip? Recovering the 19 March 2015 clocks from clicks shared with 078d.

Frozen plan: experiments/thirty/plans.md, section E3, and the shared rules in experiments/thirty-plan.md.
Reads only S429C click times (common.clicks). Run vectors and matching as E2 (e2.runs, 4 ms, all pairs).

  python -I e3.py D --selftest    synthetic data with a known answer (asserts)
  python -I e3.py D --calibrate   wrong clocks only: counts, null of C, planted copies
  python -I e3.py D --score       the real score, once, after code and calibration are pushed

Model: before the skip t_c = t_d + 586.55 + L, so t_a = t_d + 3,053.39 + L and t_b = t_d + 1,829.17 + L.
Per matched run L = (t_x - t_d) - base; R1 = 078c before 16,316.25 s, R2 = 078a, R3 = 078b, all against 078d.

Choices made before scoring
- A run sits at its first click; L uses the first clicks of the two matched runs.
- Matching is restricted to L ranges by a time coordinate in the KD-tree (|t_x - t_d - base - mid| <=
  half). --calibrate only ever queries L in [115, 1225] and [-1205, -95], the union of the wrong-clock
  windows [w - 5, w + 25], so no run at the true L in [-5, 25] is matched or counted there.
- C at clock w: the most matched runs, pooled over routes, in a window [x, x + 0.5] whose start x is a
  run's L - w with -5 <= x <= 24.5. L_hat = median of L - w in that window; L_r = route medians there.
- Clusters with p <= .01: the best window, then the best after removing its runs, and so on.
- Leave one route out: C, L_hat and p from the other two routes, with the null from those two.
- 'One stretch shorter than 60 s': all window runs lie within 60 s on 078d's clock.
- Plants: the copied 078c clicks replace 078d's clicks over the copied span (as in E2); start uniform
  over the pre-skip clicks; the pretend-true clock w is drawn from WRONG; its p is against the wrong
  clocks more than 30 s from w (disjoint windows), as the true clock is 120 s or more from all of them.
  Try k of size n uses default_rng([3, k, n]); the same draws serve both variants.
- 6-gap variant (no vote): runs of 6 gaps matched within 3 ms; the gap rule and the 4-ms sd floor stay.
- RESULT: lodo_max NA (one date; leave-one-route-out printed instead); direction 1/1 if L_hat lies in
  [8, 18] s; units = matched runs with L in [-5, 25], pooled; abstain = yes if p > .001.

Deviations from the plan
- None in the rule. Note: a copy of 8 clicks holds 7 gaps, fewer than one run of 8 gaps, so the 8-click
  plant cannot be detected by construction; it is kept as planned and the 6-gap variant shows it.
- The script is e3.py, not e3_skip.py, as the thirty scripts are named by ID.
"""
import contextlib
import io
import itertools
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import e2  # noqa: E402

ID, D_TAG = "E3", "sw15_078d"
ROUTES = {"R1": "sw15_078c", "R2": "sw15_078a", "R3": "sw15_078b"}
BASE = {r: c.PAIRS[x, D_TAG] for r, x in ROUTES.items()}           # 586.55, 3,053.39, 1,829.17
CUT = c.SKIP_078C - 30                                             # 16,316.25
LO, HI, WIN, P_HOLD = -5., 25., .5, .001
WRONG = np.array(c.WRONG, float)
NULL_SPANS = ((115., 1225.), (-1205., -95.))
TRUE_SPAN = ((LO, HI),)
VARIANTS = {"8 gaps, 4 ms": (8, .004), "6 gaps, 3 ms (no vote)": (6, .003)}
SIZES, TRIES, L_PLANT = (8, 16, 32), 100, 13.


def load(D):
    cl = c.clicks(D, {D_TAG, *ROUTES.values()})
    T = {r: cl[x][0] for r, x in ROUTES.items()}
    T["R1"] = T["R1"][T["R1"] < CUT]
    T["d"] = cl[D_TAG][0]
    return T


def prep(t, run):
    v, i = e2.runs(t, run)
    return dict(t=t, v=v, ts=t[i], te=t[i + run])


def setup(T, run, tol, spans):
    """Runs of every list, a tree per route and L span, and per route the matched L and 078d run index."""
    S = dict(run=run, tol=tol, spans=spans, P={k: prep(t, run) for k, t in T.items()}, trees={})
    for r, s in itertools.product(ROUTES, spans):
        X, half = S["P"][r], (s[1] - s[0]) / 2
        S["trees"][r, s] = cKDTree(np.c_[X["v"], X["ts"] * (tol / half)]), tol / half, (s[0] + s[1]) / 2
    d = S["P"]["d"]
    S["M"] = {r: query(S, r, d["v"], d["ts"]) for r in ROUTES}
    return S


def query(S, r, v, ts):
    """Matches of 078d runs (v, ts) with route r: L and the index of the 078d run, inside S's spans."""
    L, J = [np.empty(0)], [np.empty(0, int)]
    for s in S["spans"] if len(v) else ():
        tree, k, mid = S["trees"][r, s]
        hits = tree.query_ball_point(np.c_[v, (ts + BASE[r] + mid) * k], r=S["tol"], p=np.inf)
        n = np.fromiter(map(len, hits), int, len(hits))
        j, i = np.repeat(np.arange(len(v)), n), np.fromiter(itertools.chain.from_iterable(hits), int, n.sum())
        x = S["P"][r]["ts"][i] - ts[j] - BASE[r]
        ok = (x >= s[0]) & (x <= s[1])
        L.append(x[ok])
        J.append(j[ok])
    return np.concatenate(L), np.concatenate(J)


def best(L, ws):
    """Per clock w: C (most runs in [x, x + 0.5], x a run's L - w in [-5, 24.5]) and the window start x + w."""
    L = np.sort(L)
    cnt = np.searchsorted(L, L + WIN, "right") - np.arange(len(L))
    a, b = np.searchsorted(L, ws + LO, "left"), np.searchsorted(L, ws + HI - WIN, "right")
    C, x = np.zeros(len(ws), int), np.full(len(ws), np.nan)
    for k, (i, j) in enumerate(zip(a, b)):
        if j > i:
            m = i + cnt[i:j].argmax()
            C[k], x[k] = cnt[m], L[m]
    return C, x


def p_near(C, w):
    """p of the pretend-true clock w against the wrong clocks more than 30 s from it."""
    k = np.flatnonzero(WRONG == w)[0]
    return c.p_upper(C[np.abs(WRONG - w) > 30], C[k])


def plant(T, S, n, rng):
    """Copy n consecutive pre-skip 078c clicks over 078d at L = 13 s + w. Matched L per route, w, new 078d list."""
    pre, d, run = T["R1"], T["d"], S["run"]
    w = rng.choice(WRONG)
    while True:
        i = rng.integers(len(pre) - n + 1)
        new = pre[i:i + n] - BASE["R1"] - L_PLANT - w + rng.normal(0, .0005, n)
        if new.min() > d[0] and new.max() < d[-1]:
            break
    lo, hi = new.min(), new.max()
    d2 = np.sort(np.r_[d[(d < lo) | (d > hi)], new])
    old = S["P"]["d"]
    gone = (old["ts"] <= hi) & (old["te"] >= lo)                    # 078d runs that touch the copied span
    loc = prep(d2[(d2 >= lo - 30) & (d2 <= hi + 30)], run)          # a run spans at most 24 s
    touch = (loc["ts"] <= hi) & (loc["te"] >= lo)
    out = []
    for r in ROUTES:
        L, J = S["M"][r]
        out.append(np.r_[L[~gone[J]], query(S, r, loc["v"][touch], loc["ts"][touch])[0]])
    return out, w, d2


def counts(T):
    print("clicks: " + ", ".join(f"{ROUTES.get(k, D_TAG)}{' before 16,316.25 s' if k == 'R1' else ''} {len(t)}"
                                 for k, t in T.items()))
    for name, (run, tol) in VARIANTS.items():
        print(f"  run vectors ({name}): " + ", ".join(f"{k} {len(e2.runs(t, run)[1])}" for k, t in T.items()))
    for r in ROUTES:
        x0, x1 = T[r][0], T[r][-1]
        d0, d1 = T["d"][0] + BASE[r] + L_PLANT, T["d"][-1] + BASE[r] + L_PLANT
        print(f"  {r} ({ROUTES[r]} vs 078d, base {BASE[r]} s): overlap at L = 13 s {max(0, min(x1, d1) - max(x0, d0)):.0f} s")


def calibrate(T):
    assert all(s[0] > HI or s[1] < LO for s in NULL_SPANS)         # the true L range is never queried
    print(f"{ID} calibration on {len(WRONG)} wrong clocks; L in [-5, 25] at the true clock is never matched")
    print("one date, 2015-03-19")
    counts(T)
    for name, (run, tol) in VARIANTS.items():
        S = setup(T, run, tol, NULL_SPANS)
        C, _ = best(np.concatenate([S["M"][r][0] for r in ROUTES]), WRONG)
        top = np.sort(C)
        print(f"{name}: matched runs at the wrong-clock L: " + ", ".join(f"{r} {len(S['M'][r][0])}" for r in ROUTES))
        print(f"  null C over {len(C)} wrong clocks: mean {C.mean():.2f}, sd {C.std():.2f}, 95% {np.quantile(C, .95):.0f}, "
              f"99% {np.quantile(C, .99):.0f}, 99.9% {np.quantile(C, .999):.0f}, max {C.max()}; p <= .001 needs C > {top[-2]}, "
              f"p <= .01 needs C > {top[-21]}")
        for r in ROUTES:
            Cr, _ = best(S["M"][r][0], WRONG)
            print(f"  {r} alone: null C max {Cr.max()}, 99% {np.quantile(Cr, .99):.0f}")
        for n in SIZES:
            got = []
            for k in range(TRIES):
                L, w, _ = plant(T, S, n, np.random.default_rng([3, k, n]))
                Cw, x = best(np.concatenate(L), WRONG)
                j = np.flatnonzero(WRONG == w)[0]
                pool = np.concatenate(L)
                hat = np.median(pool[(pool >= x[j]) & (pool <= x[j] + WIN)]) - w if Cw[j] else np.nan
                got.append((p_near(Cw, w), hat - L_PLANT, Cw[j]))
            p, err, cw = np.array(got).T
            det = p <= P_HOLD
            print(f"  planted {n} clicks at L = 13 s, {TRIES} tries: p <= .001 in {det.mean():.0%}, C median "
                  f"{np.median(cw):.0f}; among detected |L_hat - 13| median "
                  f"{np.median(np.abs(err[det])) if det.any() else np.nan:.4f} s, within 0.2 s "
                  f"{np.mean(np.abs(err[det]) <= .2) if det.any() else np.nan:.0%}")


def summary(L, ws, null):
    """C, window start, L_hat and p at the true clock from per-route L arrays."""
    pool = np.concatenate(L)
    C, x = best(pool, ws)
    inside = [(l >= x[0]) & (l <= x[0] + WIN) for l in L]
    hat = np.median(pool[(pool >= x[0]) & (pool <= x[0] + WIN)]) if C[0] else np.nan
    return C[0], x[0], hat, c.p_upper(null, C[0]), inside


def score(T):
    print(f"{ID} score: the true clock (L in [-5, 25]) against {len(WRONG)} wrong clocks")
    counts(T)
    for name, (run, tol) in VARIANTS.items():
        S = setup(T, run, tol, NULL_SPANS + TRUE_SPAN)
        L = {r: S["M"][r][0] for r in ROUTES}
        J = {r: S["M"][r][1] for r in ROUTES}
        null, _ = best(np.concatenate(list(L.values())), WRONG)
        true = {r: (l >= LO) & (l <= HI) for r, l in L.items()}
        Lt = [L[r][true[r]] for r in ROUTES]
        C, x, hat, p, inside = summary(Lt, np.array([0.]), null)
        units = sum(len(l) for l in Lt)
        print(f"{name}: matched runs with L in [-5, 25]: " + ", ".join(f"{r} {len(l)}" for r, l in zip(ROUTES, Lt))
              + f" (units {units})")
        print(f"  C = {C} in [{x:.3f}, {x + WIN:.3f}] s, L_hat = {hat:.3f} s, p = {p:.4f}")
        est, when = {}, []
        for r, l, m in zip(ROUTES, Lt, inside):
            td = S["P"]["d"]["ts"][J[r][true[r]][m]]
            when.append(td)
            if m.sum() >= 3:
                est[r] = np.median(l[m])
            print(f"  {r}: {m.sum()} runs in the window, L_r {np.median(l[m]) if m.any() else np.nan:.3f} s"
                  f"{'' if m.sum() >= 3 else ' (fewer than 3: no estimate)'}, on 078d's clock "
                  + (f"{td.min():.0f}-{td.max():.0f} s" if m.any() else "-"))
        td = np.concatenate(when)
        print(f"  all window runs within one stretch under 60 s: {'yes' if len(td) and td.max() - td.min() < 60 else 'no'}")
        for k, r in enumerate(ROUTES):
            keep = [l for j, l in enumerate(Lt) if j != k]
            n_r, _ = best(np.concatenate([L[q] for q in ROUTES if q != r]), WRONG)
            Ck, xk, hk, pk, _ = summary(keep, np.array([0.]), n_r)
            print(f"  without {r}: C {Ck}, L_hat {hk:.3f} s, p {pk:.4f}")
        rest = np.sort(np.concatenate(Lt))
        for _ in range(10):
            Ck, xk = best(rest, np.array([0.]))
            pk = c.p_upper(null, Ck[0])
            if not Ck[0] or pk > .01:
                break
            w = (rest >= xk[0]) & (rest <= xk[0] + WIN)
            print(f"  cluster with p <= .01: {Ck[0]} runs, L {np.median(rest[w]):.3f} s, p {pk:.4f}")
            rest = rest[~w]
        if name.startswith("8"):
            vote = (p, hat, est, units)
    p, hat, est, units = vote
    spread = max(est.values()) - min(est.values()) if len(est) > 1 else 0.
    if p > P_HOLD:
        verdict = "abstains: the skip stays unmeasured and 078d stays unjoined with 078a/b"
    elif not 8 <= hat <= 18 or spread > .2:
        verdict = f"fails (L_hat {hat:.3f} s, routes with >= 3 runs differ by {spread:.3f} s)"
    else:
        verdict = (f"holds: L = {hat:.3f} s; 078a/d {BASE['R2'] + hat:.2f}, 078b/d {BASE['R3'] + hat:.2f}, "
                   f"078a/c after the skip {c.PAIRS['sw15_078a', 'sw15_078c'] + hat:.2f}, "
                   f"078b/c after the skip {c.PAIRS['sw15_078b', 'sw15_078c'] + hat:.2f}")
    print(f"PRIMARY (8 gaps, 4 ms): {verdict}")
    k = int(np.isfinite(hat) and 8 <= hat <= 18)
    print(f"RESULT {ID} p={p:.4f} lodo_max=NA direction={k}/1 units={units} abstain={'yes' if p > P_HOLD else 'no'}")


def selftest():
    rng = np.random.default_rng(7)
    d = e2.train(rng, 0, 30000)
    T = {"d": d}
    for r, (s0, s1) in zip(ROUTES, ((5000, 5100), (8000, 8100), (12000, 12060))):
        own, share = e2.train(rng, 0, 40000), d[(d > s0) & (d < s1)] + BASE[r] + 12
        T[r] = np.sort(np.r_[own[(own < share[0] - 1) | (own > share[-1] + 1)], share + rng.normal(0, .0003, len(share))])
    T["R1"] = T["R1"][T["R1"] < CUT]
    S = setup(T, 8, .004, NULL_SPANS + TRUE_SPAN)
    for r in ROUTES:                                                 # the time-limited query equals a full match
        X, P = S["P"][r], S["P"]["d"]
        i, j = e2.matches(X["v"], P["v"])
        x = X["ts"][i] - P["ts"][j] - BASE[r]
        want = np.sort(x[np.any([(x >= a) & (x <= b) for a, b in S["spans"]], 0)])
        assert np.allclose(np.sort(S["M"][r][0]), want), r
    S0 = setup(T, 8, .004, NULL_SPANS)
    for k in range(4):                                               # the plant shortcut equals a full rematch
        L, w, d2 = plant(T, S0, 32, np.random.default_rng([3, k, 32]))
        full = setup(dict(T, d=d2), 8, .004, NULL_SPANS)
        for r, l in zip(ROUTES, L):
            assert np.allclose(np.sort(l), np.sort(full["M"][r][0])), (k, r)
        Cw, x = best(np.concatenate(L), WRONG)
        assert p_near(Cw, w) <= P_HOLD, k
    C, x = best(np.array([0., .1, .2, .3, .45, .6, 30.]), np.array([0., 30.]))
    assert list(C) == [5, 1] and x[0] == 0                          # 30 s lies outside [-5, 25] at w = 0
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score(T)
    text = out.getvalue()
    last = text.strip().splitlines()[-1]
    assert "holds: L = 12.00" in text, text
    assert re.fullmatch(rf"RESULT {ID} p=0\.0005 lodo_max=NA direction=1/1 units=\d+ abstain=no", last), last
    print("  score report on synthetic data:", last)


if __name__ == "__main__":
    D, mode = sys.argv[1], sys.argv[2]
    if mode == "--selftest":
        selftest()
        print(f"{ID} selftest ok")
    elif mode == "--calibrate":
        calibrate(load(D))
    elif mode == "--score":
        score(load(D))
    else:
        raise SystemExit(__doc__)
