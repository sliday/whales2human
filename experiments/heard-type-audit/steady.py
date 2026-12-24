"""After the audit of #2709 by @siriusfreak: the limits on copying again with many more planted tables, so that they no longer hang on the seed.
python3 -I steady.py RETAGGED.csv
"""
import importlib.util, pathlib, random, sys
from concurrent.futures import ProcessPoolExecutor
s = importlib.util.spec_from_file_location("audit", pathlib.Path(__file__).resolve().parent / "audit.py")
A = importlib.util.module_from_spec(s)
s.loader.exec_module(A)
RATES = [i / 100 for i in range(16, 41, 2)]
MANY, SOME = 200_000, 20_000                           # planted tables per rate: all cases, and without one group


def share(job):
    X, H, st, q, n, seed = job
    return A.tail(X, H, st, q, A.excess(X, H, st), n, random.Random(seed))[0]


def main():
    good = A.corrected(A.opportunities(A.T.load(sys.argv[1])))
    sets = [("all cases", good)] + [("without " + ",".join(sorted({o["tag"] for o in good if o["grp"] == g})), [o for o in good if o["grp"] != g]) for g in sorted({o["grp"] for o in good})]
    keys, jobs = [], []
    for by_p in (True, False):
        for name, c in sets:
            st, parts = A.strata(c, by_p), 10 if name == "all cases" else 1
            for q in RATES:
                for k in range(parts):
                    keys.append((by_p, name, q))
                    jobs.append(([o["X"] for o in c], [o["H"] for o in c], st, q, (MANY if parts > 1 else SOME) // parts, f"{by_p}{name}{q}{k}"))
    with ProcessPoolExecutor(16) as ex:
        res = list(ex.map(share, jobs, chunksize=2))
    got = {}
    for k, r in zip(keys, res):
        got.setdefault(k, []).append(r)
    print("Share of planted tables with an excess as low as the real one or lower, and the copy rate at which it falls to 5%")
    for by_p in (True, False):
        print("shuffled inside", "tag and own last type (primary)" if by_p else "tag (second)")
        for name, _ in sets:
            v = [sum(got[by_p, name, q]) / len(got[by_p, name, q]) for q in RATES]
            i = next(i for i, x in enumerate(v) if x <= .05)
            cut = RATES[i - 1] + (v[i - 1] - .05) / (v[i - 1] - v[i]) * .02
            print(f"  {name:46s}limit {cut:.3f}   at .28 {v[6]:.4f}  at .30 {v[7]:.4f}  at .32 {v[8]:.4f}")


if __name__ == "__main__":
    main()
