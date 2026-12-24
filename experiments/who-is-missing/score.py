"""Wearer and other marks on the very same recorder and dive grid."""

from pathlib import Path
import sys
from itertools import product
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid


def duplicate(calls):
    bad = set()
    for a, b in product(calls, repeat=2):
        if a >= b or a[:-1] != b[:-1]:
            continue
        x, y = calls[a], calls[b]
        i, j = np.where(x[4][:, None] & y[4] & (x[2][:, None] == y[2]))
        hit = np.max(abs(x[3][i] - y[3][j]), axis=1) < 0.002
        bad.update(x[5][i[hit]])
        bad.update(y[5][j[hit]])
    return bad


def marks(view, calls, bad):
    out = {}
    for a, r in view.items():
        t, _, _, _, self, ids = calls[a]
        use = ~np.isin(ids, list(bad)) & (t >= 0) & (t < len(r["y"]))
        out[a] = np.zeros((len(r["y"]), 3), int)
        np.add.at(out[a], (t[use].astype(int), (~self[use]).astype(int)), 1)
        out[a][:, 2] = out[a][:, :2].sum(1)
    return out


def summary(name, view, m, verbose):
    for tag in (list(view) if verbose else []) + ["all"]:
        for state in [1, 2] + ([3, 4] if tag == "all" else []):
            hits = np.zeros(3, int)
            occ = np.zeros(3, int)
            n = desc = 0
            for k, r in view.items():
                if tag not in (k, "all"):
                    continue
                take = r["y"] == min(state, 2)
                if state > 2:
                    take &= r["close"] == (state == 3)
                h = m[k][take]
                d = r["start"][take]
                n += len(h)
                desc += len(set(d))
                hits += h.sum(0)
                occ += [len(set(d[x > 0])) for x in h.T]
            print(name, tag, ["", "S", "J", "Jclose", "Jfar"][state], n, desc, *hits, *occ)


def outcomes(blocks, m):
    return np.array([m[a][i : i + 10].sum(axis=0) for a, i, *_ in blocks]).reshape(-1, 3)


def contrast(v):
    return np.r_[v.sum(0), v[:, 1].sum() - v[:, 0].sum()]


def shifted(pairs, m, trace, diff):
    rng = np.random.default_rng(1062)
    simulated = np.zeros((999, 3))
    for a in sorted(m):
        low, high = trace[a][:2]
        lo, hi = (low + 9) // 10, high // 10 + 1
        offsets = rng.integers(120, 601, 999) * rng.choice([-1, 1], 999)
        for side in (0, 1):
            starts = np.array([p[side][1] for p in pairs if p[0][0] == a], int)
            if not len(starts):
                continue
            index = lo + (starts[None, :, None] + np.arange(10) - lo - offsets[:, None, None]) % (
                hi - lo
            )
            simulated += (2 * side - 1) * np.any(m[a][index] > 0, axis=2).sum(1)
    sim = np.column_stack([simulated, simulated[:, 1] - simulated[:, 0]])
    print(
        "shift observed",
        diff,
        "beaten",
        np.sum(sim < diff, axis=0),
        "quantiles",
        np.quantile(sim, [0.025, 0.5, 0.975], axis=0),
    )


def compare(name, view, m, trace, verbose):
    blocks, pairs = grid.subsets(view)
    for kind, b in [("whole", blocks), ("matched", [r for pair in pairs for r in pair])]:
        for j in [1, 2]:
            subset = [r for r in b if r[3] == j]
            h = outcomes(subset, m)
            print(name, kind, j, len(h), "marks", h.sum(0), "occupied", (h > 0).sum(0))
            if verbose:
                for past in (-1, 0, 1):
                    flag = np.array(
                        [
                            -1
                            if (s - 120) * 10 < trace[a][0]
                            else int(m[a][s - 120 : s, 2].sum() > 0)
                            for a, i, s, *_ in subset
                        ]
                    )
                    if sum(flag == past):
                        print("context", past, sum(flag == past), (h[flag == past] > 0).sum(0))
    if not pairs:
        return
    S, J = [outcomes(b, m) > 0 for b in zip(*pairs)]
    v = J.astype(int) - S
    diff = contrast(v)
    print(name, "net blocks", diff, "share", (diff / len(v)).round(5))
    if not verbose:
        return
    dates = sorted({p[0][0][:3] for p in pairs})
    mat = []
    for k in dates + sorted({p[0][0] for p in pairs}):
        use = np.array([p[0][0].startswith(k) for p in pairs])
        z = contrast(v[use])
        print("group", k, sum(use), S[use].sum(0), J[use].sum(0), "drop", diff - z)
        if len(k) == 3:
            mat.append(z)
    flips = np.array(list(product([-1, 1], repeat=len(mat)))) @ mat
    print(
        "exchanges", len(flips), "inclusive absolute tail", np.sum(abs(flips) >= abs(diff), axis=0)
    )
    shifted(pairs, m, trace, diff)


def main(data, repo):
    trace = grid.sensors(data, repo)
    for source in grid.hashes:
        calls, offsets = grid.read(data, repo, source)
        bad = duplicate(calls)
        print(source, "disputed", len(bad))
        for name, opt in [
            ("main", {}),
            ("disputed", {}),
            ("no078b", dict(remove="078b")),
            ("pairs", dict(pairs=True)),
            ("minus", dict(slip=-1)),
            ("plus", dict(slip=1)),
            ("breaks", dict(restrict=True)),
        ]:
            view = grid.assign(trace, offsets, **opt)
            m = marks(view, calls, bad if name == "disputed" else set())
            summary(source + name, view, m, name == "main")
            compare(source + name, view, m, trace, name == "main")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
