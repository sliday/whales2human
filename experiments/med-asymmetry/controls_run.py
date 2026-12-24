"""usage: controls_run.py OUTPUT_FOLDER main|extra WORLD [WORLD ...]   One JSON + one CSV per world; finished worlds are skipped."""
import sys, os, json, csv, math, time
HERE = os.path.join(sys.argv[1], "controls")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from controls_core import *
from controls_worlds import W, rng

def se(x, n): return math.sqrt(x * (1 - x) / n)

def data(w, sets):
    g = rng(w, 0); a = W[w]
    if w[0] == "C":
        p = np.full(25, .02); p[0] = .60          # cluster 0 is the 14-repertoire eastern one
        if w == "C02": p[:] = .077; p[0] = .60; p[6] = .50   # cluster 6 = first 2-repertoire eastern cluster
        return g.binomial(N, p, size=(sets, 25))
    return beta_presence(g, a["me"], a["mw"], a["re"], a["rw"], sets)

def save(name, res, head, rows):
    with open(f"{HERE}/{name}.csv", "w", newline="") as f:
        c = csv.writer(f); c.writerow(head); c.writerows(rows)
    with open(f"{HERE}/{name}.json", "w") as f:   # written last: marks the world finished
        json.dump(res, f, indent=1)

def primary(w):
    sets = 5000; K = data(w, sets); rows = []
    for i, k in enumerate(K):
        r = exact_test_units(units(N, k), EAST)
        rows.append([i, " ".join(map(str, k)), r["D"], r["count"], r["p"], r["label"]])
    L = [r[5] for r in rows]; p = np.array([r[4] for r in rows]); D = np.array([r[2] for r in rows])
    res = dict(world=w, params=W[w], sets=sets, mean_D=D.mean(), se_mean_D=D.std(ddof=1) / sets**.5,
               median_p=float(np.median(p)))
    sh = {x: L.count(x) / sets for x in ("holds", "reversed", "borderline", "not established")}
    sh["p<=.02"] = sh["holds"] + sh["reversed"]
    sh["p<.10"] = (sets - L.count("not established")) / sets
    res["share"] = sh; res["se"] = {x: se(y, sets) for x, y in sh.items()}
    save(w, res, ["set", "k_east_then_west", "D", "count", "p", "label"], rows)

def coverage(w):
    sets, B = 1000, 2000; K = data(w, sets); g = rng(w, 1); true = W[w]["me"] - W[w]["mw"]; rows = []
    for i, k in enumerate(K):
        s = k / N
        d = s[:11][g.integers(0, 11, (B, 11))].mean(1) - s[11:][g.integers(0, 14, (B, 14))].mean(1)
        lo, hi = np.percentile(d, [2.5, 97.5])    # numpy default: linear interpolation
        rows.append([i, " ".join(map(str, k)), s[:11].mean() - s[11:].mean(), lo, hi,
                     int(lo - 1e-9 <= true <= hi + 1e-9)])
    a = np.array([r[2:] for r in rows]); c = a[:, 3].mean()
    save(w, dict(world=w, params=W[w], sets=sets, draws=B, true=true, coverage=c, se=se(c, sets),
                 true_below=float((true < a[:, 1] - 1e-9).mean()), true_above=float((true > a[:, 2] + 1e-9).mean()),
                 mean_D=a[:, 0].mean(), mean_width=float((a[:, 2] - a[:, 1]).mean())),
         ["set", "k_east_then_west", "D", "lo", "hi", "covers"], rows)

def extra(w):
    """EXTRA, not in the design. Repertoire-weighted difference, on the first 2000 data sets of the world.
    With K,68 totals and k,n sums over the clusters called east: D_w = (68k - K n) / (n(68-n)).
    Compared by cross-multiplication in integers. p = (1+b)/(1+2000)."""
    sets, M = 2000, 2000; Kd = data(w, 5000)[:sets]; g = rng(w, 2); rows = []; NN = int(N.sum())
    for i, k in enumerate(Kd):
        Kt = int(k.sum())
        def nd(kk, nn): return np.abs(NN * kk - Kt * nn), nn * (NN - nn)
        idx = np.argpartition(g.random((M, 25)), 10, axis=1)[:, :11]
        a, b = nd(k[idx].sum(1), N[idx].sum(1))
        ke, ne = int(k[:11].sum()), int(N[:11].sum()); a0, b0 = nd(ke, ne)
        hits = int((a * b0 >= a0 * b).sum())
        rows.append([i, ke / ne - (Kt - ke) / (NN - ne), (1 + hits) / (1 + M)])
    D = np.array([r[1] for r in rows]); p = np.array([r[2] for r in rows])
    sh = {"p<=.02 D>0": ((p <= .02) & (D > 0)).mean(), "p<=.02 D<0": ((p <= .02) & (D < 0)).mean(),
          "p<=.02": (p <= .02).mean(), "p<.10": (p < .10).mean()}
    sh = {x: float(y) for x, y in sh.items()}
    save("X_" + w, dict(world=w, params=W[w], sets=sets, perms=M, mean_D=D.mean(), median_p=float(np.median(p)),
                        share=sh, se={x: se(y, sets) for x, y in sh.items()}), ["set", "D_w", "p"], rows)

if __name__ == "__main__":
    os.makedirs(HERE, exist_ok=True)
    mode, ws = sys.argv[2], sys.argv[3:]
    for w in ws:
        name = ("X_" if mode == "extra" else "") + w
        if os.path.exists(f"{HERE}/{name}.json"): print(name, "already done"); continue
        t = time.time()
        extra(w) if mode == "extra" else coverage(w) if w[0] == "D" else primary(w)
        print(name, "done", round(time.time() - t, 1), "s", flush=True)
