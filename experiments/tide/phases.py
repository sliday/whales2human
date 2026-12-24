"""Whales heard three days apart or more at one recorder: alike when the tide is in the same phase, opposite half a period later?

    python3 phases.py phases.png TRACKS ... --gulf INNER_TRACKS ..."""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import carried as C
import reads

F, BINS = C.F, 6


def curve(paths, only=None, reps=2000, seed=0):
    R, U, D, H, B, Z = reads.one_recording(paths)
    if only:
        k = np.char.startswith(D, only)
        U, H, B, Z = U[k], H[k], B[k], Z[k]
    weeks, w = np.unique(np.char.add(U, (H // 168).astype(int).astype(str)), return_inverse=True)
    N, M = np.zeros((BINS, len(weeks), len(weeks))), np.zeros((BINS, len(weeks), len(weeks)))
    pairs = 0
    for u in np.unique(U):
        q = np.flatnonzero(U == u)
        i, j = (q[x] for x in np.nonzero(np.tri(len(q), k=-1, dtype=bool)))
        k = (abs(H[i] - H[j]) >= 72) & (abs(F.turn(B[i] - B[j])) >= F.APART)
        i, j = i[k], j[k]
        b = np.minimum((abs((abs(H[i] - H[j]) / C.M2 + .5) % 1 - .5) * 2 * BINS).astype(int), BINS - 1)
        n = np.cos(np.radians(B[i] - B[j])) * Z[i] * Z[j]
        np.add.at(N, (b, w[i], w[j]), n)
        np.add.at(M, (b, w[i], w[j]), abs(n))
        pairs += len(i)
    m = np.stack([np.bincount(r, minlength=len(weeks)) for r in np.random.default_rng(seed).integers(len(weeks), size=(reps, len(weeks)))]).astype(float)
    m = np.vstack([np.ones(len(weeks)), m])
    v = np.einsum("ra,bac,rc->rb", m, N, m, optimize=True) / np.einsum("ra,bac,rc->rb", m, M, m, optimize=True)
    return v[0], np.percentile(v[1:], [2.5, 97.5], 0), pairs


if __name__ == "__main__":
    out, a = sys.argv[1], sys.argv[2:]
    k = a.index("--gulf")
    ink, soft, x = "#1f2328", "#59636e", (np.arange(BINS) + .5) * C.M2 / 2 / BINS
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    ax.axhline(0, color="#c5cbd1", lw=1, zorder=0)
    for name, col, dx, at, (v, ci, n) in (("At the entrance", "#257de0", -.05, (2.2, .021), curve(a[:k], "aeon1")), ("Inside the Gulf", "#f47230", .05, (3.7, .014), curve(a[k + 1:]))):
        print(name, n, "pairs", " ".join(f"{h:.1f} h {p:+.3f} ({l:+.3f} to {u:+.3f})" for h, p, l, u in zip(x, v, *ci)))
        ax.plot(x + dx, v, color=col, lw=2, marker="o", ms=8, mec="white", mew=1.5, label=name)
        ax.vlines(x + dx, *ci, color=col, lw=1.5, alpha=.55)
    ax.set_xticks([0, C.M2 / 4, C.M2 / 2], ["same phase\nof the tide", "a quarter\nof a period apart", "opposite phase\n6.2 hours apart"], color=soft, fontsize=9.5)
    ax.set_yticks([-.04, 0, .04], ["-0.04\nopposite ways", "0", "+0.04\nsame way"], color=soft, fontsize=9)
    ax.set_xlim(0, C.M2 / 2)
    ax.set_ylabel("Likeness of the course of two whales\nheard three days apart or more", color=soft, fontsize=9)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(frameon=False, fontsize=9.5, labelcolor=ink, loc="upper right")
    fig.tight_layout()
    fig.savefig(out)
