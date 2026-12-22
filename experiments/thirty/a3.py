"""A3: restarting together. A companion's return to regular clicking and the listener's own restart within 4 s.

Frozen plan: experiments/thirty/plans.md, section A3, with the A-common rules C1-C11 (in A1), and the
shared rules in experiments/thirty-plan.md. Reads only S429C click times, through common.clicks.
Pairs, shared-click mask, wrong clocks, null, plant and report come from a1.py.

  python -I a3.py D --selftest | --calibrate | --score

Choices made before scoring
- All the A1 choices that concern the shared machinery: the 11 pair segments with 078c split at its
  skip (usual() on each segment's own list), bad times (C5), C8 filling, per-date and
  leave-one-date-out p, plant (C9) with flips of Y = 0 to 1.
- Caller side of C5: a resumption is dropped, at every clock, if the caller has a bad time of its own
  in [s_p - 35, r + 34] on its clock (s_p its last usual click before the gap, r the resumption):
  the caller's own pause with the margins the plan uses for the listener.
- "Dropping gaps touching its bad times" (for e): a listener gap from U_i to U_(i+1) is dropped when a
  bad time lies in [U_i - 35, U_(i+1) + 34], the exclusion span an event inside that gap would have.
- l is the listener's last usual click strictly before t; Y = 1 when its next usual click lies in
  (t, t+4]. A listener with no later usual click has Y = 0 (coverage still needs t+4 inside J(w)).
- Onset-separated subset: |l - (s_p + m + w)| >= 3 s, its own T over the same qualifying dates and the
  same wrong clocks (C8 filling). Pass needs its p < .10.
- Contamination (true clock, in --score): share of Y = 1 events at the true clock, on qualifying dates, whose
  restart click lies within 10 ms of a raw caller click moved to the listener's clock. The 5% limit
  is kept as written. The calibration found that the same share at the wrong clocks (chance) is
  3.5-4.2% on every date (3.6% pooled), so the score prints it beside the true-clock share.
  (Review fix: an earlier version counted near-coincident restarts outside (t, t+4] too, which
  put the chance share at 8.1%, above the 5% limit.)
- The no-vote sensitivities after the score (without 241, 2014-2015 dates only, windows (0,2] and
  (0,8], first resumption per listener pause) are not in this script; 241 alone is printed as its
  per-date p.

Deviations from the plan
- None.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a1  # noqa: E402

nc, ss = a1.nc, np.searchsorted
ID, MIN_EVENTS, MIN_DATES = "A3", 10, 5
SCORES = ("near", "sub")


def qualifies(*_):
    return True


def describe(R):
    print("usual clicks per list:", {k: len(nc.usual(t)) for k, t in sorted(R.items())})


def steady(U):
    """Usual gaps, and whether the 5 usual gaps ending at each usual click have a median in [0.25, 1.5] s."""
    g, mid, i = np.diff(U), np.full(len(U), np.nan), np.arange(5, len(U))
    mid[5:] = np.median(np.stack([g[i - j] for j in range(1, 6)]), 0)
    return g, (mid >= .25) & (mid <= 1.5)


def events(R):
    """Caller resumptions: first usual click after a usual gap of 3-60 s that follows steady clicking."""
    U = nc.usual(R)
    g, ok = steady(U)
    i = np.flatnonzero((g >= 3) & (g <= 60) & ok[:-1])
    return dict(p=U[i + 1], s=U[i], lo=U[i] - 35, hi=U[i + 1] + 34)


def listener(R, bad):
    """Own usual gaps of at least 3 s after steady clicking, none touching a bad time, for e(u)."""
    U = nc.usual(R)
    g, ok = steady(U)
    k = np.flatnonzero((g >= 3) & ok[:-1])
    k = k[ss(bad, U[k + 1] + 34, "right") == ss(bad, U[k] - 35)]
    return dict(U=U, bad=bad, steady=ok, G=np.sort(g[k]))


def hazard(G, u):
    """e(u) = #{u < g <= u+4} / #{g > u} over the listener's own gaps, and the denominator."""
    den = len(G) - ss(G, u, "right")
    return (ss(G, u + 4, "right") - ss(G, u, "right")) / np.maximum(den, 1), den


def state(ear, t, J0, J1, ev, shift, Rp):
    U, bad = ear["U"], ear["bad"]
    k = ss(U, t) - 1                                  # l = last usual click before t
    l, nxt = U[np.maximum(k, 0)], np.r_[U, np.inf][k + 1]
    e, den = hazard(ear["G"], t - l)
    cover = (k >= 0) & (l - 5 >= J0) & (t + 4 <= J1)
    clean = ss(bad, t + 34, "right") == ss(bad, l - 35)
    ok = cover & clean & ear["steady"][np.maximum(k, 0)] & (t - l >= 3) & (t - l <= 30) & (den >= 5)
    x = nxt - shift                                   # the restart on the caller's clock
    j = np.clip(ss(Rp, x), 1, len(Rp) - 1)
    y = (nxt > t) & (nxt <= t + 4)
    return dict(ok=ok, cover=cover, clean=clean, e=e, y=y,
                sub=np.abs(l - ev["s"][:, None] - shift) >= 3,
                dup=y & (np.minimum(np.abs(x - Rp[j - 1]), np.abs(x - Rp[j])) < .01))   # Y = 1 events only


def expectation(ear):
    G = ear["G"]
    return f"{len(G)} own gaps >= 3 s after steady clicking; e(u) at u = 3, 10, 30: " + ", ".join(
        f"{hazard(G, u)[0]:.3f} (n {hazard(G, u)[1]})" for u in (3, 10, 30))


def extra(S, D, q):
    T, p = a1.p_at(D["sub"], q, 0)
    print(f"onset-separated subset (|l - s_p| >= 3 s): events {S['NS'][q, 0].astype(int).tolist()}, "
          f"T = {T:+.4f}, p = {p:.4f} (pass needs p < .10)")
    hits = S["y"][q, 0].sum()
    share = S["dup"][q, 0].sum() / max(hits, 1)
    print(f"contamination: {S['dup'][q, 0].sum():.0f} of {hits:.0f} restarts within 10 ms of a caller click "
          f"({share:.1%}; more than 5% means no pass); at the wrong clocks "
          f"{S['dup'][q, 1:].sum() / max(S['y'][q, 1:].sum(), 1):.1%}")


def make_restart_date(rng, name, couple, off=500., hours=3):
    """Both tags pause 5-20 s about once a minute; if coupled, listener a restarts 1 s after caller b."""
    n = hours * 60
    s = rng.uniform(-off, hours * 3600 - off, n)
    quiet = np.c_[s, s + rng.uniform(5, 20, n)]
    P = a1.synth(rng, -off, hours * 3600 - off, quiet=quiet)[0]
    r = quiet[rng.random(n) < couple, 1] + off
    own = rng.uniform(0, hours * 3600, n)
    L = a1.synth(rng, 0, hours * 3600, quiet=np.r_[np.c_[own, own + rng.uniform(5, 20, n)], np.c_[r - 8, r + 1]])[0]
    return {name + "a": L, name + "b": P}, (name + "a", name + "b", off)


def selftest():
    t = np.r_[np.arange(0, 10, .5), np.arange(16, 30, .5), np.arange(100, 110, .5), 110 + .02 * np.arange(20),
              np.arange(115, 120, .5)]
    ev = events(t)
    assert np.allclose(ev["p"], [16, 115]) and np.allclose(ev["s"], [9.5, 109.5]), ev  # a buzz is inside the gap
    assert np.allclose(hazard(np.array([3.5, 5, 6, 40.]), np.array([3, 4.5]))[0], [3 / 4, 2 / 3])
    a1.run_synthetic(sys.modules[__name__], make_restart_date, low=.1)


if __name__ == "__main__":
    a1.main(sys.modules[__name__], *sys.argv[1:])
