"""A2: a companion's buzz start and a silent pause in the listener's regular clicking, 1 to 10 s later.

Frozen plan: experiments/thirty/plans.md, section A2, with the A-common rules C1-C11 (in A1), and the
shared rules in experiments/thirty-plan.md. Reads only S429C click times, through common.clicks.
Pairs, shared-click mask, wrong clocks, null, plant and report come from a1.py.

  python -I a2.py D --selftest | --calibrate | --score

Choices made before scoring
- All the A1 choices that concern the shared machinery: 078c segments, bad times (C5) with the caller
  side ([b-40, b+110] on the caller's clock), buzz qualification computed from the lists, the
  partner's 20 buzzes inside J(0), C8 filling, per-date and leave-one-date-out p, plant (C9).
- Pause start: click i with raw gap g_i >= max(3 s, 3 x median of g_(i-5)..g_(i-1)) and g_(i-1) >= 0.2 s.
  No upper limit on g_i (the plan sets none), so the start of a long silence also counts.
- "Last 5 raw gaps before t": the 5 gaps between the last 6 raw clicks before t. Their median sets
  the pace group (< 0.6 s, >= 0.6 s) of e.
- "No raw gap of 3 s or more starts in [t-10, t)" includes a gap that starts before t and is still open
  at t, as written; it applies the same at every clock and on the listener's own moments.
- The A1 rule "drop an event whose listener has fewer than 100 eligible moments" is kept here too
  (A2 takes all A1 listener conditions); it does not bind on 140, 241 or 215a.
- Listener buzzes: as in A1 (C6), used for "no own buzz click in [t-10, t]" and the time since the
  last buzz end.
- The no-vote sensitivities after the score (thresholds 2 and 5 s, window (1,5], overlap with A1)
  are not in this script; 140 alone is printed as its per-date p.

Deviations from the plan
- None.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a1  # noqa: E402

ss = np.searchsorted
ID, MIN_EVENTS, MIN_DATES = "A2", 20, 2
SCORES = ("near", "contrast")
qualifies, describe, expectation = a1.buzz_qualified, a1.describe, a1.expectation


def events(R):
    return a1.fresh_buzzes(R, 40, 110)


def listener(R, bad):
    ear = a1.base(R, bad)
    g = np.diff(R)
    i = np.arange(5, len(R))
    last5 = np.stack([g[i - j] for j in range(1, 6)])         # the 5 raw gaps ending at click i
    ear["even"] = np.r_[np.zeros(5, bool), ((last5 >= .2) & (last5 <= 2)).all(0)]
    ear["mid"] = np.r_[np.full(5, np.nan), np.median(last5, 0)]
    k = np.arange(5, len(g))                                   # gap k starts at click k
    ear["pause"] = R[k[(g[k] >= np.maximum(3, 3 * ear["mid"][k])) & (g[k - 1] >= .2)]]
    ear["long"] = R[:-1][g >= 3]
    return a1.expect(ear, state, 8)


def state(ear, t, J0, J1, *_):
    R, P, bad, long = ear["R"], ear["pause"], ear["bad"], ear["long"]
    i = np.maximum(ss(R, t) - 1, 0)
    cover = (t - 10 >= J0) & (t + 80 <= J1)
    clean = ss(bad, t + 110, "right") == ss(bad, t - 40)
    ok = cover & clean & a1.clicking(ear, t) & ear["even"][i] & (ss(long, t) == ss(long, t - 10))
    return a1.finish(ear, dict(ok=ok, cover=cover, clean=clean, g=2 * a1.since_buzz(ear, t) + (ear["mid"][i] >= .6),
                               y=ss(P, t + 10, "right") > ss(P, t + 1, "right"),
                               yf=ss(P, t + 70, "right") > ss(P, t + 61, "right")))


def extra(S, D, q):
    T, p = a1.p_at(D["contrast"], q, 0)
    print(f"near-minus-far contrast (far window (t+61, t+70]): C = {T:+.4f}, p = {p:.4f} (pass needs p < .05)")
    print(f"far window alone: T_far = {a1.p_at(D['far'], q, 0)[0]:+.4f}")


def make_pause_date(rng, name, couple, off=500., hours=4):
    """Caller b buzzes once a minute; listener a buzzes and falls silent for 6 s on its own and, if coupled,
    from 5 s after b's buzzes."""
    pb = rng.uniform(-off, hours * 3600 - off, hours * 60)
    P, pb = a1.synth(rng, -off, hours * 3600 - off, pb)
    own = rng.uniform(0, hours * 3600, hours * 30)
    start = np.r_[own, (pb + off + 5)[rng.random(len(pb)) < couple]]
    L = a1.synth(rng, 0, hours * 3600, rng.uniform(0, hours * 3600, hours * 20), np.c_[start, start + 6])[0]
    return {name + "a": L, name + "b": P}, (name + "a", name + "b", off)


def selftest():
    t = np.r_[np.arange(0, 20, .5), np.arange(26, 40, .5), 40 + .02 * np.arange(30), np.arange(46, 60, .5)]
    ear = listener(t, np.array([]))
    assert np.allclose(ear["pause"], [19.5]), ear["pause"]                    # not the gap after the buzz
    assert np.allclose(ear["long"], [19.5, 40.58])
    a1.run_synthetic(sys.modules[__name__], make_pause_date, low=.1)


if __name__ == "__main__":
    a1.main(sys.modules[__name__], *sys.argv[1:])
