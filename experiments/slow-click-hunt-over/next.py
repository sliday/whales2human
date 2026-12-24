"""How many males would settle what is left open: does a slow click add anything while the whale still clicks?

python3 -I next.py HERE p106.svg Manuscript_mtab_etab.Rd 2019.Rdata FOLDER_WITH_SVG"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
import test
from development import NEW, OLD
from plots import read
from rule import expected, flips, marked, moments
from tables import s148m, s160w, shift

SIX = "sw08_152a sw09_141a sw09_142a sw09_153a sw09_160a sw10_150a".split()


def drawn(page, T):
    """Slow clicks and seconds of regular clicking per minute, both from the page: the table of 2019 has no clicking."""
    x = np.concatenate(page["trace"])
    x = x[np.argsort(x[:, 0], kind="stable")]
    day = (T["utc"] + T["t"][0]) % 86400 - T["t"][0]
    off, d = min(shift(T, x[:, 0], x[:, 1], day + k * 86400, 90) for k in (-1, 0, 1))
    on = sum(np.clip(np.minimum(T["t"] + 60, q[:, 0].max() - d) - np.maximum(T["t"], q[:, 0].min() - d), 0, None) for q in page["clicking"])
    return off, dict(T, slow=np.sort(page["marks"]["slow"][:, 0]) - d, clicking=on if np.isnan(T["clicking"]).all() else T["clicking"])


def cases(T, still):
    """The rule of plan.md, or the same with only moments in which the whale clicks regularly for more than 6 s"""
    M, on = moments(T), T["clicking"] > 6
    k = on[M[:, 1].astype(int)]
    base = expected(M, (lambda i, j: on[i] == on[j]) if still else (lambda i, j: True))
    j = np.flatnonzero(marked(T, M) & (k if still else True))
    j = j[np.unique(M[j, 0], return_index=True)[1]]
    j = j[~np.isnan(base[j])]
    return M[j, 4], base[j]


def held(D):
    """Every whale counts once: at least five that differ, and the exact chance of signs below .05"""
    g = np.array([d for d in D if abs(d) > 1e-9])
    return len(g) >= 5 and flips(g) < .05


if __name__ == "__main__":
    svg, depths, late, pages = sys.argv[2:6]
    A, B, W = s148m(depths), s160w(late), {}
    for w, n in (OLD | NEW).items():
        off, T = drawn(read(f"{pages}/{n}.svg"), (A if w in A else B)[w])
        if off <= 10:
            W[w] = T
    made = len(W)
    W |= test.tables(svg, depths)[0]
    print("Six males of S148M whose slow clicks are not public: rows on the climb, still clicking, share after which they hunt again")
    for w in SIX:
        M = moments(A[w])
        k = A[w]["clicking"][M[:, 1].astype(int)] > 6
        print(f"  {w} {len(M):>4} {k.sum():>4} {M[k, 4].mean():.2f}")
    for still, name in (True, "STILL CLICKING"), (False, "ALL, the rule of plan.md"):
        C = [cases(T, still) for T in W.values()]
        y, b = (np.concatenate(x) for x in zip(*C))
        ratio, has = y.sum() / b.sum(), [len(q) > 0 for q, _ in C]
        print(f"\n{name}: {len(y)} cases on {sum(has)} of {len(C)} tags, hunted again {y.sum():.0f}, expected {b.sum():.1f}")
        for part, k in ("where the rule was made", slice(0, made)), ("2005 and 2010", slice(made, None)):
            q = [c for c in C[k] if len(c[0])]
            print(f"  {part}: {sum(len(a) for a, _ in q)} cases on {len(q)} tags, {sum(a.sum() for a, _ in q):.0f} v {sum(e.sum() for _, e in q):.1f}, every whale once: chance {flips(np.array([e.mean() - a.mean() for a, e in q])):.4f}")
        print("  share of 2,000 draws in which it would hold, every whale once\n  tagged males    this effect   half of it   none")
        rng = np.random.default_rng(1)
        for n in 6, 10, 15, 20, 30:
            won = []
            for part in 1, .5, 0:
                won.append(np.mean([held([e.mean() - (rng.random(len(e)) < e * (1 - part * (1 - ratio))).mean() for a, e in (C[i] for i in rng.integers(0, len(C), n)) if len(e)]) for _ in range(2000)]))
            print(f"  {n:>12}{won[0]:>15.0%}{won[1]:>13.0%}{won[2]:>7.0%}")
