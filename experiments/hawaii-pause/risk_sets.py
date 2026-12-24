"""Does score.py compare each start with the silences that had lasted AT LEAST as long, each on its own clock?

risk_sets.py            two made-up silences, one already over and one still running, and 40 random worlds
risk_sets.py INPUTS     also every comparison of the real score, and the score on exactly the calls that recount.py keeps
The reference below is a plain double loop written from the plan. It shares nothing with score.py's table().
"""
import math, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def plain(series, cases):
    """{(start, comparison): (cue, others, own)} by the plan's words."""
    out = {}
    for a, (name_a, _, _, lasted) in enumerate(cases):
        for b, (name, i, end, length) in enumerate(cases):
            if name[:10] != name_a[:10] or length < lasted:      # another encounter, or already over
                continue
            t, (_, e, d, g) = end + lasted, series[name]         # the comparison's own end plus the elapsed time
            near = [x for x, y, z in zip(e, d, g) if abs(y - d[i]) >= 1 and z == g[i]]
            mine = [x for x, y, z in zip(e, d, g) if abs(y - d[i]) < 1 and z == g[i]]
            out[a, b] = (float(any(t - 2 < x <= t for x in near)), math.log(1 + sum(t - 60 < x <= t - 2 for x in near)),
                         math.log(1 + sum(t - 60 < x <= t + 1e-9 for x in mine)))
    return out


def same(series, label):
    cases = s.silences(series)
    event, member, X = s.table(series, cases)
    got, want = {(int(a), int(b)): tuple(x) for a, b, x in zip(event, member, X)}, plain(series, cases)
    length = np.array([c[3] for c in cases])
    shorter = int((length[member] < length[event]).sum())
    worst = max(abs(p - q) for k in want for p, q in zip(want[k], got[k])) if got.keys() == want.keys() else None
    print(f"{label}: {len(cases)} silences, {len(want)} comparisons by the plan, {len(got)} in score.py, "
          f"{'the same pairs' if got.keys() == want.keys() else 'DIFFERENT PAIRS'}, comparisons already over {shorter}, largest difference {worst}")
    assert got.keys() == want.keys() and shorter == 0 and worst < 1e-9


def main():
    # Caller at 0 ms: silences of 4 s (1 to 5) and 14 s (6 to 20). Caller at 9 ms ends codas at 4.5 and 9.
    calls = [(0, 1, 0.), (3, 4.5, 9.), (5, 6, 0.), (8, 9, 9.), (20, 21, 0.)]
    world = {"made up": tuple(np.array(x) for x in zip(*[(float(a), float(b), d, "") for a, b, d in calls]))}
    cases = s.silences(world)
    event, member, X = s.table(world, cases)
    k = {round(c[3]): n for n, c in enumerate(cases)}                       # by length: 4, 14 and the other caller's 3.5
    pairs = set(zip(event.tolist(), member.tolist()))
    assert (k[4], k[14]) in pairs and (k[14], k[4]) not in pairs            # the longer one is compared with the shorter, never back
    row = X[(event == k[4]) & (member == k[14])][0]
    assert row[0] == 1.0                                                    # its own clock: 6 + 4 = 10, a coda ended at 9
    print("made-up pair: the 14 s silence is compared at the 4 s start, on its own clock; the 4 s silence never at the 14 s start")
    rng = np.random.default_rng(7)
    for n in range(40):
        calls = sorted((t, t + 0.5, float(d), "") for d in (0, 3, 8) for t in np.cumsum(rng.gamma(2, 4, 12)))
        series = {f"2000-01-0{n % 9 + 1} x": tuple(np.array(x) for x in zip(*calls))}
        cases = s.silences(series)
        event, member, X = s.table(series, cases)
        want = plain(series, cases)
        assert {(int(a), int(b)) for a, b in zip(event, member)} == want.keys()
        assert all(np.allclose(want[int(a), int(b)], x, atol=1e-9) for a, b, x in zip(event, member, X))
    print("40 random worlds: every comparison and covariate equals the plain loop")
    if len(sys.argv) > 1:
        series, _ = s.hawaii(sys.argv[1])
        same(series, "real calls")
        drop = float(s.opened(sys.argv[1], "far-groups-codas.csv")[1267]["start"])      # the call on the 1.5 ms line
        cut = {n: tuple(x[v[0] != drop] for x in v) for n, v in series.items()}
        cases = s.silences(cut)
        beta, expected, seen = s.fit(*s.table(cut, cases))
        print(f"without that call: {len(cases)} silences, {seen} against {expected:.2f}, raw HR {math.exp(beta[0]):.6f} "
              f"(recount.py: 1091, 70, 76.37, 0.894152)")


if __name__ == "__main__":
    main()
