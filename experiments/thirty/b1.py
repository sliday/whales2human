"""B1 · Heard coda during steady echolocation: less clicking in the next 8 s.

Frozen plan: the B1 section of plans.md (this folder); shared rules in ../thirty-plan.md.

  OMP_NUM_THREADS=1 python -I b1.py D --selftest    synthetic data with a known answer
  OMP_NUM_THREADS=1 python -I b1.py D --calibrate   counts, pseudo-cue null and planted power; no real cue's clicks read
  OMP_NUM_THREADS=1 python -I b1.py D --score       the one real score

The loader and helpers here (COMMON C1-C8 of the B plans) are also used by b2.py and b3.py.

Choices made before scoring
- C2 tags: the S19A tags with S429C clicks less sw16_134a and sw16_133b (asserted to be 21 on 13 dates).
- C3/C4: shared clicks are found on the usual clicks u (coda clicks removed), as next_click.py's exact run
  did on usual clicks. Pairs 078a/078d and 078b/078d are skipped; 078c is joined with 078a/b only for its
  clicks up to SKIP_078C and with 078d only after. A moment is dropped within 30 s of any shared click of
  its own tag (both sides of every pair) or of a skip.
- C6: depth, v10 and the finite check use S06 p at floor(10 x sensor_time); 'S06 finite' means p finite at
  every 10 Hz sample from floor(10 x sensor_time(t + a)) to floor(10 x sensor_time(t + b)). Dives are maximal
  runs of finite p > 10 m; a moment is in a hole dive if its sample lies in one.
- 'At least 16 s from every cue' uses every cue of the tag that met rules (a)-(f).
- Cue and comparison windows: N counts u in (t, t+8]; the post-coda check counts u in (t+L, t+8] with
  expected (8-L)/m, L = the cue's coda length (end - start), used for every member of that cue's set so the
  windows in a set have equal length; sets with L > 7 s would be left out of that check.
- Ties in 'nearest unused t' go to the earlier second (argmin over ascending seconds).
- Plants: a plant at share f marks round(f x sets) pseudo-cues, drawn at random each replicate. The stop
  deletes u in (t, t+4]; the slowing deletes the 2nd, 4th, ... u click in (t, t+8]. Clicks are deleted from
  the tag's list and every member is recounted. Replicates use default_rng([1429, replicate, plant code]).
- Power is the share of 200 replicates with p < .05 (999 permutations) and with p <= .0017 (Holm floor).
- SMD = (mean over cues - mean over matched moments) / sqrt((var_cues + var_matched) / 2).
- Score mode also prints the no-vote split (cues followed by another marked coda starting in (s, s+8] or
  not) and every cue with N, 8/m, depth and its matched values.

Deviations from the plan
- None.
"""
import contextlib
import io
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402  (common puts experiments/ on the path for next_click)
import next_click as nc  # noqa: E402

LEFT_OUT = ("sw16_134a", "sw16_133b")    # 134a: click list does not match its S06; 133b: no clicks
HOLM = .0017


# ---------- COMMON C1-C8: loading -------------------------------------------------------------------------

def clean(t, codas):
    """C3: usual clicks less any click within 5 ms of a marked coda click (any voice)."""
    u = nc.usual(np.asarray(t, float))
    cc = np.sort(np.concatenate([x["start"] + np.r_[0, np.cumsum(x["gaps"])] for x in codas] or [[]]))
    return u[~nc.beside(u, cc, .005)]


def shared_clicks(u):
    """C4: per tag, its clicks that the file also lists on a partner tag (PAIRS clocks)."""
    out = {k: [] for k in u}
    for (a, b), off in c.PAIRS.items():
        if a not in u or b not in u or ({a, b} & {"sw15_078a", "sw15_078b"} and "sw15_078d" in (a, b)):
            continue
        x, y = u[a], u[b]
        if "sw15_078c" in (a, b):                       # 078c: with 078a/b before the skip, with 078d after
            before = "sw15_078d" not in (a, b)
            if a == "sw15_078c":
                x = x[(x <= c.SKIP_078C) == before]
            else:
                y = y[(y <= c.SKIP_078C) == before]
        out[a].append(x[nc.shared(x, y + off)])
        out[b].append(y[nc.shared(y, x - off)])
    return {k: np.unique(np.concatenate(v)) if v else np.array([]) for k, v in out.items()}


def mark_double(cd):
    """C5: flag wearer credits within 0.5 s of a wearer credit on the paired tag (PAIRS clock). Returns the count."""
    n = 0
    for (a, b), off in c.PAIRS.items():
        for x, y, o in ((a, b, off), (b, a, -off)):
            other = np.array([k["start"] for k in cd.get(y, []) if k["voice"] == "wearer"]) + o
            for k in cd.get(x, []):
                if k["voice"] == "wearer" and len(other) and np.abs(other - k["start"]).min() < .5:
                    n += not k.get("double")
                    k["double"] = True
    return n


def build(name, u, codas, p, pitch=None, A=None, shared=()):
    """One tag: usual clicks u, codas (sorted by start), 10 Hz depth p, pitch and A, its shared clicks."""
    g = SimpleNamespace(name=name, date=name[2:8], u=np.asarray(u, float), codas=codas, p=np.asarray(p, float),
                        pitch=pitch, shared=np.sort(np.asarray(shared, float)))
    g.start = np.array([x["start"] for x in codas], float)
    g.end = np.array([x["end"] for x in codas], float)
    g.cmax = np.maximum.accumulate(g.end) if len(codas) else g.end
    g.nanc = np.r_[0, np.cumsum(~np.isfinite(g.p))]
    deep = np.nan_to_num(g.p) > 10
    edge = np.diff(np.r_[0, deep.astype(int), 0])
    g.dstart = np.flatnonzero(edge == 1)
    g.dive = np.where(deep, np.cumsum(edge[:-1] == 1) - 1, -1)
    clicked = np.zeros(len(g.dstart), bool)
    d = take(g.dive, at(g, g.u), -1)
    clicked[d[d >= 0]] = True
    dmax = np.maximum.reduceat(np.nan_to_num(g.p), g.dstart) if len(g.dstart) else np.zeros(0)
    g.hole = (dmax >= 300) & ~clicked
    g.a2 = None if A is None else np.r_[np.sum(np.diff(np.asarray(A, float), axis=0) ** 2, 1), np.nan]
    return g


def load(root, motion=False):
    """C1-C6 for the 21 C2 tags. With `motion`, keep pitch and A for B2's already-started check."""
    cd = c.codas(root)
    names = sorted(set(cd) - set(LEFT_OUT))
    partners = {x for p in c.PAIRS for x in p if set(p) & set(names)}
    raw = c.clicks(root, set(names) | partners)
    names = [k for k in names if k in raw]
    assert len(names) == 21 and len({k[2:8] for k in names}) == 13, names
    u = {k: clean(raw[k][0], cd.get(k, [])) for k in raw}
    shared = shared_clicks(u)
    doubles = mark_double(cd)
    tags = {}
    for k in names:
        s = c.sensors(root, k)
        tags[k] = build(k, u[k], cd[k], s["p"], s["pitch"] if motion else None, s["A"] if motion else None, shared[k])
    print(f"C2 tags {len(tags)} on {len({g.date for g in tags.values()})} dates; double wearer credits {doubles}; "
          f"shared clicks {sum(len(g.shared) for g in tags.values())}; hole dives "
          + ", ".join(f"{k} {g.hole.sum()}" for k, g in tags.items() if g.hole.any()))
    return tags


# ---------- COMMON C1-C8: moments ------------------------------------------------------------------------

def take(x, i, fill=np.nan):
    i = np.asarray(i)
    if not len(x):
        return np.full(i.shape, fill)
    ok = (i >= 0) & (i < len(x))
    return np.where(ok, x[np.clip(i, 0, len(x) - 1)], fill)


def at(g, t):
    """S06 sample index of click-file time t."""
    return np.floor(10 * c.sensor_time(g.name, t)).astype(int)


def depth(g, t):
    return take(g.p, at(g, t))


def v10(g, t):
    i = at(g, t)
    return (take(g.p, i) - take(g.p, i - 100)) / 10


def finite(g, t, a, b):
    """S06 depth finite over [t+a, t+b]."""
    i, j = at(g, np.asarray(t, float) + a), at(g, np.asarray(t, float) + b)
    ok = (i >= 0) & (j < len(g.p))
    i, j = np.clip(i, 0, len(g.p) - 1), np.clip(j, 0, len(g.p) - 1)
    return ok & (g.nanc[j + 1] == g.nanc[i])


def marked(g, t, a, b):
    """Any marked coda (any voice, any length) overlapping [t+a, t+b]."""
    t = np.asarray(t, float)
    if not len(g.start):
        return np.zeros(t.shape, bool)
    k = np.searchsorted(g.start, t + b, "right")
    return (k > 0) & (g.cmax[np.maximum(k - 1, 0)] >= t + a)


def others(g, j, a, b):
    """For coda indices j: another marked coda overlapping [start+a, start+b]."""
    return np.array([np.any((g.start <= g.start[i] + b) & (g.end >= g.start[i] + a)
                            & (np.arange(len(g.start)) != i)) for i in j], bool)


def bad(g, t):
    """C4: within 30 s of a shared click or a skip."""
    t = np.atleast_1d(np.asarray(t, float))
    return nc.beside(t, g.shared, 30) | c.near_skip(g.name, t)


def dive_of(g, t):
    return take(g.dive, at(g, t), -1).astype(int)


def in_hole(g, t):
    d = dive_of(g, t)
    return (d >= 0) & take(g.hole, d, False).astype(bool)


def spaced(s, ok, gap):
    """In time order, keep moments that pass and lie at least `gap` s after the previous kept one."""
    keep, last = np.zeros(len(s), bool), -np.inf
    for i in np.argsort(s, kind="stable"):
        if ok[i] and s[i] - last >= gap:
            keep[i], last = True, s[i]
    return keep


def assign(cues, T, fits, gap, away, dive=None, per_dive=None, rounds=8):
    """Nearest-first matching in rounds: each cue in time order takes the nearest free second (ties to the
    earlier) at least `gap` s from every used moment; seconds within `away` s of any cue are never used.
    With `dive`, a set takes at most `per_dive` moments from one dive. Returns index arrays into T."""
    free = np.ones(len(T), bool)
    for s in cues:
        free &= np.abs(T - s) >= away
    sets = [[] for _ in cues]
    for _ in range(rounds):
        for i in np.argsort(cues, kind="stable"):
            ok = fits[i] & free
            if dive is not None:
                d, n = np.unique(dive[sets[i]], return_counts=True)
                ok &= ~np.isin(dive, d[n >= per_dive])
            if ok.any():
                j = np.flatnonzero(ok)[np.argmin(np.abs(T[ok] - cues[i]))]
                sets[i].append(j)
                free &= np.abs(T - T[j]) >= gap
    return [np.array(x, int) for x in sets]


def remove(u, ts, span, step=1):
    """Plant: delete clicks in (t, t+span] for each t (step 2: only the 2nd, 4th, ... of them)."""
    keep = np.ones(len(u), bool)
    for t in ts:
        i, j = np.searchsorted(u, [t, t + span], "right")
        keep[i + step - 1:j:step] = False
    return u[keep]


# ---------- COMMON C8: grouping, permutations and the report ----------------------------------------------

def weights(tags):
    """Set -> date weights: mean over a tag's sets, then over a date's tags (C8)."""
    tags = list(tags)
    dates = sorted({t[2:8] for t in tags})
    W = np.zeros((len(tags), len(dates)))
    for k, d in enumerate(dates):
        mine = sorted({t for t in tags if t[2:8] == d})
        for t in mine:
            i = [j for j, x in enumerate(tags) if x == t]
            W[i, k] = 1 / (len(mine) * len(i))
    return dates, W


def pad(rows):
    R = np.full((len(rows), max(len(r) for r in rows)), np.nan)
    for i, r in enumerate(rows):
        R[i, :len(r)] = r
    return R, np.array([len(r) for r in rows])


def deficit(R, n, j):
    """D = R of member j minus the mean of the set's other members. R padded (sets x members), j per set."""
    x = R[np.arange(len(n)), j]
    return x - (np.nansum(R, 1) - x) / (n - 1)


def relabel(R, n, rng, k):
    """k draws of the within-set permutation: a uniformly random member of each set is the cue."""
    j = (rng.random((k, len(n))) * n).astype(int)
    x = np.take_along_axis(R, j.T, 1).T
    return x - (np.nansum(R, 1) - x) / (n - 1)


def p_one(obs, null, lower):
    null = np.asarray(null)
    return (1 + np.sum(null <= obs if lower else null >= obs)) / (1 + len(null))


def report(test, dates, obs, null, lower, units, abstain, label="S"):
    """Per-date values and p, leave-one-date-out p, direction count and the RESULT line.
    obs: per-date values; null: draws x dates (same draws for every date)."""
    S, N = obs.mean(), null.mean(1)
    p = p_one(S, N, lower)
    print(f"{label} = {S:+.4f}, one-sided p = {p:.4f} ({'lower' if lower else 'upper'} tail, {len(N)} draws)")
    lodo = []
    for k, d in enumerate(dates):
        keep = np.arange(len(dates)) != k
        q = p_one(obs[keep].mean(), null[:, keep].mean(1), lower) if keep.any() else np.nan
        lodo.append(q)
        print(f"  {d}: {obs[k]:+.4f}, p alone {p_one(obs[k], null[:, k], lower):.4f}; without it p {q:.4f}")
    k = int(np.sum(obs < 0 if lower else obs > 0))
    lm = f"{max(lodo):.4f}" if len(dates) > 1 else "NA"
    print(f"RESULT {test} p={p:.4f} lodo_max={lm} direction={k}/{len(dates)} units={units} "
          f"abstain={'yes' if abstain else 'no'}")


def smd(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    return (a.mean() - b.mean()) / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)


# ---------- B1 ---------------------------------------------------------------------------------------------

def prior(u, t):
    """Rule (a) at times t: >= 4 u in [t-6, t), every gap < 2 s, t - last < 2 s, m = median gap in
    [.25, 2]. Returns ok, m, r3 (median of the last 3 gaps / m) and the count n."""
    t = np.atleast_1d(np.asarray(t, float))
    lo, hi = np.searchsorted(u, t - 6), np.searchsorted(u, t)
    n = hi - lo
    ok, m, r3 = n >= 4, np.full(len(t), np.nan), np.full(len(t), np.nan)
    if ok.any():
        g, L, H = np.diff(u), lo[ok], hi[ok]
        j = L[:, None] + np.arange((H - L).max() - 1)
        x = np.where(j < (H - 1)[:, None], g[np.minimum(j, len(g) - 1)], np.nan)
        mm = np.nanmedian(x, 1)
        m[ok], r3[ok] = mm, np.median(g[(H - 4)[:, None] + np.arange(3)], 1) / mm
        ok[ok] = (np.nanmax(x, 1) < 2) & (t[ok] - u[H - 1] < 2) & (mm >= .25) & (mm <= 2)
    return ok, m, r3, n


def vclass(v):
    return np.where(v > .3, 1, np.where(v < -.3, -1, 0))


def rate(u, t, m, lo=0.):
    """R = ln((N + .5) / (E + .5)), N = u clicks in (t+lo, t+8], E = (8-lo)/m from the prior pace."""
    t = np.asarray(t, float)
    n = np.searchsorted(u, t + 8, "right") - np.searchsorted(u, t + lo, "right")
    return np.log((n + .5) / ((8 - lo) / m + .5))


def b1_sets(g, verbose=None):
    """Cues (heard codas meeting (a)-(f)) with their matched clicking moments. Uses nothing after a cue."""
    j = np.array([i for i, x in enumerate(g.codas) if x["voice"] == "other" and x["n"] >= 3], int)
    s = g.start[j]
    steps = []
    ok, m, r3, n = prior(g.u, s)
    steps.append(("(a) steady clicking before", ok.copy()))
    ok &= ~others(g, j, -3, 0)
    steps.append(("(b) another coda in [s-3, s]", ok.copy()))
    ok &= finite(g, s, -10, 8)
    steps.append(("(c) S06 missing", ok.copy()))
    ok &= s + 8 <= g.u[-1] if len(g.u) else False
    steps.append(("(d) no follow-up (s+8 after last click)", ok.copy()))
    ok &= ~bad(g, s) & ~in_hole(g, s)
    steps.append(("(e) shared click, skip or hole dive", ok.copy()))
    ok = spaced(s, ok, 10)
    steps.append(("(f) < 10 s after the previous cue", ok.copy()))
    if verbose is not None:
        verbose.append(steps)
    j, s, m, r3, n = j[ok], s[ok], m[ok], r3[ok], n[ok]
    if not len(s):
        return []
    T = np.arange(np.ceil(g.u[0]), np.floor(g.u[-1] - 8) + 1)
    okT, mT, rT, nT = prior(g.u, T)
    okT &= ~marked(g, T, -8, 8) & finite(g, T, -10, 8) & ~bad(g, T) & ~in_hole(g, T)
    T, mT, rT, nT = T[okT], mT[okT], rT[okT], nT[okT]
    dT, cT = depth(g, T), vclass(v10(g, T))
    ds, cs = depth(g, s), vclass(v10(g, s))
    fits = [(np.abs(T - s[i]) >= 10) & (np.abs(mT / m[i] - 1) <= .25) & (np.abs(rT - r3[i]) <= .2)
            & (np.abs(dT - ds[i]) <= max(20, .2 * ds[i])) & (cT == cs[i]) for i in range(len(s))]
    chosen = assign(s, T, fits, gap=8, away=16)
    return [dict(tag=g.name, s=s[i], m=m[i], r3=r3[i], ratio=n[i] / (6 / m[i]), depth=ds[i], vclass=cs[i],
                 L=g.end[j[i]] - s[i], t=T[k], mt=mT[k], r3t=rT[k], ratiot=nT[k] / (6 / mT[k]), dt=dT[k],
                 after=bool(np.any((g.start > s[i]) & (g.start <= s[i] + 8))))
            for i, k in enumerate(chosen)]


def pseudo_rows(sets, u, rng, f, kind):
    """Calibration: drop the real cue, a random matched moment is the pseudo-cue (first column), a share f of
    pseudo-cues get the plant; every member recounted on the planted click list. Returns R and R post-coda."""
    pick = [rng.integers(len(x["t"])) for x in sets]
    hit = np.zeros(len(sets), bool)
    hit[rng.permutation(len(sets))[:int(round(f * len(sets)))]] = True
    R, P = [], []
    for tag in sorted({x["tag"] for x in sets}):
        mine = [i for i, x in enumerate(sets) if x["tag"] == tag]
        ts = [sets[i]["t"][pick[i]] for i in mine if hit[i]]
        v = remove(u[tag], ts, 4) if kind == "stop" else remove(u[tag], ts, 8, 2)
        for i in mine:
            x, k = sets[i], pick[i]
            order = np.r_[k, np.delete(np.arange(len(x["t"])), k)]
            R.append((i, rate(v, x["t"][order], x["mt"][order])))
            P.append((i, rate(v, x["t"][order], x["mt"][order], x["L"])))
    R, P = sorted(R, key=lambda r: r[0]), sorted(P, key=lambda r: r[0])
    return [r for _, r in R], [r for _, r in P]


def power(sets, u, f, kind, reps=200, perms=999, code=0):
    """Share of replicates with p < .05 and p <= .0017; also post-coda p < .10 jointly; and pseudo S1."""
    tags = [x["tag"] for x in sets]
    dates, W = weights(tags)
    ok_post = np.array([x["L"] <= 7 for x in sets])
    _, Wp = weights([t for t, o in zip(tags, ok_post) if o])
    p, pp, S = [], [], []
    for rep in range(reps):
        rng = np.random.default_rng([1429, rep, code])
        rows, post = pseudo_rows(sets, u, rng, f, kind)
        R, n = pad(rows)
        S.append((deficit(R, n, np.zeros(len(n), int)) @ W).mean())
        p.append(p_one(S[-1], (relabel(R, n, rng, perms) @ W).mean(1), True))
        R, n = pad([r for r, o in zip(post, ok_post) if o])
        Sp = (deficit(R, n, np.zeros(len(n), int)) @ Wp).mean()
        pp.append(p_one(Sp, (relabel(R, n, rng, perms) @ Wp).mean(1), True))
    p, pp, S = np.array(p), np.array(pp), np.array(S)
    return np.mean(p < .05), np.mean(p <= HOLM), np.mean((p < .05) & (pp < .10)), S


def counts(sets, steps):
    print("Heard codas (voice 'other', >= 3 clicks) on C2 tags, left after each rule in turn:")
    total = sum(len(st[0][1]) for st in steps)
    print(f"  {'marked':42s} {total}")
    for k, (name, _) in enumerate(steps[0] if steps else []):
        print(f"  {name:42s} {sum(int(st[k][1].sum()) for st in steps)}")
    kept = [x for x in sets if len(x["t"]) >= 2]
    print(f"  {'< 2 matched moments (abstained)':42s} {len(kept)}")
    by = {}
    for x in sets:
        d = by.setdefault(x["tag"][2:8], [0, 0, 0])
        d[0] += 1
        d[1] += len(x["t"]) >= 2
        d[2] += len(x["t"]) if len(x["t"]) >= 2 else 0
    print("Per date: cues meeting the rules / with >= 2 matched moments / matched moments in kept sets")
    for d in sorted(by):
        print(f"  {d}: {by[d][0]} / {by[d][1]} / {by[d][2]}")
    nd = len({x['tag'][2:8] for x in kept})
    abstain = len(kept) < 8 or nd < 5
    print(f"Kept {len(kept)} cues on {nd} dates; abstain = {'yes' if abstain else 'no'} (needs >= 8 on >= 5 dates)")
    return kept, abstain


def already(kept):
    """SMD of r3 and of the prior count ratio, cue minus matched (pre-cue information only)."""
    for name, a, b in (("r3", "r3", "r3t"), ("prior count ratio n[s-6,s)/(6/m)", "ratio", "ratiot")):
        x = smd([k[a] for k in kept], np.concatenate([k[b] for k in kept]))
        print(f"Already-started SMD {name}: {x:+.2f}{'  FLAG |SMD| > 0.5' if abs(x) > .5 else ''}")


def calibrate(tags):
    steps, sets = [], []
    for g in tags.values():
        sets += b1_sets(g, steps)
    kept, _ = counts(sets, steps)
    already(kept)
    u = {k: g.u for k, g in tags.items()}
    print("Pseudo-cue null and planted power (real cues dropped; 200 replicates x 999 permutations):")
    for code, (kind, f) in enumerate([("stop", 0), ("stop", .25), ("stop", .5), ("stop", 1), ("slow", .5)]):
        pw, ph, pj, S = power(kept, u, f, kind, code=code)
        print(f"  {kind} f={f:.2f}: p<.05 {pw:.2f}, p<=.0017 {ph:.2f}, with post-coda p<.10 {pj:.2f}; "
              f"pseudo S1 mean {S.mean():+.3f} sd {S.std():.3f} [5%, 95%] [{np.quantile(S, .05):+.3f}, "
              f"{np.quantile(S, .95):+.3f}]")
    print("Reference plant: stop at f = 0.5. Inconclusive if its power at p < .05 is below 0.50.")


def score(tags):
    steps, sets = [], []
    for g in tags.values():
        sets += b1_sets(g, steps)
    kept, abstain = counts(sets, steps)
    already(kept)
    if abstain:
        print("RESULT B1 p=NA lodo_max=NA direction=0/0 units=%d abstain=yes" % len(kept))
        return
    u = {k: g.u for k, g in tags.items()}
    dates, W = weights([x["tag"] for x in kept])
    R, n = pad([rate(u[x["tag"]], np.r_[x["s"], x["t"]], np.r_[x["m"], x["mt"]]) for x in kept])
    D = deficit(R, n, np.zeros(len(n), int))
    for x, d, r in zip(kept, D, R):
        print(f"  {x['tag']} s={x['s']:.1f} depth {x['depth']:.0f} m class {x['vclass']:+d}: "
              f"N={np.exp(r[0]) * (8 / x['m'] + .5) - .5:.0f} 8/m={8 / x['m']:.1f} D={d:+.3f}; matched N "
              + " ".join(f"{np.exp(q) * (8 / mm + .5) - .5:.0f}" for q, mm in zip(r[1:], x["mt"]))
              + f"; more codas within 8 s: {x['after']}")
    after = np.array([x["after"] for x in kept])
    print(f"No-vote split: mean D with another coda in (s, s+8] {D[after].mean() if after.any() else np.nan:+.3f} "
          f"(n={after.sum()}), without {D[~after].mean() if (~after).any() else np.nan:+.3f} (n={(~after).sum()})")
    null = relabel(R, n, np.random.default_rng(429), 9999)
    ok = np.array([x["L"] <= 7 for x in kept])
    Rp, n_p = pad([rate(u[x["tag"]], np.r_[x["s"], x["t"]], np.r_[x["m"], x["mt"]], x["L"]) for x in kept if x["L"] <= 7])
    dp, Wp = weights([x["tag"] for x in kept if x["L"] <= 7])
    Sp = (deficit(Rp, n_p, np.zeros(len(n_p), int)) @ Wp).mean()
    pp = p_one(Sp, (relabel(Rp, n_p, np.random.default_rng(429), 9999) @ Wp).mean(1), True)
    print(f"Required post-coda check (clicks in (e, s+8] only, {ok.sum()} cues): S1 = {Sp:+.4f}, p = {pp:.4f}; "
          f"passes: {Sp < 0 and pp < .10}")
    print(f"Counts: heard codas {sum(len(st[0][1]) for st in steps)}, cues {len(sets)}, "
          f"abstained (< 2 matched) {len(sets) - len(kept)}, units {len(kept)}")
    report("B1", dates, D @ W, null @ W, True, len(kept), False, "S1")


# ---------- self-test --------------------------------------------------------------------------------------

def fake_tags(rng, effect, dates=6, hours=3):
    """Tags that click steadily (bouts of 20 min, 5 min silent) at 400-600 m and hear a coda every ~90 s
    of clicking. With `effect`, the wearer stops clicking for 4 s after each heard coda."""
    tags = {}
    for d in range(dates):
        name = f"sw90_{d + 1:03d}a"
        u, t = [], 100.
        while t < hours * 3600:
            if (t % 1500) < 1200:
                m = rng.uniform(.5, 1)
                for _ in range(int(300 / m)):
                    t += m * rng.uniform(.95, 1.05)
                    u.append(t)
            else:
                t += 300
        u = np.array(u)
        codas, s = [], 200.
        while s < u[-1] - 60:
            if (s % 1500) < 1180:
                gaps = [.2] * 4
                codas.append(dict(start=s, end=s + .8, n=5, gaps=gaps, voice="other"))
            s += rng.uniform(80, 100)
        if effect:
            u = remove(u, [x["start"] for x in codas], 4)
        p = 500 + 100 * np.sin(2 * np.pi * np.arange(hours * 36000 + 600) / 6000)
        tags[name] = build(name, clean(u, codas), codas, p)
    return tags


def last_line(fn, tags):
    """Run a score function on synthetic tags; return its last printed line."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        fn(tags)
    return out.getvalue().strip().splitlines()[-1]


def selftest():
    u = np.arange(0, 20, .5)
    ok, m, r3, n = prior(u, np.array([10., 10.4, 25.]))
    assert ok[0] and abs(m[0] - .5) < 1e-9 and abs(r3[0] - 1) < 1e-9 and n[0] == 12 and not ok[2]
    gap = np.r_[np.arange(0, 3, .5), np.arange(5.5, 9, .5)]          # a 3 s gap inside [t-6, t)
    assert not prior(gap, np.array([8.1]))[0][0]
    assert np.allclose(remove(np.arange(10.), [2], 4), [0, 1, 2, 7, 8, 9])
    assert np.allclose(remove(np.arange(10.), [2], 4, 2), [0, 1, 2, 3, 5, 7, 8, 9])
    assert list(spaced(np.array([0, 5, 12, 13]), np.ones(4, bool), 10)) == [True, False, True, False]
    T = np.arange(0., 100)
    got = assign(np.array([50.]), T, [np.abs(T - 50) >= 10], gap=8, away=16, rounds=3)[0]
    assert list(T[got]) == [34, 66, 26], T[got]                       # nearest first, ties to the earlier
    R, n = pad([[1, 0, 0], [0, 1]])
    assert np.allclose(deficit(R, n, np.array([0, 0])), [1, -1])
    for effect, want in ((True, lambda S, p: S < -.5 and p < .01), (False, lambda S, p: abs(S) < .2 and p > .01)):
        tags = fake_tags(np.random.default_rng(5), effect)
        kept = [x for g in tags.values() for x in b1_sets(g) if len(x["t"]) >= 2]
        assert len(kept) > 100 and all(len(x["t"]) <= 8 for x in kept)
        assert all(np.all(np.abs(x["t"] - x["s"]) >= 16) for x in kept)
        dates, W = weights([x["tag"] for x in kept])
        uu = {k: g.u for k, g in tags.items()}
        R, n = pad([rate(uu[x["tag"]], np.r_[x["s"], x["t"]], np.r_[x["m"], x["mt"]]) for x in kept])
        S = (deficit(R, n, np.zeros(len(n), int)) @ W).mean()
        p = p_one(S, (relabel(R, n, np.random.default_rng(0), 999) @ W).mean(1), True)
        assert want(S, p), (effect, S, p)
    tags = fake_tags(np.random.default_rng(6), False, dates=5, hours=1)
    kept = [x for g in tags.values() for x in b1_sets(g) if len(x["t"]) >= 2][:12]
    uu = {k: g.u for k, g in tags.items()}
    hi, _, _, _ = power(kept, uu, 1, "stop", reps=20, perms=199)
    lo, _, _, _ = power(kept, uu, 0, "stop", reps=20, perms=199, code=1)
    assert hi >= .9 and lo <= .2, (hi, lo)
    line = last_line(score, fake_tags(np.random.default_rng(5), True))
    assert re.fullmatch(r"RESULT B1 p=0\.0001 lodo_max=0\.0001 direction=6/6 units=\d+ abstain=no", line), line
    print("B1 selftest ok")


def main(root, mode):
    if mode == "--selftest":
        return selftest()
    tags = load(root)
    {"--calibrate": calibrate, "--score": score}[mode](tags)


if __name__ == "__main__":
    main(*sys.argv[1:3])
