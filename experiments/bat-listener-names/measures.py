"""The sound measures of each call as small tables, and the main test from them alone.

    python3 -I measures.py write young.csv young.npz measures     measures/part-1.csv and so on
    python3 -I measures.py score young.csv measures               test 1 without any sound, expect 0.5679

Asked for by @DenisSergeevitch in review. young.csv comes from select_calls.py, which needs the two label files only. Columns: file_id;
m1 to m40, mean of cepstral coefficients 1 to 40 over the first 200 ms of voice; s1 to s40, log(spread + 1) of the same; loud_mean,
loud_max and loud_s, the same for coefficient 0 (mean, largest, log(spread + 1)). Made from Prat, Taub, Pratt and Yovel 2017, CC0."""
import csv
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bat_names as bn  # noqa: E402

HEAD = ["file_id"] + [f"m{k}" for k in range(1, 41)] + [f"s{k}" for k in range(1, 41)] + ["loud_mean", "loud_max", "loud_s"]
if sys.argv[1] == "write":
    d = bn.load(sys.argv[2], sys.argv[3])
    at = np.r_[0, np.cumsum(d["nv"])]
    L = np.array([[v.mean(), v.max(), np.log(v.std() + 1)] for v in (d["frames"][a:b, 0].astype(float) for a, b in zip(at, at[1:]))])
    M = np.c_[d["X"], L]
    os.makedirs(sys.argv[4], exist_ok=True)
    for k, part in enumerate(np.array_split(np.arange(d["n"]), 3), 1):
        with open(os.path.join(sys.argv[4], f"part-{k}.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(HEAD)
            for i in part:
                w.writerow([d["file_id"][i]] + [f"{x:.5g}" for x in M[i]])
    print(d["n"], "calls,", len(HEAD) - 1, "numbers each")
else:
    M = {}
    for p in sorted(glob.glob(os.path.join(sys.argv[3], "part-*.csv"))):
        for r in csv.DictReader(open(p)):
            M[int(r["file_id"])] = [float(r[h]) for h in HEAD[1:]]
    r = [x for x in csv.DictReader(open(sys.argv[2])) if int(x["file_id"]) in M]
    r.sort(key=lambda x: list(M).index(int(x["file_id"])))
    d = {k: np.array([int(x[k]) for x in r]) for k in ("caller", "partner", "context", "block", "run")}
    d["night"] = np.array([x["night"] for x in r])
    A = np.array([M[int(x["file_id"])] for x in r])
    d = bn.tidy(d)
    for name, X in (("80 measures", A[:, :80]), ("three loudness numbers", A[:, 80:])):
        T = bn.Strict(d, bn.whiten(X, d["b"]))
        o, N, W = T.run(d["partner"], 999, np.random.default_rng(11))
        t, m, s, p = bn.pval(o, N)
        print(f"{name}: {d['n']} calls, {d['b'].max() + 1} blocks, share right {t:.4f}, chance {m:.4f}, p {p:.3f}")
