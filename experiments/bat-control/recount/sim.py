import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import *
d = load(); h = d["held"]; o = ~h
kind, seed = sys.argv[1], int(sys.argv[2]); fx = float(sys.argv[3]) if len(sys.argv) > 3 else None; rng = np.random.default_rng(seed)
M = design(d, o); w, _ = fit(M["A"][o], d["y"][o], 10); eta = M["A"]@w[:-1]+w[-1]
z = scale(d["X"], o)[:, 4]; s = {"null":0, "same":2.0, "mixed":2.0}[kind]
if kind == "mixed":
    c = Counter(d["ctx"]); srt = sorted(c, key=lambda k: c[k]); sg = {k:(-1)**(i+1) for i,k in enumerate(srt)}; s = s*np.array([sg[x] for x in d["ctx"]])
P = []
import time; t0 = time.time()
while time.time()-t0 < 45:
    y = (rng.random(len(eta)) < 1/(1+np.exp(-(eta + s*0.5*z)))).astype(float)
    r = run(d, o, h, y=y, seed=int(rng.integers(1e9)), fixed=fx); P.append((r["Q1"][1], r["Q2"][1], r["both"][1]))
np.save(f"{os.path.dirname(os.path.abspath(__file__))}/sim_{kind}_{seed}_{fx}.npy", np.array(P))
print(kind, seed, len(P), "runs; median p Q1/Q2/both", np.round(np.median(P,0),3))
