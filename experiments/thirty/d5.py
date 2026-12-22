"""D5 · Reversal following at depth: does a listener reverse its vertical direction within 30 s after
its partner does? Frozen plan: thirty/plans.md (D5, with D1's pairs, clock map, valid data and
078c rule); shared rules: ../thirty-plan.md. D1 helpers come from d4.py.

  OMP_NUM_THREADS=1 python -I experiments/thirty/d5.py <D> --selftest | --calibrate | --score

--calibrate touches the 2,162 wrong clocks only, never the true clock. --score runs the true clock once.

Choices made before scoring
- Pairs, clock map, valid data (cut 30 s before a listed release), the 078c rule (078c times used
  at or below 16,316.25 s), the 091a gap ([6,402, 6,462] s left out), pretend clocks, plant seeds,
  leave-one-date-out, per-date p, direction (against the date's wrong-clock median), linked
  units and bootstrap exactly as in d4.py.
- 1-Hz depth P[k] = mean of the ten 10-Hz samples in [k, k+1) of the valid record; a
  confirmation at second k has time k. The zigzag runs over each tag's whole valid record; the
  first confirmation of a record counts like any other.
- Partner events: confirmations with partner P >= 300 m, at a valid, clocked partner time.
- Listener at T: P_L[floor T] >= 300 m; no confirmation (any depth) with T-30 <= k <= T; at least
  150 seconds k with T-330 <= k < T-30 and P_L[k] >= 300 m; [T-330, T+30] in the valid, clocked
  record. Baseline: confirmations at >= 300 m with T-330 <= k < T-30, over those seconds;
  e = 1 - exp(-28 r). Hit: any confirmation (any depth) with T+2 < k <= T+30.
- S(s) undefined with fewer than 4 dates of at least 20 events.
- Lag profile (no vote): x in 10-s bins (T+b, T+b+10], b = -60..50, e = 1 - exp(-10 r), over
  the eligible events (bins touching [T-30, T] are 0 by the eligibility rule).
- No vote after the score: h = 20 m (zigzag recomputed); depth 200 m (replaces 300 m in partner
  events, listener depth, deep seconds and baseline); windows (2, 15] and (2, 60] (e with 13 s
  and 58 s, the follow-up must then reach T+60); same-type reversals only (hits and the baseline
  count only listener confirmations of the partner's type; the [T-30, T] rule still uses all);
  linked units.
- No click list is used, so the shared-click rule does not apply.
Deviations from the plan
- None.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d4 import (DIRS, NAMES, NULL, PAIRS, TAGS, by_date, checksums, clocked, descriptive, dropped, last_line,  # noqa: E402
                load, n_in, null_report, power, run, S_of, synthetic_clock, variant, verdict)

NEED = (20, 4, 150)
LEVELS = (0, .05, .10, .20)
RULES = ("[T-330, T] outside the listener's valid, clocked record", "missing follow-up: (T, T+30] not valid",
         "listener shallower than 300 m at T", "listener confirmation in [T-30, T]",
         "under 150 s at 300 m or deeper in [T-330, T-30)")


def zigzag(P, h=10):
    """Causal zigzag (D5): confirmation seconds and types (+1 upturn, -1 downturn)."""
    hi = lo = P[0]
    state, ks, ty = 0, [], []
    for k, v in enumerate(P):
        hi, lo = max(hi, v), min(lo, v)
        if state != 1 and hi - v >= h:
            state = 1
        elif state != -1 and v - lo >= h:
            state = -1
        else:
            continue
        ks.append(k)
        ty.append(state)
        hi = lo = v
    return np.array(ks, float), np.array(ty, int)


def tag_features(tag, P, h=10, depth=300):
    k, ty = zigzag(P, h)
    deep = P[k.astype(int)] >= depth
    return dict(tag=tag, end=len(P) - 1., P=P, conf=k, type=ty, deep=k[deep], deeptype=ty[deep], depth=depth,
                cd=np.r_[0, np.cumsum(P >= depth)])


def features(D, h=10, depth=300):
    out = {}
    for tag in TAGS:
        p = load(D, tag)["p"]
        out[tag] = tag_features(tag, p[:len(p) // 10 * 10].reshape(-1, 10).mean(1), h, depth)
    return out


def events(feat):
    """Partner events: confirmations at P >= depth, at a valid, clocked time. Returns times and types."""
    ok = {t: clocked(t, x["deep"], x["deep"], x["end"]) for t, x in feat.items()}
    return {t: x["deep"][ok[t]] for t, x in feat.items()}, {t: x["deeptype"][ok[t]] for t, x in feat.items()}


def listen(x, T, kind=None, near=(2, 30)):
    """D5 rules at listener times T: code, hit, e, rate. With `kind`, hits and baseline count that type only."""
    P, cd = x["P"], x["cd"]
    i = np.clip(np.floor(T).astype(int), 0, len(P) - 1)
    a, b = (np.clip(np.ceil(T - w).astype(int), 0, len(cd) - 1) for w in (330, 30))
    secs = (cd[b] - cd[a]).astype(float)
    code = np.zeros(len(T), int)
    for r, ok in enumerate([clocked(x["tag"], T - 330, T, x["end"]), clocked(x["tag"], T - 330, T + max(30, near[1]), x["end"]),
                            P[i] >= x["depth"], n_in(x["conf"], T - 30, T, "both") == 0, secs >= 150], 1):
        code[(code == 0) & ~ok] = r
    if kind is None:
        hit, base = n_in(x["conf"], T + near[0], T + near[1]) > 0, n_in(x["deep"], T - 330, T - 30, "left")
    else:
        hit, base = np.zeros(len(T), bool), np.zeros(len(T))
        for s in (1, -1):
            m = kind == s
            hit[m] = n_in(x["conf"][x["type"] == s], T[m] + near[0], T[m] + near[1]) > 0
            base[m] = n_in(x["deep"][x["deeptype"] == s], T[m] - 330, T[m] - 30, "left")
    with np.errstate(invalid="ignore", divide="ignore"):
        rate = base / secs
    return code, hit, 1 - np.exp(-(near[1] - near[0]) * rate), rate


def calibrate(make):
    print("D5 calibration: the 2,162 wrong clocks only, nothing at the true clock.")
    feat = make()
    ev, _ = events(feat)
    print("per tag: zigzag confirmations (h = 10 m) at 300 m or deeper over the valid record / of them usable "
          "as partner events (078c rule, 091a gap); hours at 300 m or deeper")
    print("  " + ", ".join(f"{t[5:]} {len(x['deep'])}/{len(ev[t])} {x['cd'][-1] / 3600:.1f} h" for t, x in feat.items()))
    k, d, g, T, code, hit, e, rate = run(feat, ev, listen, NULL)
    ok = code == 0
    print("mean events per wrong clock dropped by rule: " + dropped(k, code, RULES, len(NULL)))
    print("eligible events per direction, median over wrong clocks: " + ", ".join(
        f"{P[5:]}->{L[5:]} {np.median(np.bincount(k[ok & (g == i)], minlength=len(NULL))):.0f}"
        for i, (_, L, P) in enumerate(DIRS)))
    D, n = by_date(k[ok], d[ok], (hit - e)[ok], len(NULL))
    S = null_report(D, n, NEED)
    print("planted hits (hit = 1 with probability f per eligible event; f = 0 is the false-alarm share):")
    got = power(k[ok], d[ok], hit[ok], e[ok], NEED, LEVELS, S)
    print(f"declared plant f = .10: power at .05 {got[2]:.1%} -> retirement possible (>= 80%): "
          f"{'yes' if got[2] >= .8 else 'no'}; informative (>= 50%): {'yes' if got[2] >= .5 else 'no'}")


def score(make, null=NULL):
    feat = make()
    clocks = np.r_[0., null]
    nk = len(clocks)
    ev, kinds = events(feat)
    k, d, g, T, code, hit, e, rate = run(feat, ev, listen, clocks)
    ok, t0 = code == 0, k == 0
    print(f"D5 score. Partner reversals x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; dropped: "
          + dropped(k, code, RULES, nk, 0))
    print("partner reversals at depth outside the valid, clocked record (dropped at every clock): "
          + ", ".join(f"{t[5:]} {len(x['deep']) - len(ev[t])}" for t, x in feat.items()))
    D, n = by_date(k[ok], d[ok], (hit - e)[ok], nk)
    for i, x in enumerate(NAMES):
        s = t0 & ok & (d == i)
        print(f"  {x}: share hit {hit[s].mean() if s.any() else np.nan:.3f}, mean e {e[s].mean() if s.any() else np.nan:.3f}")
    S, Q0, line = verdict("D5", D, n, NEED)
    print(f"events on dates that do not qualify (abstained): {n[0, ~Q0].sum()}")
    descriptive(D, n, S, Q0, NEED)
    print("lag profile of x by 10-s bin (true clock / mean of wrong clocks):")
    for b in range(-60, 60, 10):
        x = np.zeros(len(T))
        for i, (_, L, _) in enumerate(DIRS):
            s = ok & (g == i)
            x[s] = (n_in(feat[L]["conf"], T[s] + b, T[s] + b + 10) > 0) - (1 - np.exp(-10 * rate[s]))
        Sb = S_of(*by_date(k[ok], d[ok], x[ok], nk), NEED[0], NEED[1])
        print(f"  ({b:+d}, {b + 10:+d}]: {Sb[0]:+.4f} / {np.nanmean(Sb[1:]):+.4f}")
    print("No vote:")
    for label, fx in (("h = 20 m", make(h=20)), ("depth 200 m", make(depth=200))):
        k2, d2, _, _, code2, hit2, e2, _ = run(fx, events(fx)[0], listen, clocks)
        variant(label, *by_date(k2[code2 == 0], d2[code2 == 0], (hit2 - e2)[code2 == 0], nk), NEED)
    for w in (2, 15), (2, 60):
        k2, d2, _, _, code2, hit2, e2, _ = run(feat, ev, listen, clocks, near=w)
        variant(f"window {w}", *by_date(k2[code2 == 0], d2[code2 == 0], (hit2 - e2)[code2 == 0], nk), NEED)
    k2, d2, _, _, code2, hit2, e2, _ = run(feat, ev, listen, clocks, kinds)
    variant("same-type reversals only", *by_date(k2[code2 == 0], d2[code2 == 0], (hit2 - e2)[code2 == 0], nk), NEED)
    print(line)


def synth(rng, follow, span=20000., rate=1 / 150):
    """Every tag at 500 m all the time with Poisson confirmations on a shared timeline; with `follow`,
    each partner confirmation draws a listener confirmation 4-25 s later with probability 0.5."""
    own = {}
    for t in TAGS:
        x = np.sort(rng.uniform(0, span, rng.poisson(span * rate)))
        own[t] = x[np.diff(x, prepend=-99) > 20]
    timeline = {t: v.copy() for t, v in own.items()}
    if follow:
        for a, b in PAIRS:
            hit = own[a][rng.random(len(own[a])) < .5]
            timeline[b] = np.sort(np.r_[timeline[b], hit + rng.uniform(4, 25, len(hit))])
    feat = {}
    for t in TAGS:
        x = np.floor(np.sort(synthetic_clock(t, timeline[t])))
        x = np.unique(x[(x > 0) & (x < span - 1)])
        f = tag_features(t, np.full(int(span), 500.))
        f.update(conf=x, type=np.where(np.arange(len(x)) % 2, 1, -1), deep=x, deeptype=np.where(np.arange(len(x)) % 2, 1, -1))
        feat[t] = f
    return feat


def selftest():
    # zigzag: down to 400, up 10 m (upturn at the first sample 10 m above the bottom), down 10 m (downturn)
    P = np.r_[np.linspace(0, 400, 41), 395, 390, 385, 395, 400]
    k, ty = zigzag(P)
    assert list(ty) == [-1, 1, -1] and list(k) == [1, 42, 44], (k, ty)
    clocks = np.r_[0., NULL[::6]]
    for follow, seed, want in (True, 5, lambda p: p <= .01), (False, 0, lambda p: p > .05):
        feat = synth(np.random.default_rng(seed), follow)
        k, d, g, T, code, hit, e, rate = run(feat, events(feat)[0], listen, clocks)
        ok = code == 0
        S, Q0, line = verdict("D5", *by_date(k[ok], d[ok], (hit - e)[ok], len(clocks)), NEED)
        print(line)
        assert want(float(line.split("p=")[1].split()[0])), line
    line = last_line(score, lambda **kw: synth(np.random.default_rng(5), True), NULL[::3])
    print("score path on synthetic data:", line)
    assert line.startswith("RESULT D5 p=0.00") and line.endswith("abstain=no"), line
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    if mode == "--calibrate":
        checksums(D)
    {"--calibrate": calibrate, "--score": score}[mode](lambda **kw: features(D, **kw))


if __name__ == "__main__":
    main(*sys.argv[1:3])
