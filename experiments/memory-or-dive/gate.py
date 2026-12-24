"""Gate 2: planted worlds on the real timetable and dive phases. Prints no result about real kinds.

python3 -I gate.py S19A.csv S06_DIR WORLD [RUNS]    # WORLD: phase phase_placebo mem0 mem0.1 mem0.15 mem0.3 whale bout
"""
import importlib.util
import pathlib
import sys
from collections import Counter

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

LIMIT = {"phase": "ABSORBED at least 80%", "mem0": "each verdict at most 5%"}
K, FIRST = 10, 5000                       # ten planted kinds; seeds not used in gate 1 or by the reviewer's pilot
ZIPF = 1 / np.arange(1, K + 1) / (1 / np.arange(1, K + 1)).sum()


def by_phase(names):
    """Shares close to those published in #1947: one main kind on the way down, another elsewhere."""
    tab = []
    for n in names:
        p = ZIPF.copy()
        main = {0: .55, 1: .11} if n == "down" else {1: .75, 0: .01}
        p[list(main)] = 0
        p *= (1 - sum(main.values())) / p.sum()
        for k, v in main.items():
            p[k] = v
        tab.append(p)
    return np.array(tab)


def make(world, rng, lay, names, state):
    rows = lay.rows
    if world.startswith("mem"):           # phase, last coda and older codas with this weight
        return S.plant(lay, S.encode(rows)[0], state, rng, float(world[3:]))
    if world.startswith("phase"):         # phase alone, no memory
        tab = by_phase(names)
        return np.array([rng.choice(K, p=tab[s]) for s in state])
    new = np.zeros(len(rows), int)
    if world == "whale":                  # each whale on each day has its own mix
        mix = {w: rng.dirichlet(3 * ZIPF + 1e-3) for w in sorted({(r["who"], r["day"]) for r in rows})}
        return np.array([rng.choice(K, p=mix[r["who"], r["day"]]) for r in rows])
    if world == "bout":                   # the mix changes every 120 s
        for idx in lay.recs:
            block = None
            for i in idx:
                if int(rows[i]["t"] // 120) != block:
                    block, p = int(rows[i]["t"] // 120), rng.dirichlet(3 * ZIPF + 1e-3)
                new[i] = rng.choice(K, p=p)
        return new
    raise SystemExit("unknown world " + world)


def main():
    world, runs = sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 200
    rows = S.calls(sys.argv[1])
    d = S.dives(sys.argv[2], {r["tag"] for r in rows})
    for r in rows:
        r["state"] = S.phase(d[r["tag"]], r["t"]) if r["tag"] in d else None
    rows = [r for r in rows if r["state"] is not None]
    lay, names = S.Layout(rows), sorted({r["state"] for r in rows})
    state = np.array([names.index(r["state"]) for r in rows])
    v, plain, known = Counter(), [], []
    for seed in range(FIRST, FIRST + runs):
        rng = np.random.default_rng(seed)
        kinds = make(world, rng, lay, names, state)
        used = S.elsewhere(rows, d, names, rng) if world == "phase_placebo" else state
        g0, g1 = (S.gain(S.losses(lay, kinds, s, k))[0] for s, k in ((state, False), (used, True)))
        v[S.verdict(g0, g1)] += 1
        plain.append(g0.mean())
        known.append(g1.mean())
    share = {k: v[k] / runs for k in ("ABSORBED", "NOT ABSORBED", "NO ANSWER")}
    ok = share["ABSORBED"] >= .8 if world == "phase" else share["ABSORBED"] <= .05 and (world != "mem0" or share["NOT ABSORBED"] <= .05)
    print(f"{world:14s} {runs} runs: gain without phase {np.mean(plain):+.3f}, with phase {np.mean(known):+.3f}; "
          + ", ".join(f"{k} {x:.1%}" for k, x in share.items()) + f"; needs {LIMIT.get(world, 'ABSORBED at most 5%')}: {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
