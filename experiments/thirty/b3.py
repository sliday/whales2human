"""B3 · Hearing or calling: is the echolocation delay larger after a heard coda than after the wearer's own coda?

Frozen plan: the B3 section of plans.md (this folder); shared rules in ../thirty-plan.md. Cues, matched moments
(the joint B2 assignment) and Y come from b2.py; loader and helpers from b1.py.

  OMP_NUM_THREADS=1 python -I b3.py D --selftest    synthetic data with a known answer
  OMP_NUM_THREADS=1 python -I b3.py D --calibrate   counts, pseudo-cue null and planted power; no real cue's clicks read
  OMP_NUM_THREADS=1 python -I b3.py D --score       the one real score

Choices made before scoring
- As b2.py for cues, the joint assignment and Y. Valid cue = a set with >= 2 moments from >= 2 other dives.
- S3 uses the dates with >= 1 valid cue of each voice; there, mean D of own cues minus mean D of heard cues,
  pooling the date's tags; S3 = mean over those dates. Labels are permuted within each tag, so every date
  keeps its counts of each voice and the same dates contribute in every draw.
- Units = valid cues on the contributing dates. Direction = dates with own minus heard > 0.
- Plant: each replicate draws a pseudo-cue in every valid set (it keeps the real cue's voice); round(f x
  heard sets) pseudo-heard cues, drawn at random, get u deleted in (t, t+30]; Y recomputed for every member.
  Replicates use default_rng([1431, replicate, f code]). Power as in b2.py, upper tail.
- Already-started check: B2's four SMDs (cue minus matched) per voice and their difference (heard - own).

Deviations from the plan
- None in the rules. Valid own cues: 33, not the plan's 32 (see b2.py); 28 lie on the 9 dates with both voices.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b1  # noqa: E402
import b2  # noqa: E402


def setup(valid):
    """Dates with both voices, the cues on them, set -> date matrix and own labels."""
    both = sorted(d for d in {x["tag"][2:8] for x in valid}
                  if {x["voice"] for x in valid if x["tag"][2:8] == d} == {"other", "wearer"})
    used = [x for x in valid if x["tag"][2:8] in both]
    M = np.array([[x["tag"][2:8] == d for d in both] for x in used], float).reshape(len(used), len(both))
    own = np.array([x["voice"] == "wearer" for x in used])
    return both, used, M, own


def s3(D, own, M):
    """Per date: mean D over own cues minus mean D over heard cues (D, own: draws x cues or cues)."""
    D, own = np.atleast_2d(D), np.atleast_2d(own).astype(float)
    return (D * own) @ M / (own @ M) - (D * (1 - own)) @ M / ((1 - own) @ M)


def shuffle(own, tags, rng, k):
    """k draws of voice labels permuted among the valid cues of each tag."""
    out = np.tile(own, (k, 1))
    for t in sorted(set(tags)):                          # fixed order: reproducible under any hash seed
        i = np.flatnonzero(np.array(tags) == t)
        out[:, i] = own[i][np.argsort(rng.random((k, len(i))), 1)]
    return out


def abstains(used, both):
    n = [sum(x["voice"] == v for x in used) for v in ("other", "wearer")]
    print(f"Dates with >= 1 valid cue of each voice: {len(both)} ({', '.join(both)}); valid heard {n[0]}, "
          f"own {n[1]} on those dates")
    a = len(both) < 5 or min(n) < 15
    print(f"B3 abstain = {'yes' if a else 'no'} (needs >= 5 such dates and >= 15 valid cues of each voice)")
    return a


def power(used, M, own, u, f, reps=200, perms=999, code=0):
    tags = [x["tag"] for x in used]
    p, S = [], []
    for rep in range(reps):
        rng = np.random.default_rng([1431, rep, code])
        heard = np.flatnonzero(~own)
        plant = np.zeros(len(used), bool)
        plant[rng.permutation(heard)[:int(round(f * len(heard)))]] = True
        R, n = b1.pad(b2.pseudo(used, u, rng, plant))
        D = b1.deficit(R, n, np.zeros(len(n), int))
        S.append(s3(D, own, M).mean())
        p.append(b1.p_one(S[-1], s3(D, shuffle(own, tags, rng, perms), M).mean(1), False))
    p = np.array(p)
    return np.mean(p < .05), np.mean(p <= b1.HOLM), np.array(S)


def prepare(tags, steps):
    sets = b2.all_sets(tags, steps=steps)
    valid = sorted(b2.counts(sets, steps, "other") + b2.counts(sets, steps, "wearer"), key=lambda x: (x["tag"], x["s"]))
    both, used, M, own = setup(valid)
    a = abstains(used, both)
    print("Already-started SMDs (cue minus matched), heard / own / heard - own:")
    h = b2.already([x for x in used if x["voice"] == "other"], " heard")
    o = b2.already([x for x in used if x["voice"] == "wearer"], " own")
    for name, x in zip(b2.FEATURES, h - o):
        print(f"  difference {name}: {x:+.2f}{'  FLAG > 0.5' if abs(x) > .5 else ''}")
    return both, used, M, own, a


def calibrate(tags):
    steps = {"other": [], "wearer": []}
    both, used, M, own, a = prepare(tags, steps)
    u = {k: g.u for k, g in tags.items()}
    print("Pseudo-cue null and planted delay on pseudo-heard cues (200 replicates x 999 label permutations):")
    for code, f in enumerate((0, .25, .5, 1)):
        pw, ph, S = power(used, M, own, u, f, code=code)
        print(f"  f={f:.2f}: p<.05 {pw:.2f}, p<=.0017 {ph:.2f}; pseudo S3 mean {S.mean():+.3f} sd {S.std():.3f} "
              f"[5%, 95%] [{np.quantile(S, .05):+.3f}, {np.quantile(S, .95):+.3f}]")
    print("Reference plant: f = 0.5. Inconclusive if its power at p < .05 is below 0.50.")


def score(tags):
    steps = {"other": [], "wearer": []}
    both, used, M, own, a = prepare(tags, steps)
    if a:
        print(f"RESULT B3 p=NA lodo_max=NA direction=0/0 units={len(used)} abstain=yes")
        return
    u = {k: g.u for k, g in tags.items()}
    R, n = b1.pad([b2.onset(u[x["tag"]], np.r_[x["s"], x["t"]]) for x in used])
    D = b1.deficit(R, n, np.zeros(len(n), int))
    obs = s3(D, own, M)[0]
    null = s3(D, shuffle(own, [x["tag"] for x in used], np.random.default_rng(431), 9999), M)
    for k, d in enumerate(both):
        i = M[:, k] > 0
        print(f"  {d}: heard deficit {D[i & ~own].mean():+.3f} (n={np.sum(i & ~own)}), "
              f"own deficit {D[i & own].mean():+.3f} (n={np.sum(i & own)})")
    print(f"Counts: valid cues on dates with both voices {len(used)} (heard {np.sum(~own)}, own {np.sum(own)})")
    b1.report("B3", both, obs, null, False, len(used), False, "S3")


def selftest():
    for delay, want in ((("other",), lambda S, p: S > .1 and p < .01), ((), lambda S, p: abs(S) < .15 and p > .01)):
        tags = b2.fake_tags(np.random.default_rng(3), delay)
        valid = [x for x in b2.all_sets(tags) if x["valid"]]
        both, used, M, own = setup(valid)
        assert len(both) == 8 and own.sum() >= 20 and (~own).sum() >= 20
        sh = shuffle(own, [x["tag"] for x in used], np.random.default_rng(0), 50)
        assert np.all(sh @ M == own @ M)                              # counts per date kept
        u = {k: g.u for k, g in tags.items()}
        R, n = b1.pad([b2.onset(u[x["tag"]], np.r_[x["s"], x["t"]]) for x in used])
        D = b1.deficit(R, n, np.zeros(len(n), int))
        S = s3(D, own, M).mean()
        p = b1.p_one(S, s3(D, shuffle(own, [x["tag"] for x in used], np.random.default_rng(1), 999), M).mean(1), False)
        assert want(S, p), (delay, S, p)
    D = np.array([1., 3, 0, 0])
    assert np.allclose(s3(D, np.array([1, 1, 0, 0], bool), np.array([[1.], [1], [1], [1]])), [[2.]])
    hi, _, _ = power(used, M, own, u, 1, reps=20, perms=199)
    lo, _, _ = power(used, M, own, u, 0, reps=20, perms=199, code=1)
    assert hi >= .9 and lo <= .2, (hi, lo)
    line = b1.last_line(score, b2.fake_tags(np.random.default_rng(3), ("other",)))
    assert line.startswith("RESULT B3 p=0.000") and line.endswith("units=64 abstain=no"), line
    print("B3 selftest ok")


def main(root, mode):
    if mode == "--selftest":
        return selftest()
    tags = b1.load(root, motion=True)
    {"--calibrate": calibrate, "--score": score}[mode](tags)


if __name__ == "__main__":
    main(*sys.argv[1:3])
