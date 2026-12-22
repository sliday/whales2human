"""E2: shared clicks on same-date tag pairs that have no clock yet.

Frozen plan: experiments/thirty/plans.md, section E2, and the shared rules in experiments/thirty-plan.md.
Reads S429C click times and listed depths (common.clicks); S19A codas and TagOnTime only for no-vote secondaries.

  python -I e2.py D --selftest      synthetic data with a known answer (asserts)
  python -I e2.py D --decoys 0:150  match the cross-date decoy pairs of draws 0-149, cached in D/CUE/thirty_e2
  python -I e2.py D --calibrate     decoys only: run-vector counts, decoy null, planted shared stretches
  python -I e2.py D --score         the real score, once, after code and calibration are pushed

Run --decoys in chunks (0:150, 150:300, ... 900:999) until every draw is cached, then --calibrate.
E4 reuses the decoys through decoy_null() and the matching through scan() and cluster().

Choices made before scoring
- Run vectors: raw click times, 8 consecutive gaps, every gap in (0.2, 3) s and their sd above 4 ms
  (next_click_after.clocks). A run sits at its first click. Matches: every pair of runs within 4 ms in
  every gap (cKDTree.query_ball_point, p=inf, r=0.004, distance <= r counts).
- C1 counts the offsets in a closed window [o_i, o_i + 4 s] started at an offset; offset_hat is their
  median. C2 is the most offsets in any 4-s window whose centre lies more than 10 s from offset_hat
  (windows started at an offset to the right of offset_hat, ended at one to the left).
- Decoy tags: the tags of the 27 candidate pairs and E4's 7 Norway tags; controls and PAIRS tags are
  not used. Era families by year: 2001-2003; 2005-2013 with pm10 and pm13; 2014-2016; 2017-2021.
  Draw k (default_rng(2)): a candidate pair uniformly, then uniformly one pair of tags from different
  date codes in that pair's family (pairs unordered, alphabetical). A pair drawn twice is matched once.
- One-whale rule as next_click_after.same, on the raw lists at offset_hat: minutes from the later
  list start, a's clicks in [m, m+60), b's in [m-4, m+64), minutes with at least 30 of each; share()
  above .9 in more than half of them.
- Plants: the copied clicks replace y's clicks over the copied span, so both lists hold the same
  clicks there, as in the shared stretches of #429 (inserting them into a clicking list would
  interleave the trains and break every run). The copy starts at the first click of a random run of
  x; its place in y is uniform over y's span; jitter sd 0.5 ms per click. Try k (0-99) uses decoy
  draw k for all four lengths (default_rng([2, k, length])). A plant counts as a declared clock by the
  scoring rule (C1 >= 20, above every decoy C1, C1 >= 3 x C2); the offset error is offset_hat - planted.
- Test-level p: the smallest pair p among candidate pairs that do not abstain and are not one whale.
  Leave one date out: the same without that date code's pairs. Direction: date codes with a two-whale
  clock out of date codes with a two-whale pair that does not abstain. units = such pairs (a one-whale
  pair is reported, not counted, as the plan says).
- Copied rows (i): the i-th clicks of both runs of every matched run in the C1 window, pairs counted
  once; |z_a - z_b| <= 0.05 m in more than half of those with both depths = copied rows.
- TagOnTime (ii): expected offset = TagOn(b) - TagOn(a). Coda clock (iii): 100a/b and 106a/b only.
- Shared stretches (iv): matched runs of the C1 window on a's clock, joined when under 20 s apart.
- A void test (a failed control) prints RESULT with abstain=yes.

Deviations from the plan
- Controls: the plan asks for 'the 11 PAIRS with their own runs'. Only 8 pairs in common.PAIRS have
  their own runs: 078a/b, 078a/c and 078b/c share none and keep the coda clock (next-click-plan.md,
  second run; E3 says the same), and 078a/d, 078b/d are chained. Requiring those three would void the
  test by construction, so the controls are the 8: 119a/b, 061b/c, 078c/d, 090a/b, 091a/b, 140a/b,
  241a/b, 215a/b, each to be found within 0.1 s of its PAIRS value, plus 248a/b as one whale.
- The script is e2.py, not e2_shared.py, as the thirty scripts are named by ID.
"""
import contextlib
import csv
import io
import itertools
import os
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import next_click_after as nca  # noqa: E402

ID = "E2"
CAND = [("pm10_222a", "pm10_222b"), ("pm10_228a", "pm10_228b"), ("pm13_061a", "pm13_061b"),
        ("sw02_238a", "sw02_238b"), ("sw02_239a", "sw02_239b"), ("sw02_240a", "sw02_240c"),
        ("sw02_254a", "sw02_254b"), ("sw02_254a", "sw02_254c"), ("sw02_254b", "sw02_254c"),
        ("sw03_165a", "sw03_165b"), ("sw03_197a", "sw03_197b"), ("sw03_206a", "sw03_206c"),
        ("sw03_249a", "sw03_249b"), ("sw03_249a", "sw03_249c"), ("sw03_249b", "sw03_249c"),
        ("sw03_253a", "sw03_253b"), ("sw03_253a", "sw03_253c"), ("sw03_253b", "sw03_253c"),
        ("sw14_106a", "sw14_106b"), ("sw14_114a", "sw14_114b"), ("sw15_100a", "sw15_100b"),
        ("sw16_134a", "sw16_134b"), ("sw16_134a", "sw16_134ad"), ("sw16_134b", "sw16_134ad"),
        ("sw19_253b", "sw19_253c"), ("sw19_255b", "sw19_255c"), ("sw19_259a", "sw19_259b")]
NORWAY = ("sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b")
NO_RUNS = {("sw15_078a", "sw15_078b"), ("sw15_078a", "sw15_078c"), ("sw15_078b", "sw15_078c"),
           ("sw15_078a", "sw15_078d"), ("sw15_078b", "sw15_078d")}
OWN_RUNS = {p: o for p, o in c.PAIRS.items() if p not in NO_RUNS}
ONE_WHALE = ("sw19_248a", "sw19_248b")
CODA_CLOCK = (("sw14_106a", "sw14_106b"), ("sw15_100a", "sw15_100b"))
RUN, TOL, WIN, SEP, MIN_RUNS, MIN_C1, RATIO, N_DECOYS = 8, .004, 4., 10., 500, 20, 3, 999
LENGTHS, TRIES = (30, 60, 120, 300), 100


def family(tag):
    y = int(tag[2:4])
    return "2001-2003" if y <= 3 else "2005-2013" if y <= 13 else "2014-2016" if y <= 16 else "2017-2021"


def runs(t, run=RUN):
    """Run vectors of `run` gaps, each in (0.2, 3) s, sd above 4 ms, and the index of their first click."""
    if len(t) <= run:
        return np.empty((0, run)), np.empty(0, int)
    v = np.lib.stride_tricks.sliding_window_view(np.diff(t), run)
    i = np.flatnonzero(((v > .2) & (v < 3)).all(1) & (v.std(1) > .004))
    return v[i], i


def load(D, tags):
    """tag -> dict t (raw click times), z (listed depth), v (run vectors), i (first click of each run)."""
    out = {}
    for k, (t, z) in c.clicks(D, set(tags)).items():
        v, i = runs(t)
        out[k] = dict(t=t, z=z, v=v, i=i)
    return out


def matches(va, vb, tree=None):
    """Every pair of runs within 4 ms in every gap: indices into va and into vb."""
    hits = (tree or cKDTree(vb)).query_ball_point(va, r=TOL, p=np.inf)
    n = np.fromiter(map(len, hits), int, len(hits))
    return np.repeat(np.arange(len(va)), n), np.fromiter(itertools.chain.from_iterable(hits), int, n.sum())


def offsets(A, B, ia, ib):
    """o = t_a - t_b (seconds to add to b's clock to get a's, the PAIRS convention)."""
    return A["t"][A["i"][ia]] - B["t"][B["i"][ib]]


def scan(A, B):
    ia, ib = matches(A["v"], B["v"])
    return offsets(A, B, ia, ib), ia, ib


def cluster(off):
    """C1, offset_hat, C2 and the C1 window (see the docstring)."""
    off = np.sort(off)
    if not len(off):
        return 0, np.nan, 0, (np.nan, np.nan)
    k = np.arange(len(off))
    ahead = np.searchsorted(off, off + WIN, "right") - k          # in [o_k, o_k + 4]
    behind = k + 1 - np.searchsorted(off, off - WIN, "left")      # in [o_k - 4, o_k]
    i = ahead.argmax()
    hat = np.median(off[i:i + ahead[i]])
    c2 = max(ahead[off + WIN / 2 - hat > SEP].max(initial=0), behind[hat - (off - WIN / 2) > SEP].max(initial=0))
    return int(ahead[i]), float(hat), int(c2), (off[i], off[i] + WIN)


def p_decoy(c1, null):
    return (1 + np.sum(np.asarray(null) >= c1)) / (1 + len(null))


def clock(c1, c2, null):
    return c1 >= MIN_C1 and c1 > np.max(null) and c1 >= RATIO * c2


# ---------- decoys ----------

def draws():
    """999 cross-date decoy pairs, stratified by the era family of a random candidate pair."""
    tags = sorted({x for p in CAND for x in p} | set(NORWAY))
    pools = {}
    for x, y in itertools.combinations(tags, 2):
        if x[:8] != y[:8] and family(x) == family(y):
            pools.setdefault(family(x), []).append((x, y))
    rng = np.random.default_rng(2)
    out = []
    for _ in range(N_DECOYS):
        pool = pools[family(CAND[rng.integers(len(CAND))][0])]
        out.append(pool[rng.integers(len(pool))])
    return out


def cache(D, x, y):
    return Path(D) / "CUE" / "thirty_e2" / f"{x}__{y}.npz"


def decoys(D, span):
    lo, hi = map(int, span.split(":"))
    todo = [p for p in sorted(set(draws()[lo:hi])) if not cache(D, *p).exists()]
    cache(D, "x", "y").parent.mkdir(exist_ok=True)
    R = load(D, {x for p in todo for x in p})
    for x, y in todo:
        ia, ib = matches(R[x]["v"], R[y]["v"])
        tmp = cache(D, x, y).with_suffix(".tmp.npz")
        np.savez(tmp, ia=ia, ib=ib)
        os.replace(tmp, cache(D, x, y))
    left = sum(not cache(D, *p).exists() for p in set(draws()))
    print(f"draws {lo}:{hi}: matched {len(todo)} new decoy pairs; {left} distinct pairs still missing")


def decoy_null(D, R=None):
    """C1 and C2 of the 999 decoy draws (stops if any is not cached), and the loaded tags."""
    pairs = draws()
    missing = sorted({p for p in pairs if not cache(D, *p).exists()})
    if missing:
        raise SystemExit(f"{len(missing)} decoy pairs not cached: run --decoys 0:150 ... 900:999 first")
    R = R or load(D, {x for p in pairs for x in p})
    got = {}
    for x, y in set(pairs):
        m = np.load(cache(D, x, y))
        got[x, y] = cluster(offsets(R[x], R[y], m["ia"], m["ib"]))[:3:2] + (len(m["ia"]),)
    return np.array([got[p] for p in pairs]), pairs, R


# ---------- plants ----------

def plant(X, Y, ia, ib, tree, length, rng):
    """Copy `length` s of x's clicks over y's at a random offset. Offsets of all matched runs, planted offset."""
    tx, ty = X["t"], Y["t"]
    s = tx[X["i"][rng.integers(len(X["i"]))]]
    new = tx[(tx >= s) & (tx < s + length)]
    o = s - rng.uniform(ty[0], ty[-1] - length)
    new = new - o + rng.normal(0, .0005, len(new))
    lo, hi = new.min(), new.max()
    y2 = np.sort(np.r_[ty[(ty < lo) | (ty > hi)], new])
    gone = (ty[Y["i"]] <= hi) & (ty[Y["i"] + RUN] >= lo)        # y's runs that touch the copied span
    keep = ~gone[ib]
    local = y2[(y2 >= lo - 30) & (y2 <= hi + 30)]                  # a run spans at most 24 s
    v, i = runs(local)
    touch = (local[i] <= hi) & (local[i + RUN] >= lo)
    ja, jb = matches(v[touch], X["v"], tree)
    off = np.r_[offsets(X, Y, ia[keep], ib[keep]), tx[X["i"][jb]] - local[i[touch]][ja]]
    return off, o, y2


def plants(D, null, pairs, R):
    print(f"planted shared stretches, {TRIES} tries per length on decoy draws 0-{TRIES - 1}: "
          "declared clocks, offset error")
    out = {L: [] for L in LENGTHS}
    for k in range(TRIES):
        x, y = pairs[k]
        m = np.load(cache(D, x, y))
        tree = cKDTree(R[x]["v"])
        for L in LENGTHS:
            off, o, _ = plant(R[x], R[y], m["ia"], m["ib"], tree, L, np.random.default_rng([2, k, L]))
            c1, hat, c2, _ = cluster(off)
            out[L].append((clock(c1, c2, null), hat - o, c1))
    for L, v in out.items():
        ok, err, c1 = np.array(v).T
        ok = ok.astype(bool)
        print(f"  {L:3d} s: declared {ok.mean():.0%}, C1 median {np.median(c1):.0f}; among declared |error| median "
              f"{np.median(np.abs(err[ok])) if ok.any() else np.nan:.4f} s, within 0.1 s "
              f"{np.mean(np.abs(err[ok]) <= .1) if ok.any() else np.nan:.0%}")
    return out


def calibrate(D):
    print(f"{ID} calibration: decoy pairs only; no candidate pair, control or true clock is matched")
    stats, pairs, R = decoy_null(D)
    c1, c2, n = stats.T
    tags = sorted({x for p in CAND for x in p} | set(ONE_WHALE) | {x for p in OWN_RUNS for x in p})
    R.update(load(D, set(tags) - set(R)))
    print("run vectors per tag (a pair abstains below 500):")
    for x, y in CAND + [ONE_WHALE]:
        print(f"  {x}/{y[5:]}: {len(R[x]['i'])}/{len(R[y]['i'])}"
              + ("  ABSTAINS" if min(len(R[x]['i']), len(R[y]['i'])) < MIN_RUNS else ""))
    print("  controls with their own runs: " + ", ".join(f"{a}/{b[5:]} {o}" for (a, b), o in OWN_RUNS.items()))
    print(f"decoy null: {len(pairs)} draws, {len(set(pairs))} distinct pairs, by family "
          + str({f: sum(family(p[0]) == f for p in pairs) for f in sorted({family(p[0]) for p in pairs})}))
    print(f"  matched runs per decoy: median {np.median(n):.0f}, max {n.max():.0f}")
    print(f"  C1: median {np.median(c1):.0f}, 95% {np.quantile(c1, .95):.0f}, 99% {np.quantile(c1, .99):.0f}, "
          f"max {c1.max():.0f} -> a pair needs C1 >= {max(MIN_C1, int(c1.max()) + 1)} for p = .001")
    print(f"  C2: median {np.median(c2):.0f}, max {c2.max():.0f}; decoys with C1 >= 20 {np.mean(c1 >= MIN_C1):.1%}, "
          f"also C1 >= 3 x C2 {np.mean((c1 >= MIN_C1) & (c1 >= RATIO * c2)):.1%}")
    for f in sorted({family(p[0]) for p in pairs}):
        x = c1[[family(p[0]) == f for p in pairs]]
        print(f"  {f}: C1 median {np.median(x):.0f}, max {x.max():.0f}")
    plants(D, c1, pairs, R)


# ---------- score ----------

def one_whale(a, b, off):
    """Share of minutes with both lists >= 30 clicks where share() > .9; one whale if above one half."""
    y = b + off
    s = []
    for m in np.arange(max(a[0], y[0]), min(a[-1], y[-1]) - 60, 60):
        u = a[np.searchsorted(a, m):np.searchsorted(a, m + 60)]
        v = y[np.searchsorted(y, m - 4):np.searchsorted(y, m + 64)]
        if min(len(u), len(v)) >= 30:
            s.append(nca.share(u, v))
    s = np.array(s)
    return (s > .9).mean() if len(s) else 0., len(s)


def copied(A, B, ia, ib):
    """Share of clicks of matched runs whose listed depths agree within 0.05 m."""
    k = np.arange(RUN + 1)
    pairs = np.unique(np.c_[(A["i"][ia][:, None] + k).ravel(), (B["i"][ib][:, None] + k).ravel()], axis=0)
    dz = np.abs(A["z"][pairs[:, 0]] - B["z"][pairs[:, 1]])
    dz = dz[np.isfinite(dz)]
    return (dz <= .05).mean() if len(dz) else np.nan, len(dz)


def stretches(A, ia):
    s, e = A["t"][A["i"][ia]], A["t"][A["i"][ia] + RUN]
    o = np.argsort(s)
    s, e = s[o], np.maximum.accumulate(e[o])
    new = np.r_[True, s[1:] - e[:-1] >= 20]
    g = np.cumsum(new) - 1
    return [(s[g == j].min(), e[g == j].max(), int((g == j).sum())) for j in range(g[-1] + 1)] if len(s) else []


def tagon(D):
    out = {}
    with (Path(D) / "S19A/retag.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if not r["TagOnTime"]:                 # blank for sw133a
                continue
            h, m, s = map(int, r["TagOnTime"].split(":"))
            out[c.year(r["Tag"])] = 3600 * h + 60 * m + s
    return out


def coda_clock(ca, cb):
    """Offsets t_a - t_b of coda pairs with equal clicks >= 4 and every ICI within 2 ms: largest 1-s cluster."""
    off = np.sort([x["start"] - y["start"] for x in ca for y in cb if x["n"] == y["n"] >= 4
                   and np.all(np.abs(np.subtract(x["gaps"], y["gaps"])) <= .002)])
    if not len(off):
        return 0, np.nan
    n = np.searchsorted(off, off + 1, "right") - np.arange(len(off))
    i = n.argmax()
    return int(n[i]), float(np.median(off[i:i + n[i]]))


def judge(R, a, b, null):
    A, B = R[a], R[b]
    off, ia, ib = scan(A, B)
    c1, hat, c2, (w0, w1) = cluster(off)
    one, minutes = one_whale(A["t"], B["t"], hat) if c1 else (0., 0)
    w = (off >= w0) & (off <= w1)
    return dict(a=a, b=b, runs=(len(A["i"]), len(B["i"])), n=len(off), c1=c1, hat=hat, c2=c2,
                p=p_decoy(c1, null), clock=clock(c1, c2, null), one=one > .5, share=one, minutes=minutes,
                abstain=min(len(A["i"]), len(B["i"])) < MIN_RUNS, ia=ia[w], ib=ib[w])


def line(r):
    return (f"{r['a']}/{r['b'][5:]}: runs {r['runs'][0]}/{r['runs'][1]}, matched {r['n']}, C1 {r['c1']}, "
            f"offset_hat {r['hat']:.2f} s, C2 {r['c2']}, p {r['p']:.4f}, clock {'yes' if r['clock'] else 'no'}, "
            f"one-whale minutes {r['share']:.0%} of {r['minutes']}{', ABSTAINS' if r['abstain'] else ''}")


def score(D, R=None, null=None, codas=None, on=None, cand=CAND, own=None, whale=ONE_WHALE):
    own = OWN_RUNS if own is None else own
    if null is None:
        stats, _, R = decoy_null(D)
        null = stats[:, 0]
        R.update(load(D, ({x for p in cand for x in p} | set(whale) | {x for p in own for x in p}) - set(R)))
        codas, on = c.codas(D), tagon(D)
    print(f"{ID} score: {len(cand)} candidate pairs against {len(null)} decoy C1 (max {np.max(null):.0f})")
    print("controls (the test is void if any fails):")
    void = False
    for (a, b), o in own.items():
        r = judge(R, a, b, null)
        ok = r["clock"] and abs(r["hat"] - o) <= .1
        void |= not ok
        print(f"  {line(r)}; PAIRS {o} -> {'found' if ok else 'NOT FOUND'}")
    r = judge(R, *whale, null)
    ok = r["clock"] and r["one"]
    void |= not ok
    print(f"  {line(r)} -> {'one whale, found' if ok else 'NOT FOUND AS ONE WHALE'}")
    print("candidate pairs:")
    rows = [judge(R, a, b, null) for a, b in cand]
    for r in rows:
        print("  " + line(r))
        if not r["c1"]:
            continue
        A, B = R[r["a"]], R[r["b"]]
        share, n = copied(A, B, r["ia"], r["ib"])
        extra = [f"listed depths within 0.05 m {share:.0%} of {n} shared clicks"
                 f" ({'copied rows' if share > .5 else 'mis-assigned clicks'})"]
        if r["a"] in on and r["b"] in on:
            d = r["hat"] - (on[r["b"]] - on[r["a"]])
            h = round(d / 3600)
            extra.append(f"offset_hat - TagOn difference {d:.2f} s: " + ("within 2 s" if abs(d) <= 2 else
                         f"within 2 s of {h:+d} h" if h and abs(d - 3600 * h) <= 2 else "neither"))
        if (r["a"], r["b"]) in CODA_CLOCK:
            k, o = coda_clock(codas.get(r["a"], []), codas.get(r["b"], []))
            extra.append(f"coda clock {o:.2f} s from {k} coda pairs" + ("" if k >= 5 else " (fewer than 5: none)"))
        st = stretches(A, r["ia"])
        extra.append(f"{len(st)} shared stretches, {sum(e - s for s, e, _ in st):.0f} s on {r['a']}'s clock: "
                     + ", ".join(f"{s:.0f}-{e:.0f} ({k} runs)" for s, e, k in st[:12]) + (" ..." if len(st) > 12 else ""))
        print("    " + "; ".join(extra))
    live = [r for r in rows if not r["abstain"]]
    two = [r for r in live if not r["one"]]
    found = [r for r in two if r["clock"]]
    dates = sorted({r["a"][:8] for r in two})        # a one-whale pair is reported, not counted (plan)
    hit = sorted({r["a"][:8] for r in found})
    print(f"counts: {len(rows)} pairs, {len(rows) - len(live)} abstain, {sum(r['one'] for r in live)} one whale, "
          f"{len(found)} two-whale pairs with a clock on {len(hit)} of {len(dates)} date codes: "
          + ", ".join(f"{r['a']}/{r['b'][5:]} {r['hat']:.2f} s" for r in found))
    p = min([r["p"] for r in two], default=1.)
    lodo = []
    for d in dates:
        own = [r for r in two if r["a"][:8] == d]
        rest = [r for r in two if r["a"][:8] != d]
        lodo.append(min([r["p"] for r in rest], default=1.))
        print(f"  {d}: {len(own)} two-whale pairs, {sum(r['clock'] for r in own)} with a clock, smallest p "
              f"{min([r['p'] for r in own], default=1.):.4f}; without it {sum(r['clock'] for r in rest)} with a clock, "
              f"smallest p {lodo[-1]:.4f}")
    print(f"PRIMARY: {len(found)} two-whale pairs with a clock" + (" (VOID: a control failed)" if void else ""))
    print(f"RESULT {ID} p={p:.4f} lodo_max={f'{max(lodo):.4f}' if lodo else 'NA'} direction={len(hit)}/{len(dates)} "
          f"units={len(two)} abstain={'yes' if void or not live else 'no'}")


# ---------- selftest ----------

def train(rng, t0, t1):
    """Irregular clicking: gaps 0.4-1.2 s drifting, with 20-s pauses."""
    g = np.clip(.8 + .3 * np.sin(np.arange(int((t1 - t0) / .5)) / 40) + rng.normal(0, .05, int((t1 - t0) / .5)), .3, 2)
    g[rng.random(len(g)) < .01] = 20
    t = t0 + np.cumsum(g)
    return t[t < t1]


def selftest():
    rng = np.random.default_rng(5)
    v, i = runs(np.r_[0, np.cumsum([.5] * 12)])
    assert len(i) == 0                                             # perfectly regular: sd 0, no run
    t = np.r_[0, np.cumsum([.5, .6, .5, .7, .5, .6, .5, .8, .1, .5])]
    v, i = runs(t)
    assert list(i) == [0] and np.allclose(v[0], np.diff(t)[:8])   # the gap of 0.1 s ends the run
    off = np.r_[np.full(30, 100.), 100.5, np.full(9, 113.), np.full(5, 90.)]
    c1, hat, c2, _ = cluster(off)
    assert (c1, hat, c2) == (31, 100., 9), (c1, hat, c2)
    a, b, x = train(rng, 0, 7200), train(rng, 0, 7200), train(rng, 0, 7200)
    s0 = a[(a > 3000) & (a < 3240)]                                 # 240 s of a's clicks also listed on b
    b = np.sort(np.r_[b[(b < 3000 - 1234.5) | (b > 3240 - 1234.5)], s0 - 1234.5 + rng.normal(0, .0003, len(s0))])
    R = {k: dict(t=t, z=np.zeros(len(t)), v=runs(t)[0], i=runs(t)[1]) for k, t in (("sw99_001a", a), ("sw99_001b", b),
         ("sw99_002a", x), ("sw99_003a", a), ("sw99_003b", a + 500 + rng.normal(0, .0003, len(a))))}
    null = np.array([cluster(scan(R["sw99_001a"], R["sw99_002a"])[0])[0]] * 999)
    r = judge(R, "sw99_001a", "sw99_001b", null)
    assert r["clock"] and abs(r["hat"] - 1234.5) < .01 and not r["one"] and r["p"] == .001, line(r)
    r = judge(R, "sw99_003a", "sw99_003b", null)
    assert r["clock"] and r["one"] and abs(r["hat"] + 500) < .01, line(r)
    assert not judge(R, "sw99_001a", "sw99_002a", null)["clock"]
    print("  " + line(judge(R, "sw99_001a", "sw99_001b", null)))
    X, Y = R["sw99_002a"], R["sw99_001b"]
    ia, ib = matches(X["v"], Y["v"])
    tree = cKDTree(X["v"])
    for k in range(20):                                            # the shortcut equals a full rematch
        off, o, y2 = plant(X, Y, ia, ib, tree, (30, 300)[k % 2], np.random.default_rng([9, k]))
        v2, i2 = runs(y2)
        full = scan(X, dict(t=y2, v=v2, i=i2))[0]
        assert np.allclose(np.sort(off), np.sort(full)), k
        c1, hat, c2, _ = cluster(off)
        assert k % 2 == 0 or (c1 >= 100 and abs(hat - o) < .01)
    assert len(draws()) == 999 and all(x[:8] != y[:8] and family(x) == family(y) for x, y in draws())
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score(None, R, null, {}, {}, cand=[("sw99_001a", "sw99_001b"), ("sw99_003a", "sw99_003b")],
              own={("sw99_001a", "sw99_001b"): 1234.5}, whale=("sw99_003a", "sw99_003b"))
    last = out.getvalue().strip().splitlines()[-1]
    assert re.fullmatch(rf"RESULT {ID} p=0\.0010 lodo_max=1\.0000 direction=1/1 units=1 abstain=no", last), last
    print("  score report on synthetic data:", last)


if __name__ == "__main__":
    D, mode = sys.argv[1], sys.argv[2]
    if mode == "--selftest":
        selftest()
        print(f"{ID} selftest ok")
    elif mode == "--decoys":
        decoys(D, sys.argv[3])
    elif mode == "--calibrate":
        calibrate(D)
    elif mode == "--score":
        score(D)
    else:
        raise SystemExit(__doc__)
