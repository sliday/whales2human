"""C2 · Time to reach the surface after a heard coda during the ascent.

Plan: thirty/plans.md, section C2 (frozen 2026-12-22); shared rules in ../thirty-plan.md.
The common C definitions (CD1-CD10) and the calibrate/score driver are in c1.py.

  OMP_NUM_THREADS=1 python -I c2.py D --selftest | --calibrate | --score

Choices made before scoring
- All shared choices listed in c1.py (clock shift, skips, abstention, null draws without units,
  per-date and leave-one-date-out p, CD10 power, wearer names, excerpts) apply here too.
- Eligible coda: heard (CD6), clear of the skips, with m < i < b of a deep dive, v(i) <= -0.3,
  30 <= d0(i) <= 600 and i >= 100 (v exists only from index 150). The first such coda of each
  ascent makes the unit.
- A unit whose dive has no surfacing (record end or release cut) is 'missing follow-up'.
- Comparisons: every other deep dive j with a surfacing, c = first index in [m_j, b_j) with
  d0(c) <= d0(i), kept if |v(c) - v(i)| <= 0.4. As the plan says, other dives are not
  excluded for holding heard codas (unlike C1 and C3).
- A = min(1200, (s - i) / 10) s for the event, min(1200, (s_j - c) / 10) for comparisons;
  plants act on the capped event value. Because c is the first sample at or above the event's
  depth, a comparison has on average about 0.05 s less to go; this tilts near-ties against the
  event (conservative), and the shift null carries the same tilt.
- 'Already under way': mean over scored units of [v(i) - v(i-300)] minus the mean of
  [v(c) - v(c-300)] over its comparisons; the flag fires below -0.2 m/s (already speeding up
  upward).
- After-score variant 'no wearer coda in the previous 60 s' drops heard codas with a wearer
  coda in [i - 600, i) before the first eligible coda is chosen. 'Comparisons inside marked
  excerpts only' keeps comparison moments c that lie inside a REC excerpt (moved with the
  codas). 'Without 2 March 2015' leaves out sw15_061 from both the score and the null.

Deviations from the plan
- Shared rule 'a null of at least 999 draws': all 1,202 CD9 shifts are computed, but only
  809 give a scored unit on this data (see --calibrate). p is conditional on those draws
  (smallest possible p 1/810). No offsets were added, to keep CD9 as frozen.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c1  # noqa: E402  common C definitions and the driver
import common as c  # noqa: E402
from c1 import SHIFT, at, count, excerpts  # noqa: E402

ID = "C2"
SIGN = -1                                                   # reaching the surface sooner is better
PLANTS = [("A <- 0.8 A", lambda y: .8 * y), ("A <- max(0, A - 30 s)", lambda y: max(0., y - 30))]
LEAST = 10


def units(T, k, tol=.4, band=(30, 600), quiet=0, excerpt=False):
    """Ascents with their first eligible heard coda and comparison moments on the tag's other ascents."""
    us, tally = [], Counter()
    for x in T.values():
        i, ok = at(x, x.heard, k)
        tally["codas near a clock skip"] += int((~ok).sum())
        i = i[ok & (i >= 100) & (i < x.n)]
        i = i[(x.v[i] <= -.3) & (x.d0[i] >= band[0]) & (x.d0[i] <= band[1])]
        if quiet:
            i = i[count(at(x, x.own, k)[0], i - 10 * quiet, i) == 0]
        d = np.searchsorted(x.m, i) - 1                     # the dive whose deepest sample comes before i
        good = d >= 0
        good[good] = i[good] < x.b[d[good]]
        span = excerpts(x, k)
        for e, i0 in zip(*np.unique(d[good], return_index=True)):
            i0 = i[good][i0]
            if x.s[e] < 0:
                tally["missing follow-up (no surfacing)"] += 1
                continue
            comps = []
            for j in np.flatnonzero(x.s >= 0):
                q = np.searchsorted(-x.up[j], -x.d0[i0])    # first index with d0 <= d0(i)
                if j == e or q == len(x.up[j]):
                    continue
                cc = x.m[j] + q
                if abs(x.v[cc] - x.v[i0]) <= tol and (not excerpt or ((span[:, 0] <= cc) & (span[:, 1] >= cc)).any()):
                    comps.append((j, cc))
            us.append(dict(tag=x.tag, dive=e, i=i0, comps=comps))
    return us, tally


def outcome(T, u):
    """Remaining ascent time A, capped at 1,200 s, for the event and its comparisons."""
    x = T[u["tag"]]
    return min(1200., (x.s[u["dive"]] - u["i"]) / 10), np.array([min(1200., (x.s[j] - cc) / 10) for j, cc in u["comps"]])


VARIANTS = [("speed tolerance 0.3 m/s", dict(tol=.3), SHIFT, None),
            ("depth band 50 to 600 m", dict(band=(50, 600)), SHIFT, None),
            ("no wearer coda in the previous 60 s", dict(quiet=60), SHIFT, None),
            ("comparisons inside marked excerpts only", dict(excerpt=True), SHIFT, None),
            ("all 2,162 WRONG offsets", {}, c.WRONG, None),
            ("without 2 March 2015 (sw15_061)", {}, SHIFT, lambda t: t[:8] != "sw15_061")]


def report(T, us, real, null, shifts):
    """Per-unit A and the 'already under way' flag."""
    gaps = []
    for u, (tag, y, ys) in zip([u for u in us if len(u["comps"]) >= 2], real):
        x, i = T[tag], u["i"]
        gaps.append(x.v[i] - x.v[i - 300] - np.mean([x.v[cc] - x.v[cc - 300] for _, cc in u["comps"]]))
        print(f"  {tag} dive {u['dive']}: coda at {x.d0[i]:.0f} m, A {y:.0f} s, comparisons' median "
              f"{np.median(ys):.0f} s (n {len(ys)}), U {c1.U(y, ys, SIGN):.2f}")
    g = float(np.mean(gaps)) if gaps else np.nan
    print(f"Already under way: events' v(i) - v(i-300) minus comparisons' {g:+.3f} m/s -> "
          f"{'FLAG' if g < -.2 else 'no flag'} (limit -0.2)")


def selftest():
    # Synthetic tags: ascents at 0.8-1.2 m/s, random codas; in the 'linked' world the ascent speeds up
    # to 2 m/s from the first eligible coda on. (With identical noise-free ascents every comparison
    # moment, the first sample at or above the event's depth, would have up to 0.1 s less to go.)
    me = sys.modules[__name__]
    for linked in (True, False):
        rng, T = np.random.default_rng(5), {}
        for g in range(6):
            knots, heard = [(0, 0), (400, 0)], []
            for _ in range(16):
                z, bottom, up = rng.uniform(750, 900), rng.uniform(1200, 1600), rng.uniform(.8, 1.2)
                t0 = knots[-1][0]
                t1 = t0 + (z - 50) / 1.2 + bottom
                rise = sorted(c1.draw(rng, t1, t1 + z / up))
                first = [h for h in rise if h > t1 + 20 and 40 <= z - up * (h - t1) <= 590][:1]
                change = (z - up * (first[0] - t1), 2.) if first and linked else None
                t0, t1, t2 = c1.dive(knots, z, bottom, up=up, change=change)
                heard += c1.draw(rng, t0, t1) + [h for h in rise if h <= (first[0] if change else t2)]
                if change:
                    heard += c1.draw(rng, first[0] + 1, t2)
                si = rng.uniform(300, 900)
                heard += c1.draw(rng, t2, t2 + si)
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
