import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import *
import recount
from main import show
part = sys.argv[1]
if part == "read":
    d = load(min_ctx=1); o = ~d["held"]; c = Counter(d["ctx"][o]); keep = np.isin(d["ctx"], [k for k in c if c[k] >= 100]); d = {k: (v[keep] if isinstance(v, np.ndarray) and len(v) == len(keep) else v) for k, v in d.items()}; h = d["held"]
    print("contexts counted on open days only, kept:", sorted(set(d["ctx"].tolist())), "cases", len(h)); show("other reading: contexts by open days", run(d, ~h, h))
    d = load(); h = d["held"]; recount.cvfolds = lambda day, tr, rng, k=5: np.where(tr, rng.integers(0, k, len(tr)), -1); show("other reading: folds of cases, not days", run(d, ~h, h)); show("   same, opening only", run(d, ~h, h, cols=(6,7)))
if part == "clip":
    d = load(clip=True); h = d["held"]; show("other reading: segments cut at section edges", run(d, ~h, h)); show("   same, opening only", run(d, ~h, h, cols=(6,7)))
if part == "splits":
    d = load(); u = np.unique(d["day"]); rg = np.random.default_rng(int(sys.argv[2])); R = []; import time; t0 = time.time()
    while time.time()-t0 < 55:
        s = np.isin(d["day"], rg.permutation(u)[:125]); a = run(d, ~s, s, fixed=3); b = run(d, ~s, s, fixed=30); c = run(d, ~s, s, fixed=3, cols=(6,7)); R.append([a["Q1"][0], a["Q1"][1], a["Q2"][0], a["Q2"][1], b["Q1"][0], b["Q1"][1], b["Q2"][0], b["Q2"][1], c["Q1"][0], c["Q1"][1]])
    np.save(f"{D}/splits_{sys.argv[2]}.npy", np.array(R))
if part == "perm":
    from breaks2 import shufsigns
    d = load(); h = d["held"]; fx = dict(A=1, B=1, C=10); rg = np.random.default_rng(int(sys.argv[2])); N = [[run(d, ~h, h, fixed=fx)[q][0] for q in ("Q1","Q2","both")]]; import time; t0 = time.time()
    while time.time()-t0 < 55: r = run(shufsigns(rg), ~h, h, fixed=fx); N.append([r[q][0] for q in ("Q1","Q2","both")])
    np.save(f"{D}/permfix_{sys.argv[2]}.npy", np.array(N))
