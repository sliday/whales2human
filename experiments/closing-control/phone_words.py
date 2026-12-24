"""Added after the outside review of #2499. phone_words.py APPTEK retag.csv
1. Words with a hyphen (uh-huh, mm-hmm) kept whole, where phone.py splits them. Kinds F and S, G as a check.
2. p of the score on whales for other seeds of the shuffle.
"""
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone as P  # noqa: E402

C, cw = P.C, P.cw


class Whole:
    """re, but with the hyphen inside words kept by the tokenizer of phone.read"""
    def __getattr__(self, name):
        return getattr(re, name)

    @staticmethod
    def findall(pattern, text):
        return re.findall(r"[a-z'][a-z'-]*", text)


def main():
    path, whale = Path(sys.argv[1]), sys.argv[2]
    D = cw.load(whale)
    for name, limit in (("ten minute rule on", cw.NEXT), ("ten minute rule off", np.inf)):
        cw.NEXT = limit
        rows = cw.decisions(D)
        for how, R in (("own kind in", rows), ("own kind out", [(*r[:5], [*r[5][:4], 0.0, 0.0], r[6]) for r in rows])):
            S = cw.Score(R)
            p = [S.test(np.random.default_rng(s))[1] for s in range(1, 9)]
            print(f"whales, {name}, {how}: p {min(p):.3f} to {max(p):.3f} over 8 seeds", flush=True)
    cw.NEXT = 600.0
    P.re = Whole()
    calls = [c for c in P.read(path) if c["accent"] not in P.BUILD]
    accent, whales = P.circles(calls)[1], C.shape(whale)
    with Pool(os.cpu_count()) as pool:
        for how in "GFS":
            good = P.truth(calls, pool, how, True)
            for o in ("own", "start"):
                have, back = P.world(calls, pool, how, o)
                C.tell(f"{how}, hyphens kept, {'people' if o == 'own' else 'strangers'}, x1", P.batch(pool, have, back, accent, whales, 1, 100, 999), good)


if __name__ == "__main__":
    main()
