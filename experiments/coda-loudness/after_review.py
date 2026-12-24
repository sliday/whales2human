"""after_review.py TABLES shares|power|literal|floor: asked for at the second review of #2561, after the score. Nothing here
changes the planned score. All use the scored rule in full: 999 moves and the look before the coda.

shares    how many clicks credited to a listener may be another whale's, and power with that share left unchanged
power     the plan's power table again (the plan's own run used 299 moves for chance)
literal   the score if rule 3 starts from the listener's last direction, as plan.md words it, and not from the median of
          its last three, as coda_loudness.py does
floor     the score if a click that is not heard counts as 7.78 dB. The detector asks for six times the noise, which is
          7.78 dB; plan.md took it for 6 dB
"""
import importlib.util
import multiprocessing
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("coda_loudness", Path(__file__).resolve().with_name("coda_loudness.py"))
cl = importlib.util.module_from_spec(spec)
sys.modules["coda_loudness"] = cl
spec.loader.exec_module(cl)
WORLDS = 400
FOUND = "changes after a coda"


def credited():
    """Clicks due, credited to the listener, and found by the same follower 0.6 ms aside: all, and not the listener's own."""
    n = np.zeros(4)
    for E in cl._E:
        for t0, t1, way in E.codas:
            if t0 - cl.BEFORE < E.t[0] or t1 + cl.WAIT + cl.AFTER > E.t[-1]:
                continue
            for g, pace, now, slope in cl.listeners(E, t0, way):
                late = lambda k: k[E.t[k] >= t1 + cl.WAIT]
                own = late(cl.follow(E, E.t[g[-1]], now, slope, t0, t1))
                for aside in (-0.6, 0.6):
                    side = late(cl.follow(E, E.t[g[-1]], now + aside, slope, t0, t1))
                    n += cl.AFTER / pace, len(own), len(side), len(np.setdiff1d(side, own))
    return n


def planted(job):
    """One moved world with every plant: a share of listeners fainter, except in foreign clicks."""
    k, plants = job
    rng = np.random.default_rng((cl.SEED, 3, k))
    out, back = [[] for _ in plants], []
    for E in cl._E:
        move = rng.uniform(*cl.MOVE) * rng.choice((-1, 1))
        back.append(cl.cases(E, move, True))
        rows = [[] for _ in plants]
        for n, (t0, t1, way) in enumerate(E.codas):
            a, b = t0 + move, t1 + move
            if a - cl.BEFORE < E.t[0] or b + cl.WAIT + cl.AFTER > E.t[-1]:
                continue
            for g, pace, now, slope in cl.listeners(E, a, way):
                i = cl.follow(E, E.t[g[-1]], now, slope, a, b)
                v0 = E.v[i[E.t[i] >= b + cl.WAIT]]
                turns, mixed = rng.random(), rng.random(len(v0))
                for r, (foreign, share, size) in zip(rows, plants):
                    v = v0
                    if turns < share:
                        v = np.maximum(v0 - size * (mixed >= foreign), 0)
                        v = v[v > 0]
                    r.append((n, E.v[g].sum() / max(cl.BEFORE / pace, len(g)), v.sum() / max(cl.AFTER / pace, len(v))))
        for o, r in zip(out, rows):
            o.append(np.array(r).reshape(-1, 3))
    return out, back


def main():
    what = sys.argv[2]
    if what == "floor":
        cl.FLOOR = 10 * np.log10(6)
    cl.load(sys.argv[1])
    if what == "literal":
        whales = cl.listeners
        cl.listeners = lambda E, t0, way: [(g, pace, E.z[g[-1]], slope) for g, pace, _, slope in whales(E, t0, way)]
    with multiprocessing.get_context("fork").Pool() as pool:
        run = lambda ks, back=False, plant=None: pool.map(cl.world, [(k, back, plant) for k in ks], chunksize=8)
        S, B = cl.Score(run(range(cl.MOVES))), cl.Score(run(range(cl.MOVES), True))
        if what in ("literal", "floor"):
            real = run([-1])[0]
            now, before = S.verdict(real), B.verdict(run([-1], True)[0])
            print(sum(len(np.unique(q[:, 0])) for q in real), "codas,", sum(map(len, real)), "listeners")
            for label, v in (("after", now), ("before", before)):
                for i, name in enumerate(cl.NAMES):
                    print(f"{label} the coda, {name}: {v[0][i]:+.2f} dB ({v[0][i] - v[2][i]:+.2f} to {v[0][i] + v[2][i]:+.2f}), p {v[1][i]:.3f}")
            print("READING:", cl.reading(now, before))
        if what == "shares":
            due, own, side, other = credited()
            print(f"credited to the listener: {own / due:.0%} of the clicks due; 0.6 ms aside: {side / due:.0%}, not the listener's own {other / due:.0%}")
            print(f"so foreign among the credited: up to {other / own:.0%}, or {side / own:.0%} with the listener's own clicks counted")
            sizes = ((0.1, 10), (0.2, 10), (0.3, 10), (0.2, 99))
            plants = [(f, *s) for f in (0, 0.07, 0.3, 0.41, 0.47) for s in sizes]
            worlds = pool.map(planted, [(k, plants) for k in range(WORLDS)], chunksize=4)
            backs = [B.verdict(b) for _, b in worlds]
            for i in range(0, len(plants), len(sizes)):
                line = []
                for j in range(i, i + len(sizes)):
                    v = [S.verdict(w[j]) for w, _ in worlds]
                    line.append(f"{np.mean([x[0][0] for x in v]):+.2f} dB {np.mean([cl.reading(x, b)[0] == FOUND for x, b in zip(v, backs)]):.0%}")
                print(f"{plants[i][0]:.0%} foreign | 1 in 10, 1 in 5, 3 in 10 10 dB fainter, 1 in 5 silent: " + " | ".join(line), flush=True)
        if what == "power":
            backs = [B.verdict(b) for b in run(range(1000, 1160), True)]
            for share, size, either in ((0, 0, 0), (0.1, 10, 0), (0.2, 10, 0), (0.3, 10, 0), (0.3, 5, 0), (0.5, 3, 0), (0.2, 10, 1), (0.3, 10, 1), (0.5, 5, 1)):
                r = np.array([cl.reading(S.verdict(w), b) for w, b in zip(run(range(1000, 1160), False, (share, size, either)), backs)]) == FOUND
                print(f"{share:.0%} of listeners {size} dB {'either way' if either else 'fainter'}: found signed {r[:, 0].mean():.0%}, size {r[:, 1].mean():.0%}", flush=True)


if __name__ == "__main__":
    main()
