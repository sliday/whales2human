"""A5 · Starting together: a companion's first clicks of a dive and a silent listener's own first
click within 5 min. Frozen plan: thirty/plans.md (A5, with A-common C1-C11 under A1); shared
rules: ../thirty-plan.md. A-common helpers come from a4.py.

  OMP_NUM_THREADS=1 python -I experiments/thirty/a5.py <D> --selftest | --calibrate | --score

--calibrate touches wrong clocks only (|w| >= 600 s). --score runs the true clock once.

Choices made before scoring
- Partner bout start: first raw click after a raw gap of at least 300 s inside the partner's
  segment list. Partner starts within 30 s of a partner bad time (shared clicks, skips; C5 set
  as in a4.bad_times) are dropped at every clock: the shared rule leaves shared clicks out with
  30 s on either side, and this keeps the event set the same at the true and wrong clocks.
- l = the listener's last raw click before t; Y = 1 if its first raw click after t is in (t, t+300].
- e(u) counts all the listener's raw gaps of 120 s or more in its segment list, the current gap
  included, as the plan says (no exclusion is stated, unlike A4).
- Required S06 check: the subset is the events whose listener has S06 (2014-2015 tags, not
  078d; 078c only at t < 16,316 s) and whose depth p[round(10 x sensor_time(L, t))] is at most
  20 m. Events without a readable depth are not in the subset. Dates qualify in the subset with
  at least 2 subset events at the true clock; same wrong clocks.
- Plant (C9): one uniform draw per event from default_rng([429, k]) serves all levels (nested).
  A pretend clock at which the test would abstain counts as no pass.
- Partner descent (descriptive, no vote): S06 sample indices that are the first deeper than 20 m
  after at least 600 samples (60 s) shallower than 10 m; the one nearest the click is used.
- No-vote variants in --score: horizon 600 s (coverage, bad-time span and e follow it), listener
  silent at least 300 s, and without sw19_241.
- 'Dates with eligible units' and per-date p as in a4.py.
Deviations from the plan
- None.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a4 import (NULL, PRE, SYN, any_in, bad_times, by_date, c, directions, flip, fmt, joint, last_line,  # noqa: E402
                null_summary, power, segments, test, verdict)

RULES = ("listener not silent for 120 s", "[l, t+h] outside joint coverage", "listener bad time in [l-30, t+h+30]",
         "baseline from under 3 gaps")
S06 = {"sw14_119a", "sw14_119b", "sw15_061b", "sw15_061c", "sw15_078a", "sw15_078b", "sw15_078c",
       "sw15_090a", "sw15_090b", "sw15_091a", "sw15_091b"}


def bout_starts(t, bad, gap=300):
    """First raw click after a raw gap of `gap` s or more, not within 30 s of a partner bad time."""
    s = t[np.flatnonzero(np.diff(t) >= gap) + 1]
    return s[~any_in(bad, s - 30, s + 30)]


def listen(t, lo, hi, tl, bad, horizon=300, silent=120):
    """For listener times t: code (0 eligible, else 1 + first rule failed), Y, x = Y - e(u)."""
    i = np.searchsorted(tl, t, "left") - 1
    l = tl[np.maximum(i, 0)]
    nxt = tl[np.minimum(np.searchsorted(tl, t, "right"), len(tl) - 1)]
    u = t - l
    g = np.diff(tl)
    g = np.sort(g[g >= 120])
    above = np.searchsorted(g, u, "right")
    num, den = np.searchsorted(g, u + horizon, "right") - above, len(g) - above
    code = np.zeros(len(t), int)
    for r, ok in enumerate([(i >= 0) & (u >= silent), (l >= lo) & (t + horizon <= hi),
                            ~any_in(bad, l - 30, t + horizon + 30), den >= 3], 1):
        code[(code == 0) & ~ok] = r
    y = (nxt > t) & (nxt <= t + horizon)
    with np.errstate(invalid="ignore", divide="ignore"):
        return code, y, y - num / den


def depth_at(p, tag, t):
    """Listener S06 depth at click-file time t (nan where it cannot be read)."""
    if p is None:
        return np.full(len(t), np.nan)
    i = np.rint(10 * c.sensor_time(tag, t))
    ok = (i >= 0) & (i < len(p)) & ((tag != "sw15_078c") | (t < PRE))
    return np.where(ok, p[np.clip(i, 0, len(p) - 1).astype(int)], np.nan)


def evaluate(dirs, bad, clocks, names, depth, horizon=300, silent=120):
    """Flat arrays over (direction, partner start, clock): clock index, date index, code, Y, x, and
    whether the event is in the S06 subset (listener depth at t readable and at most 20 m)."""
    out = []
    for date, Ln, Pn, RL, RP, m in dirs:
        s = bout_starts(RP[0], bad.get(Pn, []))
        lo, hi = joint(RL, RP, m, clocks)
        k = np.tile(np.arange(len(clocks)), len(s))
        t = ((s + m)[:, None] + clocks).ravel()
        code, y, x = listen(t, lo[k], hi[k], RL[0], bad.get(Ln, []), horizon, silent)
        out.append((k, np.full(k.size, names.index(date)), code, y, x, depth_at(depth.get(Ln), Ln, t) <= 20))
    return [np.concatenate(v) for v in zip(*out)]


def descents(p):
    """S06 indices of the first sample deeper than 20 m after at least 60 s shallower than 10 m."""
    edge = np.flatnonzero(np.diff(np.r_[0, p < 10, 0]))
    out = []
    for a, b in edge.reshape(-1, 2):
        deep = np.flatnonzero(p[b:] > 20) if b - a >= 600 else []
        if len(deep):
            out.append(b + deep[0])
    return np.unique(out)


def calibrate(dirs, bad, names, depth):
    print("A5 calibration: the 1,202 wrong clocks only, nothing at the true clock.")
    for date, Ln, Pn, RL, RP, m in dirs:
        print(f"  {Pn} -> {Ln}: partner bout starts {len(bout_starts(RP[0], bad.get(Pn, [])))}")
    k, d, code, y, x, sub = evaluate(dirs, bad, NULL, names, depth)
    nk, ok, every = len(NULL), code == 0, np.ones(len(names), bool)
    print("mean events per wrong clock dropped by rule: "
          + "; ".join(f"{r}: {np.sum(code == i + 1) / nk:.1f}" for i, r in enumerate(RULES)))
    D, n = by_date(k[ok], d[ok], x[ok], nk, len(names))
    null_summary(D, n, names, every, 2, 5, 15)
    print("S06 subset (listener at most 20 m deep at t):")
    s = ok & sub
    null_summary(*by_date(k[s], d[s], x[s], nk, len(names)), names, every, 2, 1, 1)
    print("planted joint start, Y = 1 with probability f (power at .05 / .0017; f = 0 is the false-alarm share):")
    got = power(k[ok], d[ok], y[ok], x[ok], nk, len(names), 2, 5, 15, (0, .10, .25, .40), flip)
    power(k[ok], d[ok], y[ok], x[ok], nk, len(names), 2, 1, 1, (.10, .25, .40), flip, "descriptive, abstention gate ignored: ")
    print(f"required: power at f = .25 >= 80% -> {'met' if got[2, 0] >= .8 else 'NOT met'}")


def score(dirs, bad, names, depth):
    clocks = np.r_[0., NULL]
    nk, nd = len(clocks), len(names)
    k, d, code, y, x, sub = evaluate(dirs, bad, clocks, names, depth)
    t0, ok = k == 0, code == 0
    print(f"A5 score. Partner bout starts x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; dropped: "
          + "; ".join(f"{r}: {np.sum(t0 & (code == i + 1))}" for i, r in enumerate(RULES)))
    print("every event at the true clock (date, direction, u, Y, e):")
    j = 0
    for date, Ln, Pn, RL, RP, m in dirs:
        s = bout_starts(RP[0], bad.get(Pn, []))
        for t, i in zip(s + m, range(j, j + len(s))):
            e = i * nk                                  # row of this start at the true clock
            if code[e] == 0:
                u = t - RL[0][np.searchsorted(RL[0], t) - 1]
                print(f"  {date} {Pn}->{Ln} u {u:7.1f} Y {int(y[e])} e {y[e] - x[e]:.3f} S06 subset {sub[e]}")
        j += len(s)
    D, n = by_date(k[ok], d[ok], x[ok], nk, nd)
    Q, result = verdict("A5", names, D, n, 2, 5, 15)
    s = ok & sub
    Ds, ns = by_date(k[s], d[s], x[s], nk, nd)
    Ts, ps = test(Ds, ns[0] >= 2)
    print(f"S06 subset, listener not already diving (required p < .10): T {Ts:+.4f}, p {fmt(ps)}, "
          f"{ns[0, ns[0] >= 2].sum()} events on {np.sum(ns[0] >= 2)} dates")
    print("No vote:")
    T2, p2 = test(D, Q & (np.array(names) != "sw19_241"))
    print(f"  without sw19_241: T {T2:+.4f}, p {fmt(p2)}")
    for h, q in (600, 120), (300, 300):
        k2, d2, code2, y2, x2, _ = evaluate(dirs, bad, clocks, names, depth, h, q)
        D2, n2 = by_date(k2[code2 == 0], d2[code2 == 0], x2[code2 == 0], nk, nd)
        T2, p2 = test(D2, n2[0] >= 2)
        print(f"  horizon {h} s, listener silent >= {q} s: T {T2:+.4f}, p {fmt(p2)}, dates {np.sum(n2[0] >= 2)}")
    rel = {}                                             # (partner, start) -> start minus nearest descent start
    for date, Ln, Pn, RL, RP, m in dirs:
        ds = descents(depth[Pn]) if Pn in depth else []
        for s in bout_starts(RP[0], bad.get(Pn, [])) if len(ds) else []:
            if Pn != "sw15_078c" or s < PRE:
                st = c.sensor_time(Pn, s)
                rel[Pn, s] = st - ds[np.argmin(np.abs(ds / 10 - st))] / 10
    rel = list(rel.values())
    if rel:
        print(f"  partner first click minus its S06 descent start (s): median {np.median(rel):.0f}, "
              f"quartiles {np.quantile(rel, .25):.0f} to {np.quantile(rel, .75):.0f}, n {len(rel)}")
    print(result)


def synth(rng, joint_start, span=60000.):
    """Dates with tags A (listener) and B (partner, B's clock + 1000 s = A's clock), both diving with
    silences of 400-900 s. With `joint_start`, A's first click of a bout comes 20-200 s after B's."""
    segs = []
    for i in range(len(SYN)):
        sb = np.cumsum(rng.uniform(1500, 2600, int(span / 1500)))
        sa = sb + rng.uniform(20, 200, len(sb)) if joint_start else np.cumsum(rng.uniform(1500, 2600, len(sb))) + 300
        tag = []
        for s0 in sa, sb:
            t = np.concatenate([np.arange(s, s + rng.uniform(900, 1300), .8) for s in s0])
            tag.append((t, np.full(len(t), 500.)))
        segs.append((SYN[i], f"A{i}", f"B{i}", 1000., tag[0], (tag[1][0] - 1000, tag[1][1])))
    return segs


def selftest():
    tl = np.r_[np.arange(0, 100, 1.), np.arange(400, 500, 1.), np.arange(700, 800, 1.), np.arange(1300, 1400, 1.),
               np.arange(2000, 2100, 1.)]
    # gaps of 301, 201, 501, 601 s; at t = 250 (u = 151): Y = 1 (next click 400), e = #{151 < g <= 451}/#{g > 151} = 2/4
    code, y, x = listen(np.array([250.]), -np.inf, np.inf, tl, [])
    assert code[0] == 0 and y[0] and abs(x[0] - .5) < 1e-9, (code, y, x)
    assert listen(np.array([150.]), -np.inf, np.inf, tl, [])[0][0] == 1          # silent only 51 s
    assert listen(np.array([250.]), -np.inf, np.inf, tl, [560.])[0][0] == 3       # bad time before t + 330
    assert listen(np.array([250.]), 0, 500, tl, [])[0][0] == 2                    # follow-up beyond coverage
    assert np.array_equal(descents(np.r_[np.full(700, 5.), np.full(10, 15.), np.full(10, 30.), np.full(50, 5.)]), [710])
    clocks = np.r_[0., NULL[::6]]
    for js, want in (True, lambda p: p <= .005), (False, lambda p: p > .05):
        segs = synth(np.random.default_rng(5), js)
        names = sorted({s[0] for s in segs})
        k, d, code, y, x, _ = evaluate(directions(segs), {}, clocks, names, {})
        ok = code == 0
        _, result = verdict("A5", names, *by_date(k[ok], d[ok], x[ok], len(clocks), len(names)), 2, 5, 15)
        print(result)
        assert want(float(result.split("p=")[1].split()[0])), result
    line = last_line(score, directions(synth(np.random.default_rng(5), True)), {}, list(SYN), {})
    print("score path on synthetic data:", line)
    assert line.startswith("RESULT A5 p=0.00") and "abstain=no" in line, line
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    segs = segments(D)
    names = sorted({s[0] for s in segs})
    depth = {k: c.sensors(D, k)["p"] for k in S06}
    if mode == "--calibrate":
        calibrate(directions(segs), bad_times(segs), names, depth)
    elif mode == "--score":
        score(directions(segs), bad_times(segs), names, depth)


if __name__ == "__main__":
    main(*sys.argv[1:3])
