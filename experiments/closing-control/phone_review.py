"""Added after the internal review of the result. phone_review.py APPTEK retag.csv
1. What is a silence? Does the other side call on while the listener is silent, in people and in whales?
2. How long are the pauses that follow in the whale table?
3. Silence by who said goodbye: the other, the listener, both.
4. Three times the data with the whale share of silence.
"""
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone as P  # noqa: E402
import phone_after as A  # noqa: E402

C, cw = P.C, P.cw


def talks_on(D, rows):
    """silences in which another voice starts within the minute, and all silences"""
    n = [0, 0]
    for tag, a, _, _, stop, _, heard in rows:
        if stop:
            v = D[tag]
            now = max(v[(v[:, 2] == 1) & (v[:, 0] == a), 1].max(), v[(v[:, 2] == 0) & (v[:, 0] == heard), 1].max())
            n[0] += bool(((v[:, 2] == 0) & (v[:, 0] > now) & (v[:, 0] <= now + cw.QUIET)).any())
            n[1] += 1
    return n


def main():
    calls = [c for c in P.read(Path(sys.argv[1])) if c["accent"] not in P.BUILD]
    accent, whales = P.circles(calls)[1], C.shape(sys.argv[2])
    W = cw.load(sys.argv[2])
    print("1. another whale calls on within the minute: %d of %d silences" % tuple(talks_on(W, cw.decisions(W))))
    old, cw.NEXT = cw.NEXT, np.inf
    print("   ten minute rule off: %d of %d" % tuple(talks_on(W, cw.decisions(W))))
    cw.NEXT = old
    with Pool(os.cpu_count()) as pool:
        D = P.tables(calls, "G")
        have = C.decided(D, pool)
        rows = [r for v in have.values() for r in v]
        print("   telephone, the other side talks on: %d of %d" % tuple(talks_on(D, rows)))
        gaps = np.concatenate([v[1:, 0] - np.maximum.accumulate(v[:, 1])[:-1] for v in W.values()])
        print(f"2. whale tags: {(gaps > 60).sum()} pauses of everyone longer than 60 s, {(gaps > 600).sum()} of them longer than ten minutes")
        for name, h, o in (("both", 1, 1), ("only the other", 1, 0), ("only the listener", 0, 1), ("neither", 0, 0)):
            y = [r[4] for r in rows if (r[2] == 0) == h and (r[3] == 0) == o]
            print(f"3. goodbye from {name}: silent {sum(y)} of {len(y)} ({np.mean(y):.1%})")
        for how in "GF":
            good, (have, _) = P.truth(calls, pool, how), P.world(calls, pool, how, back=False)
            rng = np.random.default_rng(1)
            picks = [P.dated(P.draw(rng, have, accent, whales * 3), lambda p: C.rows_of(have, p)) for _ in range(100)]
            loud = [A.noisy(r, np.random.default_rng([78, i])) for i, r in enumerate(picks)]
            for name, f in (("as it is", list), ("own kind out", A.no_own)):
                C.tell(f"4. {how}, x3, whale share, {name}", pool.map(C.verdict, [(f(r), None, [1, i], 999) for i, r in enumerate(loud)], chunksize=1), good)


if __name__ == "__main__":
    main()
