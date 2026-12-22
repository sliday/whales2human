"""B2 · Heard coda in the silent descent: echolocation starts later.

Frozen plan: the B2 section of plans.md (this folder); shared rules in ../thirty-plan.md. Loader and helpers
from b1.py (COMMON C1-C8). The joint assignment of matched moments to heard and own cues lives here; b3.py
uses it.

  OMP_NUM_THREADS=1 python -I b2.py D --selftest    synthetic data with a known answer
  OMP_NUM_THREADS=1 python -I b2.py D --calibrate   counts, pseudo-cue null and planted power; no real cue's clicks read
  OMP_NUM_THREADS=1 python -I b2.py D --score       the one real score

Choices made before scoring
- As b1.py for C2-C6 (tags, usual clicks, shared clicks, S06 index, finite check, dives, hole dives).
- 'No u click between the start of the current dive and s': the last u click before s lies at an S06 sample
  before the dive's first sample deeper than 10 m (or there is none). The same rule makes a matched moment
  'silent since that dive's start'. '>= 60 s since the last click' holds when there is no earlier click.
- Matched moments are whole seconds from 0 to the last u click - 30 s that lie in a dive (S06 > 10 m) that
  is not a hole dive. 'S06 finite' for them is over [t-15, t+30], as for cues. Time since dive start =
  (S06 sample of t - first sample of the dive) / 10.
- Joint assignment: heard and own cues of a tag (both after the 30 s spacing within their voice) in time
  order; '>= 30 s from any cue' means any such cue of either voice; '>= 10 s from any used moment' counts
  moments used by any set on the tag. Ties to the earlier second.
- Y(t) = 1 if any u click lies in (t, t+30] (the same as 'first u click after t in (t, t+30]').
- Plant: in each replicate round(f x sets) pseudo-cues, drawn at random, get u deleted in (t, t+30] on the
  tag's list; every member's Y is recomputed on that list. Replicates use default_rng([1430, replicate, f code]).
- Already-started features at s (or t), from S06 sample i: v10; dv = (p[i] - p[i-50]) / 5 - (p[i-100] -
  p[i-150]) / 5; pitch = mean of pitch[i-50:i] (rad); log RMS of successive differences of A over samples
  i-100 .. i-1. SMD as in b1.py. The no-vote dv rerun (score only) repeats the joint assignment with
  |dv(t) - dv(s)| <= 0.2 m/s added for every cue.
- Power is the share of 200 replicates with p < .05 (999 permutations) and with p <= .0017.

Deviations from the plan
- None in the rules. Heard counts match the plan (53 cues on 11 dates, 34 valid on 9). Own counts: 45 cues
  as planned, but 33 valid rather than the plan's 32 (15_091 has 3, not 2; sw15_091a's own cue at 7,876 s
  keeps exactly 2 moments). Nothing was tuned to match.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b1  # noqa: E402
from b1 import at, depth, dive_of, finite, take, v10  # noqa: E402

FEATURES = ("v10", "dv", "pitch", "log RMS dA")


def features(g, t):
    i = at(g, t)
    p = lambda k: take(g.p, i - k)  # noqa: E731
    out = [v10(g, t), (p(0) - p(50)) / 5 - (p(100) - p(150)) / 5]
    if g.pitch is not None:
        w = np.arange(-50, 0)
        out.append(np.nanmean(take(g.pitch, i[:, None] + w), 1) if len(i) else np.zeros(0))
        w = np.arange(-100, -1)
        out.append(np.log(np.sqrt(np.nanmean(take(g.a2, i[:, None] + w), 1))) if len(i) else np.zeros(0))
    return np.array(out).T.reshape(len(np.atleast_1d(t)), -1)


def silent(g, t):
    """No u click from the start of t's dive up to t, and none in [t-60, t)."""
    k = np.searchsorted(g.u, t) - 1
    last = take(g.u, k)
    d = dive_of(g, t)
    start = take(g.dstart, d, -1)
    return (d >= 0) & ((k < 0) | ((t - last >= 60) & (at(g, np.nan_to_num(last)) < start)))


def cues(g, voice, steps=None):
    """Fresh codas of one voice in the silent descent (B2 rules; own codas also not double-credited)."""
    j = np.array([i for i, x in enumerate(g.codas) if x["voice"] == voice and x["n"] >= 3
                  and not x.get("double")], int)
    s = g.start[j]
    rules = [("depth >= 20 m and v10 > 0.3 m/s", lambda: (depth(g, s) >= 20) & (v10(g, s) > .3)),
             ("a click since dive start or in [s-60, s)", lambda: silent(g, s)),
             ("another coda in [s-5, s]", lambda: ~b1.others(g, j, -5, 0)),
             ("S06 missing in [s-15, s+30]", lambda: b1.finite(g, s, -15, 30)),
             ("no follow-up (s+30 after last click)", lambda: s + 30 <= g.u[-1]),
             ("shared click, skip or hole dive", lambda: ~b1.bad(g, s) & ~b1.in_hole(g, s))]
    ok, log = np.ones(len(s), bool), []
    for name, rule in rules:
        ok &= rule()
        log.append((name, ok.copy()))
    ok = b1.spaced(s, ok, 30)
    log.append(("< 30 s after the previous cue", ok.copy()))
    if steps is not None:
        steps.append(log)
    return s[ok]


def joint(g, dv_tol=None, steps=None):
    """B2/B3 sets on one tag: every heard and own cue with its matched silent-descent moments."""
    heard, own = cues(g, "other", None if steps is None else steps["other"]), cues(
        g, "wearer", None if steps is None else steps["wearer"])
    s = np.r_[heard, own]
    voice = np.array(["other"] * len(heard) + ["wearer"] * len(own))
    o = np.argsort(s, kind="stable")
    s, voice = s[o], voice[o]
    if not len(s):
        return []
    T = np.arange(0, np.floor(g.u[-1] - 30) + 1)
    d = dive_of(g, T)
    ok = (d >= 0) & ~b1.in_hole(g, T) & silent(g, T) & (v10(g, T) > .3) & ~b1.marked(g, T, -30, 30) \
        & finite(g, T, -15, 30) & ~b1.bad(g, T)
    T, d = T[ok], d[ok]
    since = (at(g, T) - g.dstart[d]) / 10
    fT, fs = features(g, T), features(g, s)
    ds, dT, ss = depth(g, s), depth(g, T), (at(g, s) - g.dstart[dive_of(g, s)]) / 10
    cd = dive_of(g, s)
    fits = []
    for i in range(len(s)):
        f = (d != cd[i]) & (np.abs(T - s[i]) >= 120) & (np.abs(fT[:, 0] - fs[i, 0]) <= .4) \
            & (np.abs(dT - ds[i]) <= max(15, .15 * ds[i])) & (np.abs(since - ss[i]) <= 120)
        if dv_tol is not None:
            f &= np.abs(fT[:, 1] - fs[i, 1]) <= dv_tol
        fits.append(f)
    chosen = b1.assign(s, T, fits, gap=10, away=30, dive=d, per_dive=2)
    return [dict(tag=g.name, voice=voice[i], s=s[i], t=T[k], dives=d[k], f=fs[i], ft=fT[k],
                 valid=len(k) >= 2 and len(set(d[k])) >= 2) for i, k in enumerate(chosen)]


def all_sets(tags, dv_tol=None, steps=None):
    return [x for g in tags.values() for x in joint(g, dv_tol, steps)]


def onset(u, t):
    """Y = 1 if a u click lies in (t, t+30]."""
    t = np.asarray(t, float)
    return (np.searchsorted(u, t + 30, "right") > np.searchsorted(u, t, "right")).astype(float)


def pseudo(sets, u, rng, plant):
    """Calibration: drop the real cue; a random matched moment is the pseudo-cue (first column). Pseudo-cues
    with `plant` get u deleted in (t, t+30]; every member's Y is recomputed on the planted lists."""
    pick = [rng.integers(len(x["t"])) for x in sets]
    v = {tag: b1.remove(u[tag], [x["t"][k] for x, k, h in zip(sets, pick, plant) if h and x["tag"] == tag], 30)
         for tag in {x["tag"] for x in sets}}
    return [onset(v[x["tag"]], x["t"][np.r_[k, np.delete(np.arange(len(x["t"])), k)]]) for x, k in zip(sets, pick)]


def counts(sets, steps, voice):
    log = steps[voice]
    name = {"other": "Heard", "wearer": "Own"}[voice]
    print(f"{name} codas (>= 3 clicks{', not double-credited' if voice == 'wearer' else ''}) on C2 tags, "
          "left after each rule in turn:")
    print(f"  {'marked':44s} {sum(len(st[0][1]) for st in log)}")
    for k, (rule, _) in enumerate(log[0]):
        print(f"  {rule:44s} {sum(int(st[k][1].sum()) for st in log)}")
    mine = [x for x in sets if x["voice"] == voice]
    valid = [x for x in mine if x["valid"]]
    print(f"  {'< 2 moments from >= 2 other dives (abstained)':44s} {len(valid)}")
    by = {}
    for x in mine:
        b = by.setdefault(x["tag"][2:8], [0, 0, 0])
        b[0] += 1
        b[1] += x["valid"]
        b[2] += len(x["t"]) if x["valid"] else 0
    print(f"  per date: cues / valid / matched moments in valid sets: "
          + ", ".join(f"{d} {b[0]}/{b[1]}/{b[2]}" for d, b in sorted(by.items())))
    print(f"  valid {len(valid)} on {len({x['tag'][2:8] for x in valid})} dates")
    return valid


def already(valid, label=""):
    out = []
    for k, name in enumerate(FEATURES[:len(valid[0]["f"])]):     # synthetic tags have no pitch or A
        a = [x["f"][k] for x in valid]
        b = np.concatenate([x["ft"][:, k] for x in valid])
        out.append(b1.smd(a, b))
        print(f"  already-started SMD{label} {name}: {out[-1]:+.2f}{'  FLAG |SMD| > 0.5' if abs(out[-1]) > .5 else ''}")
    return np.array(out)


def power(sets, u, f, reps=200, perms=999, code=0):
    dates, W = b1.weights([x["tag"] for x in sets])
    p, S = [], []
    for rep in range(reps):
        rng = np.random.default_rng([1430, rep, code])
        plant = np.zeros(len(sets), bool)
        plant[rng.permutation(len(sets))[:int(round(f * len(sets)))]] = True
        R, n = b1.pad(pseudo(sets, u, rng, plant))
        S.append((b1.deficit(R, n, np.zeros(len(n), int)) @ W).mean())
        p.append(b1.p_one(S[-1], (b1.relabel(R, n, rng, perms) @ W).mean(1), True))
    p = np.array(p)
    return np.mean(p < .05), np.mean(p <= b1.HOLM), np.array(S)


def calibrate(tags):
    steps = {"other": [], "wearer": []}
    sets = all_sets(tags, steps=steps)
    valid = counts(sets, steps, "other")
    counts(sets, steps, "wearer")
    nd = len({x["tag"][2:8] for x in valid})
    print(f"B2 abstain = {'yes' if len(valid) < 20 or nd < 6 else 'no'} (needs >= 20 valid heard cues on >= 6 dates)")
    already(valid)
    u = {k: g.u for k, g in tags.items()}
    print("Pseudo-cue null and planted delay (real cues dropped; 200 replicates x 999 permutations):")
    for code, f in enumerate((0, .25, .5, 1)):
        pw, ph, S = power(valid, u, f, code=code)
        print(f"  f={f:.2f}: p<.05 {pw:.2f}, p<=.0017 {ph:.2f}; pseudo S2 mean {S.mean():+.3f} sd {S.std():.3f} "
              f"[5%, 95%] [{np.quantile(S, .05):+.3f}, {np.quantile(S, .95):+.3f}]")
    print("Reference plant: f = 0.5. Inconclusive if its power at p < .05 is below 0.50.")


def latency(u, t):
    k = np.searchsorted(u, t, "right")
    return f"{u[k] - t:.0f}" if k < len(u) else "none"


def scored(valid, u, rng, draws=9999):
    dates, W = b1.weights([x["tag"] for x in valid])
    R, n = b1.pad([onset(u[x["tag"]], np.r_[x["s"], x["t"]]) for x in valid])
    D = b1.deficit(R, n, np.zeros(len(n), int))
    return dates, W, R, D, b1.relabel(R, n, rng, draws)


def score(tags):
    steps = {"other": [], "wearer": []}
    sets = all_sets(tags, steps=steps)
    valid = counts(sets, steps, "other")
    nd = len({x["tag"][2:8] for x in valid})
    already(valid)
    if len(valid) < 20 or nd < 6:
        print(f"RESULT B2 p=NA lodo_max=NA direction=0/0 units={len(valid)} abstain=yes")
        return
    u = {k: g.u for k, g in tags.items()}
    dates, W, R, D, null = scored(valid, u, np.random.default_rng(430))
    for x, r, dd in zip(valid, R, D):
        v = tags[x["tag"]].u
        print(f"  {x['tag']} s={x['s']:.1f}: Y={r[0]:.0f} latency {latency(v, x['s'])} s, D={dd:+.2f}; matched Y "
              + "".join(f"{q:.0f}" for q in r[1:len(x['t']) + 1]) + ", latencies "
              + " ".join(latency(v, t) for t in x["t"]))
    dv = [x for x in all_sets(tags, dv_tol=.2) if x["voice"] == "other" and x["valid"]]
    if dv:
        _, W2, _, D2, null2 = scored(dv, u, np.random.default_rng(430))
        print(f"No-vote rerun matching dv within 0.2 m/s: {len(dv)} cues, S2 = {(D2 @ W2).mean():+.4f}, "
              f"p = {b1.p_one((D2 @ W2).mean(), (null2 @ W2).mean(1), True):.4f}")
    print(f"Counts: heard codas {sum(len(st[0][1]) for st in steps['other'])}, cues "
          f"{sum(x['voice'] == 'other' for x in sets)}, abstained (no valid set) "
          f"{sum(x['voice'] == 'other' and not x['valid'] for x in sets)}, units {len(valid)}")
    b1.report("B2", dates, D @ W, null @ W, True, len(valid), False, "S2")


# ---------- self-test --------------------------------------------------------------------------------------

def fake_tags(rng, delay, dates=8, dives=16):
    """Tags that dive every 2,980 s: 8 min at the surface, descent at 1 m/s to 800 m (silent until an onset
    60-200 s in), clicking every 0.7 s to the end of 15 min at the bottom, silent ascent. Heard and own codas fall in the silent
    descent of half the dives. `delay`: voice -> onset delayed to at least 45 s after such a coda."""
    tags = {}
    for k in range(dates):
        name = f"sw91_{k + 1:03d}a"
        p, u, codas = [], [], []
        for n in range(dives):
            t0 = n * 2980 + 480
            p.append(np.zeros(4800))
            down = np.arange(0, 800, .1)
            p += [down, np.full(9000, 800.), down[::-1]]
            on = t0 + rng.uniform(60, 200)
            if n % 2:
                voice = "other" if (n // 2) % 2 == 0 else "wearer"
                s = t0 + rng.uniform(30, on - t0 - 10)
                codas.append(dict(start=s, end=s + 1, n=5, gaps=[.25] * 4, voice=voice))
                if voice in delay:
                    on = max(on, s + 45)
            u.append(np.arange(on, t0 + 800 + 900, .7))
        tags[name] = b1.build(name, np.concatenate(u), codas, np.concatenate(p))
    return tags


def selftest():
    tags = fake_tags(np.random.default_rng(1), ())
    g = next(iter(tags.values()))
    assert silent(g, np.array([480 + 30.]))[0] and not silent(g, np.array([480 + 900.]))[0]
    for delay, want in ((("other",), lambda S, p: S < -.1 and p < .01), ((), lambda S, p: abs(S) < .1 and p > .01)):
        tags = fake_tags(np.random.default_rng(2), delay)
        sets = all_sets(tags)
        valid = [x for x in sets if x["voice"] == "other" and x["valid"]]
        assert len(valid) >= 30 and all(len(set(x["dives"])) >= 2 for x in valid)
        assert all(np.bincount(x["dives"]).max() <= 2 and np.all(np.abs(x["t"] - x["s"]) >= 120) for x in sets)
        u = {k: g.u for k, g in tags.items()}
        dates, W, R, D, null = scored(valid, u, np.random.default_rng(0), 999)
        S = (D @ W).mean()
        p = b1.p_one(S, (null @ W).mean(1), True)
        assert want(S, p), (delay, S, p)
    hi, _, _ = power(valid[:20], u, 1, reps=20, perms=199)
    lo, _, _ = power(valid[:20], u, 0, reps=20, perms=199, code=1)
    assert hi >= .9 and lo <= .2, (hi, lo)
    line = b1.last_line(score, fake_tags(np.random.default_rng(2), ("other",)))
    assert line.startswith("RESULT B2 p=0.000") and line.endswith("units=32 abstain=no"), line
    print("B2 selftest ok")


def main(root, mode):
    if mode == "--selftest":
        return selftest()
    tags = b1.load(root, motion=True)
    {"--calibrate": calibrate, "--score": score}[mode](tags)


if __name__ == "__main__":
    main(*sys.argv[1:3])
