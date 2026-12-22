"""E6: does the listener's click lean toward one position in the partner's rhythm on new paired dates?

Frozen plan: experiments/thirty/plans.md, section E6, and the shared rules in experiments/thirty-plan.md.
Reads S429C click times (common.clicks); clocks only from the printed scores of E2 and E4.

  python -I e6.py D --selftest                       synthetic data with a known answer (asserts)
  python -I e6.py D --calibrate [E2_OUT E4_OUT ...]  eligible counts and planted locks, wrong clocks only
  python -I e6.py D --score E2_OUT E4_OUT            the real score, once, after E2 and E4 are scored

E2_OUT and E4_OUT are the saved stdout of e2.py --score and e4.py --score. Each pair line there
(e2.line: 'sw17_182a/182b: runs ..., offset_hat 1283.12 s, ..., clock yes, one-whale minutes 3% of 98')
gives a clock. Without such files there are no eligible pairs: --score abstains, and --calibrate runs
the planted check on cross-date stand-in pairs, which have no true clock at all.

Choices made before scoring
- Qualifying pairs: a pair line with 'clock yes' whose pair is one of E2's 27 candidates or E4's five,
  and whose one-whale share prints below 50% (E2 calls one whale above one half; a printed 50% is
  left out). The eight next-click dates, 248a/b and the controls are never candidates. Clock =
  offset_hat (seconds to add to the second tag to get the first, as next_click.EXACT).
- Lists: next_click.usual of each raw list, as next_click.py's exact run. Masks: next_click.setup(
  exact=True), i.e. shared clicks (next_click.shared at the clock) with 30 s either side; none of these
  tags has a known skip.
- A direction (listener <- partner) is eligible with >= 1,000 listener-eligible clicks (after masks)
  inside the joint span [max(first_L, first_P + o), min(last_L, last_P + o)]. Date = the listener's
  date code; dates weigh equally (mean over directions within a date, then over dates).
- The value of a direction at clock error s is next_click.timing(place=True) with lags -2..4 s; it is
  computed once per distinct shift s + lag on a 0.1-s grid (the selftest checks it equals timing()).
  Listener clicks more than 1,300 s outside the partner's span are dropped first (they can never count).
- z = (value - mean of the 2,002 near-wrong values) / their sd, per direction; the pooled null uses the
  same standardisation at each near-wrong s. p = (1 + #{pooled null >= observed}) / 2003. Per date: the
  date's z against its own pooled null. lodo_max: largest p with one date left out. direction: dates
  with z > 0 out of eligible dates. units: eligible directions.
- Reverse control: k = the first partner click after (t - shift - lag), valid when that click is
  regular (partner ok) and arrives within 1.5 s; position = (time until it) / its gap (a phase flip
  of 'position within that click's gap', which leaves the statistic unchanged). Its own near-wrong
  standardisation. The test fails if the pooled reverse z >= the forward z.
- No-vote: the forward score against the 2,162 far-wrong clocks (common.WRONG), its own standardisation.
- Planted check (calibrate): anchor A0 = true clock + 600 s per qualifying pair (stand-ins: the clock
  that centres the partner's span on the listener's). Try i (0-39) uses A0 + i s, so that the 40
  tries at q = 0 are 40 different wrong clocks. Per pair a phase phi ~ U(0, 1) (default_rng([6, q, i])).
  q of the listener clicks that have an arrived, regular partner click within 1.5 s at the planted
  0.85-s delay are moved to A0 + i + 0.85 + a[k] + phi * g[k] (a[k] the partner's last arrived click,
  g[k] its gap). The score is the same pooled z, against the anchor's own near-wrong null recomputed
  on the planted clicks, on a 1-s grid (202 shifts, 10-110 s either side; shortcut: p no smaller
  than 1/203, so power is reported at p <= .05 and p <= 1/203 only; the score uses all 2,002).
- Stand-ins (no clocks yet): sw14_106a with sw14_114a, sw19_253b with sw19_255c (cross-date, same
  era family, 20-26 k listener-eligible clicks each); each pair is one stand-in 'date'.

Deviations from the plan
- The plan's planted check runs on the eligible pairs, which exist only after E2 and E4 are scored.
  Before that, calibrate runs it on cross-date stand-ins. Once E2 and E4 have printed their scores,
  rerun --calibrate with those files (still before E6's score) for the planned check.
- The script is e6.py, not e6_position.py, as the thirty scripts are named by ID.
"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import e2  # noqa: E402
import e4  # noqa: E402
import next_click as nc  # noqa: E402  (common puts experiments/ on the path)

ID = "E6"
LAGS = np.arange(-2., 5)
NEAR = np.r_[np.arange(-1100, -99), np.arange(100, 1101)] / 10          # 2,002 near-wrong clocks
FAR = np.array(c.WRONG, float)                                           # 2,162 far-wrong clocks
NEAR1 = np.r_[np.arange(-110, -9), np.arange(10, 111)].astype(float)     # 202, planted check only
CAND = set(e2.CAND) | set(e4.PUBLISHED)
STAND_INS = (("sw14_106a", "sw14_114a"), ("sw19_253b", "sw19_255c"))
MIN_CLICKS, DELAY, ANCHOR, TRIES, QS = 1000, .85, 600., 40, (0., .05, .10, .20)
LINE = re.compile(r"(\w+)/(\w+): runs .*?offset_hat (\S+) s, .*?clock (yes|no), one-whale minutes (\d+)% of")


# ---------- clocks and directions ----------

def read_clocks(paths):
    """(first, second) -> offset_hat from the pair lines of E2/E4 score outputs."""
    out = {}
    for p in paths:
        for line in Path(p).read_text().splitlines():
            m = LINE.search(line)
            if m and m[4] == "yes" and int(m[5]) < 50 and (m[1], m[1][:5] + m[2]) in CAND:
                out[m[1], m[1][:5] + m[2]] = float(m[3])
    return out


def directions(pairs, clicks, dates=None):
    """Both directions of each pair: listener clicks after masks, partner rhythm, clock, date, counts."""
    P, ear = nc.setup(pairs, clicks, exact=True)
    out = []
    for L, Pt, off in P:
        t, sent = ear[L][0][0], ear[Pt][3]
        a = sent[0]
        lo, hi = max(clicks[L][0], a[0] + off), min(clicks[L][-1], a[-1] + off)
        t = t[(t >= a[0] + off - 1300) & (t <= a[-1] + off + 1300)]
        n = int(np.sum((t >= lo) & (t <= hi)))
        key = (L, Pt) if (L, Pt) in pairs else (Pt, L)
        out.append(dict(L=L, P=Pt, off=off, t=t, sent=sent, n=n, all=len(nc.listener(clicks[L])[0]),
                        date=dates[key] if dates else L[:8], pair=key,
                        minute=(t // nc.WINDOW).astype(int), nmin=int(t.max() // nc.WINDOW) + 3 if len(t) else 1))
    return out


# ---------- the statistic (next_click.timing, place=True) ----------

def contrib(t, sent, u, reverse=False):
    """Per listener click at absolute shift u: counted or not, and exp(2 pi i position)."""
    a, g, ok = sent
    x = t - u
    if reverse:
        k = np.minimum(np.searchsorted(a, x, "right"), len(a) - 1)
        d = a[k] - x
        m = (d > 0) & ok[k] & (d < 1.5)
    else:
        k = np.searchsorted(a, x, "right") - 1
        d = x - a[k]
        m = (k > 0) & ok[k] & (d < 1.5)
    return m, np.exp(2j * np.pi * d[m] / g[k[m]])


def tables(Dr, U, reverse=False, t=None, minute=None):
    """Per shift in U and minute: sum of exp(2 pi i position) and count."""
    t = Dr["t"] if t is None else t
    minute = Dr["minute"] if minute is None else minute
    S, N = np.zeros((len(U), Dr["nmin"]), complex), np.zeros((len(U), Dr["nmin"]))
    for j, u in enumerate(U):
        m, z = contrib(t, Dr["sent"], u, reverse)
        S[j] = np.bincount(minute[m], z.real, Dr["nmin"]) + 1j * np.bincount(minute[m], z.imag, Dr["nmin"])
        N[j] = np.bincount(minute[m], minlength=Dr["nmin"])
    return S, N


def stat_from(S, N):
    with np.errstate(invalid="ignore", divide="ignore"):
        v = ((np.abs(S) ** 2 - N).sum(1)) / np.sqrt((N ** 2).sum(1))
    return np.where(N.sum(1) > 50, v, np.nan)


def values(Dr, shifts, reverse=False, chunk=64):
    """Value at each clock error s: mean over LAGS of the statistic at off + s + lag."""
    keys = np.round(10 * (np.asarray(shifts, float)[:, None] + LAGS)).astype(int)
    uk, inv = np.unique(keys, return_inverse=True)
    st = np.concatenate([stat_from(*tables(Dr, Dr["off"] + uk[i:i + chunk] / 10, reverse))
                         for i in range(0, len(uk), chunk)])
    return st[inv.reshape(keys.shape)].mean(1)


def pooled(Z, dates, leave=None):
    """Mean over directions within a date, then over dates (rows: directions)."""
    names = sorted({d for d in dates if d != leave})
    return np.mean([np.nanmean(Z[[d == x for d in dates]], 0) for x in names], 0)


def standard(V):
    """Columns: [true, null...]; each row standardised by its null."""
    mu, sd = np.nanmean(V[:, 1:], 1, keepdims=True), np.nanstd(V[:, 1:], 1, keepdims=True)
    return (V - mu) / sd


def p_of(null, obs):
    """common.p_upper, but a NaN observed value (too few counted clicks) gives p = 1, not the smallest p."""
    return c.p_upper(null, obs) if np.isfinite(obs) else 1.


# ---------- planted check ----------

def plant(Dr, anchor, q, phi, rng):
    """Move q of the listener clicks with an arrived regular partner click to a fixed phase + 0.85 s."""
    a, g, ok = Dr["sent"]
    x = Dr["t"] - anchor - DELAY
    k = np.searchsorted(a, x, "right") - 1
    can = np.flatnonzero((k > 0) & ok[k] & (x - a[np.maximum(k, 0)] < 1.5))
    M = np.sort(rng.choice(can, int(round(q * len(can))), replace=False)) if q else np.zeros(0, int)
    return M, anchor + DELAY + a[k[M]] + phi * g[k[M]]          # within 1.5 s of the click moved


def sums(Dr, tt, mm, U):
    """Per shift in U and minute: sum of exp(2 pi i position) and count, for clicks tt in minutes mm (2-D at once)."""
    a, g, ok = Dr["sent"]
    x = tt[None, :] - U[:, None]
    k = np.searchsorted(a, x, "right") - 1
    d = x - a[k]
    r, col = np.nonzero((k > 0) & ok[k] & (d < 1.5))
    z = np.exp(2j * np.pi * d[r, col] / g[k[r, col]])
    i, n = r * Dr["nmin"] + mm[col], len(U) * Dr["nmin"]
    S = np.bincount(i, z.real, n) + 1j * np.bincount(i, z.imag, n)
    return S.reshape(len(U), -1), np.bincount(i, minlength=n).reshape(len(U), -1).astype(float)


def planted_values(Dr, base, d0, i, M, new):
    """Values at A0 + i + s for s in [0] + NEAR1, with clicks M moved to `new`, from the base tables."""
    S0, N0, A0 = base
    keys = (i + np.r_[0., NEAR1][:, None] + LAGS).astype(int)
    uk, inv = np.unique(keys, return_inverse=True)
    S, N = S0[uk - d0], N0[uk - d0]
    if len(M):
        U = A0 + uk.astype(float)
        old, now = sums(Dr, Dr["t"][M], Dr["minute"][M], U), sums(Dr, new, np.maximum(new // nc.WINDOW, 0).astype(int), U)
        S, N = S - old[0] + now[0], N - old[1] + now[1]
    return stat_from(S, N)[inv.reshape(keys.shape)].mean(1)


def sensitivity(dirs, anchors, tries=TRIES, qs=QS):
    """Pass rates of the pooled score at planted locks; anchors: pair -> A0 (absolute clock)."""
    d0, d1 = int(NEAR1.min() + LAGS.min()), int(tries - 1 + NEAR1.max() + LAGS.max())
    base = []
    for Dr in dirs:
        A0 = anchors[Dr["pair"]] * (1 if Dr["L"] == Dr["pair"][0] else -1)
        base.append(tables(Dr, A0 + np.arange(d0, d1 + 1)) + (A0,))
    dates = [Dr["date"] for Dr in dirs]
    print(f"planted check: {len(dirs)} directions, {len(set(dates))} dates, {tries} tries per q, "
          f"null of {len(NEAR1)} near-wrong clocks (1-s grid) around each anchor")
    out = {}
    for q in qs:
        got = []
        for i in range(tries):
            rng = np.random.default_rng([6, int(round(q * 100)), i])
            phi = {p: rng.uniform() for p in sorted({Dr["pair"] for Dr in dirs})}
            V = []
            for Dr, b in zip(dirs, base):
                M, new = plant(Dr, b[2] + i, q, phi[Dr["pair"]], rng)
                V.append(planted_values(Dr, b, d0, i, M, new))
            z = pooled(standard(np.array(V)), dates)
            got.append((z[0], p_of(z[1:], z[0])))
        z, p = np.array(got).T
        out[q] = p
        print(f"  q {q:.0%}: pooled z median {np.median(z):+.2f}; p <= .05 in {np.mean(p <= .05):.0%}, "
              f"p <= 1/203 in {np.mean(p <= 1 / 203 + 1e-12):.0%}")
    return out


# ---------- calibrate ----------

def load(D, tags):
    return {k: nc.usual(t) for k, (t, _) in c.clicks(D, set(tags)).items()}


def calibrate(D, paths=()):
    print(f"{ID} calibration: wrong clocks only (anchors 600 s or more from any true clock, or cross-date stand-ins)")
    tags = sorted({x for p in CAND for x in p})
    clicks = load(D, tags)
    print("listener-eligible clicks per candidate tag (whole record, before masks and joint span):")
    for d in sorted({x[:8] for x in tags}):
        print(f"  {d}: " + ", ".join(f"{x[8:]} {len(nc.listener(clicks[x])[0])}" for x in tags if x[:8] == d))
    clocks = read_clocks(paths)
    if clocks:
        print(f"clocks read from {len(paths)} file(s): " + ", ".join(f"{a}/{b[5:]} {o:.2f}" for (a, b), o in clocks.items()))
        dirs = directions(clocks, {k: clicks[k] for p in clocks for k in p})
        anchors = {p: o + ANCHOR for p, o in clocks.items()}
    else:
        print("no E2/E4 clocks given: 0 eligible dates; the planted check runs on cross-date stand-ins")
        sub = {k: clicks[k] for p in STAND_INS for k in p}
        mid = {k: (t[0] + t[-1]) / 2 for k, t in sub.items()}
        clocks = {(a, b): round(mid[a] - mid[b], 1) for a, b in STAND_INS}
        dirs = directions(clocks, sub, dates={p: f"stand-in {k + 1}" for k, p in enumerate(STAND_INS)})
        anchors = dict(clocks)
    for Dr in dirs:
        print(f"  {Dr['L']} <- {Dr['P']} ({Dr['date']}): listener-eligible {Dr['all']}, after masks in the joint span "
              f"{Dr['n']}" + ("" if Dr["n"] >= MIN_CLICKS else "  NOT ELIGIBLE"))
    dirs = [Dr for Dr in dirs if Dr["n"] >= MIN_CLICKS]
    print(f"eligible: {len(dirs)} directions on {len({Dr['date'] for Dr in dirs})} dates")
    if len({Dr["date"] for Dr in dirs}) >= 2:
        sensitivity(dirs, anchors)


# ---------- score ----------

def score(D, paths=(), data=None, near=NEAR, far=FAR):
    clocks, clicks = data or (read_clocks(paths), None)
    print(f"{ID} score: {len(clocks)} qualifying pairs from {len(paths)} file(s): "
          + ", ".join(f"{a}/{b[5:]} {o:.2f}" for (a, b), o in clocks.items()))
    dirs = []
    if clocks:
        clicks = clicks or load(D, {x for p in clocks for x in p})
        dirs = directions(clocks, clicks)
        for Dr in dirs:
            print(f"  {Dr['L']} <- {Dr['P']}: listener-eligible {Dr['all']}, after masks in the joint span {Dr['n']}"
                  + ("" if Dr["n"] >= MIN_CLICKS else "  NOT ELIGIBLE"))
    dirs = [Dr for Dr in dirs if Dr["n"] >= MIN_CLICKS]
    dates = [Dr["date"] for Dr in dirs]
    names = sorted(set(dates))
    print(f"counts: {len(clocks)} pairs, {2 * len(clocks)} directions, {len(dirs)} eligible on {len(names)} dates")
    if len(names) < 2:
        print("PRIMARY: fewer than 2 dates with an eligible direction -> ABSTAINS")
        print(f"RESULT {ID} p=NA lodo_max=NA direction=0/{len(names)} units={len(dirs)} abstain=yes")
        return
    sh = np.r_[0., near]
    Z = standard(np.array([values(Dr, sh) for Dr in dirs]))
    R = standard(np.array([values(Dr, sh, reverse=True) for Dr in dirs]))
    W = standard(np.array([values(Dr, np.r_[0., far]) for Dr in dirs]))
    z, r, w = pooled(Z, dates), pooled(R, dates), pooled(W, dates)
    p = p_of(z[1:], z[0])
    for Dr, x in zip(dirs, Z[:, 0]):
        print(f"  {Dr['L']} <- {Dr['P']}: z {x:+.2f}")
    lodo, up = [], 0
    for d in names:
        zd = np.nanmean(Z[[x == d for x in dates]], 0)
        rest = pooled(Z, dates, leave=d)
        lodo.append(p_of(rest[1:], rest[0]))
        up += zd[0] > 0
        print(f"  {d}: z {zd[0]:+.2f}, p {p_of(zd[1:], zd[0]):.4f}; without it p {lodo[-1]:.4f}")
    print(f"reverse control: pooled z {r[0]:+.2f} (forward {z[0]:+.2f}), p {p_of(r[1:], r[0]):.4f}")
    print(f"no vote, far-wrong clocks ({len(far)}): pooled z {w[0]:+.2f}, p {p_of(w[1:], w[0]):.4f}")
    fails = p > .05 or r[0] >= z[0] or up <= len(names) / 2
    print(f"PRIMARY: pooled z {z[0]:+.2f}, p {p:.4f} against {len(near)} near-wrong clocks"
          + (" -> FAILS" if fails else ""))
    print(f"RESULT {ID} p={p:.4f} lodo_max={max(lodo):.4f} direction={up}/{len(names)} units={len(dirs)} abstain=no")


# ---------- selftest ----------

def train(rng, n, start=0.):
    g = np.clip(.7 + .15 * np.sin(np.arange(n) / 30) + rng.normal(0, .04, n), .3, 1.4)
    return start + np.cumsum(g)


def selftest():
    import contextlib
    import io
    import tempfile
    rng = np.random.default_rng(3)
    # the vectorised statistic equals next_click.timing(place=True)
    a, b = train(rng, 6000), train(rng, 6000, 50.)
    Dr = directions({("sw97_001a", "sw97_001b"): 30.}, {"sw97_001a": a, "sw97_001b": b})[0]
    for s in (0., 12.3, -57.1):
        want = nc.timing(nc.listener(a), nc.partner(b), 30. + s, LAGS, True)
        assert np.isclose(values(Dr, [s])[0], want), (s, values(Dr, [s]), want)
    # incremental planted values equal a full recomputation
    base = tables(Dr, 630. + np.arange(-112, 118)) + (630.,)
    M, new = plant(Dr, 633., .2, .3, np.random.default_rng(1))
    assert len(M) > 100
    got = planted_values(Dr, base, -112, 3, M, new)
    moved = dict(Dr, t=np.r_[np.delete(Dr["t"], M), new])
    moved["minute"] = (moved["t"] // nc.WINDOW).astype(int)
    full = values(dict(moved, off=633.), np.r_[0., NEAR1])
    assert np.allclose(got, full, equal_nan=True)
    # clocks from score lines
    txt = ("  sw17_182a/182b: runs 1/2, matched 9, C1 400, offset_hat 1283.42 s, C2 3, p 0.0010, clock yes, one-whale minutes 2% of 90\n"
           "  sw14_106a/106b: runs 1/2, matched 9, C1 4, offset_hat 12.00 s, C2 3, p 0.4000, clock no, one-whale minutes 0% of 90\n"
           "  sw19_248a/248b: runs 1/2, matched 9, C1 999, offset_hat -3.00 s, C2 3, p 0.0010, clock yes, one-whale minutes 97% of 90\n"
           "  sw19_253b/253c: runs 1/2, matched 9, C1 999, offset_hat 5.00 s, C2 3, p 0.0010, clock yes, one-whale minutes 80% of 90\n"
           "  sw15_090a/090b: runs 1/2, matched 9, C1 999, offset_hat 1449.72 s, C2 3, p 0.0010, clock yes, one-whale minutes 1% of 90\n")
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "lines.txt"
        f.write_text(txt)
        assert read_clocks([f]) == {("sw17_182a", "sw17_182b"): 1283.42}
    # two dates: listener clicks locked to the partner's rhythm at the true clock -> small p
    clicks, clocks = {}, {}
    for d, off in (("sw97_002", 400.), ("sw97_003", 950.)):
        P = train(rng, 6000)
        L = np.sort(P[1:] + off + DELAY + .3 * np.diff(P) + rng.normal(0, .005, len(P) - 1))
        clicks[d + "a"], clicks[d + "b"], clocks[d + "a", d + "b"] = L, P, off
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score(None, data=(clocks, clicks), near=NEAR[::10], far=FAR[::10])
    last = out.getvalue().strip().splitlines()[-1]
    assert re.fullmatch(rf"RESULT {ID} p=0\.0050 lodo_max=0\.0050 direction=2/2 units=4 abstain=no", last), out.getvalue()
    print("  locked synthetic:", last)
    with contextlib.redirect_stdout(out := io.StringIO()):                # one date abstains
        score(None, data=({("sw97_002a", "sw97_002b"): 400.}, clicks), near=NEAR[::10], far=FAR[::10])
    assert out.getvalue().strip().endswith(f"RESULT {ID} p=NA lodo_max=NA direction=0/1 units=2 abstain=yes")
    for d in ("sw97_002", "sw97_003"):                                    # listeners on their own rhythm
        clicks[d + "a"] = 500 + np.cumsum(np.clip(.6 + .1 * np.sin(np.arange(7000) / 47) + rng.normal(0, .04, 7000), .3, 1.4))
    with contextlib.redirect_stdout(out := io.StringIO()):
        score(None, data=(clocks, clicks), near=NEAR[::10], far=FAR[::10])
    last = out.getvalue().strip().splitlines()[-1]
    assert float(re.search(r"p=(\S+)", last)[1]) > .05, out.getvalue()
    print("  independent synthetic:", last)
    with contextlib.redirect_stdout(out := io.StringIO()):
        score(None, data=({}, {}))
    assert out.getvalue().strip().endswith(f"RESULT {ID} p=NA lodo_max=NA direction=0/0 units=0 abstain=yes")
    assert p_of(np.zeros(9), np.nan) == 1. and p_of(np.zeros(9), 1.) == .1


if __name__ == "__main__":
    D, mode = sys.argv[1], sys.argv[2]
    if mode == "--selftest":
        selftest()
        print(f"{ID} selftest ok")
    elif mode == "--calibrate":
        calibrate(D, sys.argv[3:])
    elif mode == "--score":
        score(D, sys.argv[3:])
    else:
        raise SystemExit(__doc__)
