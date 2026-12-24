"""After #2097 cited this page, not planned: is the pace of a companion closer in the shared hunt than in its hunts just before and after? same_or_next.py CLALL TAGS

For every pair and the same hunts of the one whale: the correlation with the shared hunt of the other, and with the hunt of the other just before or just after it. Both whales take both parts.
"""
import importlib.util, sys
from itertools import combinations, product
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("confirm", Path(__file__).with_name("confirm.py")); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)


def shared(H, g, a, b):
    """Numbers of the hunts of both that share five minutes, as in confirm.overlaps."""
    out = []
    for (i, p), (j, q) in product(enumerate(H.get(a, [])), enumerate(H.get(b, []))):
        lo, hi = max(p[0, 0] + g[a], q[0, 0] + g[b]), min(p[-1, 0] + g[a], q[-1, 0] + g[b])
        if hi - lo >= 300:
            out.append((lo, i, j))
    return [x[1:] for x in sorted(out)]


def compare(H, V, groups):
    """day, weight, r with the shared hunt, r with the neighbouring one, before (-1) or after (+1), minutes between the two hunts of the companion"""
    out, r = [], lambda x, y: float(c.unit(np.array(x)) @ c.unit(np.array(y)))
    for g in groups:
        for a, b in combinations(g, 2):
            S = shared(H, g, a, b)
            if len(S) < 4:
                continue
            for (x, y, T), s in product(((a, b, S), (b, a, [(j, i) for i, j in S])), (-1, 1)):
                K = [(i, j) for i, j in T if 0 <= j + s < len(V[y])]
                if len(K) >= 4:
                    u = [V[x][i] for i, _ in K]
                    out.append((a[:-1], a + b[-1], len(K) - 1, r(u, [V[y][j] for _, j in K]), r(u, [V[y][j + s] for _, j in K]), s, np.median([abs(H[y][j + s][:, 0].mean() - H[y][j][:, 0].mean()) for _, j in K]) / 60))
    return out


def tell(name, R):
    d, w, same, near = np.array([x[0] for x in R]), *(np.array([x[i] for x in R], float) for i in (2, 3, 4)); q = np.unique(d)
    A, N, W = (np.array([v[d == k].sum() for k in q]) for v in (w * same, w * near, w)); D = A - N
    Z = np.array(list(product((-1, 1), repeat=len(q)))) @ D; k = np.random.default_rng(1).integers(len(q), size=(20000, len(q))); f = (D[k].sum(1) / W[k].sum(1))
    print(f"{name}: shared hunt {A.sum() / W.sum():+.2f}, the one beside it {N.sum() / W.sum():+.2f}, difference {D.sum() / W.sum():+.2f} ({np.quantile(f, .025):+.2f} to {np.quantile(f, .975):+.2f}), above zero on {(D > 0).sum()} of {len(q)} days, two-sided p {np.mean(abs(Z) >= abs(D.sum()) - 1e-12):.3f}; {len({x[1] for x in R})} pairs")


if __name__ == "__main__":
    rows = c.d.minutes(*sys.argv[1:3])[0]; H = c.hunts(rows); dep = {}
    for r in rows:
        dep.setdefault(r[0], {}).setdefault(r[1], []).append(r[3])
    pace = {k: [s[:, 1].mean() for s in v] for k, v in H.items()}; depth = {k: [np.mean(v) for _, v in sorted(g.items()) if len(v) >= 10] for k, g in dep.items()}
    for name, V in (("pace", pace), ("depth", depth)):
        A, B = compare(H, V, c.NEW), compare(H, V, c.h.CLOCK)
        for text, R in (("new pairs", A), ("first set", B), ("all", A + B)):
            tell(f"{name}, {text}", R)
            if text != "all" and name == "pace":
                for s in (-1, 1):
                    tell(f"    the companion's hunt {'before' if s < 0 else 'after'}", [x for x in R if x[5] == s])
        print(f"    minutes between the two hunts of the companion, middle value {np.median([x[6] for x in A + B]):.0f}")
