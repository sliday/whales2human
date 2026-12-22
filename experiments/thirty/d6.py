"""D6 · Relay: does a listener leave the surface within 3 min after its partner comes back up?
Frozen plan: thirty/plans.md (D6, with D1's definitions, pairs, clock map, valid data and 078c
rule); shared rules: ../thirty-plan.md. D1 helpers come from d4.py.

  OMP_NUM_THREADS=1 python -I experiments/thirty/d6.py <D> --selftest | --calibrate | --score

--calibrate touches the 2,162 wrong clocks only, never the true clock. --score runs the true clock once.

Choices made before scoring
- Pairs, clock map, valid data (cut 30 s before a listed release), the 078c rule (078c times used
  at or below 16,316.25 s), the 091a gap ([6,402, 6,462] s left out), pretend clocks, plant seeds,
  leave-one-date-out, per-date p, direction (against the date's wrong-clock median), linked
  units and bootstrap exactly as in d4.py.
- D1 on 1-Hz depth P[k] (mean of the ten 10-Hz samples in [k, k+1)) of the valid record. A
  foraging dive is a maximal run of seconds with P > 20 m reaching 100 m; a run that starts at
  the first or ends at the last valid second has no departure or arrival. Departure D: last
  second k in [start-300, start) with P <= 5 m; arrival U: first second in [end, end+300) with
  P <= 5 m (end = one past the run). Closed interval [U_j, D_j+1) of consecutive foraging dives
  when both are defined and U_j < D_j+1; L = D_j+1 - U_j.
- Partner events: every defined arrival at a valid, clocked partner time.
- Listener at T: T in a closed interval [U, D_L); the whole interval [U, D_L] in the valid,
  clocked record (078c rule; clear of the 091a gap); P_L[floor T] <= 10 m; a = T - U >= 60 s;
  mean of the 10-Hz pitch samples (degrees) with T-5 <= k/10 < T at least -30 degrees;
  D_L > T+10. Baseline from all the listener's other closed intervals in its valid record (also
  those after the 078c cut: durations need no clock with the partner); n >= 3. As in d1.py, a
  closed interval that touches 30 s around a skip (091a at 6,432 s, 078c at 16,346.25 s, sensor
  clock) is left out everywhere, as the current interval and from baselines.
- The plan's plant (D_L = T + U(30, 180) when D_L - T > 190, probability f) only turns misses
  into hits, so it is applied as hit = 1 when u < f, with the seeds of d4.py.
- S(s) undefined with fewer than 3 dates of at least 3 events.
- No vote after the score: windows (10, 100] and (10, 300] (baseline with the same W); listener
  age at least 120 s; partner arrivals at a 10 m threshold (listener intervals stay at 5 m, as
  the outcome is D1's departure); linked units; the full list of true-clock events.
- No click list is used, so the shared-click rule does not apply.
Deviations from the plan
- None.
Reviewer fix (before scoring)
- Pitch means use finite samples only: 078b has NaN pitch at 3,524.8-3,526.8 s, and the cumulative
  sum had turned every later 078b pitch mean into NaN (no eligibility change: 078b as listener
  abstains on its baseline; only the dropped-by-rule counts move).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from d4 import (DIRS, NAMES, NULL, PAIRS, TAGS, by_date, checksums, clocked, descriptive, dropped, last_line,  # noqa: E402
                load, null_report, power, run, synthetic_clock, variant, verdict)

NEED = (3, 3, 15)
LEVELS = (0, .25, .50)
RULES = ("T not inside a closed surface interval", "interval outside the valid, clocked record",
         "listener deeper than 10 m at T", "surface age under 60 s", "mean pitch over [T-5, T) under -30 degrees",
         "departure within 10 s of T", "baseline from under 3 other intervals")


def surface(P, thr=5):
    """D1: departures D and arrivals U (thr m) of the foraging dives of 1-Hz depth P; nan if undefined."""
    edge = np.flatnonzero(np.diff(np.r_[0, P > 20, 0]))
    Dp, Up = [], []
    for i, j in zip(edge[::2], edge[1::2]):
        if P[i:j].max() < 100:
            continue
        s = np.flatnonzero(P[max(i - 300, 0):i] <= 5)
        Dp.append(max(i - 300, 0) + s[-1] if len(s) else np.nan)
        s = np.flatnonzero(P[j:j + 300] <= thr)
        Up.append(j + s[0] if len(s) else np.nan)
    return np.array(Dp, float), np.array(Up, float)


def tag_features(tag, P, pitch):
    Dp, Up = surface(P)
    ok = np.isfinite(Up[:-1]) & np.isfinite(Dp[1:]) & (Up[:-1] < Dp[1:])
    if tag in c.SKIPS:                                  # intervals touching 30 s around a skip go everywhere
        ok &= (Dp[1:] < c.SKIPS[tag] - 30) | (Up[:-1] > c.SKIPS[tag] + 30)
    start, stop = Up[:-1][ok], Dp[1:][ok]
    U10 = surface(P, 10)[1]
    deg = np.degrees(pitch)
    fin = np.isfinite(deg)                              # 078b has 2 s of NaN pitch: mean over finite samples
    return dict(tag=tag, end=len(P) - 1., P=P, cq=np.r_[0, np.cumsum(np.where(fin, deg, 0))], cn=np.r_[0, np.cumsum(fin)],
                start=start, stop=stop, L=np.sort(stop - start), arrive=Up[np.isfinite(Up)], arrive10=U10[np.isfinite(U10)])


def features(D):
    out = {}
    for tag in TAGS:
        x = load(D, tag)
        n = len(x["p"]) // 10
        out[tag] = tag_features(tag, x["p"][:10 * n].reshape(n, 10).mean(1), x["pitch"])
    return out


def events(feat, key="arrive"):
    return {t: x[key][clocked(t, x[key], x[key], x["end"])] for t, x in feat.items()}


def listen(x, T, W=190, age=60):
    """D6 rules at listener times T: code, hit, e, surface age a, D_L - T."""
    start, stop, P, cq, Ls = x["start"], x["stop"], x["P"], x["cq"], x["L"]
    if not len(start):
        z = np.zeros(len(T))
        return np.ones(len(T), int), z.astype(bool), z, z, z
    j = np.clip(np.searchsorted(start, T, "right") - 1, 0, None)
    U, DL = start[j], stop[j]
    a, wait = T - U, DL - T
    i = np.clip(np.floor(T).astype(int), 0, len(P) - 1)
    lo, hi = (np.clip(np.ceil(10 * (T - w)).astype(int), 0, len(cq) - 1) for w in (5, 0))
    hit = (wait > 10) & (wait <= W)
    above = np.searchsorted(Ls, a + 10, "right")
    n = len(Ls) - above - (wait > 10)                                   # the current interval left out
    k = np.searchsorted(Ls, a + W, "right") - above - hit
    with np.errstate(invalid="ignore", divide="ignore"):
        pitch = (cq[hi] - cq[lo]) / (x["cn"][hi] - x["cn"][lo])
        e = k / n
    code = np.zeros(len(T), int)
    for r, ok in enumerate([(T >= U) & (T < DL), clocked(x["tag"], U, DL, x["end"]), P[i] <= 10, a >= age,
                            pitch >= -30, wait > 10, n >= 3], 1):
        code[(code == 0) & ~ok] = r
    return code, hit, e, a, wait


def calibrate(make):
    print("D6 calibration: the 2,162 wrong clocks only, nothing at the true clock.")
    feat = make()
    ev = events(feat)
    print("per tag: partner arrivals (valid record / usable: 078c rule, 091a gap); closed surface intervals; "
          "median interval (min)")
    print("  " + ", ".join(f"{t[5:]} {len(x['arrive'])}/{len(ev[t])}, {len(x['L'])}, {np.median(x['L']) / 60:.1f}"
                           for t, x in feat.items()))
    k, d, g, T, code, hit, e, a, wait = run(feat, ev, listen, NULL)
    ok = code == 0
    print("mean events per wrong clock dropped by rule: " + dropped(k, code, RULES, len(NULL)))
    print("eligible events per direction, median (max) over wrong clocks: " + ", ".join(
        f"{P[5:]}->{L[5:]} {np.median(c):.0f} ({c.max()})" for i, (_, L, P) in enumerate(DIRS)
        for c in [np.bincount(k[ok & (g == i)], minlength=len(NULL))]))
    D, n = by_date(k[ok], d[ok], (hit - e)[ok], len(NULL))
    S = null_report(D, n, NEED)
    print("planted departures (hit = 1 with probability f per eligible event; f = 0 is the false-alarm share):")
    got = power(k[ok], d[ok], hit[ok], e[ok], NEED, LEVELS, S)
    print(f"declared plant f = .50: power at .05 {got[2]:.1%} -> retirement possible (>= 80%): "
          f"{'yes' if got[2] >= .8 else 'no'}; informative (>= 50%): {'yes' if got[2] >= .5 else 'no'}")


def score(make, null=NULL):
    feat = make()
    clocks = np.r_[0., null]
    nk = len(clocks)
    ev = events(feat)
    k, d, g, T, code, hit, e, a, wait = run(feat, ev, listen, clocks)
    ok, t0 = code == 0, k == 0
    print(f"D6 score. Partner arrivals x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; dropped: "
          + dropped(k, code, RULES, nk, 0))
    print("partner arrivals outside the valid, clocked record (dropped at every clock): "
          + ", ".join(f"{t[5:]} {len(x['arrive']) - len(ev[t])}" for t, x in feat.items()))
    print("eligible events at the true clock (date, partner -> listener, T on the listener clock, age, D_L - T, hit, e):")
    for i in np.flatnonzero(t0 & ok):
        _, L, P = DIRS[g[i]]
        print(f"  {NAMES[d[i]]} {P[5:]}->{L[5:]} T {T[i]:9.2f} a {a[i]:6.0f} wait {wait[i]:6.0f} hit {int(hit[i])} e {e[i]:.3f}")
    D, n = by_date(k[ok], d[ok], (hit - e)[ok], nk)
    S, Q0, line = verdict("D6", D, n, NEED)
    print(f"events on dates that do not qualify (abstained): {n[0, ~Q0].sum()}")
    descriptive(D, n, S, Q0, NEED)
    print("No vote:")
    for label, evx, kw in (("window (10, 100]", ev, dict(W=100)), ("window (10, 300]", ev, dict(W=300)),
                           ("listener age >= 120 s", ev, dict(age=120)),
                           ("partner arrival at 10 m", events(feat, "arrive10"), {})):
        k2, d2, _, _, code2, hit2, e2, *_ = run(feat, evx, listen, clocks, **kw)
        variant(label, *by_date(k2[code2 == 0], d2[code2 == 0], (hit2 - e2)[code2 == 0], nk), NEED)
    print(line)


def synth(rng, relay, span=40000.):
    """1-Hz depth (0 m at the surface, 400 m in dives) per tag, dive cycles drawn on a shared timeline.
    With `relay`, the second tag of each pair, at the surface for 60 s or more when the first comes up,
    leaves 20-150 s later with probability 0.7 (if it would have stayed longer)."""
    plan = {}
    for t in TAGS:
        s, dives = rng.uniform(0, 3000), []
        while s < span:
            dives.append([s, s + rng.uniform(1200, 1800)])
            s = dives[-1][1] + rng.uniform(600, 1200)
        plan[t] = np.array(dives)
    if relay:
        for a, b in PAIRS:
            for u in plan[a][:, 1]:
                j = np.searchsorted(plan[b][:, 0], u)          # b's next departure
                if 0 < j < len(plan[b]) and u - plan[b][j - 1, 1] >= 60 and plan[b][j, 0] > u + 150 and rng.random() < .7:
                    plan[b][j, 0] = u + rng.uniform(20, 150)
    feat = {}
    for t, dives in plan.items():
        P = np.zeros(int(span))
        for s, e in synthetic_clock(t, dives):
            P[int(np.clip(s, -1, span)) + 1:int(np.clip(e, 0, span))] = 400
        feat[t] = tag_features(t, P, np.zeros(10 * len(P)))
    return feat


def selftest():
    P = np.r_[np.zeros(100), np.full(200, 150), np.zeros(100), np.full(50, 30), np.zeros(100), np.full(300, 200), np.zeros(50)]
    Dp, Up = surface(P)
    assert list(Dp) == [99, 549] and list(Up) == [300, 850], (Dp, Up)
    x = tag_features("sw15_090a", P, np.zeros(10 * len(P)))
    assert list(x["start"]) == [300] and list(x["stop"]) == [549]
    clocks = np.r_[0., NULL[::6]]
    for relay, seed, want in (True, 1, lambda p: p <= .01), (False, 0, lambda p: p > .05):
        feat = synth(np.random.default_rng(seed), relay)
        k, d, g, T, code, hit, e, *_ = run(feat, events(feat), listen, clocks)
        ok = code == 0
        S, Q0, line = verdict("D6", *by_date(k[ok], d[ok], (hit - e)[ok], len(clocks)), NEED)
        print(line)
        assert want(float(line.split("p=")[1].split()[0])), line
    line = last_line(score, lambda: synth(np.random.default_rng(1), True), NULL[::3])
    print("score path on synthetic data:", line)
    assert line.startswith("RESULT D6 p=0.00") and line.endswith("abstain=no"), line
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    if mode == "--calibrate":
        checksums(D)
    {"--calibrate": calibrate, "--score": score}[mode](lambda: features(D))


if __name__ == "__main__":
    main(*sys.argv[1:3])
