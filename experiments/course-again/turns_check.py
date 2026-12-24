"""After the maintainer's review: how much of the half-hour reading hangs on the repaired compasses, and on which pair? turns_check.py S06

Signed turns as in turns.py. acc: the accelerometer of 106b and 114b is blamed (the repair used on the page), mag: the magnetometer. For one pair every shift of the second record is
taken once. Drawing them 4,999 times, as turns.py does, would make p smaller than one pair can show. 114a and 100a end where they came off."""
import contextlib
import io
import sys

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):                        # turns.py prints its own tables on import
    import turns as u


def one(T, q, w):
    """one pair: correlation, how many of its distinct shifts reach it, and p from them"""
    x, y, _ = q
    s = [t for t in sorted(T[x]) if t in T[y]]
    A, tb = np.array([T[x][t] for t in s]), sorted(T[y])
    B, at = np.array([T[y][t] for t in tb]), np.searchsorted(tb, s)
    k, f = np.arange(far := int(np.ceil(max(1800, 2 * w) / 300)), len(B) - far + 1), lambda b: (A * b).sum(-1) / np.sqrt((A * A).sum() * (b * b).sum(-1))
    real, null = f(B[at]), f(B[(at[None] + k[:, None]) % len(B)])
    return real, (null >= real).sum(), len(k), (1 + (null >= real).sum()) / (len(k) + 1)


u.sc.END.update({"sw14_114a": 27988, "sw15_100a": 20510})
for blame in ("acc", "mag"):
    R = u.c.load(sys.argv[1], u.c.TEN, blame)
    u.rng = np.random.default_rng(4)
    M = u.h.mates(R)
    for w in (600, 1200, 1800):
        T = u.turns(R, w, w)
        r, m, hi, p, n, _ = u.agree(T, M, w)
        each = [one(T, q, w) for q in M]
        print(f"{blame}, last {w // 60} and next {w // 60} min: {r:+.2f}, by chance {m:+.2f} (to {hi:+.2f}), p {p:.4f}, {n} moments; "
              + ", ".join(f"{q[0][5:]}/{q[1][-1]} {e[0]:+.2f} ({e[1]} of {e[2]} shifts as large, p {e[3]:.3f})" for q, e in zip(M, each)))
    T = u.turns(R, 1800, 1800)
    for q in M:
        r, m, hi, p, n, _ = u.agree(T, [o for o in M if o != q], 1800)
        print(f"  {blame}, 30 min without {q[0][5:]}/{q[1][-1]}: {r:+.2f}, p {p:.4f}")
