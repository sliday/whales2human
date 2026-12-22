"""C1 · Heard codas during the ascent and the length of the next surface interval.

Plan: thirty/plans.md, section C1 (frozen 2026-12-22); shared rules in ../thirty-plan.md.
This file also holds the common C definitions (CD1-CD10) and the calibrate/score driver
that c2.py and c3.py reuse.

  OMP_NUM_THREADS=1 python -I c1.py D --selftest    synthetic dives with a known answer
  OMP_NUM_THREADS=1 python -I c1.py D --calibrate   counts, wrong-clock null, planted power
  OMP_NUM_THREADS=1 python -I c1.py D --score       the real score, once

--calibrate counts eligible units at the true clock from coda timing and dive shape only;
it never reads an outcome (surface interval, time to surface, bottom depth) there. The
self-test runs both modes on synthetic tags with a guard that fails if any outcome is read
at the true clock during calibration.

Choices made before scoring
- CD4 at the record start: d0 and q0 need 51 samples and v needs d0 100 samples back, so v
  starts at index 150, not 100. Nothing is lost: no deep dive starts in the first 15 s.
- CD5: a run of zc >= 20 that reaches the record end (or the release cut) still counts as a
  deep dive, but it has no surfacing, so it never forms an SI or an ascent unit.
- CD6 near_skip is read on the click-file clock that common.codas() gives, after the shift:
  a coda moved by k s near a skip is dropped like a real one there.
- CD9 adds k to every coda start on the click-file clock, then common.sensor_time maps it to
  the sensor clock (this matters only on 091a). Moved codas that leave the record drop out;
  nothing wraps around.
- An ascent counts as 'unmarked' only if it holds no heard coda at all, including codas
  dropped near a skip. An event needs one heard coda clear of the skips.
- Units abstain with fewer than 2 comparisons. A null draw without any scored unit has no S
  and is left out of the null, so p is conditional on draws with units; --calibrate and
  --score print how many draws that leaves (C1: all 1,202 on this data).
- One-sided p = common.p_upper over the finite null draws. Per-date p uses the null of that
  date's mean U. Leave-one-date-out runs over the dates with scored units at the true clock
  (lodo_max = NA with fewer than 2 such dates). Direction counts dates with mean U > .5.
- abstain=yes when the plan's minimum is not met (C1: 10 scored SIs on 5 dates).
- CD10 planted power: each of SHIFT[::3] (401 draws) is a pseudo-real clock tested against
  the other 1,201 draws. Power is the share of all 401 with planted p <= .05 (and <= .0017);
  draws without scored units count as misses. The false-positive share is the same without
  the plant.
- Leave-one-wearer-out uses the plan's Names (FORK 078a/085a/090b, TBB 091a/097a/119b,
  JOCASTA 114b/133a) plus LAIUS (100a, 134a), the one other S19A Name on two CD2 dates.
  It has no vote.
- After-score sensitivities (no vote) run in --score, each with its own null. 'Inside a
  marked excerpt' means overlapping a REC excerpt (first coda start to last coda end of
  that REC); excerpts move with the codas under the shift.
- C1 dive-duration match: |dur_j - dur_k| <= .25 x dur_k with dur = s - a.
- C1 plant 'L + 300 s' is not capped; '1.5 x L' is capped at 3,600 s as written.
- C1 'already under way': ascent speed over the last 120 s = (d0(s) - d0(s - 1200)) / 120;
  the flag fires if the mean over scored units of (event - mean of its comparisons) lies
  beyond +-0.2 m/s.
- C1 S_own mirrors S_heard with wearer codas (Focal 1.0, any click count): events have a
  wearer coda clear of the skips in [m, s); comparisons have none in their ascent. The 95th
  percentile of S_heard - S_own is taken over the same 1,202 shifts.
- C1 'ascent window only below 30 m' keeps codas with zc >= 30 in both the event and the
  comparison windows. 'Inside a marked excerpt' for C1: the ascent [m_j, s_j) overlaps one.

Deviations from the plan
- None.
"""
import contextlib
import io
import sys
import time
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402  (also puts experiments/ on the path)

ID = "C1"
TAGS = ("sw14_106a sw14_106b sw14_114b sw14_119a sw14_119b sw15_061b sw15_078a sw15_078b sw15_078c sw15_085a "
        "sw15_090a sw15_090b sw15_091a sw15_091b sw15_097a sw15_100a sw15_100b sw16_103a sw16_115b sw16_133a "
        "sw16_134a").split()                                                   # CD2
NAMES = {"FORK": ("sw15_078a", "sw15_085a", "sw15_090b"), "TBB": ("sw15_091a", "sw15_097a", "sw14_119b"),
         "JOCASTA": ("sw14_114b", "sw16_133a"), "LAIUS": ("sw15_100a", "sw16_134a")}
SHIFT = [k for k in c.WRONG if abs(k) >= 600]                                  # CD9, list order
assert len(SHIFT) == 1202 and 0 not in SHIFT


# ---------- common C definitions (CD1-CD9) ----------

def trailing(x):
    """Mean of x[i-50..i] at every i (CD4); NaN before the first full window."""
    return np.r_[np.full(50, np.nan), np.convolve(x, np.ones(51) / 51, "valid")]


def tag_data(tag, p, pitch, codas):
    """CD4-CD6 for one tag: smoothed and trailing depth, pitch, speed, deep dives, coda starts."""
    zc = np.convolve(p, np.ones(51) / 51, "same")
    d0 = trailing(p)
    v = np.r_[np.full(100, np.nan), (d0[100:] - d0[:-100]) / 10]
    run = np.flatnonzero(np.diff(np.r_[0, zc >= 20, 0]))
    shallow = np.flatnonzero(zc < 10)
    dives = []
    for a, b in zip(run[::2], run[1::2]):
        if zc[a:b].max() >= 300:
            m = a + int(np.argmax(zc[a:b]))
            top = a + np.flatnonzero(zc[a:b] >= .8 * zc[m])
            k = np.searchsorted(shallow, b)
            dives.append((a, m, b, shallow[k] if k < len(shallow) else -1, top[0], top[-1]))
    a, m, b, s, bs, ae = np.array(dives, int).reshape(-1, 6).T
    nxt = np.r_[a[1:], -1]
    rec = {}
    for k in codas:
        rec.setdefault(k["rec"], []).append((k["start"], k["end"]))
    return SimpleNamespace(
        tag=tag, n=len(p), zc=zc, d0=d0, v=v, q0=trailing(np.degrees(pitch)),
        a=a, m=m, b=b, s=s, bs=bs, ae=ae, nxt=nxt, closed=(s >= 0) & (nxt > s),
        zb=np.array([np.median(zc[i:j + 1]) for i, j in zip(bs, ae)]),               # C3 bottom depth
        down=[np.fmax.accumulate(d0[i:j]) for i, j in zip(a, m)],                    # C3: first c with d0 >= x
        up=[np.fmin.accumulate(d0[i:j]) for i, j in zip(m, b)],                      # C2: first c with d0 <= x
        heard=np.array(sorted(k["start"] for k in codas if k["voice"] == "other" and k["n"] >= 3)),
        own=np.array(sorted(k["start"] for k in codas if k["voice"] == "wearer")),
        rec=np.array([(min(r)[0], max(e for _, e in r)) for r in rec.values()]).reshape(-1, 2))


def load(root):
    """CD1-CD3: codas and 10 Hz depth and pitch of the CD2 tags, cut before the listed releases."""
    import heard_call                       # RELEASE (common put experiments/ on the path)
    codas, T = c.codas(root), {}
    for tag in TAGS:
        x = c.sensors(root, tag)
        cut = 10 * (heard_call.RELEASE[tag[5:]] - 30) if tag[5:] in heard_call.RELEASE else len(x["p"])
        T[tag] = tag_data(tag, x["p"][:cut], x["pitch"][:cut], codas.get(tag, []))
    return T


def at(x, t, k):
    """Sorted sensor indices of coda starts moved by k s (CD9), and whether each is clear of the skips."""
    t = np.asarray(t, float) + k
    i = np.floor(10 * c.sensor_time(x.tag, t)).astype(int)
    o = np.argsort(i, kind="stable")
    return i[o], ~c.near_skip(x.tag, t)[o]


def count(i, lo, hi):
    """Number of sorted indices i in [lo, hi), elementwise over lo and hi."""
    return np.searchsorted(i, hi) - np.searchsorted(i, lo)


def excerpts(x, k):
    """REC excerpts (first coda start to last coda end) as sensor indices, moved with the codas."""
    return np.floor(10 * c.sensor_time(x.tag, x.rec + k)).astype(int)


# ---------- C1 ----------

SIGN = 1                                                    # a longer surface interval is better
PLANTS = [("L <- min(3600, 1.5 L)", lambda y: min(3600., 1.5 * y)), ("L <- L + 300 s", lambda y: y + 300.)]
LEAST = 10


def units(T, k, cap=3600, match=.25, below=-np.inf, own=False, excerpt=False):
    """Event SIs after an ascent [m, s) with a heard coda, and their matched comparisons; codas moved by k s."""
    us, tally = [], Counter()
    for x in T.values():
        i, ok = at(x, x.own if own else x.heard, k)
        if below > -np.inf:
            deep = x.zc[np.clip(i, 0, x.n - 1)] >= below
            i, ok = i[deep], ok[deep]
        tally["codas near a clock skip"] += int((~ok).sum())
        end = np.where(x.s >= 0, x.s, x.n)
        hit = count(i[ok], x.m, end) > 0
        free = x.closed & (count(i, x.m, end) == 0)
        if excerpt:
            span = excerpts(x, k)
            free &= [((span[:, 0] < s) & (span[:, 1] >= m)).any() for m, s in zip(x.m, x.s)]
        dur = x.s - x.a
        for e in np.flatnonzero(hit):
            if not x.closed[e]:
                tally["missing follow-up (no closed SI)"] += 1
                continue
            us.append(dict(tag=x.tag, dive=e, cap=cap, comps=np.flatnonzero(free & (abs(dur - dur[e]) <= match * dur[e]))))
    return us, tally


def outcome(T, u):
    """L = min(cap, SI length in s) for the event and its comparisons."""
    x = T[u["tag"]]
    L = np.minimum(u["cap"], (x.nxt - x.s) / 10)
    return L[u["dive"]], L[u["comps"]]


VARIANTS = [("cap 1,800 s", dict(cap=1800), SHIFT, None),
            ("matching +-40%", dict(match=.4), SHIFT, None),
            ("ascent window only below 30 m", dict(below=30), SHIFT, None),
            ("all 2,162 WRONG offsets", {}, c.WRONG, None),
            ("comparisons only with the ascent inside a marked excerpt", dict(excerpt=True), SHIFT, None)]


def report(T, us, real, null, shifts):
    """C1 extras: per-unit L, the 'already under way' flag and the S_own control."""
    gaps = []
    for u, (tag, y, ys) in zip([u for u in us if len(u["comps"]) >= 2], real):
        x = T[tag]
        speed = (x.d0[x.s] - x.d0[x.s - 1200]) / 120
        gaps.append(speed[u["dive"]] - speed[u["comps"]].mean())
        print(f"  {tag} dive {u['dive']}: L {y:.0f} s, comparisons' median {np.median(ys):.0f} s "
              f"(n {len(ys)}), U {U(y, ys, SIGN):.2f}")
    g = float(np.mean(gaps)) if gaps else np.nan
    print(f"Already under way: events' last-120-s ascent speed minus comparisons' {g:+.3f} m/s -> "
          f"{'FLAG' if abs(g) > .2 else 'no flag'} (limit 0.2)")
    own = S_of(outcomes(T, units(T, 0, own=True)[0], outcome), SIGN)[0]
    own_null = np.array([S_of(outcomes(T, units(T, k, own=True)[0], outcome), SIGN)[0] for k in shifts])
    heard = S_of(real, SIGN)[0]
    q95 = np.nanpercentile(null - own_null, 95) if np.isfinite(null - own_null).any() else np.nan
    print(f"S_own {own:.3f} (p {pval(own_null, own):.4f}); S_heard - S_own {heard - own:+.3f}, 95th percentile "
          f"under the shifts {q95:+.3f} -> {'specific to hearing' if heard - own > q95 else 'not specific to hearing'}")


# ---------- shared driver ----------

def U(y, ys, sign):
    """Outrank share with ties 0.5 (CD8); sign -1 when the smaller outcome is better."""
    d = sign * (y - np.asarray(ys, float))
    return float(np.mean(d > 0) + .5 * np.mean(d == 0))


def outcomes(T, us, f):
    """(tag, event outcome, comparison outcomes) for the units with at least 2 comparisons."""
    return [(u["tag"], *f(T, u)) for u in us if len(u["comps"]) >= 2]


def S_of(rows, sign, plant=None, keep=None):
    """S = mean over dates of the date's mean U (CD8), and the per-date means."""
    by = {}
    for tag, y, ys in rows:
        if keep is None or keep(tag):
            by.setdefault(tag[:8], []).append(U(plant(y) if plant else y, ys, sign))
    per = {d: float(np.mean(v)) for d, v in sorted(by.items())}
    return (float(np.mean(list(per.values()))) if per else np.nan), per


def pval(null, obs):
    null = np.asarray(null, float)
    return c.p_upper(null[np.isfinite(null)], obs) if np.isfinite(obs) else np.nan


def counts(T, us, tally):
    """Events, scored and abstained units per date; returns scored units and dates with any."""
    by = Counter((u["tag"][:8], len(u["comps"]) >= 2) for u in us)
    dates = sorted({t[:8] for t in T})
    for d in dates:
        print(f"  {d}: events {by[d, True] + by[d, False]}, scored {by[d, True]}, abstained {by[d, False]}")
    n, k = sum(by[d, True] for d in dates), sum(by[d, True] > 0 for d in dates)
    print(f"  all: events {len(us)}, scored {n} on {k} dates, abstained (< 2 comparisons) {len(us) - n}; "
          + "; ".join(f"{a} {b}" for a, b in sorted(tally.items())))
    return n, k


def calibrate(T, spec, shifts=SHIFT):
    t0 = time.time()
    print(f"{spec.ID} calibration on wrong clocks only. Eligible counts per date at the true clock "
          "(coda timing and dive shape only, no outcome read):")
    counts(T, *spec.units(T, 0))
    rows = [outcomes(T, spec.units(T, k)[0], spec.outcome) for k in shifts]
    null = np.array([S_of(r, spec.SIGN)[0] for r in rows])
    ok = np.isfinite(null)
    n_u = np.array([len(r) for r in rows])
    n_d = np.array([len({t[:8] for t, _, _ in r}) for r in rows])
    full = (n_u >= spec.LEAST) & (n_d >= 5)
    print(f"Null over {len(shifts)} shifts |k| >= 600 s: {ok.sum()} with scored units; S mean {null[ok].mean():.3f}, "
          f"sd {null[ok].std():.3f}, 5/50/95% {np.percentile(null[ok], [5, 50, 95]).round(3).tolist()}, "
          f"max {null[ok].max():.3f}; {len(np.unique(null[ok].round(9)))} distinct values, "
          f"{np.mean(null[ok] >= null[ok].max() - 1e-9):.3f} of draws tied at the max")
    print(f"  scored units per shift: median {np.median(n_u):.0f} (range {n_u.min()}-{n_u.max()}); dates: median "
          f"{np.median(n_d):.0f} (range {n_d.min()}-{n_d.max()}); share meeting the minimum ({spec.LEAST} units on "
          f"5 dates) {full.mean():.2f}")
    pseudo = list(range(0, len(shifts), 3))
    p0 = np.array([pval(np.delete(null, j), null[j]) for j in pseudo])
    print(f"Pseudo-real clocks SHIFT[::3]: {len(pseudo)}, each against the other {len(shifts) - 1}; "
          f"unplanted false-positive share p <= .05: {np.mean(p0 <= .05):.3f}")
    for label, f in spec.PLANTS:
        pp = np.array([pval(np.delete(null, j), S_of(rows[j], spec.SIGN, plant=f)[0]) for j in pseudo])
        sub = full[pseudo]
        print(f"Planted {label}: power at p <= .05 {np.mean(pp <= .05):.3f}, at p <= .0017 "
              f"{np.mean(pp <= .0017):.3f}; at p <= .05 among the {sub.sum()} meeting the minimum "
              f"{np.mean(pp[sub] <= .05):.3f}")
    print(f"Runtime {time.time() - t0:.0f} s")


def score(T, spec, shifts=SHIFT):
    t0, sign = time.time(), spec.SIGN
    us, tally = spec.units(T, 0)
    print(f"{spec.ID} score at the true clock. Counts per date:")
    n, k = counts(T, us, tally)
    real = outcomes(T, us, spec.outcome)
    S, per = S_of(real, sign)
    rows = [outcomes(T, spec.units(T, s)[0], spec.outcome) for s in shifts]

    def p_for(keep):
        return pval([S_of(r, sign, keep=keep)[0] for r in rows], S_of(real, sign, keep=keep)[0])

    null = np.array([S_of(r, sign)[0] for r in rows])
    p = pval(null, S)
    print(f"S {S:.4f}, one-sided p {p:.4f} from {np.isfinite(null).sum()} null draws (null median "
          f"{np.nanmedian(null):.3f})")
    if np.isfinite(null).sum() < 999:
        print(f"  NOTE: only {np.isfinite(null).sum()} of {len(shifts)} draws have scored units (shared rule asks for "
              f"999); p is conditional on those")
    for d, v in per.items():
        print(f"  {d}: mean U {v:.3f} (units {sum(t[:8] == d for t, _, _ in real)}), "
              f"p {p_for(lambda t, d=d: t[:8] == d):.4f}")
    lodo = {d: p_for(lambda t, d=d: t[:8] != d) for d in per} if len(per) > 1 else {}
    for d, v in lodo.items():
        print(f"  without {d}: p {v:.4f}")
    for name, tags in NAMES.items():
        print(f"  without wearer {name}: p {p_for(lambda t, tags=tags: t not in tags):.4f}")
    direction = sum(v > .5 for v in per.values())
    spec.report(T, us, real, null, shifts)
    print("Sensitivity after the score (no vote):")
    for label, opt, shifts, keep in spec.VARIANTS:
        r0 = outcomes(T, spec.units(T, 0, **opt)[0], spec.outcome)
        nv = [S_of(outcomes(T, spec.units(T, s, **opt)[0], spec.outcome), sign, keep=keep)[0] for s in shifts]
        sv = S_of(r0, sign, keep=keep)[0]
        print(f"  {label}: S {sv:.4f}, p {pval(nv, sv):.4f} ({len(nv)} shifts), "
              f"units {sum(keep is None or keep(t) for t, _, _ in r0)}")
    lodo_max = f"{max(lodo.values()):.4f}" if lodo else "NA"
    abstain = "yes" if n < spec.LEAST or k < 5 else "no"
    print(f"Runtime {time.time() - t0:.0f} s")
    print(f"RESULT {spec.ID} p={p:.4f} lodo_max={lodo_max} direction={direction}/{len(per)} units={n} "
          f"abstain={abstain}")


def main(spec):
    if len(sys.argv) != 3 or sys.argv[2] not in ("--selftest", "--calibrate", "--score"):
        sys.exit(f"usage: {Path(sys.argv[0]).name} D --selftest | --calibrate | --score")
    t0 = time.time()
    if sys.argv[2] == "--selftest":
        spec.selftest()
        print(f"{spec.ID} selftest ok ({time.time() - t0:.0f} s)")
        return
    T = load(sys.argv[1])
    print(f"Loaded {len(T)} tags in {time.time() - t0:.0f} s")
    (calibrate if sys.argv[2] == "--calibrate" else score)(T, spec)


# ---------- self-test helpers (also used by c2.py and c3.py) ----------

def fake(tag, knots, heard=(), own=()):
    """Self-test tag: depth through (time s, depth m) knots at 10 Hz, flat pitch, codas at the given times."""
    t, z = np.array(knots, float).T
    p = np.interp(np.arange(int(t[-1] * 10)) / 10, t, z)
    cod = [dict(start=s, end=s + 1, n=5, voice="other", rec=f"r{j}") for j, s in enumerate(heard)]
    cod += [dict(start=s, end=s + 1, n=5, voice="wearer", rec=f"w{j}") for j, s in enumerate(own)]
    return tag_data(tag, p, np.zeros_like(p), cod)


def draw(rng, lo, hi, every=1500.):
    """Coda times at random, one per `every` s on average, in [lo, hi)."""
    return list(rng.uniform(lo, hi, rng.poisson(max(hi - lo, 0) / every)))


def driver_check(spec, T):
    """Run --calibrate and --score on synthetic tags; calibration must never read an outcome at the true clock.
    Returns the fields of the RESULT line."""
    def units(T, k, **opt):
        us, tally = spec.units(T, k, **opt)
        return [dict(u, k=k) for u in us], tally

    def outcome(T, u):
        assert u["k"] != 0 or not blind, "calibration read an outcome at the true clock"
        return spec.outcome(T, u)

    guard = SimpleNamespace(**{a: getattr(spec, a) for a in ("ID", "SIGN", "PLANTS", "LEAST", "report")},
                            units=units, outcome=outcome, VARIANTS=[(a, o, s[::24], k) for a, o, s, k in spec.VARIANTS])
    out = io.StringIO()
    with contextlib.redirect_stdout(out):          # fewer shifts, to keep it quick
        blind = True
        calibrate(T, guard, SHIFT[::6])
        blind = False
        score(T, guard, SHIFT[::6])
    text = out.getvalue()
    assert "Planted" in text and "RESULT" in text, text
    return dict(f.split("=") for f in text.strip().splitlines()[-1].split()[2:])


def selftest():
    # one dive by hand: 100 s at the surface, 1 m/s to 450 m, deepening to 500 m over 300 s, back at 1 m/s
    x = fake("sw90_000a", [(0, 0), (100, 0), (550, 450), (850, 500), (1350, 0), (1600, 0)])
    assert len(x.a) == 1 and abs(x.a[0] - 1200) <= 2 and abs(x.m[0] - 8482) <= 3 and abs(x.b[0] - 13300) <= 2
    assert abs(x.s[0] - 13400) <= 2 and abs(x.bs[0] - 4998) <= 3 and abs(x.ae[0] - 9502) <= 3 and not x.closed[0]
    assert abs(x.v[3000] - 1) < 1e-9 and abs(x.d0[3000] - 197.5) < 1e-6
    i, ok = at(SimpleNamespace(tag="sw15_091a"), [6420., 7000.], 0)
    assert list(i) == [64200, int(10 * (7000 - 11.23))] and list(ok) == [False, True]
    # Synthetic tags: random codas; after an ascent [m, s) with a coda the surface interval is 1,500 s
    # ('linked') or as long as any other (300-900 s).
    for linked in (True, False):
        rng, T = np.random.default_rng(11), {}
        for g in range(6):
            knots, heard = [(0, 0), (400, 0)], []
            for _ in range(16):
                t0, t1, t2 = dive(knots, rng.uniform(750, 900), rng.uniform(1200, 1600))
                new = [h for h in draw(rng, t0, t2) if min(abs(h - t1), abs(h - t2)) > 20]
                event = any(t1 < h < t2 for h in new)
                si = 1500 if event and linked else rng.uniform(300, 900)
                heard += new + [h for h in draw(rng, t2, t2 + si) if h > t2 + 20]
                knots.append((t2 + si, 0))
            T[f"sw9{g}_001a"] = fake(f"sw9{g}_001a", knots, heard)
        me = sys.modules[__name__]
        if linked:
            r = driver_check(me, T)
            assert float(r["p"]) <= .01 and r["direction"] == "6/6" and r["abstain"] == "no", r
            assert S_of(outcomes(T, units(T, 0)[0], outcome), SIGN)[0] == 1.0
        else:
            S = S_of(outcomes(T, units(T, 0)[0], outcome), SIGN)[0]
            null = [S_of(outcomes(T, units(T, k)[0], outcome), SIGN)[0] for k in SHIFT[::6]]
            assert pval(null, S) > .05, (S, pval(null, S))


def dive(knots, z, bottom, up=1.2, down=1.2, change=None):
    """Self-test: append one deep dive from the surface (descent, a bottom that deepens by 50 m, ascent).
    change=(depth, speed) sets a new ascent speed from that depth up. Returns descent start, deepest, surfacing."""
    t0 = knots[-1][0]
    knots += [(t0 + (z - 50) / down, z - 50), (t0 + (z - 50) / down + bottom, z)]
    t1 = knots[-1][0]
    if change:
        t = t1 + (z - change[0]) / up
        knots += [(t, change[0]), (t + change[0] / change[1], 0)]
    else:
        knots.append((t1 + z / up, 0))
    return t0, t1, knots[-1][0]


if __name__ == "__main__":
    main(sys.modules[__name__])
