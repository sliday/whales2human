"""E4: do shared clicks confirm the Norway deployment clocks used by earlier tests?

Frozen plan: experiments/thirty/plans.md, section E4, and the shared rules in experiments/thirty-plan.md.
Reads S429C click times (common.clicks). Matching, decoys and the clock rule are E2's (e2.py).

  python -I e4.py D --selftest      synthetic data with a known answer (asserts)
  python -I e4.py D --calibrate     decoys only: run vectors, decoy null, E2 plants, Delta_min plants
  python -I e4.py D --score         the real score, once, after code and calibration are pushed

--calibrate and --score need E2's 999 decoy pairs cached (e2.py D --decoys 0:150 ... 900:999).
--calibrate never matches a Norway pair. --score prints one e2.line() per pair; e6.py reads those lines.

Choices made before scoring
- Published offsets (seconds to add to the second tag's click time to get the first's), copied from
  pursuit_origins.CLOCKS as (attach_b + shift_b) - (attach_a + shift_a): 199a/b 5,848; 199a/c 13,885;
  199b/c 8,037; 182a/b 1,283; 186a/b 21,907. The selftest re-derives them from the attachment times.
- Run vectors, matches, C1, offset_hat, C2, the decoy draws, p and the clock rule (C1 >= 20, above every
  decoy C1, C1 >= 3 x C2) are E2's own functions (e2.judge), so E4 uses E2's 999 decoys as the plan says.
  e2.judge also gives the one-whale share; it is printed for e6.py and has no vote here.
- Delta = offset_hat - published. Delta_min = (matched-run offset inside the C1 window nearest to the
  published offset) - published, signed; |Delta_min| decides: <= 3 s CONSISTENT, <= 6 s UNDECIDED,
  above 6 s CONTRADICTED. The date is decided by its pair with a clock and the largest C1.
- Per-date p: the smallest decoy p among the date's pairs. Test p (Holm): the smallest per-date p.
  lodo_max: the largest over dates of the smallest per-date p without that date (NA with one date).
  direction: CONSISTENT dates out of dates with a clock; units = dates with a clock; abstain = no date
  has a clock.
- Shared stretches: matched runs of the C1 window joined as in e2.stretches (gaps under 20 s); per
  stretch the median offset, spread (max - min) and drift (least-squares slope, ms per min, 3+ runs).
- 'Delta equal for all three 2005 pairs': reported as the range of their Delta (no vote); within 3 s
  counts as equal.
- 2005 no-vote check: matched runs with |o - (published + w)| <= 3 s, per pair and summed, at w = 0
  against the 2,162 wrong clocks; p = (1 + #{count_w >= count_0}) / 2163. Only in --score.
- Delta_min plants (the plan's 'known offset' plants, 100 tries): decoy draws whose family is E4's
  (2005-2013 or 2017-2021), first 100 in draw order. 60 s of x's clicks replace y's (as E2's plants),
  cut in six 10-s pieces; piece j sits at the planted clock o plus a delay d0 + drift * j / 5, with
  d0 ~ U(-10, 10) s and drift ~ U(-2, 2) s (default_rng([4, k])); jitter sd 0.5 ms. The planted clock
  plays the published offset. The true class comes from the piece delay nearest 0. Reported: clocks
  declared, the error of Delta_min against that delay, and agreement of the three classes.
- E2 plants: e2.plants() as E2 runs them (30, 60, 120, 300 s; 100 tries each).

Deviations from the plan
- The plan plants '60 s of clicks with a planted delay drift up to 2 s'. A smooth drift of 2 s in 60 s
  stretches every gap by about 3%, 15-30 ms, far beyond the 4-ms run rule, so no run would ever match.
  The drift is therefore made in six 10-s steps: within a piece the gaps are kept, across pieces the
  delay drifts by up to 2 s. A base delay d0 up to 10 s is added so the plants also test the
  UNDECIDED and CONTRADICTED classes.
- The script is e4.py, not e2_shared.py --norway, as the thirty scripts are named by ID.
"""
import contextlib
import io
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import e2  # noqa: E402

ID = "E4"
PUBLISHED = {("sw05_199a", "sw05_199b"): 5848., ("sw05_199a", "sw05_199c"): 13885., ("sw05_199b", "sw05_199c"): 8037.,
             ("sw17_182a", "sw17_182b"): 1283., ("sw17_186a", "sw17_186b"): 21907.}
ATTACH = {"sw05_199a": ("2005-07-18 13:05:47", -7200), "sw05_199b": ("2005-07-18 14:43:15", -7200),   # pursuit_origins
          "sw05_199c": ("2005-07-18 16:57:12", -7200), "sw17_182a": ("2017-07-01 17:00:35", -282),
          "sw17_182b": ("2017-07-01 17:17:16", 0), "sw17_186a": ("2017-07-05 17:03:51", 0),
          "sw17_186b": ("2017-07-05 23:08:53", 5)}
CONSISTENT, UNDECIDED = 3., 6.
TRIES, PIECES, LENGTH = 100, 6, 60.


def published_from_attach():
    t = {k: datetime.fromisoformat(s).timestamp() + d for k, (s, d) in ATTACH.items()}
    return {(a, b): t[b] - t[a] for a, b in PUBLISHED}


def classify(dmin):
    return "CONSISTENT" if abs(dmin) <= CONSISTENT else "UNDECIDED" if abs(dmin) <= UNDECIDED else "CONTRADICTED"


def delta_min(off, window, pub):
    """Signed distance from pub to the nearest matched-run offset inside the C1 window."""
    w = off[(off >= window[0]) & (off <= window[1])]
    return float(w[np.argmin(np.abs(w - pub))] - pub) if len(w) else np.nan


def fmt(v, d=4):
    return f"{v:.{d}f}" if np.isfinite(v) else "NA"


# ---------- calibration ----------

def plant_drift(X, Y, ia, ib, tree, rng, d0, drift):
    """60 s of x's clicks over y's, in six 10-s pieces at clock o + d0 + drift*j/5. Offsets of all runs, o, delays."""
    tx, ty = X["t"], Y["t"]
    s = tx[X["i"][rng.integers(len(X["i"]))]]
    o = s - rng.uniform(ty[0], ty[-1] - LENGTH - 30)
    delay = d0 + drift * np.arange(PIECES) / (PIECES - 1)
    step = LENGTH / PIECES
    new = np.concatenate([tx[(tx >= s + j * step) & (tx < s + (j + 1) * step)] - o - delay[j] for j in range(PIECES)])
    new = np.sort(new + rng.normal(0, .0005, len(new)))
    lo, hi = new[0], new[-1]
    y2 = np.sort(np.r_[ty[(ty < lo) | (ty > hi)], new])
    gone = (ty[Y["i"]] <= hi) & (ty[Y["i"] + e2.RUN] >= lo)        # as e2.plant
    keep = ~gone[ib]
    local = y2[(y2 >= lo - 30) & (y2 <= hi + 30)]
    v, i = e2.runs(local)
    touch = (local[i] <= hi) & (local[i + e2.RUN] >= lo)
    ja, jb = e2.matches(v[touch], X["v"], tree)
    off = np.r_[e2.offsets(X, Y, ia[keep], ib[keep]), tx[X["i"][jb]] - local[i[touch]][ja]]
    return off, o, delay, y2


def delta_plants(D, null, pairs, R):
    """The plan's known-offset plants on E4-family decoys: error of Delta_min and agreement of classes."""
    mine = [k for k, p in enumerate(pairs) if e2.family(p[0]) in ("2005-2013", "2017-2021")][:TRIES]
    print(f"Delta_min plants: {len(mine)} tries on E4-family decoy draws, 60 s in six 10-s pieces, "
          "base delay U(-10, 10) s, drift U(-2, 2) s")
    rows = []
    for k in mine:
        x, y = pairs[k]
        m = np.load(e2.cache(D, x, y))
        rng = np.random.default_rng([4, k])
        d0, drift = rng.uniform(-10, 10), rng.uniform(-2, 2)
        off, o, delay, _ = plant_drift(R[x], R[y], m["ia"], m["ib"], cKDTree(R[x]["v"]), rng, d0, drift)
        c1, hat, c2, win = e2.cluster(off)
        truth = delay[np.argmin(np.abs(delay))]
        rows.append((e2.clock(c1, c2, null), delta_min(off, win, o), truth, hat - o, np.median(delay), c1))
    ok, dm, truth, delta, mid, c1 = (np.array(v) for v in zip(*rows))
    ok = ok.astype(bool)
    err = np.abs(dm) - np.abs(truth)
    print(f"  clocks declared {ok.mean():.0%} (C1 median {np.median(c1):.0f}, min {c1.min():.0f})")
    if ok.any():
        e = err[ok]
        print(f"  |Delta_min| - |nearest planted delay| among declared: median {np.median(e):+.3f} s, "
              f"5% {np.quantile(e, .05):+.3f}, 95% {np.quantile(e, .95):+.3f}, within 0.1 s {np.mean(np.abs(e) <= .1):.0%}, "
              f"within 0.5 s {np.mean(np.abs(e) <= .5):.0%}")
        print(f"  Delta - median planted delay: median |error| {np.median(np.abs(delta - mid)[ok]):.3f} s")
        tc, ec = [classify(v) for v in truth[ok]], [classify(v) for v in dm[ok]]
        for cls in ("CONSISTENT", "UNDECIDED", "CONTRADICTED"):
            got = [e for t, e in zip(tc, ec) if t == cls]
            print(f"  true {cls:12} {len(got):3d}: classed " + ", ".join(f"{g} {got.count(g)}" for g in sorted(set(got))))
        agree = np.mean([t == e for t, e in zip(tc, ec)])
        print(f"  classes agree in {agree:.0%} of declared plants")
    return ok, err


def calibrate(D):
    print(f"{ID} calibration: decoy pairs only; no Norway pair is matched, no published offset is tested")
    stats, pairs, R = e2.decoy_null(D)
    c1, c2, n = stats.T
    R.update(e2.load(D, {x for p in PUBLISHED for x in p} - set(R)))
    print("pairs (date, run vectors, spans, overlap under the published offset):")
    for (a, b), pub in PUBLISHED.items():
        ta, tb = R[a]["t"], R[b]["t"] + pub
        ov = max(0., min(ta[-1], tb[-1]) - max(ta[0], tb[0]))
        print(f"  {a[:8]} {a[5:]}/{b[5:]}: runs {len(R[a]['i'])}/{len(R[b]['i'])}, spans {ta[-1] - ta[0]:.0f}/"
              f"{tb[-1] - tb[0]:.0f} s, overlap {ov:.0f} s")
    print(f"dates: {len({a[:8] for a, _ in PUBLISHED})}, pairs: {len(PUBLISHED)}")
    print(f"decoy null (E2's {len(pairs)} draws, {len(set(pairs))} distinct pairs): C1 median {np.median(c1):.0f}, "
          f"95% {np.quantile(c1, .95):.0f}, 99% {np.quantile(c1, .99):.0f}, max {c1.max():.0f}; "
          f"a pair needs C1 >= {max(e2.MIN_C1, int(c1.max()) + 1)} for p = .001")
    for f in ("2005-2013", "2017-2021"):
        x = c1[[e2.family(p[0]) == f for p in pairs]]
        print(f"  {f} draws {len(x)}: C1 median {np.median(x):.0f}, max {x.max():.0f}")
    e2.plants(D, c1, pairs, R)
    delta_plants(D, c1, pairs, R)


# ---------- score ----------

def stretch_lines(A, B, r):
    off = e2.offsets(A, B, r["ia"], r["ib"])
    ts = A["t"][A["i"][r["ia"]]]
    out = []
    for s, e, k in e2.stretches(A, r["ia"]):
        m = (ts >= s) & (ts <= e)
        o, t = off[m], ts[m]
        slope = np.polyfit(t - t[0], o, 1)[0] * 6e4 if len(o) >= 3 and np.ptp(t) > 0 else np.nan
        out.append(f"{s:.0f}-{e:.0f} s ({k} runs) offset {np.median(o):.3f} spread {np.ptp(o):.3f} drift {fmt(slope, 1)} ms/min")
    return out


def score(D, R=None, null=None, published=PUBLISHED, wrong=c.WRONG):
    if null is None:
        stats, _, R = e2.decoy_null(D)
        null = stats[:, 0]
        R.update(e2.load(D, {x for p in published for x in p} - set(R)))
    print(f"{ID} score: {len(published)} pairs against {len(null)} decoy C1 (max {np.max(null):.0f})")
    rows = []
    for (a, b), pub in published.items():
        r = e2.judge(R, a, b, null)
        off = e2.offsets(R[a], R[b], r["ia"], r["ib"])
        r.update(pub=pub, delta=r["hat"] - pub, dmin=delta_min(off, (off.min(), off.max()), pub) if len(off) else np.nan)
        rows.append(r)
        print("  " + e2.line(r))
        print(f"    published {pub:.0f} s: Delta {fmt(r['delta'], 3)} s, Delta_min {fmt(r['dmin'], 3)} s"
              + (f" -> {classify(r['dmin'])}" if r["clock"] else " (no clock)"))
        for s in stretch_lines(R[a], R[b], r) if r["c1"] else []:
            print("    stretch " + s)
    dates = sorted({r["a"][:8] for r in rows})
    verdict, p_date = {}, {}
    for d in dates:
        mine = [r for r in rows if r["a"][:8] == d]
        p_date[d] = min(r["p"] for r in mine)
        live = [r for r in mine if r["clock"]]
        if live:
            r = max(live, key=lambda r: r["c1"])
            verdict[d] = classify(r["dmin"])
            print(f"  {d}: decided by {r['a'][5:]}/{r['b'][5:]} (C1 {r['c1']}): Delta_min {r['dmin']:+.3f} s -> "
                  f"{verdict[d]}; date p {p_date[d]:.4f}")
        else:
            print(f"  {d}: no pair has a clock -> ABSTAINS; date p {p_date[d]:.4f}")
    five = [r for r in rows if r["a"][:8] == "sw05_199"]
    if five:
        dl = [r["delta"] for r in five if r["clock"]]
        print("  2005 Delta per pair: " + ", ".join(f"{r['a'][5:]}/{r['b'][5:]} {fmt(r['delta'], 3)}" for r in five)
              + (f"; range {np.ptp(dl):.3f} s ({'equal' if np.ptp(dl) <= CONSISTENT else 'not equal'} within 3 s)"
                 if len(dl) > 1 else ""))
        w = np.r_[0., wrong]
        tot = np.zeros(len(w))
        for r in five:
            off = np.sort(e2.scan(R[r["a"]], R[r["b"]])[0])
            cnt = np.searchsorted(off, r["pub"] + w + 3, "right") - np.searchsorted(off, r["pub"] + w - 3, "left")
            tot += cnt
            print(f"  2005 no-vote {r['a'][5:]}/{r['b'][5:]}: {cnt[0]} runs within 3 s of published, wrong clocks "
                  f"median {np.median(cnt[1:]):.0f} max {cnt[1:].max()}, p {c.p_upper(cnt[1:], cnt[0]):.4f}")
        print(f"  2005 no-vote summed: {tot[0]:.0f} runs, wrong clocks max {tot[1:].max():.0f}, p {c.p_upper(tot[1:], tot[0]):.4f}")
    bad = [d for d in dates if verdict.get(d) == "CONTRADICTED"]
    print(f"counts: {len(rows)} pairs, {sum(r['clock'] for r in rows)} with a clock; {len(dates)} dates, "
          f"{len(verdict)} with a clock, {len(dates) - len(verdict)} abstain; CONSISTENT "
          f"{sum(v == 'CONSISTENT' for v in verdict.values())}, UNDECIDED {sum(v == 'UNDECIDED' for v in verdict.values())}, "
          f"CONTRADICTED {len(bad)}")
    lodo = []
    for d in dates:
        rest = [x for x in dates if x != d]
        if rest:
            lodo.append(min(p_date[x] for x in rest))
            print(f"  without {d}: contradicted {sum(x in bad for x in rest)}, smallest date p {lodo[-1]:.4f}")
    print(f"PRIMARY: {len(bad)} contradicted dates of {len(dates)}" + (" -> FAILS" if bad else ""))
    p = min(p_date.values())
    print(f"RESULT {ID} p={p:.4f} lodo_max={fmt(max(lodo)) if lodo else 'NA'} "
          f"direction={sum(v == 'CONSISTENT' for v in verdict.values())}/{len(verdict)} units={len(verdict)} "
          f"abstain={'yes' if not verdict else 'no'}")


# ---------- selftest ----------

def selftest():
    got = published_from_attach()
    assert all(abs(got[p] - v) < 1e-6 for p, v in PUBLISHED.items()), got
    assert classify(3) == "CONSISTENT" and classify(-4) == "UNDECIDED" and classify(6.5) == "CONTRADICTED"
    assert np.isclose(delta_min(np.array([10., 11.5, 12.]), (11., 13.), 10.2), 1.3)
    rng = np.random.default_rng(7)
    a, b, x, y = (e2.train(rng, 0, 7200) for _ in range(4))
    # date 1: b lists 240 s of a's clicks at 1,000 s + 1.2 s travel; published 1,000 -> CONSISTENT
    s0 = a[(a > 3000) & (a < 3240)]
    b = np.sort(np.r_[b[(b < s0[0] - 1001.2) | (b > s0[-1] - 1001.2)], s0 - 1001.2 + rng.normal(0, .0003, len(s0))])
    # date 2: y lists 240 s of x's clicks at 2,000 s; published 1,990 -> CONTRADICTED
    s1 = x[(x > 4000) & (x < 4240)]
    y = np.sort(np.r_[y[(y < s1[0] - 2000) | (y > s1[-1] - 2000)], s1 - 2000 + rng.normal(0, .0003, len(s1))])
    R = {k: dict(t=t, z=np.zeros(len(t)), v=e2.runs(t)[0], i=e2.runs(t)[1])
         for k, t in (("sw05_199a", a), ("sw05_199b", b), ("sw98_002a", x), ("sw98_002b", y))}
    null = np.array([e2.cluster(e2.scan(R["sw05_199a"], R["sw98_002b"])[0])[0]] * 999)
    pub = {("sw05_199a", "sw05_199b"): 1000., ("sw98_002a", "sw98_002b"): 1990.}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score(None, R, null, pub, wrong=[-600., 600.])
    text = out.getvalue()
    assert re.search(r"sw05_199: decided by .* Delta_min \+1\.\d+ s -> CONSISTENT", text), text
    assert re.search(r"2005 no-vote 199a/199b: \d+ runs within 3 s of published, wrong clocks median 0 max 0", text), text
    assert re.search(r"sw98_002: decided by .* Delta_min \+(9\.99|10\.00)\d s -> CONTRADICTED", text), text
    last = text.strip().splitlines()[-1]
    assert re.fullmatch(rf"RESULT {ID} p=0\.0010 lodo_max=0\.0010 direction=1/2 units=2 abstain=no", last), last
    print("  synthetic score:", last)
    # drift plants: the shortcut equals a full rematch and recovers the nearest piece delay
    X, Y = R["sw98_002a"], R["sw05_199a"]
    ia, ib = e2.matches(X["v"], Y["v"])
    tree = cKDTree(X["v"])
    for k in range(6):
        g = np.random.default_rng([9, k])
        off, o, delay, y2 = plant_drift(X, Y, ia, ib, tree, g, g.uniform(-10, 10), g.uniform(-2, 2))
        v2, i2 = e2.runs(y2)
        assert np.allclose(np.sort(off), np.sort(e2.scan(X, dict(t=y2, v=v2, i=i2))[0])), k
        c1, hat, c2, win = e2.cluster(off)
        assert c1 >= 5 and np.abs(delay - delta_min(off, win, o)).min() < .05, (k, delay, delta_min(off, win, o))


if __name__ == "__main__":
    D, mode = sys.argv[1], sys.argv[2]
    if mode == "--selftest":
        selftest()
        print(f"{ID} selftest ok")
    elif mode == "--calibrate":
        calibrate(D)
    elif mode == "--score":
        score(D)
    else:
        raise SystemExit(__doc__)
