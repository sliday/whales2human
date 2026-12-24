"""Two weak points of the planned score, both found by others in #2509: the companion's end does not matter (@Shalimov04), and the
listener's first hunt carries much of it (@sergey-nechaev). Own code, exact counts, no draws.

ends.py clall.txt S06    a few seconds. No plan, written after the score."""
import sys
from itertools import permutations

import numpy as np

from three_more_pairs import FAR, NEAR, REST, YOUNG, Pairs, hunts


def orders(start, length):
    """every order of a whale's hunts that leaves REST minutes before its next start"""
    room = np.maximum(np.r_[np.diff(start) - REST, np.inf], length)
    return np.array([q for q in permutations(length) if (np.array(q) <= room + 1e-9).all()])


def main():
    H, _ = hunts(sys.argv[1], sys.argv[2])
    S, L, use = {k: v[:, 0] for k, v in H.items()}, {k: v[:, 1] - v[:, 0] for k, v in H.items()}, {}
    print("1 pairs of hunts begun 3 to 15 min apart. Age of the listener's hunt when the companion stops, for the companion's shortest and longest hunt")
    for a, b in permutations(S, 2):
        if a[:8] != b[:8]:
            continue
        for i, j in zip(*np.nonzero((abs(S[a][:, None] - S[b][None]) >= NEAR) & (abs(S[a][:, None] - S[b][None]) < FAR))):
            lo, hi = (S[b][j] + f(L[b]) - S[a][i] for f in (np.min, np.max))
            always, never = lo >= YOUNG and hi < L[a].min(), lo >= L[a].max()
            print(f"   listener {a[5:]} hunt {i + 1}: {lo:.1f} to {hi:.1f} min, its own hunts last {L[a].min():.1f} to {L[a].max():.1f} ->", "always a case" if always else "never a case" if never else "depends")
            if always:
                use.setdefault(a, []).append(i)
    print("2 all orders of the companion's hunts, the listener's as they were")
    for a in use:
        b = next(k for k in S if k[:8] == a[:8] and k != a)
        g = Pairs({a: H[a], b: H[b]})
        true, all_ = sorted(c[0] for c in g.cases(g.length)), orders(S[b], L[b])
        print(f"   {b[5:]}: {sum(np.allclose(sorted(c[0] for c in g.cases({a: L[a], b: q})), true) for q in all_)} of {len(all_)} orders leave the cases and the score as they are")
    print("3 all orders of the listeners' hunts, with and without their first hunts")
    for name, skip in (("all hunts", ()), ("without the first of 100a", ("sw15_100a",)), ("without the three first hunts", tuple(use))):
        T, real, n = np.zeros(1), 0, 0
        for a, slots in use.items():
            d = int(a in skip)
            f = lambda q: sum(q[..., i - d] - (q.sum(-1) - q[..., i - d]) / (q.shape[-1] - 1) for i in slots)
            T = (T[:, None] + f(orders(S[a][d:], L[a][d:]))[None]).ravel()
            real, n = real + f(L[a][d:]), n + len(slots)
        print(f"   {name:30s} {real / n:+.2f} min, {(T <= real + 1e-6).sum()} of {T.size} orders as low, {(T <= real + 1e-6).mean():.4f}")


if __name__ == "__main__":
    main()
