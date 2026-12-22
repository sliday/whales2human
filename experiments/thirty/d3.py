"""D3 · End of foraging: does a listener stop foraging within 2 min after its partner falls silent at
depth? Frozen plan: thirty/plans.md (D3); shared rules: ../thirty-plan.md. The per-date score, null,
plant and reports come from d1.py.

  OMP_NUM_THREADS=1 python -I experiments/thirty/d3.py <D> --selftest | --calibrate | --score

--calibrate evaluates the 2,162 wrong clocks of common.WRONG only; the true clock is never touched.
--score evaluates the true clock once, against the same wrong clocks.

Choices made before scoring
- Clocks: common.PAIRS on the click-file clock for the plan's ten pairs (no sensors). A partner
  time x is x + m + s on the listener's clock, m = +off when the listener is the pair's first tag.
- Bouts on each tag's whole usual-click list (common.clicks, next_click.usual): maximal runs with
  gaps under 480 s; the start is observed unless it is the list's first bout, the end unless it
  is the last. Depths are the listed depths of the usual clicks; medians as written.
- 078c: bouts containing 16,346.25 s are dropped. With 078a or 078b only 078c bouts that end at or
  before 16,316.25 s are used (as partner, as listener and in its baseline); with 078d only bouts
  that start at or after 16,376.25 s. 'Whole segment' for the baseline is thus the 078c bouts on
  the pair's side of the skip; for every other tag it is the whole list.
- Partner event: the observed end of a partner foraging bout (>= 600 s, median depth >= 200 m;
  its start need not be observed), last-click depth >= 100 m, no partner doubtful time within 60 s.
- Doubtful times per tag: the union over the tag's D3 pairs of usual clicks in shared runs at the
  true offset (first tag next_click.shared(x, y + off), second next_click.shared(y, x - off)) on
  the pair's lists (078c cut to its side), plus 30 s around common.SKIPS: 'a doubtful time within
  60 s' is a shared click within 60 s or a skip within 90 s.
- Listener rules in the plan's order; clicks in [T-20, T] and [T-80, T-60] are usual clicks. The
  baseline leaves out the current bout exactly.
- Required subset: partner bouts with an observed start; |start(B_L) - (start_P + m + s)| >= 180 s;
  pooled mean x at the true clock.
- Plant: end(B) = T + U(15, 120) is always a hit, so the plant turns a miss into a hit (d1.power).
- Linked units {119+091}, {078+090}, 061, 140, 215; LODO, per-date p, direction, bootstrap as d1.py.
- No-vote checks after the score as listed: without 140 and 215; silences 300 s and 900 s (bouts,
  observed ends and the outcome all change with it); windows (10, 70] and (10, 250].
Deviations from the plan
- None.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d1  # noqa: E402
from d1 import PER_DATE, PRE, WRONG, c, fmt, p_of, rule_counts, score, table  # noqa: E402

POST = c.SKIP_078C + 30
D3_PAIRS = {p: c.PAIRS[p] for p in [("sw14_119a", "sw14_119b"), ("sw15_061b", "sw15_061c"), ("sw15_078a", "sw15_078b"),
                                     ("sw15_078a", "sw15_078c"), ("sw15_078b", "sw15_078c"), ("sw15_078c", "sw15_078d"),
                                     ("sw15_090a", "sw15_090b"), ("sw15_091a", "sw15_091b"), ("sw18_140a", "sw18_140b"),
                                     ("sw21_215a", "sw21_215b")]}
RULES = ("not in a foraging bout with observed start and end (078c: on the pair's side of the skip)",
         "bout under 300 s old", "bout ends within 10 s", "under 3 clicks in [T-20, T] or shallower than 200 m",
         "under 3 clicks in [T-80, T-60] or climbing more than 30 m", "doubtful time within 60 s of T or of the bout end",
         "baseline from under 3 other bouts")
PARTNER = ("last click shallower than 100 m", "doubtful time within 60 s of the end")


def part(pair, tag):
    """The stretch of 078c a pair may use."""
    return ("post" if "sw15_078d" in pair else "pre") if tag == "sw15_078c" else None


def cut(t, z, where):
    keep = t <= PRE if where == "pre" else t >= POST if where == "post" else np.ones(len(t), bool)
    return t[keep], z[keep]


def bouts(t, z, where=None, silence=480):
    """Usual clicks with depths and their bouts (gaps under `silence`): start, end, foraging and observed flags."""
    u = c.nc.usual(t)
    zu = z[np.searchsorted(t, u)]
    gap = np.flatnonzero(np.diff(u) >= silence)
    first, last = np.r_[0, gap + 1], np.r_[gap, len(u) - 1]
    start, end = u[first], u[last]
    med = np.array([np.median(zu[i:j + 1]) for i, j in zip(first, last)])
    i = np.arange(len(first))
    use = end <= PRE if where == "pre" else start >= POST if where == "post" else np.ones(len(first), bool)
    forage = (end - start >= 600) & (med >= 200) & use
    return dict(u=u, z=zu, start=start, end=end, forage=forage, seen_s=i > 0, seen_e=i < len(first) - 1, lastz=zu[last],
                full=forage & (i > 0) & (i < len(first) - 1))


def doubtful(C, pairs):
    bad = {}
    for (a, b), off in pairs.items():
        x, y = (c.nc.usual(cut(*C[k], part((a, b), k))[0]) for k in (a, b))
        bad.setdefault(a, []).append(x[c.nc.shared(x, y + off)])
        bad.setdefault(b, []).append(y[c.nc.shared(y, x - off)])
    return {k: np.unique(np.concatenate(v)) for k, v in bad.items()}


def near(tag, bad, t):
    return (np.searchsorted(bad, t - 60, "left") < np.searchsorted(bad, t + 60, "right")) | c.near_skip(tag, t, 90)


def ends(B, tag, bad):
    """Partner events: observed ends of foraging bouts with the partner rules, their starts (nan if unobserved),
    and the number dropped by each partner rule."""
    j = np.flatnonzero(B["forage"] & B["seen_e"])
    code = np.zeros(len(j), int)
    code[B["lastz"][j] < 100] = 1
    code[(code == 0) & near(tag, bad, B["end"][j])] = 2
    k = j[code == 0]
    return B["end"][k], np.where(B["seen_s"][k], B["start"][k], np.nan), [int(np.sum(code == r)) for r in (1, 2)]


def listen(T, B, tag, bad, hi=130, lo=10):
    """Listener times T -> code (0 eligible, else 1 + first failed rule), hit, x = hit - e, start and end of the bout."""
    start, end, full, u, z = (B[k] for k in ("start", "end", "full", "u", "z"))
    j = np.maximum(np.searchsorted(start, T, "right") - 1, 0)
    a, Lc = T - start[j], end[j] - start[j]
    stay = Lc > a + lo
    hit = stay & (Lc <= a + hi)
    code = np.zeros(len(T), int)
    for r, ok in enumerate([(T >= start[j]) & (T <= end[j]) & full[j], a >= 300, stay], 1):
        code[(code == 0) & ~ok] = r
    idx = np.flatnonzero(code == 0)
    q = [np.searchsorted(u, T[idx] + s, side) for s, side in ((-20, "left"), (0, "right"), (-80, "left"), (-60, "right"))]
    for i, a0, a1, b0, b1 in zip(idx, *q):
        if a1 - a0 < 3 or (m := np.median(z[a0:a1])) < 200:
            code[i] = 4
        elif b1 - b0 < 3 or m - np.median(z[b0:b1]) < -30:
            code[i] = 5
    Ls = np.sort(end[full] - start[full])
    above = np.searchsorted(Ls, a + lo, "right")
    num = np.searchsorted(Ls, a + hi, "right") - above - hit
    den = len(Ls) - above - stay
    for r, ok in enumerate([~near(tag, bad, T) & ~near(tag, bad, end[j]), den >= 3], 6):
        code[(code == 0) & ~ok] = r
    with np.errstate(invalid="ignore", divide="ignore"):
        return code, hit, hit - num / den, start[j], end[j]


def evaluate(C, bad, pairs, clocks, names, hi=130, silence=480):
    """Flat arrays over (direction, partner end, clock): k, d, code, hit, x, far (bouts began >= 180 s apart),
    T, start and end of the listener bout, direction index."""
    out, memo = [], {}
    dirs = [(a[:8], L, P, (a, b)) for a, b in pairs for L, P in ((a, b), (b, a))]
    for di, (date, L, P, pair) in enumerate(dirs):
        for key in (L, part(pair, L)), (P, part(pair, P)):
            if key not in memo:
                memo[key] = bouts(*C[key[0]], key[1], silence)
        BL, BP = memo[L, part(pair, L)], memo[P, part(pair, P)]
        E, S0, _ = ends(BP, P, bad[P])
        m = pairs[L, P] if (L, P) in pairs else -pairs[P, L]
        k = np.tile(np.arange(len(clocks)), len(E))
        T = ((E + m)[:, None] + clocks).ravel()
        code, hit, x, sL, eL = listen(T, BL, L, bad[L], hi)
        with np.errstate(invalid="ignore"):
            far = np.abs(sL - ((S0 + m)[:, None] + clocks).ravel()) >= 180
        out.append((k, np.full(k.size, names.index(date)), code, hit, x, far, T, sL, eL, np.full(k.size, di)))
    return dirs, [np.concatenate(v) for v in zip(*out)]


def side_table(C, bad, pairs):
    """Single-tag counts: partner ends kept and dropped per direction, listener bouts with observed start and end."""
    for a, b in pairs:
        for L, P in (a, b), (b, a):
            BL, BP = bouts(*C[L], part((a, b), L)), bouts(*C[P], part((a, b), P))
            E, S0, drop = ends(BP, P, bad[P])
            print(f"  {P}->{L}: partner foraging-bout ends kept {len(E)} (with observed start {np.isfinite(S0).sum()}), dropped "
                  f"{dict(zip(PARTNER, drop))}; listener complete foraging bouts {BL['full'].sum()}")


def calibrate(C, bad, pairs, names):
    print("D3 calibration: the 2,162 wrong clocks only (common.WRONG), nothing at the true clock.")
    side_table(C, bad, pairs)
    _, (k, d, code, hit, x, far, *_) = evaluate(C, bad, pairs, WRONG, names)
    ok = code == 0
    print("mean events per wrong clock dropped by rule: "
          + "; ".join(f"{r}: {np.sum(code == i + 1) / len(WRONG):.1f}" for i, r in enumerate(RULES)))
    d1.null_report(names, k[ok], d[ok], x[ok], 4, 20)
    s = ok & far
    sub = np.bincount(k[s], x[s], len(WRONG)) / np.maximum(np.bincount(k[s], minlength=len(WRONG)), 1)
    print(f"required subset (bouts began >= 180 s apart) at wrong clocks: mean x {sub.mean():+.4f}, sd {sub.std():.4f}, "
          f"median events {np.median(np.bincount(k[s], minlength=len(WRONG))):.0f}")
    print("planted stop (miss -> hit with probability f; power at p <= .05 / .0017):")
    got = d1.power(k[ok], d[ok], hit[ok], x[ok], names, 4, 20)
    a = got[2, 0]
    print(f"declared plant f = 0.5: power at .05 = {a:.2f} -> "
          + ("retirement possible if p > .05" if a >= .8 else "uninformative if p > .05" if a < .5 else "'not shown' if p > .05"))


def score_run(C, bad, pairs, names, wrong=WRONG):
    clocks = np.r_[0., wrong]
    nk = len(clocks)
    side_table(C, bad, pairs)
    dirs, (k, d, code, hit, x, far, T, sL, eL, di) = evaluate(C, bad, pairs, clocks, names)
    t0, ok = k == 0, code == 0
    miss = np.zeros(len(T), bool)
    for i, (_, L, _, pair) in enumerate(dirs):
        m = t0 & (di == i) & (code == 1)
        B = bouts(*C[L], part(pair, L))
        j = np.maximum(np.searchsorted(B["start"], T[m], "right") - 1, 0)
        miss[m] = (T[m] >= B["start"][j]) & (T[m] <= B["end"][j]) & B["forage"][j] & ~B["seen_e"][j]
    print(f"D3 score. Partner ends x listeners at the true clock: {t0.sum()}; eligible {np.sum(t0 & ok)}; "
          f"missing follow-up (in a foraging bout whose end is not observed) {miss.sum()}; dropped by rule: "
          + rule_counts(code, RULES, t0))
    print("every eligible event at the true clock: date, partner -> listener, T, bout age, end - T, hit, e, x, bouts began >= 180 s apart")
    for i in np.flatnonzero(t0 & ok):
        date, L, P, _ = dirs[di[i]]
        print(f"  {date} {P}->{L} T {T[i]:9.1f} a {T[i] - sL[i]:6.0f} end-T {eL[i] - T[i]:6.0f} hit {int(hit[i])} "
              f"e {hit[i] - x[i]:.3f} x {x[i]:+.3f} far {bool(far[i])}")
    M, n = table(k[ok], d[ok], x[ok], nk, len(names))
    print(f"eligible events on dates with under 3 (abstained): {int(n[0, n[0] < PER_DATE].sum())}")
    result = d1.verdict("D3", names, k[ok], d[ok], x[ok], nk, 4, 20)
    s = t0 & ok & far
    print(f"required subset, bouts began >= 180 s apart (mean x > 0 required): {x[s].mean() if s.any() else np.nan:+.4f} over {s.sum()} events")
    print("No vote:")
    S2 = score(M, n, 4, np.array([x_ not in ("sw18_140", "sw21_215") for x_ in names]))
    print(f"  without 20 May 2018 and 3 Aug 2021: S {S2[0]:+.4f}, p {fmt(p_of(S2[1:], S2[0]))}")
    for hi, sil in (130, 300), (130, 900), (70, 480), (250, 480):
        _, (k2, d2, code2, _, x2, *_) = evaluate(C, bad, pairs, clocks, names, hi, sil)
        M2, n2 = table(k2[code2 == 0], d2[code2 == 0], x2[code2 == 0], nk, len(names))
        S2 = score(M2, n2, 4)
        print(f"  window (10, {hi}], silence {sil} s: S {S2[0]:+.4f}, p {fmt(p_of(S2[1:], S2[0]))}")
    print(result)
    return result


# ---------------- self-test ----------------

def train(rng, s, e, depth=500.):
    """Usual clicks about 0.8 s apart from s to e (both exact) at about `depth` m."""
    mid = np.arange(s + .8, e - .2, .8)
    t = np.r_[s, mid + rng.uniform(-.1, .1, len(mid)), e]
    return t, depth + rng.normal(0, 3, len(t))


def synth(rng, follow, dates=5, span=60000., off=1000.):
    """Dates with tags a and b (b's clock + off = a's clock). With `follow`, a's foraging bout ends 20-110 s
    after each of b's, otherwise a dives on its own cycle."""
    C, pairs = {}, {}
    for i in range(dates):
        A, B = f"syn_{i:04d}a", f"syn_{i:04d}b"
        a, b, s, prev = [], [], 500., -1e4
        while s < span:
            dur = rng.uniform(1500, 2500)
            b.append(train(rng, s, s + dur))
            if follow:
                e = s + dur + rng.uniform(20, 110)
                a.append(train(rng, max(prev + 600, e - rng.uniform(900, 1400)), e))
                prev = e
            s += dur + rng.uniform(600, 1000)
        s = 300.
        while not follow and s < span:
            dur = rng.uniform(900, 2400)
            a.append(train(rng, s, s + dur))
            s += dur + rng.uniform(600, 1000)
        C[A] = tuple(np.concatenate(v) for v in zip(*a))
        tb, zb = (np.concatenate(v) for v in zip(*b))
        C[B] = tb - off, zb
        pairs[A, B] = off
    return C, pairs


def selftest():
    rng = np.random.default_rng(1)
    spans = [(0, 100), (1000, 2000), (2600, 3800), (4400, 5800), (6400, 8000), (8600, 8700)]
    B = bouts(*(np.concatenate(v) for v in zip(*[train(rng, s, e) for s, e in spans])))
    assert B["full"].sum() == 4 and not B["seen_s"][0] and not B["seen_e"][-1]
    # a = 950 in the 1000-s bout: hit; e over the other complete bouts (1200, 1400, 1600 s) with window 300 = 1/3
    code, hit, x, *_ = listen(np.array([1950., 1200.]), B, "x", np.array([]), hi=300)
    assert np.array_equal(code, [0, 2]) and hit[0] and abs(x[0] - (1 - 1 / 3)) < 1e-9, (code, hit, x)
    assert listen(np.array([1950.]), B, "x", np.array([2055.]))[0][0] == 6       # doubtful time within 60 s of the end
    E, S0, drop = ends(B, "x", np.array([]))
    assert np.array_equal(E, B["end"][1:5]) and np.isfinite(S0).all() and drop == [0, 0]
    t = np.r_[np.arange(15500, 16400, 100.), 16330.]                           # one 830-s bout ending after 16,316.25 s
    assert bouts(t, np.full(len(t), 500.))["forage"].sum() == 1 and bouts(t, np.full(len(t), 500.), "pre")["forage"].sum() == 0
    clocks = np.r_[0., WRONG[::5]]                                              # both signs (WRONG alternates them)
    for follow, want in (True, lambda p: p <= .005), (False, lambda p: p > .05):
        C, pairs = synth(np.random.default_rng(2 + follow), follow)
        names = sorted({a[:8] for a, _ in pairs})
        bad = {k: np.array([]) for k in C}
        _, (k, d, code, hit, x, *_) = evaluate(C, bad, pairs, clocks, names)
        ok = code == 0
        result = d1.verdict("D3", names, k[ok], d[ok], x[ok], len(clocks), 4, 20)
        print(result)
        assert want(float(result.split("p=")[1].split()[0])), result
    result = score_run(C, bad, pairs, names, WRONG[::9])                     # the --score path, on synthetic data
    assert result.startswith("RESULT D3 p=") and float(result.split("p=")[1].split()[0]) > .05, result
    print("selftest ok")


def main(D, mode):
    if mode == "--selftest":
        return selftest()
    C = c.clicks(D, {t for p in D3_PAIRS for t in p})
    names = sorted({a[:8] for a, _ in D3_PAIRS})
    bad = doubtful(C, D3_PAIRS)
    {"--calibrate": calibrate, "--score": score_run}[mode](C, bad, D3_PAIRS, names)


if __name__ == "__main__":
    main(*sys.argv[1:3])
