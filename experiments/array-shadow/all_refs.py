"""Replace each B on r with all other donors of the same parity, one at a time."""

import runpy
import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

audit = runpy.run_path(str(Path(__file__).with_name("check.py")))
s = audit["s"]
require = audit["require"]


def candidates(i, n):
    return [(i + k) % n for k in range(2, n, 2)]


def unit(x):
    length = np.sqrt(np.einsum("ij,ij->i", x, x))[:, None]
    return np.divide(x, length, out=np.zeros_like(x), where=length > 0)


def evaluate(q, ra, part, fb, r, t, offset):
    source = r[t[:, None] + np.arange(-52, 52) - offset]
    ref = ra + unit(source) * np.linalg.norm(part)
    bank = sliding_window_view(ref, 80, axis=1)
    den = np.sqrt(np.einsum("ijk,ijk->ij", bank, bank))
    cross = np.abs(np.einsum("ijk,k->ij", bank, q))
    best = np.divide(cross, den, out=np.zeros_like(den), where=den > 0).argmax(1)
    chosen = unit(bank[np.arange(len(t)), best])
    rem = q - np.einsum("ij,j->i", chosen, q)[:, None] * chosen
    witness = unit(sliding_window_view(fb, 80))
    vals = np.abs(np.einsum("ij,kj->ik", unit(rem), witness)).max(axis=1)
    vals[np.linalg.norm(rem, axis=1) <= 1e-12 * np.linalg.norm(q)] = 0.0
    vals[~np.any(source, axis=1)] = np.nan
    return vals


def group_data(x, orders):
    data = []
    require(len({a for a, b in orders}) == len(orders), "donor reuse")
    for i, (a, b) in enumerate(orders):
        _, drop, _, quiet = s["cases"](x, a, b, 0.25)
        q, r, fa, fb = drop
        ra = quiet[1]
        off = b[1] - a[1]
        part = r - ra
        t = np.array([orders[k][1][0] for k in candidates(i, len(orders))], dtype=int)
        if not len(t):
            continue
        require(not np.isin(t, [a[0], b[0]]).any(), "self replacement")
        scores = evaluate(q, ra, part, fb, x[1], t, off)
        # Independent scalar checks: both neighbors and a remote replacement.
        for k in {0, len(t) // 2, len(t) - 1}:
            other = audit["replace"](x[1], t[k], off, part)
            if other is None:
                require(np.isnan(scores[k]), "empty")
                continue
            v = audit["independently"](q, ra + other, fa, fb)[1]
            require(
                abs(v - scores[k]) < 1e-9 and (v >= 0.55) == (scores[k] >= 0.55),
                "substitution drift",
            )
        usable = np.isfinite(scores)
        local = np.unique([0, len(t) - 1])
        local = local[usable[local]]
        if not usable.any():
            continue
        alarm = scores >= 0.55
        data.append(
            [
                abs(off) <= 12,
                s["score"](*drop)[1] >= 0.55,
                alarm[0] if usable[0] else np.nan,
                alarm[local].mean() if len(local) else np.nan,
                alarm[usable].mean(),
                sum(usable),
                sum(alarm),
            ]
        )
    return np.asarray(data, dtype=float).reshape(-1, 7)


def main(root):
    panel = {}
    for g, path, phones, ratio, full in s["inputs"](root):
        x, _ = s["audio"](path, phones)
        orders = audit["ordering"](list(audit["marks_from"](x[1], x[2], ratio, full)))
        rows = group_data(x, orders)
        panel[g] = rows
        n = len(orders)
        print(
            g,
            "orders",
            n,
            "missing targets",
            n - len(rows),
            "unavailable swaps",
            n * (n // 2 - 1) - int(sum(rows[:, 5])),
        )
    for label, code in [("all", None), ("inside", 1), ("outside", 0)]:
        sub = {g: z if code is None else z[z[:, 0] == code] for g, z in panel.items()}
        total = np.concatenate(list(sub.values()))
        print(label, "n actual next swaps swapped-alarms ; local-rate all-swap-rate")
        for g, z in [*sub.items(), ("pooled", total)]:
            if not len(z):
                continue
            print(
                g,
                len(z),
                *(int(z[:, k].sum()) for k in (1, 2, 5, 6)),
                *(f"{v:.6f}" for v in z[:, 3:5].mean(0)),
            )
        for omit in [None, *sub]:
            blocks = [z[:, 1:5].mean(0) for g, z in sub.items() if g != omit and len(z)]
            if not blocks:
                continue
            rates = np.mean(blocks, axis=0)
            print(
                "omit",
                omit,
                len(blocks),
                *(f"{v:.6f}" for v in rates),
                "gaps",
                *(f"{v:+.6f}" for v in rates[0] - rates[1:]),
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
