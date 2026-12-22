"""B4 · Timing lock: does echolocation start 1-5 s after a heard coda ends?

Frozen plan: thirty/plans.md, section B4, with COMMON C1-C10 from section B1. Shared rules:
thirty-plan.md. This file also holds the COMMON inputs that b5.py and b6.py import.

  OMP_NUM_THREADS=1 python -I b4.py D --selftest | --calibrate | --score

D holds S19A/retag.csv, S06/*.mat and CUE/clall.txt (or CUE/clicks.npz), as for common.py.

Choices made before scoring
- Onset: the first usual click (C3) of each dive (C6: run of S06 samples deeper than 10 m). The dive
  counts if that click lies at >= 20 m with v10 > 0.3 m/s, both finite, and more than 30 s from a
  shared click or a skip. This gives the plan's unconditional pool exactly: 121 onsets, same per date.
- Shared clicks (C4) are searched on the raw click lists with next_click.shared, both directions of
  every PAIRS entry; 078c meets 078a/b only up to SKIP_078C and 078d only after it; 078a/b with 078d
  are not checked.
- A heard coda [s, e] overlaps [o-1, o] if s <= o and e >= o-1 (closed intervals). L uses the latest
  heard-coda end <= o-1. Eligible: no overlap and L <= 30; locked: L <= 5.
- Per date: the date's value at the true alignment against the same date's values at the 1,082 shifts
  (shifts where the date has no eligible onset left out). The date counts in the stated direction if
  its value is above the mean of its shifted values. Leave-one-date-out uses the same shifts.
- Sensitivity: the 100 pseudo-real alignments delta0 are drawn from the shift list with
  default_rng(1432), with replacement. The planted share f is of the onsets eligible and unlocked at
  delta0, pooled over tags, rounded, chosen at random. The synthetic clicks go into the usual-click list
  and the onsets are found again from it, so a planted onset above 20 m or before the dive start is
  treated as the score would treat it.
- Before the score only the onset pool and eligible counts at shifted codas are printed. Eligible and
  locked onsets at the true alignment, and onsets inside a heard coda, are printed by --score only.

Deviations from the plan
- None.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

nc = c.nc
TAGS = ("sw14_106a", "sw14_106b", "sw14_114a", "sw14_114b", "sw14_119a", "sw14_119b", "sw15_061b",
        "sw15_078a", "sw15_078b", "sw15_078c", "sw15_085a", "sw15_090a", "sw15_090b", "sw15_091a",
        "sw15_091b", "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a", "sw16_115b", "sw16_133a")  # C2
SHIFTS = np.array([s * k for k in range(60, 601) for s in (1, -1)], float)  # 1,082 coda shifts


def index(tag, t):
    """S06 sample (10 Hz) at click-file time t (C6)."""
    return np.floor(10 * c.sensor_time(tag, t)).astype(int)


def finish(T):
    """Add dive labels, dive starts, hole dives and heard-coda arrays to a tag record."""
    p, u = T["p"], T["u"]
    deep = p > 10                                   # NaN is not deeper than 10 m
    first = deep & ~np.r_[False, deep[:-1]]
    T["lab"] = np.cumsum(first) * deep              # 0 outside dives, k inside dive k
    T["dstart"] = np.r_[0, np.flatnonzero(first)]   # first sample of dive k
    top, clicked = np.zeros(len(T["dstart"])), np.zeros(len(T["dstart"]), bool)
    np.maximum.at(top, T["lab"], np.nan_to_num(p))
    i = index(T["tag"], u)
    clicked[T["lab"][i[(i >= 0) & (i < len(p))]]] = True
    T["hole"] = (top >= 300) & ~clicked              # hole dive: max >= 300 m, no usual click
    h = [q for q in T["codas"] if q["voice"] == "other" and q["n"] >= 3]
    T["heard"] = tuple(np.array([q[k] for q in h], float) for k in ("start", "end", "row"))
    T["marked"] = tuple(np.array([q[k] for q in T["codas"]], float) for k in ("start", "end"))
    T["date"] = T["tag"][:8]
    return T


def load(D, tags=TAGS):
    """COMMON C1-C6 per tag: usual clicks u, S06 depth p and pitch, dives, codas, shared-click times."""
    pairs = {k: off for k, off in c.PAIRS.items() if set(k) & set(tags)}
    raw = c.clicks(D, set(tags) | {k for pair in pairs for k in pair})
    cod = c.codas(D)
    bad = {k: [] for k in raw}
    for (a, b), off in pairs.items():
        if "sw15_078d" in (a, b) and "sw15_078c" not in (a, b):
            continue
        ta, tb = raw[a][0], raw[b][0]
        if "sw15_078c" in (a, b):  # 078c meets 078a/b only before its skip and 078d only after
            late = "sw15_078d" in (a, b)
            if a == "sw15_078c":
                ta = ta[(ta > c.SKIP_078C) == late]
            else:
                tb = tb[(tb > c.SKIP_078C) == late]
        bad[a].append(ta[nc.shared(ta, tb + off)])
        bad[b].append(tb[nc.shared(tb, ta - off)])
    Ts = []
    for tag in tags:
        x, cc = c.sensors(D, tag), cod.get(tag, [])
        u = nc.usual(raw[tag][0])
        hits = np.sort(np.concatenate([q["start"] + np.r_[0, np.cumsum(q["gaps"])] for q in cc] or [[]]))
        u = u[~nc.beside(u, hits, .005)]  # C3: no click within 5 ms of a marked coda click
        Ts.append(finish(dict(tag=tag, u=u, p=x["p"], pitch=x["pitch"], codas=cc,
                              bad=np.unique(np.concatenate(bad[tag] or [[]])))))
    return Ts


def onsets(T, u=None):
    """First usual click of each dive, kept at >= 20 m with v10 > 0.3, finite S06, 30 s from shared clicks and skips."""
    u = T["u"] if u is None else u
    p = T["p"]
    i = index(T["tag"], u)
    inside = (i >= 0) & (i < len(p))
    d = np.zeros(len(u), int)
    d[inside] = T["lab"][i[inside]]
    dive, k = np.unique(d, return_index=True)
    dive, k = dive[dive > 0], k[dive > 0]
    o, io = u[k], i[k]
    z = p[io]
    v = np.where(io >= 100, (z - p[np.maximum(io - 100, 0)]) / 10, np.nan)
    keep = (z >= 20) & (v > .3) & np.isfinite(v) & ~nc.beside(o, T["bad"]) & ~c.near_skip(T["tag"], o)
    return dict(o=o[keep], i=io[keep], dive=dive[keep], depth=z[keep], v10=v[keep])


def lock(o, hs, he, shifts):
    """Draws x onsets: eligible, locked and L, with heard codas moved by each shift."""
    S, E = np.sort(hs), np.sort(he)
    x = np.asarray(o, float)[None, :] - np.asarray(shifts, float)[:, None]  # onset against unshifted codas
    if not len(E):
        z = np.zeros(x.shape, bool)
        return z, z, np.full(x.shape, np.inf)
    over = np.searchsorted(S, x, "right") > np.searchsorted(E, x - 1, "left")  # some coda overlaps [o-1, o]
    k = np.searchsorted(E, x - 1, "right")
    L = np.where(k > 0, x - E[np.maximum(k - 1, 0)], np.inf)
    elig = ~over & (L <= 30)
    return elig, elig & (L <= 5), L


def tally(Ts, ons, shifts):
    """Locked and eligible onset counts, draws x tags."""
    out = [lock(on["o"], T["heard"][0], T["heard"][1], shifts) for T, on in zip(Ts, ons)]
    return np.stack([lo.sum(1) for _, lo, _ in out], 1), np.stack([el.sum(1) for el, _, _ in out], 1)


def mean_ok(a, axis):
    """Mean over finite entries; NaN where there are none."""
    ok = np.isfinite(a)
    n = ok.sum(axis)
    return np.where(n > 0, np.where(ok, a, 0).sum(axis) / np.maximum(n, 1), np.nan)


def by_date(values, dates):
    """Draws x tags -> draws x dates (mean over the date's tags with a value), and the date names."""
    days = sorted(set(dates))
    return np.stack([mean_ok(values[:, [x == d for x in dates]], 1) for d in days], 1), days


def weights(tags):
    """Units x dates: a date's value is the mean over its tags of the tag-mean (units listed by tag)."""
    days = sorted({t[:8] for t in tags})
    W = np.zeros((len(tags), len(days)))
    for j, t in enumerate(tags):
        W[j, days.index(t[:8])] = 1 / (tags.count(t) * len({x for x in tags if x[:8] == t[:8]}))
    return W, days


def s4(locked, elig, dates):
    """Per draw: the per-date values of locked/eligible (tags with eligible onsets), and the date names."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return by_date(locked / elig, dates)


def report(ID, obs, null, days, units, abstain, centre=None):
    """Score, one-sided p, per-date values and p, leave-one-date-out p, and the RESULT line.

    obs: per-date values at the real alignment; null: draws x dates. The score is the mean over dates
    with a value. A date points the stated way if its value is above `centre` (default: its null mean)."""
    S, Sn = mean_ok(obs, 0), mean_ok(null, 1)
    p = c.p_upper(Sn[np.isfinite(Sn)], S) if np.isfinite(S) else np.nan  # no eligible unit: no p
    centre = mean_ok(null, 0) if centre is None else centre
    print(f"{ID}: score {S:.4f}, null mean {mean_ok(Sn, 0):.4f} sd {np.std(Sn[np.isfinite(Sn)]):.4f}, "
          f"{np.isfinite(Sn).sum()} null draws, one-sided p {p:.4f}")
    lodo, k, n = [], 0, 0
    for j, d in enumerate(days):
        if not np.isfinite(obs[j]):
            print(f"  {d}: no eligible unit")
            continue
        n, k = n + 1, k + int(obs[j] > centre[j])
        col = null[:, j][np.isfinite(null[:, j])]
        rest = np.arange(len(days)) != j
        s, sn = mean_ok(obs[rest], 0), mean_ok(null[:, rest], 1)
        lodo.append(c.p_upper(sn[np.isfinite(sn)], s) if np.isfinite(s) else np.nan)
        print(f"  {d}: value {obs[j]:.4f} (direction against {centre[j]:.4f}), p alone {c.p_upper(col, obs[j]):.4f}; "
              f"without it score {s:.4f}, p {lodo[-1]:.4f}")
    lm = f"{np.nanmax(lodo):.4f}" if n > 1 else "NA"
    pp = f"{p:.4f}" if np.isfinite(p) else "NA"
    print(f"RESULT {ID} p={pp} lodo_max={lm} direction={k}/{n} units={units} abstain={'yes' if abstain else 'no'}")
    return dict(p=p, S=S, lodo=lodo, k=k, n=n)


def plant(Ts, ons, d0, f, rng):
    """Onsets after planting a lock in a share f of the onsets eligible but unlocked at shift d0:
    usual clicks from e_last + U(1, 5) s, every 0.8 s, up to the real first click."""
    cand = []
    for t, (T, on) in enumerate(zip(Ts, ons)):
        el, lo, L = lock(on["o"], T["heard"][0], T["heard"][1], [d0])
        cand += [(t, on["o"][j], on["o"][j] - L[0, j]) for j in np.flatnonzero(el[0] & ~lo[0])]
    extra = {}
    for j in rng.permutation(len(cand))[:round(f * len(cand))]:
        t, o, e = cand[j]
        extra.setdefault(t, []).append(np.arange(e + rng.uniform(1, 5), o, .8))
    out = list(ons)
    for t, x in extra.items():
        out[t] = onsets(Ts[t], np.sort(np.concatenate([Ts[t]["u"], *x])))
    return out


def calibrate(Ts, reps=100):
    dates = [T["date"] for T in Ts]
    ons = [onsets(T) for T in Ts]
    days = sorted(set(dates))
    pool = {d: sum(len(on["o"]) for T, on in zip(Ts, ons) if T["date"] == d) for d in days}
    print(f"onset pool (unconditional): {sum(pool.values())} on {sum(v > 0 for v in pool.values())} dates", pool)
    lo, el = tally(Ts, ons, SHIFTS)
    per, _ = s4(lo, el, dates)
    S = mean_ok(per, 1)
    ok = np.isfinite(S)
    print(f"null at the 1,082 shifts only: {ok.sum()} valid, S4 mean {S[ok].mean():.4f} sd {S[ok].std():.4f}, "
          f"95th {np.quantile(S[ok], .95):.4f}, 99th {np.quantile(S[ok], .99):.4f}, max {S[ok].max():.4f}")
    print(f"shifts with S4 = 1: {np.mean(S[ok] >= 1):.3f}; smallest attainable p {c.p_upper(S[ok], 1.):.4f}; "
          f"plan abstains if fewer than 999 shifts are valid: {'yes' if ok.sum() < 999 else 'no'}")
    ed, _ = by_date(el.astype(float), dates)  # mean eligible per tag; times tags per date below
    ntag = np.array([dates.count(d) for d in days])
    print(f"eligible onsets at shifted codas: total mean {el.sum(1).mean():.1f}, range {el.sum(1).min()}-{el.sum(1).max()}; "
          f"dates with any: mean {np.isfinite(per).sum(1).mean():.1f}, min {np.isfinite(per).sum(1).min()}")
    for j, d in enumerate(days):
        print(f"  {d}: eligible per shift mean {(ed[:, j] * ntag[j]).mean():.2f} max {(ed[:, j] * ntag[j]).max():.0f}; "
              f"null locked share mean {mean_ok(per[:, j], 0):.3f} ({np.isfinite(per[:, j]).sum()} shifts with eligible)")
    rng = np.random.default_rng(1432)
    ps = {f: [] for f in (0, .25, .5)}
    for _ in range(reps):
        d0 = rng.choice(SHIFTS)
        comb = d0 + SHIFTS
        comb = comb[np.abs(comb) >= 60]  # never near the true alignment
        for f in ps:
            lo, el = tally(Ts, plant(Ts, ons, d0, f, rng), np.r_[d0, comb])
            S = mean_ok(s4(lo, el, dates)[0], 1)
            ps[f].append(c.p_upper(S[1:][np.isfinite(S[1:])], S[0]) if np.isfinite(S[0]) else 1.)
    for f, v in ps.items():
        v = np.array(v)
        print(f"planted lock f={f}: {reps} pseudo-real alignments, share p<.05 {np.mean(v < .05):.2f}, "
              f"p<=.0017 {np.mean(v <= .0017):.2f}, median p {np.median(v):.3f}" + (" (false alarms)" if f == 0 else ""))
    print("reference f=0.5: power", "meets" if np.mean(np.array(ps[.5]) < .05) >= .5 else "BELOW", "the plan's 50%")


def score(Ts):
    dates = [T["date"] for T in Ts]
    ons = [onsets(T) for T in Ts]
    lo, el = tally(Ts, ons, np.r_[0., SHIFTS])
    per, days = s4(lo, el, dates)
    pool = dropped = inside = 0
    cases, hist = [], np.zeros(30, int)
    for T, on in zip(Ts, ons):
        hs, he, rows = T["heard"]
        e1, l1, L = lock(on["o"], hs, he, [0.])
        x1 = np.asarray(on["o"])[None, :]
        pool += len(on["o"])
        dropped += int((np.searchsorted(np.sort(hs), x1, "right") > np.searchsorted(np.sort(he), x1 - 1, "left")).sum())
        inside += sum(bool(((hs <= o) & (he >= o)).any()) for o in on["o"])
        hist += np.histogram(L[e1], np.arange(0, 31))[0]
        for j in np.flatnonzero(l1[0]):
            row = int(rows[np.argmin(np.abs(he - (on["o"][j] - L[0, j])))])
            cases.append((T["tag"], row, round(float(L[0, j]), 2), round(float(on["depth"][j]), 1)))
    print(f"onsets {pool}; dropped, heard coda over [o-1, o] {dropped} (of which inside a heard coda {inside}); "
          f"no heard-coda end 1-30 s before {pool - dropped - el[0].sum()}; eligible {el[0].sum()}; "
          f"locked {lo[0].sum()}; missing follow-up 0")
    print("L histogram, 1-s bins from 0:", hist.tolist())
    print("locked cases (tag, S19A row, L s, depth m):", cases)
    valid = int(np.isfinite(mean_ok(per[1:], 1)).sum())
    abstain = el[0].sum() < 10 or np.isfinite(per[0]).sum() < 5 or valid < 999
    return report("B4", per[0], per[1:], days, int(el[0].sum()), abstain)


def synth(rng, ndates=6, dives=8, lag=None, gap=lambda rng, n: np.full(n, .8)):
    """Synthetic tags: dives at 1 m/s to 600 m, clicks from 60-100 m depth; per dive one heard coda
    ending `lag` s before the onset (U(1, 30) s if None) and heard codas every 10-30 s within 700 s,
    none from 35 s before to 5 s after the onset."""
    Ts = []
    for d in range(ndates):
        p, u, cod = np.zeros(dives * 20000 + 3000), [], []
        for k in range(dives):
            t0 = 2000 * k + 300
            p[10 * t0:10 * (t0 + 1800)] = np.r_[np.arange(6000) / 10, np.full(6000, 600.), 600 - np.arange(6000) / 10]
            o = t0 + rng.uniform(60, 100)
            u.append(o + np.r_[0, np.cumsum(gap(rng, 1000))])
            e = o - 700 + np.cumsum(rng.uniform(10, 30, 80))
            e = np.r_[o - (rng.uniform(1, 30) if lag is None else lag), e[((e < o - 35) | (e > o + 5)) & (e < o + 700)]]
            cod += [dict(start=x - .8, end=x, n=5, gaps=[.2] * 4, row=len(cod) + 2 + j, voice="other", rec=f"r{k}")
                    for j, x in enumerate(e)]
        Ts.append(finish(dict(tag=f"sx{d:02d}_000a", u=np.concatenate(u), p=p, pitch=np.zeros(len(p)),
                              codas=cod, bad=np.array([]))))
    return Ts


def selftest():
    # lock(): onset 100 locked (L 4), 200 eligible (L 25), 300 dropped (inside a coda)
    el, lo, L = lock([100., 200., 300.], np.array([90., 150., 299.5]), np.array([96., 175., 300.5]), [0., 10.])
    assert el.tolist() == [[True, True, False], [False, True, False]] and lo.tolist() == [[True, False, False], [False] * 3]
    assert np.allclose(L[0, :2], [4, 25]) and np.isclose(L[1, 1], 15)
    per, days = s4(np.array([[1, 0, 1]]), np.array([[4, 0, 2]]), ["a", "a", "b"])
    assert np.isclose(mean_ok(per, 1)[0], .375) and days == ["a", "b"]
    rng = np.random.default_rng(0)
    T = synth(rng, 1, 3)[0]
    on = onsets(T)
    assert len(on["o"]) == 3 and np.all(on["depth"] >= 60) and np.allclose(on["v10"], 1)
    for lag, ok in ((3, lambda r: r["p"] <= .002 and r["k"] == 6), (None, lambda r: r["p"] > .05)):
        Ts = synth(np.random.default_rng(1), lag=lag)
        assert ok(score(Ts))
    ons = [onsets(T) for T in Ts]
    # planting at a wrong shift locks every eligible unlocked onset there
    d0 = 300.
    lo0, el0 = tally(Ts, ons, [d0])
    lo1, el1 = tally(Ts, plant(Ts, ons, d0, 1., rng), [d0])
    assert lo1.sum() == el1.sum() == el0.sum() > lo0.sum()
    calibrate(Ts, reps=3)  # the calibration path runs
    print("selftest ok")


def main(D, mode):
    t0 = time.time()
    if mode == "--selftest":
        selftest()
    else:
        Ts = load(D)
        print(f"loaded {len(Ts)} tags in {time.time() - t0:.0f} s")
        {"--calibrate": calibrate, "--score": score}[mode](Ts)
    print(f"runtime {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
