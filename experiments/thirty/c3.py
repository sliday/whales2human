"""C3 · Heard codas during the descent and the depth of that dive.

Plan: thirty/plans.md, section C3 (frozen 2026-12-22); shared rules in ../thirty-plan.md.
The common C definitions (CD1-CD10) and the calibrate/score driver are in c1.py.

  OMP_NUM_THREADS=1 python -I c3.py D --selftest | --calibrate | --score

Choices made before scoring
- All shared choices listed in c1.py (clock shift, skips, abstention, null draws without units,
  per-date and leave-one-date-out p, CD10 power, wearer names, excerpts) apply here too.
- Tags qualify with at least 3 deep dives (CD5, all runs counted).
- Eligible coda: heard (CD6), clear of the skips, with a <= i < bs of a deep dive,
  20 <= d0(i) <= 200, v(i) >= 0.3 and i >= 100 (v exists only from index 150). The first such
  coda of each descent makes the unit.
- A dive whose run of zc >= 20 reaches the record end or release cut has an unfinished bottom
  phase: as an event it is 'missing follow-up', and it is never a comparison.
- Comparisons: every other finished deep dive j, c = first index in [a_j, m_j) with
  d0(c) >= d0(i), kept if |v(c) - v(i)| <= 0.4, |q0(c) - q0(i)| <= 15 degrees (NaN pitch
  fails) and no heard coda at all (skips included) in [a_j, c].
- Zb = median zc over [bs, ae], inclusive; plants act on the event's Zb.
- 'Already under way': mean over scored units of [v(i) - v(i-300)] minus the mean of
  [v(c) - v(c-300)] over its comparisons; the flag fires below -0.1 m/s (already slowing).
- After-score variant 'comparisons within +-3 h' keeps |c - i| <= 108,000 samples; 'no wearer
  coda in the previous 60 s' drops heard codas with a wearer coda in [i - 600, i) before the
  first eligible coda is chosen.

Deviations from the plan
- Shared rule 'a null of at least 999 draws': all 1,202 CD9 shifts are computed, but only
  601 give a scored unit on this data (see --calibrate). p is conditional on those draws
  (smallest possible p 1/602). No offsets were added, to keep CD9 as frozen.
  On this data no coda moved earlier lands in a descent, so the usable draws are the positive
  shifts, most with a single unit. Three draws reach S = 1.0, so p cannot fall below about
  .0066 and the test cannot pass the Holm floor (.0017).
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c1  # noqa: E402  common C definitions and the driver
import common as c  # noqa: E402
from c1 import SHIFT, at, count  # noqa: E402

ID = "C3"
SIGN = -1                                                   # a shallower bottom is better
PLANTS = [("Zb <- 0.85 Zb", lambda y: .85 * y), ("Zb <- Zb - 50 m", lambda y: y - 50.)]
LEAST = 12


def units(T, k, tol=.4, band=(20, 200), quiet=0, hours=None, top=False):
    """Descents with their first eligible heard coda and matched moments on the tag's other descents."""
    us, tally = [], Counter()
    for x in T.values():
        if len(x.a) < 3:
            continue
        heard, ok = at(x, x.heard, k)
        tally["codas near a clock skip"] += int((~ok).sum())
        i = heard[ok & (heard >= 100) & (heard < x.n)]
        i = i[(x.v[i] >= .3) & (x.d0[i] >= band[0]) & (x.d0[i] <= band[1])]
        if quiet:
            i = i[count(at(x, x.own, k)[0], i - 10 * quiet, i) == 0]
        d = np.searchsorted(x.a, i, "right") - 1            # the dive that started at or before i
        good = d >= 0
        good[good] = i[good] < x.bs[d[good]]
        done = x.b < x.n
        for e, i0 in zip(*np.unique(d[good], return_index=True)):
            i0 = i[good][i0]
            if not done[e]:
                tally["missing follow-up (bottom phase not finished)"] += 1
                continue
            comps = []
            for j in np.flatnonzero(done):
                q = np.searchsorted(x.down[j], x.d0[i0])    # first index with d0 >= d0(i)
                if j == e or q == len(x.down[j]):
                    continue
                cc = x.a[j] + q
                if (abs(x.v[cc] - x.v[i0]) <= tol and abs(x.q0[cc] - x.q0[i0]) <= 15
                        and count(heard, x.a[j], cc + 1) == 0 and (hours is None or abs(cc - i0) <= hours * 36000)):
                    comps.append((j, cc))
            us.append(dict(tag=x.tag, dive=e, i=i0, top=top, comps=comps))
    return us, tally


def outcome(T, u):
    """Bottom depth Zb (or the maximum depth zc[m]) of the event dive and of its comparison dives."""
    x = T[u["tag"]]
    z = x.zc[x.m] if u["top"] else x.zb
    return z[u["dive"]], z[[j for j, _ in u["comps"]]]


VARIANTS = [("maximum depth zc[m] instead of the median bottom depth", dict(top=True), SHIFT, None),
            ("comparisons within +-3 h", dict(hours=3), SHIFT, None),
            ("depth band 20 to 100 m", dict(band=(20, 100)), SHIFT, None),
            ("no wearer coda in the previous 60 s", dict(quiet=60), SHIFT, None),
            ("all 2,162 WRONG offsets", {}, c.WRONG, None)]


def report(T, us, real, null, shifts):
    """Per-unit Zb and the 'already under way' flag."""
    gaps = []
    for u, (tag, y, ys) in zip([u for u in us if len(u["comps"]) >= 2], real):
        x, i = T[tag], u["i"]
        gaps.append(x.v[i] - x.v[i - 300] - np.mean([x.v[cc] - x.v[cc - 300] for _, cc in u["comps"]]))
        print(f"  {tag} dive {u['dive']}: coda at {x.d0[i]:.0f} m, Zb {y:.0f} m, comparisons' median "
              f"{np.median(ys):.0f} m (n {len(ys)}), U {c1.U(y, ys, SIGN):.2f}")
    g = float(np.mean(gaps)) if gaps else np.nan
    print(f"Already under way: events' v(i) - v(i-300) minus comparisons' {g:+.3f} m/s -> "
          f"{'FLAG' if g < -.1 else 'no flag'} (limit -0.1)")


def selftest():
    # Synthetic tags: descents at 1.2 m/s, random codas; in the 'linked' world a dive with an
    # eligible coda in its descent levels off at 500 m instead of 850-950 m.
    me = sys.modules[__name__]
    for linked in (True, False):
        rng, T = np.random.default_rng(3), {}
        for g in range(6):
            knots, heard = [(0, 0), (400, 0)], []
            for _ in range(16):
                t0 = knots[-1][0]
                early = [h for h in c1.draw(rng, t0, t0 + 190, 400.) if not 10 < h - t0 < 30 and h - t0 < 150]
                event = any(h - t0 > 30 for h in early)             # eligible: about 36 to 180 m
                z = 500 if event and linked else rng.uniform(850, 950)
                _, t1, t2 = c1.dive(knots, z, rng.uniform(1200, 1600))
                si = rng.uniform(300, 900)
                heard += early + c1.draw(rng, t0 + 190, t2 + si)
                knots.append((t2 + si, 0))
            T[f"sw9{g}_001a"] = c1.fake(f"sw9{g}_001a", knots, heard)
        if linked:
            r = c1.driver_check(me, T)
            assert float(r["p"]) <= .01 and r["direction"] == "6/6" and r["abstain"] == "no", r
        else:
            S = c1.S_of(c1.outcomes(T, units(T, 0)[0], outcome), SIGN)[0]
            null = [c1.S_of(c1.outcomes(T, units(T, k)[0], outcome), SIGN)[0] for k in SHIFT[::6]]
            assert c1.pval(null, S) > .05, (S, c1.pval(null, S))


if __name__ == "__main__":
    c1.main(sys.modules[__name__])
