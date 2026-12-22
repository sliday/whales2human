"""C4 · A partner's codas and the recipient's next dive-phase change (two tags, wrong clocks).

Frozen plan: thirty/plans.md, section C4. Shared rules: ../thirty-plan.md. Data D as in common.py.
  OMP_NUM_THREADS=1 python -I c4.py D --selftest     synthetic data with a known answer
  OMP_NUM_THREADS=1 python -I c4.py D --calibrate    counts, wrong-clock null, planted effect
  OMP_NUM_THREADS=1 python -I c4.py D --score        the score, once
This file also holds the common C definitions (CD3-CD10) and the scoring helpers used by c5.py and c6.py.

Choices made before scoring
- Episodes have exclusive ends: descent [a, bs), bottom [bs, ae+1), ascent [ae+1, s), SI [s_k, a(k+1)).
  A descent that starts at the first sample is censored. Every episode must end inside the record,
  after the release cut (CD3). Episodes before B's first departure are not episodes.
- (Review fix, before scoring.) A deep dive whose run of zc >= 20 reaches the record end or release
  cut is censored: its descent and bottom are not episodes and its bs and ae+1 are not phase changes
  (S_move, 'B changed first'). Before the fix they were kept, with a bottom 'ending' at the cut, on
  12 tags including the receivers 119a, 119b, 078a, 078b and 090b. Its departure a stays a change.
- The unit is the B episode. On 19 March 2015 two callers can hit one 078 episode: the earliest
  eligible coda of either counts.
- Exclusions are fixed on A's coda times at the true pair clock and kept for every wrong clock:
  double credit (51 codas), 30 s around the 078c and 091a skips on either tag, the 078c side after
  16,316 s. The shared-click rule of thirty-plan.md is not applied in the primary score: C4 uses no
  click list (predictor = codas, outcome = S06), its plan does not name the rule, its eligible counts
  were made without it, and the double-credit rule is its coda-level counterpart. Leaving out A codas
  within 30 s of a click listed on both tags is a no-vote check after the score.
- Wrong clock k replaces off by off + k: t_B = t_A - (off + k) when A is first in the PAIRS key,
  t_A + off + k when second. B's sensor index is floor(10 x common.sensor_time(B, t_B)).
- S_move events: the starts of A's phases (a, bs, ae+1, s) from A's S06, put on A's click clock
  (the inverse of common.sensor_time) and then treated exactly like A's codas, same exclusions.
- 'Already under way': B's v(i) - v(i-300) at the event minus the comparisons' mean at their
  matched moments (start_j + el), signed toward the next phase: + in SI (going down), - in descent
  (levelling off), bottom (going up) and ascent (rising faster). The flag fires above 0.2 m/s.
- 'B changed first': B's episode ends at or before A's next phase change (A's S06, at the true
  clock, on B's sensor clock). Units with no later A phase change are left out of that share.
- Null draws whose wrong clock gives no unit at all are dropped from the null (counted and printed).
- Planted check (CD10): R_event <- 0.75 x R_event at each of SHIFT[::3], scored against the other
  1,201 unplanted wrong clocks. Power is the share with p <= .05 (and with p <= .0017).
- No-vote checks printed after the score (plan 'Sensitivity, after scoring'): all 2,162 WRONG,
  without 19 March 2015 (078), only A codas also marked 'other' on B, S per phase; and without
  A codas within 30 s of shared clicks (see above).

Calibration note (wrong clocks only, before scoring)
- sw14_119 has no unit at the true clock (as the plan found) but has units at many wrong clocks,
  with a high mean U there (.67 after the review fix). It lifts the null mean of S to .530, which makes the test conservative.

Deviations from the plan
- None in the primary score. The shared-click rule (thirty-plan.md) is reported as a no-vote check
  only; with it, 29 more A codas go and 27 episodes are scored instead of 29. The plan counted 30 scored
  episodes; one of them (090) was the censored descent removed by the review fix above.
"""
import contextlib
import io
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from heard_call import RELEASE  # noqa: E402  (CD3 release times; common puts experiments/ on the path)

SHIFT = [k for k in c.WRONG if abs(k) >= 600]       # CD9: 1,202 wrong clocks, list order
PSEUDO = list(range(0, len(SHIFT), 3))               # CD10: SHIFT[::3] as pseudo-real
CD2 = ("sw14_106a sw14_106b sw14_114b sw14_119a sw14_119b sw15_061b sw15_078a sw15_078b sw15_078c sw15_085a "
       "sw15_090a sw15_090b sw15_091a sw15_091b sw15_097a sw15_100a sw15_100b sw16_103a sw16_115b sw16_133a "
       "sw16_134a").split()
CUT_078C = 16316.0
W = np.ones(51) / 51


# ---------- common C definitions ----------

def motion(p, pitch):
    """CD4 from 10 Hz depth (m) and pitch (rad): zc centred; d0, q0 (degrees) trailing 51; v m/s, + down."""
    n = len(p)
    d0, q0 = np.convolve(p, W)[:n], np.convolve(np.degrees(pitch), W)[:n]
    d0[:50] = q0[:50] = np.nan
    v = np.r_[np.full(100, np.nan), d0[100:] - d0[:-100]] / 10
    t = dict(n=n, zc=np.convolve(p, W, "same"), d0=d0, q0=q0, v=v)
    t["dives"] = dives(t["zc"])
    return t


def track(root, tag):
    """CD3-CD5 for one tag, S06 cut 30 s before a listed release."""
    x = c.sensors(root, tag)
    cut = 10 * (RELEASE[tag[5:]] - 30) if tag[5:] in RELEASE else None
    return motion(x["p"][:cut], x["pitch"][:cut])


def runs(mask):
    d = np.diff(np.r_[0, mask.astype(np.int8), 0])
    return np.flatnonzero(d == 1), np.flatnonzero(d == -1)


def dives(zc):
    """CD5: deep dives (a, m, b, s, bs, ae); s is None when the surfacing is not recorded."""
    out, shallow = [], np.flatnonzero(zc < 10)
    for a, b in zip(*runs(zc >= 20)):
        m = a + int(np.argmax(zc[a:b]))
        if zc[m] < 300:
            continue
        k = np.searchsorted(shallow, b)
        deep = a + np.flatnonzero(zc[a:b] >= .8 * zc[m])
        out.append((a, m, b, int(shallow[k]) if k < len(shallow) else None, int(deep[0]), int(deep[-1])))
    return out


def heard(tag, cds):
    """CD6: sensor indices of heard codas (Focal 0.0, n >= 3, not within 30 s of a clock skip)."""
    t = [x["start"] for x in cds if x["voice"] == "other" and x["n"] >= 3 and not c.near_skip(tag, x["start"])]
    return np.floor(10 * c.sensor_time(tag, t)).astype(int)


def wearer(tag, cds):
    """Sensor indices of the wearer's own codas (Focal 1.0)."""
    return np.floor(10 * c.sensor_time(tag, [x["start"] for x in cds if x["voice"] == "wearer"])).astype(int)


def excerpts(tag, cds):
    """Marked stretches: first start to last end of the codas in each S19A REC, as sensor indices."""
    span = {}
    for x in cds:
        a, b = span.get(x["rec"], (x["start"], x["end"]))
        span[x["rec"]] = min(a, x["start"]), max(b, x["end"])
    return [tuple(np.floor(10 * c.sensor_time(tag, ab)).astype(int)) for ab in span.values()]


# ---------- scoring helpers shared by C4-C6 ----------

def outrank(ev, comps, lower=True):
    """CD8: share of comparisons the event beats, ties 0.5."""
    comps = np.asarray(comps, float)
    win = comps > ev if lower else comps < ev
    return np.mean(win) + .5 * np.mean(comps == ev)


def per_date(units, dates, f):
    """Mean of f(unit) per date, nan where a date has no unit."""
    by = defaultdict(list)
    for u in units:
        by[u["date"]].append(f(u))
    return np.array([np.mean(by[d]) if by[d] else np.nan for d in dates])


def S(m):
    """Mean over the dates that have units (last axis); nan if none."""
    m = np.atleast_2d(m)
    n = np.isfinite(m).sum(-1)
    return np.where(n > 0, np.nansum(m, -1) / np.maximum(n, 1), np.nan)


def p_of(null, obs):
    null = np.asarray(null)
    return c.p_upper(null[np.isfinite(null)], obs)


def describe(name, null):
    x = null[np.isfinite(null)]
    print(f"  null {name}: {len(x)} draws (dropped {len(null) - len(x)} without units), mean {x.mean():.4f}, "
          f"sd {x.std():.4f}, 5% {np.quantile(x, .05):.4f}, 50% {np.median(x):.4f}, 95% {np.quantile(x, .95):.4f}, "
          f"99.83% {np.quantile(x, .9983):.4f}, max {x.max():.4f}")


def power(null_s, planted, label, pseudo=PSEUDO):
    """Each pseudo-real wrong clock (positions `pseudo` in the null) against the other draws; share with p <= .05."""
    p = np.array([p_of(np.delete(null_s, j), s) for j, s in zip(pseudo, planted)])
    ok = np.isfinite(planted)
    print(f"  {label}: {ok.sum()} pseudo-real draws, mean S {np.nanmean(planted):.4f}, "
          f"p <= .05 in {np.mean(p[ok] <= .05):.1%}, p <= .0017 in {np.mean(p[ok] <= .0017):.1%}")
    return np.mean(p[ok] <= .05)


def verdict(test, obs, null, dates, n_units, enough, label="score"):
    """Score, p, per-date p, leave-one-date-out p and direction from per-date rows."""
    s, p = S(obs)[0], p_of(S(null), S(obs)[0])
    print(f"{label}: S {s:.4f}, p {p:.4f} from {np.isfinite(S(null)).sum()} wrong draws")
    have = [j for j in range(len(dates)) if np.isfinite(obs[j])]
    lodo = []
    for j in have:
        keep = [x for x in range(len(dates)) if x != j]
        pl = p_of(S(null[:, keep]), S(obs[keep])[0]) if len(have) > 1 else np.nan
        lodo.append(pl)
        print(f"  {dates[j]}: S {obs[j]:.4f}, alone p {p_of(null[:, j], obs[j]):.4f}, without it p {pl:.4f}")
    k = sum(obs[j] > .5 for j in have)
    lo = f"{max(lodo):.4f}" if len(have) > 1 else "NA"
    if test:
        print(f"RESULT {test} p={p:.4f} lodo_max={lo} direction={k}/{len(have)} units={n_units} "
              f"abstain={'no' if enough else 'yes'}")
    return s, p


def by_wearer(units, dates, names, null_units, f):
    """Leave-one-wearer-out p (by S19A Name)."""
    for name in sorted(set(names.values())):
        def keep(us):
            return [u for u in us if names[u["tag"]] != name]
        o = per_date(keep(units), dates, f)
        nl = np.array([per_date(keep(us), dates, f) for us in null_units])
        if np.isfinite(o).any():
            print(f"  without wearer {name}: S {S(o)[0]:.4f}, p {p_of(S(nl), S(o)[0]):.4f}")


# ---------- C4 ----------

PHASES = ("SI", "descent", "bottom", "ascent")
TOWARD = {"SI": 1, "descent": -1, "bottom": -1, "ascent": -1}   # sign of v change that leads to the next phase


def episodes(t):
    """Complete C4 episodes of one tag as arrays start, end (exclusive), phase index."""
    out, dv = [], t["dives"]
    for k, (a, m, b, s, bs, ae) in enumerate(dv):
        if b < t["n"]:                                  # a run cut by the record end has no CD5 bottom: censored
            if a > 0:
                out.append((a, bs, 1))
            out.append((bs, ae + 1, 2))
        if s is not None:
            out.append((ae + 1, s, 3))
            if k + 1 < len(dv) and s < dv[k + 1][0]:
                out.append((s, dv[k + 1][0], 0))
    e = np.array([x for x in out if x[1] < t["n"]], int).reshape(-1, 3)
    e = e[np.argsort(e[:, 0])]
    return dict(start=e[:, 0], end=e[:, 1], phase=e[:, 2])


def changes(t):
    """Starts of a tag's phases (a, bs, ae+1, s) as sensor indices."""
    x = [i for a, m, b, s, bs, ae in t["dives"]
         for i in (a if a > 0 else None, *((bs, ae + 1) if b < t["n"] else ()), s) if i is not None]
    return np.array(sorted(i for i in x if i < t["n"]), int)


def click_time(tag, i):
    """Sensor index -> click-file time (inverse of common.sensor_time)."""
    t = np.asarray(i, float) / 10
    return t + c.LOST_091A * (t > c.SKIP_091A) if tag == "sw15_091a" else t


def receiver(t):
    r = dict(t, **episodes(t))
    r["si"] = (t["d0"] < 10) & (t["v"] <= .2) & (t["q0"] > -30)
    return r


def eligible_state(r, i, ph):
    v = r["v"][i]
    return np.select([ph == 0, ph == 1, ph == 3], [r["si"][i], v >= .3, v <= -.3], True)


def units(k, events, recv, values=True):
    """B episodes with an eligible event at wrong clock k. Without values: positions and counts only."""
    first = {}
    for A, B, d, off, tA in events:
        if not len(tA):
            continue
        r = recv[B]
        i = np.floor(10 * c.sensor_time(B, tA + d * (off + k))).astype(int)
        j = np.searchsorted(r["start"], i, "right") - 1
        ok = j >= 0
        i, j = i[ok], j[ok]
        ok = (i < r["end"][j]) & (i - r["start"][j] >= 300)
        i, j = i[ok], j[ok]
        ok = eligible_state(r, i, r["phase"][j])
        for ii, jj in zip(i[ok], j[ok]):
            if (B, jj) not in first or ii < first[B, jj][0]:
                first[B, jj] = ii, A
    out, abstain = [], []
    for (B, j), (i, A) in sorted(first.items()):
        r = recv[B]
        st, en, ph = r["start"][j], r["end"][j], r["phase"][j]
        el = i - st
        dur = r["end"] - r["start"]
        cj = np.flatnonzero((r["phase"] == ph) & (np.arange(len(dur)) != j) & (dur > el))
        u = dict(date=B[:8], tag=B, A=A, phase=PHASES[ph], i=i, j=j, el=el, ncomp=len(cj))
        if len(cj) < 2:
            abstain.append(u)
            continue
        if values:
            u["ev"] = min(1200, (en - i) / 10)
            u["comps"] = np.minimum(1200, (dur[cj] - el) / 10)
            u["cj"] = cj
        out.append(u)
    return out, abstain


def U4(u, plant=1.0):
    return outrank(plant * u["ev"], u["comps"])


def pairs_of(names):
    """Ordered (A, B, d, off) for the PAIRS with S06 on both tags, 078d left out."""
    out = []
    for (f, s), off in c.PAIRS.items():
        if f in names and s in names:
            out += [(f, s, -1, off), (s, f, 1, off)]
    return out


def same(xb, xa, dt):
    """B's coda xb copies A's coda xa: same n, start within 2 s at the pair clock, every gap within 2 ms."""
    return xb["n"] == xa["n"] and abs(xb["start"] - xa["start"] - dt) < 2 and \
        all(abs(g - h) < .002 for g, h in zip(xb["gaps"], xa["gaps"]))


def prepare(root):
    """Fixed A events (codas and phase changes) per ordered pair, receivers, exclusion counts."""
    cds = c.codas(root)
    have = {p.stem[:9] for p in Path(root, "S06").glob("*.mat")}
    pairs = [p for p in pairs_of(have) if "078d" not in p[0] + p[1]]
    tags = {x for p in pairs for x in p[:2]}
    tr = {g: track(root, g) for g in sorted(tags)}
    recv = {g: receiver(tr[g]) for g in tr}
    clicks = c.clicks(root, tags)
    coda_ev, move_ev, arrived_ev, far_ev, why = [], [], [], [], defaultdict(int)
    for A, B, d, off in pairs:
        mine = [x for x in cds.get(A, []) if x["voice"] == "wearer" and x["n"] >= 3]
        if not mine:
            continue
        theirs = [x for x in cds.get(B, []) if x["voice"] == "wearer"]
        other = [x for x in cds.get(B, []) if x["voice"] == "other"]
        dt = d * off                                   # t_B = t_A + dt at the true clock
        a, b = clicks[A][0], clicks[B][0]
        both = a[c.nc.shared(a, b - dt)]               # A's clicks that B also lists

        def bad(tA):
            tB = tA + dt
            if A == "sw15_078c" and tA > CUT_078C or B == "sw15_078c" and tB > CUT_078C:
                return "078c after 16,316 s"
            if c.near_skip(A, tA) or c.near_skip(B, tB):
                return "near a skip"
            return ""
        keep, keep_arr, keep_far = [], [], []
        for x in mine:
            reason = "double credit" if any(same(y, x, dt) for y in theirs) else bad(x["start"])
            why[reason or "kept"] += 1
            if not reason:
                keep.append(x["start"])
                if any(same(y, x, dt) for y in other):
                    keep_arr.append(x["start"])
                if not len(both) or np.min(np.abs(both - x["start"])) >= 30:
                    keep_far.append(x["start"])
                else:
                    why["kept, but within 30 s of shared clicks"] += 1
        coda_ev.append((A, B, d, off, np.array(keep)))
        arrived_ev.append((A, B, d, off, np.array(keep_arr)))
        far_ev.append((A, B, d, off, np.array(keep_far)))
        tm = click_time(A, changes(tr[A]))
        move_ev.append((A, B, d, off, np.array([x for x in tm if not bad(x)])))
    return dict(coda=coda_ev, move=move_ev, arrived=arrived_ev, far=far_ev, recv=recv, why=dict(why), tracks=tr)


def table(all_units, dates, f=U4, keep=lambda u: True):
    return np.array([per_date([u for u in us if keep(u)], dates, f) for us in all_units])


def calibrate(root):
    P = prepare(root)
    recv = P["recv"]
    print("A wearer codas (n >= 3) by fate, summed over ordered pairs:", P["why"])
    print("A codas per ordered pair after exclusions:", {f"{A}->{B}": len(t) for A, B, _, _, t in P["coda"]})
    sc, ab = units(0, P["coda"], recv, values=False)  # positions and counts only, no outcome
    print(f"eligible B episodes at the true clock: {len(sc) + len(ab)}; scored {len(sc)}, abstain {len(ab)}")
    for d in sorted({u['date'] for u in sc + ab}):
        ph = defaultdict(int)
        for u in sc:
            if u["date"] == d:
                ph[u["phase"]] += 1
        print(f"  {d}: scored {sum(ph.values())} {dict(ph)}, abstain {sum(u['date'] == d for u in ab)}")
    far = units(0, P["far"], recv, values=False)
    print(f"  no-vote variant without A codas within 30 s of shared clicks: scored {len(far[0])}, abstain {len(far[1])}")
    dates = sorted({A[:8] for A, *_ in P["coda"]})
    null, move = [units(k, P["coda"], recv)[0] for k in SHIFT], [units(k, P["move"], recv)[0] for k in SHIFT]
    n = np.array([len(us) for us in null])
    print(f"units per wrong clock: median {np.median(n):.0f}, 5-95% {np.quantile(n, .05):.0f}-{np.quantile(n, .95):.0f}, "
          f"with fewer than 12: {np.mean(n < 12):.1%}")
    T, M = table(null, dates), table(move, dates)
    describe("S_coda", S(T))
    describe("S_move", S(M))
    describe("S_coda - S_move", S(T) - S(M))
    print("  per-date null mean S:", dict(zip(dates, np.round(np.nanmean(T, 0), 4))))
    print("planted effect (R_event x 0.75):")
    power(S(T), [S(per_date(null[j], dates, lambda u: U4(u, 1)))[0] for j in PSEUDO], "unplanted, false positives")
    got = power(S(T), [S(per_date(null[j], dates, lambda u: U4(u, .75)))[0] for j in PSEUDO], "planted")
    print(f"planted power at p <= .05: {got:.1%} (plan requires >= 50% for a 'retired' verdict)")


def score(root):
    report(prepare(root))


def report(P, shifts=SHIFT, wrong=c.WRONG):
    """The score and its checks from prepared events (real data, or synthetic in the selftest)."""
    recv, tr = P["recv"], P["tracks"]
    dates = sorted({A[:8] for A, *_ in P["coda"]})
    real, ab = units(0, P["coda"], recv)
    null = [units(k, P["coda"], recv)[0] for k in shifts]
    print("A wearer codas (n >= 3) by fate:", P["why"])
    obs, T = per_date(real, dates, U4), table(null, dates)
    print(f"events (B episodes) {len(real) + len(ab)}, scored {len(real)}, abstained {len(ab)}; "
          f"missing follow-up: censored episodes are not episodes (B moments outside complete episodes dropped)")
    enough = len(real) >= 12 and np.isfinite(obs).sum() >= 3
    for u in real:
        print(f"  {u['tag']} <- {u['A']} {u['phase']}: R {u['ev']:.0f} s, comparisons median "
              f"{np.median(u['comps']):.0f} s (n {len(u['comps'])}), U {U4(u):.3f}")
    verdict(None, obs, T, dates, len(real), enough, "C4 S_coda")
    mv, _ = units(0, P["move"], recv)
    mnull = table([units(k, P["move"], recv)[0] for k in shifts], dates)
    mo = per_date(mv, dates, U4)
    diff, dnull = S(obs)[0] - S(mo)[0], S(T) - S(mnull)
    q95 = np.nanquantile(dnull, .95)
    print(f"S_move {S(mo)[0]:.4f} ({len(mv)} units); S_coda - S_move {diff:.4f}, 95th null {q95:.4f}: "
          f"{'specific to the coda' if diff > q95 else 'synchrony, not coda'}")
    pre = []
    for u in real:
        r = recv[u["tag"]]
        at = r["start"][u["cj"]] + u["el"]
        dv = lambda i: r["v"][i] - r["v"][i - 300]  # noqa: E731
        pre.append(TOWARD[u["phase"]] * (dv(u["i"]) - np.nanmean(dv(at))))
    print(f"already under way: mean signed v(i) - v(i-300), events minus comparisons {np.nanmean(pre):+.3f} m/s"
          f" -> {'FLAG' if np.nanmean(pre) > .2 else 'no flag'}")
    first = []
    for u in real:
        A, B, d, off, _ = next(e for e in P["coda"] if e[0] == u["A"] and e[1] == u["tag"])
        tA = click_time(B, u["i"]) - d * off            # A clock of the event moment
        nxt = changes(tr[A])
        nxt = click_time(A, nxt)
        later = nxt[nxt > tA]
        if len(later):
            first.append(recv[B]["end"][u["j"]] <= np.floor(10 * c.sensor_time(B, later[0] + d * off)))
    print(f"B changed phase before A's next change: {np.sum(first)}/{len(first)}")
    print("no-vote checks:")
    s_all = [units(k, P["coda"], recv)[0] for k in wrong]
    verdict(None, obs, table(s_all, dates), dates, len(real), True, "  all 2,162 WRONG")
    keep = [d for d in dates if d != "sw15_078"]
    verdict(None, obs[[dates.index(d) for d in keep]], T[:, [dates.index(d) for d in keep]], keep, 0, True,
            "  without 19 March 2015 (078)")
    ar = units(0, P["arrived"], recv)[0]
    verdict(None, per_date(ar, dates, U4), table([units(k, P["arrived"], recv)[0] for k in shifts], dates), dates,
            len(ar), True, f"  only A codas also marked 'other' on B ({len(ar)} units)")
    far = units(0, P["far"], recv)[0]
    verdict(None, per_date(far, dates, U4), table([units(k, P["far"], recv)[0] for k in shifts], dates), dates,
            len(far), True, f"  without A codas within 30 s of shared clicks ({len(far)} units)")
    for ph in PHASES:
        o = per_date([u for u in real if u["phase"] == ph], dates, U4)
        if np.isfinite(o).any():
            verdict(None, o, table(null, dates, keep=lambda u: u["phase"] == ph), dates, 0, True, f"  {ph} only")
    verdict("C4", obs, T, dates, len(real), enough)


def selftest():
    rng = np.random.default_rng(1)

    def profile(n_dives):
        p, pitch = [], []
        for _ in range(n_dives):
            si, deep, bot = rng.integers(3000, 9000), rng.uniform(450, 800), rng.integers(4000, 8000)
            down = np.linspace(0, deep, int(deep / 1.2 * 10))
            bottom = deep + 20 * np.sin(np.arange(bot) / 300)
            seg = [np.zeros(si), down, bottom, down[::-1]]
            p += seg
            pitch += [np.zeros(si), np.full(len(down), -1.), np.zeros(bot), np.full(len(down), 1.)]
        return np.concatenate(p + [np.zeros(4000)]), np.concatenate(pitch + [np.zeros(4000)])
    p0, q0 = profile(25)
    t = motion(p0, q0)
    assert len(t["dives"]) == 25 and all(x[3] is not None for x in t["dives"])
    a_last, cut = t["dives"][-1][0], t["dives"][-1][4] + 100     # record ends 10 s into the last bottom
    tc = motion(p0[:cut], q0[:cut])
    assert episodes(tc)["start"].max() < a_last and changes(tc).max() == a_last, "censored dive kept"
    r = receiver(t)
    assert set(r["phase"]) == {0, 1, 2, 3} and np.all(r["start"][1:] >= r["end"][:-1])
    assert outrank(1, [2, 1, 0]) == .5 and outrank(1, [0, 0], lower=False) == 1
    off, recv = 1000.0, {"sw99_001b": r}
    # A's coda 25 s before B's phase end, on every scorable episode but the bottom (no state rule there)
    times = np.array([(e - 250) / 10 + off for st, e, ph in zip(r["start"], r["end"], r["phase"]) if e - st > 600])
    for effect in (True, False):
        tA = times if effect else rng.uniform(times.min(), times.max(), len(times))
        ev = [("sw99_001a", "sw99_001b", -1, off, tA)]
        real = units(0, ev, recv)[0]
        T = np.array([S(per_date(units(k, ev, recv)[0], ["sw99_001"], U4))[0] for k in SHIFT])
        s = S(per_date(real, ["sw99_001"], U4))[0]
        p = p_of(T, s)
        print(f"selftest C4 effect={effect}: {len(real)} units, S {s:.3f}, p {p:.4f}")
        assert (p <= .002 and s > .7) if effect else p > .01
        cnt = units(0, ev, recv, values=False)[0]
        assert all("ev" not in u for u in cnt) and len(cnt) == len(real)
    out = io.StringIO()                                 # the --score path, on the synthetic pair
    with contextlib.redirect_stdout(out):
        report(dict(coda=ev, move=ev, arrived=ev, far=ev, recv=recv, why={}, tracks={"sw99_001a": t}),
               SHIFT[::5], c.WRONG[::9])
    line = [x for x in out.getvalue().splitlines() if x.startswith("RESULT C4 ")]
    assert len(line) == 1, out.getvalue()
    print("selftest C4 report on the null pair:", line[0])
    print("selftest C4 ok")


if __name__ == "__main__":
    root, mode = sys.argv[1], sys.argv[2]
    {"--selftest": lambda r: selftest(), "--calibrate": calibrate, "--score": score}[mode](root)
