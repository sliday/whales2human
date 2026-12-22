"""B5 · Slower first echolocation clicks after a heard coda

Frozen plan: thirty/plans.md, section B5, with COMMON C1-C10 from section B1 (inputs in b4.py).
Shared rules: thirty-plan.md.

  OMP_NUM_THREADS=1 python -I b5.py D --selftest | --calibrate | --score

Choices made before scoring
- Onsets are the B4 pool (b4.onsets). Both groups need >= 11 usual clicks within 60 s: the onset click
  and 10 more, the 11th at most o + 60. F = ln(median of those 10 gaps).
- H: the latest heard-coda end <= o-1 lies in [o-30, o-1] and no heard coda overlaps [o-1, o] (B4's
  eligibility at the true alignment). N: no marked coda of any voice or length overlaps [o-120, o+30].
  Intervals are closed.
- Matching: same tag, |depth difference| <= max(25 m, 20% of the H depth), |v10 difference| <= 0.4 m/s;
  nearest in depth first, ties by time; up to 6. An N onset may serve several sets.
- Score permutations: default_rng(433), one uniform member per set per draw, drawn as a 9,999 x sets
  array. Per-date p and leave-one-date-out p use the same draws. A date points the stated way if its
  value is above 0.
- Already-started SMD: (mean over sets of x_H minus the set's matched mean) / sqrt((var of x over H
  onsets + var of x over every matched membership) / 2), for depth, v10, pitch (degrees) and time from
  dive start to onset.
- Sensitivity: default_rng(1433). In each of 200 replicates every set with >= 2 matches gets one random
  match as pseudo-H, the other matches as its comparisons (same pseudo-H for every plant in a
  replicate). The plant adds ln(m) to the pseudo-H's F, which is the log median of its gaps times m,
  for a random rounded share f of the pseudo-sets; m in {1.10, 1.25}, f in {0, 0.5, 1}. 999
  permutations each; power = share of replicates with p < .05 (and <= .0017).
- --calibrate reads click intervals only after N onsets that are matched to some H onset; F of the H
  onsets is computed by --score only. It does count H onsets at the true alignment (needed for the
  abstention rule and the pseudo-sets). H is B4's eligible set, so B4's eligible count (not its locked
  count) is known before B4 is scored.

Deviations from the plan
- None.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b4  # noqa: E402


def enough(T, o):
    """At least 11 usual clicks in [o, o+60] (o is itself a usual click)."""
    u, j = T["u"], np.searchsorted(T["u"], o)
    return (j + 10 < len(u)) & (u[np.minimum(j + 10, len(u) - 1)] <= np.asarray(o) + 60)


def pace(T, o):
    """F = ln(median of the first 10 gaps between usual clicks, from the onset click)."""
    u = T["u"]
    return np.array([np.log(np.median(np.diff(u[j:j + 11]))) for j in np.searchsorted(u, o)])


def sets(T, on):
    """[(H onset index, matched N onset indices)] in the tag's onset pool; H with no match left out."""
    o, z, v = on["o"], on["depth"], on["v10"]
    ok = enough(T, o)
    H = b4.lock(o, *T["heard"][:2], [0.])[0][0] & ok
    ms, me = T["marked"]
    N = ok & ~((ms[None, :] <= o[:, None] + 30) & (me[None, :] >= o[:, None] - 120)).any(1)
    out = []
    for h in np.flatnonzero(H):
        m = np.flatnonzero(N & (np.abs(z - z[h]) <= max(25, .2 * z[h])) & (np.abs(v - v[h]) <= .4))
        if len(m):
            out.append((h, m[np.argsort(np.abs(z[m] - z[h]), kind="stable")][:6]))
    return out, int(H.sum()), int(N.sum()), int(ok.sum())


def values(Fm, pick, W):
    """Draws x dates for one chosen member per set (pick: draws x sets): D = F_chosen - mean(F_others)."""
    k, tot = np.isfinite(Fm).sum(1), np.nansum(Fm, 1)
    f = Fm[np.arange(len(Fm)), pick]
    return ((k * f - tot) / (k - 1)) @ W


def padded(rows, width=7):
    out = np.full((len(rows), width), np.nan)
    for j, r in enumerate(rows):
        out[j, :len(r)] = r
    return out


def smd(Ts, found):
    """Already-started check: SMD of H against matched N for depth, v10, pitch and time since dive start."""
    def covariates(T, on):
        i = on["i"]
        return dict(depth=on["depth"], v10=on["v10"], pitch=np.degrees(T["pitch"][i]),
                    since=(i - T["dstart"][on["dive"]]) / 10)
    xs = {}
    for T, on, ss in found:
        x = covariates(T, on)
        for k, v in x.items():
            a = xs.setdefault(k, ([], [], []))
            for h, m in ss:
                a[0].append(v[h] - v[m].mean())
                a[1].append(v[h])
                a[2].extend(v[m])
    for k, (d, h, m) in xs.items():
        x = np.mean(d) / np.sqrt((np.var(h) + np.var(m)) / 2) if np.var(h) + np.var(m) > 0 else 0.
        print(f"  SMD {k}: {x:+.2f}" + ("  FLAG |SMD| > 0.5" if abs(x) > .5 else ""))


def gather(Ts):
    found, counts = [], {}
    for T in Ts:
        on = b4.onsets(T)
        ss, nH, nN, n11 = sets(T, on)
        found.append((T, on, ss))
        c = counts.setdefault(T["date"], np.zeros(5, int))
        c += [len(on["o"]), n11, nH, nN, len(ss)]
    print("per date: onsets, with 11 clicks in 60 s, H, N, H with >= 1 match")
    for d, c in sorted(counts.items()):
        print(f"  {d}: {' '.join(map(str, c))}")
    tot = sum(counts.values())
    nd = sum(c[4] > 0 for c in counts.values())
    print(f"total {tot.tolist()}; sets on {nd} dates; matches per set "
          f"{[len(m) for _, _, ss in found for _, m in ss]}")
    return found, tot[4] < 8 or nd < 4


def calibrate(Ts, reps=200, perms=999):
    found, abstain = gather(Ts)
    print("plan abstains on counts:", "yes" if abstain else "no")
    smd(Ts, found)
    pools, tags = [], []
    for T, on, ss in found:
        for _, m in ss:
            if len(m) >= 2:  # a pseudo-set needs a comparison left
                pools.append(pace(T, on["o"][m]))
                tags.append(T["tag"])
    W, days = b4.weights(tags)
    print(f"pseudo-sets: {len(pools)} on {len(days)} dates")
    rng = np.random.default_rng(1433)
    plants = [(1., 0.), (1.10, .5), (1.10, 1.), (1.25, .5), (1.25, 1.)]
    ps, s0 = {x: [] for x in plants}, []
    for _ in range(reps):
        rows = []
        for F in pools:
            q = rng.integers(len(F))
            rows.append(np.r_[F[q], np.delete(F, q)])
        Fm = padded(rows)
        k = np.isfinite(Fm).sum(1)
        pick = (rng.random((perms, len(Fm))) * k).astype(int)
        for m, f in plants:
            Fp = Fm.copy()
            Fp[rng.permutation(len(Fp))[:round(f * len(Fp))], 0] += np.log(m)
            obs = values(Fp, np.zeros(len(Fp), int), W).mean()
            null = values(Fp, pick, W).mean(1)
            ps[m, f].append(b4.c.p_upper(null, obs))
            if f == 0:
                s0.append((obs, null.std()))
    s0 = np.array(s0)
    print(f"pseudo-real S5 with no plant: mean {s0[:, 0].mean():+.4f}, sd over replicates {s0[:, 0].std():.4f}; "
          f"permutation null sd mean {s0[:, 1].mean():.4f}")
    for (m, f), v in ps.items():
        v = np.array(v)
        print(f"planted x{m:.2f} at f={f}: share p<.05 {np.mean(v < .05):.2f}, p<=.0017 {np.mean(v <= .0017):.2f}, "
              f"median p {np.median(v):.3f}" + (" (false alarms)" if f == 0 else ""))
    print("reference x1.25 at f=0.5: power", "meets" if np.mean(np.array(ps[1.25, .5]) < .05) >= .5 else "BELOW",
          "the plan's 50%")


def score(Ts):
    found, abstain = gather(Ts)
    smd(Ts, found)
    rows, tags = [], []
    for T, on, ss in found:
        for h, m in ss:
            F = pace(T, on["o"][np.r_[h, m]])
            rows.append(F)
            tags.append(T["tag"])
            j = np.searchsorted(T["u"], on["o"][h])
            print(f"  {T['tag']} H at {on['o'][h]:.1f} s, {on['depth'][h]:.0f} m: gaps "
                  f"{np.round(np.diff(T['u'][j:j + 11]), 2).tolist()} F {F[0]:+.3f}; matched F {np.round(F[1:], 3).tolist()}")
    if not rows:
        print("RESULT B5 p=NA lodo_max=NA direction=0/0 units=0 abstain=yes")
        return dict(p=np.nan)
    Fm = padded(rows)
    W, days = b4.weights(tags)
    obs = values(Fm, np.zeros(len(Fm), int), W)
    pick = (np.random.default_rng(433).random((9999, len(Fm))) * np.isfinite(Fm).sum(1)).astype(int)
    print("missing follow-up 0 (onsets without 11 clicks in 60 s are not eligible, counted above)")
    return b4.report("B5", obs, values(Fm, pick, W), days, len(Fm), abstain, centre=np.zeros(len(days)))


def selftest():
    assert np.allclose(values(np.array([[1., 0, 0], [2, 1, np.nan]]), np.zeros(2, int), np.eye(2)), [1, 1])
    W, days = b4.weights(["sx00_000a", "sx00_000a", "sx00_000b", "sx01_000a"])
    assert days == ["sx00_000", "sx01_000"] and np.allclose(W[:, 0], [.25, .25, .5, 0]) and W[3, 1] == 1

    def world(slow):
        rng = np.random.default_rng(5)
        Ts = b4.synth(rng, ndates=5, dives=12, gap=lambda r, n: .8 * np.exp(r.normal(0, .1, n)))
        for T in Ts:
            on = b4.onsets(T)
            ends = np.array([q["end"] for q in T["codas"]])
            keep = np.zeros(len(ends), bool)
            for k, o in enumerate(on["o"]):  # even dives keep only the coda 1-30 s before onset (H), odd ones none (N)
                keep |= (k % 2 == 0) & (ends >= o - 30) & (ends <= o - 1)
                if slow and k % 2 == 0:
                    after = (T["u"] > o) & (T["u"] < o + 1000)
                    T["u"][after] = o + slow * (T["u"][after] - o)
            T["codas"] = [q for q, x in zip(T["codas"], keep) if x]
            b4.finish(T)
        return Ts
    T = world(0)[0]
    on = b4.onsets(T)
    ss, nH, nN, n11 = sets(T, on)
    assert nH == 6 and nN == 6 and n11 == 12
    z = on["depth"]
    for h, m in ss:  # every N onset within the depth tolerance, nearest first (6 N onsets per tag here)
        assert h % 2 == 0 and set(m) == {n for n in range(1, 12, 2) if abs(z[n] - z[h]) <= max(25, .2 * z[h])}
        assert np.all(np.diff(np.abs(z[m] - z[h])) >= 0)
    assert np.allclose(pace(dict(u=np.arange(20.)), [3.]), 0)
    for slow, ok in ((1.25, lambda r: r["p"] < .001 and abs(r["S"] - np.log(1.25)) < .05), (0, lambda r: r["p"] > .05)):
        assert ok(score(world(slow)))
    calibrate(world(0), reps=5, perms=99)  # the calibration path runs
    print("selftest ok")


def main(D, mode):
    t0 = time.time()
    if mode == "--selftest":
        selftest()
    else:
        Ts = b4.load(D)
        print(f"loaded {len(Ts)} tags in {time.time() - t0:.0f} s")
        {"--calibrate": calibrate, "--score": score}[mode](Ts)
    print(f"runtime {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
