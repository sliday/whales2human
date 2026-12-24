"""Chosen after the score of step two. phone_after.py APPTEK retag.csv
1. The test without its forecast model: the silence is compared with the mean of the date only.
   Then only the kind of the listener's own last remark is taken out of the model, or only the rest of it.
2. More silences that have nothing to do with a goodbye, until a sample has as large a share of them as the whale table (6.1%).
"""
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone as P  # noqa: E402

C, cw = P.C, P.cw
SHARE = 28 / 460


def flat(rows):
    return [(*r[:5], [0.0] * 6, r[6]) for r in rows]


def no_own(rows):
    return [(*r[:5], [*r[5][:4], 0.0, 0.0], r[6]) for r in rows]


def only_own(rows):
    return [(*r[:5], [0.0] * 4 + list(r[5][4:]), r[6]) for r in rows]


def noisy(rows, rng):
    y = np.array([r[4] for r in rows])
    q = max(0.0, (SHARE * len(y) - y.sum()) / (len(y) - y.sum()))
    return [(*r[:4], int(r[4] or rng.random() < q), *r[5:]) for r in rows]


def main():
    calls = [c for c in P.read(Path(sys.argv[1])) if c["accent"] not in P.BUILD]
    accent, whales = P.circles(calls)[1], C.shape(sys.argv[2])
    with Pool(os.cpu_count()) as pool:
        for how in "GFS":
            good = P.truth(calls, pool, how)
            print(f"\n{how}")
            for o in ("own", "start"):
                have, _ = P.world(calls, pool, how, o, False)
                rng, picks = np.random.default_rng(1), []
                for _ in range(100):
                    picks.append(P.dated(P.draw(rng, have, accent, whales), lambda p: C.rows_of(have, p)))
                loud = [noisy(r, np.random.default_rng([77, i])) for i, r in enumerate(picks)]
                for name, rows, f in (("with the model", picks, list), ("without the model", picks, flat), ("model without own kind", picks, no_own), ("model of own kind only", picks, only_own),
                                      ("whale share of silence, with", loud, list), ("whale share of silence, no own kind", loud, no_own), ("whale share of silence, without", loud, flat)):
                    C.tell(f"{'people' if o == 'own' else 'strangers'}, {name}", pool.map(C.verdict, [(f(r), None, [1, i], 999) for i, r in enumerate(rows)], chunksize=1), good)
            have, _ = P.world(calls, pool, how, "start", False)
            rng = np.random.default_rng(3)
            for c in range(4):
                rows = [P.dated(P.draw(rng, have, accent, whales), lambda p: C.rows_of(have, p)) for _ in range(40)]
                n = [sum(b for a, b in pool.map(C.planted, [(f(r), c, .2, False, [9, c, i]) for i, r in enumerate(rows)])) for f in (list, no_own, flat)]
                print(f"+20% planted after {C.NAMES[how][c]:24s} found {n[0]}/40 with the model, {n[1]}/40 without own kind, {n[2]}/40 without the model", flush=True)


if __name__ == "__main__":
    main()
