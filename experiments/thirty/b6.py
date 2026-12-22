"""B6 · Vocal reply before echolocation: the wearer's own coda within 6 s of a heard coda in the silent descent

Frozen plan: thirty/plans.md, section B6, with COMMON C1-C10 from section B1 (inputs in b4.py) and the
cue rules of B2. Shared rules: thirty-plan.md.

  OMP_NUM_THREADS=1 python -I b6.py D --selftest | --calibrate | --score

Choices made before scoring
- Cues: heard codas meeting all of B2's cue rules at their first click s (>= 20 m and v10 > 0.3; no
  usual click in the dive before s and none in [s-60, s); no other marked coda over [s-5, s]; S06 finite
  over [s-15, s+30]; s+30 <= last usual click; 30 s from shared clicks and skips; not in a hole dive),
  then thinned in time order to >= 10 s after the last kept cue. This gives the plan's 66 cues on 11
  dates exactly.
- Own codas: voice 'wearer', >= 3 clicks, not within 0.5 s of a wearer credit (any length) on a PAIRS
  partner tag. This removes the plan's 136 credits.
- REC window: w0 = min(the number after the REC name's last '_' as seconds, +11.23 s on 091a after
  6,432 s; the REC's first coda start), else the first coda start; w1 = the latest coda end of any voice
  in the REC. A cue is covered if e + 6 <= w1. Y counts own codas of the cue's REC starting in (e, e+6].
  'sw061b00' has no numeric suffix, so its window runs from its first to its last coda: 10,517 s with
  838 codas, holding 9 of the 61 covered cues. Kept as the plan defines it; there the shift moves own
  codas across about 3 h, so the 15_061 null tests co-occurrence in bouts more than 6-s timing.
- Null: every REC with a covered cue gets its own offset U[0, w1-w0); own starts wrap inside [w0, w1).
  9,999 draws from default_rng(434), drawn as one draws x RECs array (RECs ordered by tag, then name).
  Per-date p and leave-one-date-out p use the same draws. A date points the stated way if its value is
  above the mean of its null.
- Sensitivity: default_rng(1434). 200 replicates; each draws one offset per REC as pseudo-real own
  times, plants e + U(1, 5) s in a random rounded share f of the covered cues with no pseudo-real own
  start in (e, e+6], then 999 further offsets of the pseudo-real times with the planted starts. The
  composed offsets are uniform within each REC, so single RECs can land near their real times; only
  aggregate power is printed.
- --calibrate prints cue and coverage counts and the null at shifted own codas only. The real Y,
  replied cases, own codas inside the heard coda and the own-rhythm check are printed by --score only.
  Own-rhythm check: time from the REC's latest own start <= e to e, real and averaged over null draws.

Deviations from the plan
- None.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b4  # noqa: E402

c = b4.c


def cues(T):
    """Heard codas in the silent descent (B2's cue rules), >= 10 s apart."""
    p, u, lab, tag = T["p"], T["u"], T["lab"], T["tag"]
    ms, me = T["marked"]
    out, last = [], -np.inf
    for q in sorted((q for q in T["codas"] if q["voice"] == "other" and q["n"] >= 3), key=lambda q: q["start"]):
        s = q["start"]
        i = int(b4.index(tag, s))
        if i < 150 or i + 300 >= len(p) or not np.isfinite(p[i - 150:i + 301]).all():
            continue
        k = np.searchsorted(u, s)
        j = int(b4.index(tag, u[k - 1])) if k else -1
        clicked = k and (s - u[k - 1] < 60 or 0 <= j < len(p) and lab[j] == lab[i])  # in this dive or < 60 s ago
        if (p[i] >= 20 and p[i] - p[i - 100] > 3 and not clicked and not T["hole"][lab[i]]
                and ((ms <= s) & (me >= s - 5)).sum() == 1 and s + 30 <= u[-1] and s - last >= 10
                and not b4.nc.beside(np.array([s]), T["bad"])[0] and not c.near_skip(tag, s)):
            out.append(q)
            last = s
    return out


def own(Ts):
    """tag -> own codas: wearer, >= 3 clicks, no wearer credit within 0.5 s on a PAIRS partner."""
    w = {T["tag"]: [q for q in T["codas"] if q["voice"] == "wearer"] for T in Ts}
    t = {k: np.array([q["start"] for q in v]) for k, v in w.items()}
    double = {k: np.zeros(len(v), bool) for k, v in t.items()}
    for (a, b), off in c.PAIRS.items():
        if a in t and b in t:
            for x, y, o in ((a, b, off), (b, a, -off)):
                double[x] |= (np.abs(t[x][:, None] - t[y][None, :] - o) < .5).any(1)
    print("double credits left out:", sum(int(v.sum()) for v in double.values()))
    return {k: [q for q, d in zip(v, double[k]) if not d and q["n"] >= 3] for k, v in w.items()}


def window(tag, rec, codas):
    """[w0, w1] of a REC excerpt from its name and its marked codas."""
    w0, tail = min(q["start"] for q in codas), rec.rsplit("_", 1)[1:]
    if tail and tail[0].replace(".", "", 1).isdigit():
        x = float(tail[0])
        w0 = min(w0, x + c.LOST_091A * (tag == "sw15_091a" and x > c.SKIP_091A))
    return w0, max(q["end"] for q in codas)


def units(Ts):
    """Covered cues and the RECs they lie in. Prints counts per date."""
    mine = own(Ts)
    recs, cue, counts = [], [], {}
    for T in Ts:
        n = counts.setdefault(T["date"], np.zeros(2, int))
        found = cues(T)
        n[0] += len(found)
        for name in sorted({q["rec"] for q in found}):
            w0, w1 = window(T["tag"], name, [q for q in T["codas"] if q["rec"] == name])
            covered = [q for q in found if q["rec"] == name and q["end"] + 6 <= w1]
            if covered:
                x = np.array([q["start"] for q in mine[T["tag"]] if q["rec"] == name])
                recs.append(dict(tag=T["tag"], rec=name, w0=w0, w1=w1, own=x))
                cue += [dict(tag=T["tag"], r=len(recs) - 1, s=q["start"], e=q["end"], row=q["row"]) for q in covered]
                n[1] += len(covered)
    print("per date: cues in silent descent (10-s thinning), covered")
    for d, x in sorted(counts.items()):
        print(f"  {d}: {x[0]} {x[1]}")
    nd = sum(x[1] > 0 for x in counts.values())
    print(f"cues {sum(x[0] for x in counts.values())}, covered {len(cue)} on {nd} dates, in {len(recs)} RECs; "
          f"own codas in those RECs {[len(r['own']) for r in recs]}; REC spans s {[round(r['w1'] - r['w0']) for r in recs]}")
    return recs, cue, len(cue) < 15 or nd < 5


def wrap(r, x, off):
    """Own starts x moved by `off` (draws) inside [w0, w1)."""
    return r["w0"] + np.mod(np.asarray(x)[None, :] - r["w0"] + np.asarray(off, float)[:, None], r["w1"] - r["w0"])


def replies(cue, starts):
    """Y, draws x cues: an own start in (e, e+6]. starts: per REC, draws x own starts."""
    Y = np.zeros((len(starts[0]), len(cue)), bool)
    for j, q in enumerate(cue):
        x = starts[q["r"]]
        Y[:, j] = ((x > q["e"]) & (x <= q["e"] + 6)).any(1)
    return Y


def shifted(recs, base, rng, n):
    """n draws of one offset per REC, applied to the per-REC start arrays `base`."""
    off = rng.random((n, len(recs))) * np.array([r["w1"] - r["w0"] for r in recs])
    return [wrap(r, x, off[:, k]) for k, (r, x) in enumerate(zip(recs, base))]


def calibrate(Ts, reps=200, perms=999):
    recs, cue, abstain = units(Ts)
    print("plan abstains on counts:", "yes" if abstain else "no")
    if not cue:
        return
    W, days = b4.weights([q["tag"] for q in cue])
    null = replies(cue, shifted(recs, [r["own"] for r in recs], np.random.default_rng(434), 9999)) @ W
    S = null.mean(1)
    print(f"null at shifted own codas only (the score's 9,999 draws): S6 mean {S.mean():.4f} sd {S.std():.4f}, "
          f"95th {np.quantile(S, .95):.4f}, 99th {np.quantile(S, .99):.4f}, max {S.max():.4f}")
    print("  per-date null mean Y:", {d: round(float(v), 3) for d, v in zip(days, null.mean(0))})
    rng = np.random.default_rng(1434)
    ps = {f: [] for f in (0, .1, .25)}
    for _ in range(reps):
        pseudo = [x[0] for x in shifted(recs, [r["own"] for r in recs], rng, 1)]
        free = np.flatnonzero(~replies(cue, [x[None] for x in pseudo])[0])
        for f in ps:
            base = [list(x) for x in pseudo]
            for j in rng.permutation(free)[:round(f * len(free))]:
                base[cue[j]["r"]].append(cue[j]["e"] + rng.uniform(1, 5))
            obs = (replies(cue, [np.array(x)[None] for x in base]) @ W).mean()
            ps[f].append(c.p_upper((replies(cue, shifted(recs, base, rng, perms)) @ W).mean(1), obs))
    for f, v in ps.items():
        v = np.array(v)
        print(f"planted replies f={f}: share p<.05 {np.mean(v < .05):.2f}, p<=.0017 {np.mean(v <= .0017):.2f}, "
              f"median p {np.median(v):.3f}" + (" (false alarms)" if f == 0 else ""))
    print("reference f=0.25: power", "meets" if np.mean(np.array(ps[.25]) < .05) >= .5 else "BELOW", "the plan's 50%")


def score(Ts):
    recs, cue, abstain = units(Ts)
    if not cue:
        print("RESULT B6 p=NA lodo_max=NA direction=0/0 units=0 abstain=yes")
        return dict(p=np.nan)
    W, days = b4.weights([q["tag"] for q in cue])
    real = [r["own"][None] for r in recs]
    Y = replies(cue, real)[0]
    null_starts = shifted(recs, [r["own"] for r in recs], np.random.default_rng(434), 9999)
    null = replies(cue, null_starts) @ W
    during = 0
    for j, q in enumerate(cue):
        r = recs[q["r"]]
        during += int(((r["own"] >= q["s"]) & (r["own"] <= q["e"])).sum())
        since = lambda x: q["e"] - np.where(x <= q["e"], x, -np.inf).max(1, initial=-np.inf)  # noqa: E731
        lag = r["own"][(r["own"] > q["e"]) & (r["own"] <= q["e"] + 6)] - q["e"]
        held = since(null_starts[q["r"]])
        held = held[np.isfinite(held)].mean() if np.isfinite(held).any() else np.nan
        print(f"  {q['tag']} row {q['row']} e {q['e']:.1f}: Y {int(Y[j])}"
              + (f", reply after {np.round(lag, 2).tolist()} s" if Y[j] else "")
              + f"; since own last {since(real[q['r']])[0]:.1f} s, null mean {held:.1f} s")
    print(f"covered cues {len(cue)}, replied {int(Y.sum())}; own codas starting during a heard cue coda (not counted) {during}; "
          "missing follow-up 0 (uncovered cues are not eligible, counted above)")
    return b4.report("B6", Y.astype(float) @ W, null, days, len(cue), abstain)


def selftest():
    r = dict(w0=10., w1=20.)
    assert np.allclose(wrap(r, [12., 19.], [3., 9.]), [[15, 12], [11, 18]])
    assert window("sw15_091a", "sw091a001_7000", [dict(start=7020., end=7021.)]) == (7011.23, 7021.)
    assert window("sw15_090a", "sw090a00", [dict(start=50., end=51.), dict(start=60., end=62.)]) == (50., 62.)

    def world(reply):
        rng = np.random.default_rng(7)
        Ts = b4.synth(rng, ndates=6, dives=6)
        for T in Ts:
            heard = [q for q in T["codas"]]
            for rec in sorted({q["rec"] for q in heard}):
                lo, hi = window(T["tag"], rec, [q for q in heard if q["rec"] == rec])
                x = ([q["end"] + rng.uniform(1, 5) for q in heard if q["rec"] == rec and rng.random() < .6] if reply
                     else list(rng.uniform(lo, hi - 1, 20)) if rec != "r0" else [])  # r0: a REC with no own coda
                T["codas"] += [dict(start=t, end=t + .6, n=4, gaps=[.2] * 3, row=0, voice="wearer", rec=rec) for t in x]
            b4.finish(T)
        return Ts
    Ts = world(False)
    assert all(len(cues(T)) > 5 for T in Ts)
    for reply, ok in ((True, lambda r: r["p"] < .001 and r["k"] == 6), (False, lambda r: r["p"] > .05)):
        assert ok(score(world(reply)))
    calibrate(world(False), reps=3, perms=99)  # the calibration path runs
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
