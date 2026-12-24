"""Other choices, after the score, without a vote. python3 after.py"""
import numpy as np

import join as J

D = J.Data()
P0 = D.P
G = D.G


def run(name, P=P0, lags=range(2, 7), watch=1200.0):
    D.P, J.LAGS, J.WATCH = P, lags, watch
    rng = np.random.default_rng(0)
    c = np.mean([J.index(r, np.unique(r[:, 3]))[:, 0] for r in (D.strangers(rng) for _ in range(60))], 0)
    R = D.pairs()
    r = J.judge(R, c)
    print(f"{name:58s}" + " | ".join(f"{v:+.3f} ({a:+.3f} to {b:+.3f})" for v, a, b in r) + f" | {len(set(R[:, 2]))} newcomers, {len(set(R[:, 3]))} days", flush=True)


print(f"{'':58s}" + " | ".join(J.WAYS))
run("as scored")
run("half a minute to one minute later", lags=range(1, 3))
run("4 to 6 minutes later", lags=range(8, 13))
run("the first 10 minutes of the newcomer", watch=600.0)
run("the first 40 minutes", watch=2400.0)
n = np.bincount(P0[:, 0])
run("one first whale only", P0[n[P0[:, 0]] == 1])
run("three first whales or more", P0[n[P0[:, 0]] >= 3])
gap = G.first[P0[:, 0]] - G.first[P0[:, 1]]
run("the first whale heard for 10 minutes or more before", P0[gap >= 600])
last = {}
for a, b in P0:
    last[a] = max(last.get(a, 0), G.first[b])
run("the last whale to start before the newcomer", np.array([(a, b) for a, b in P0 if G.first[b] == last[a]]))
quiet = np.array([not np.any((G.site[G.good] == G.site[a]) & (G.last[G.good] < G.first[a]) & (G.last[G.good] > G.first[a] - 7200)) for a in P0[:, 0]])
run("nobody else heard in the two hours before", P0[quiet])
