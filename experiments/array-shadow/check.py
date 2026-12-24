"""Recalculate from filtered samples. Then interrogate changes on the reference only."""

import io
import runpy
import sys
from contextlib import redirect_stdout
from fractions import Fraction
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as windows
from scipy.signal import find_peaks

s = runpy.run_path(str(Path(__file__).with_name("shadow.py")))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def norms(y):
    return np.sqrt(np.einsum("ij,ij->i", y, y))


def match(v, bank):
    div = np.linalg.norm(v) * norms(bank)
    return np.divide(
        abs(np.einsum("ij,j->i", bank, v)), div, out=np.zeros_like(div), where=div > 0
    )


def marks_from(r, f, ratio, full):
    def energy(x):
        rows = windows(np.pad(x, (10, 9)), 20)
        return np.einsum("ij,ij->i", rows, rows)

    e = energy(r)
    minimum = np.median(energy(f)) * 27
    lim = round((full + 2) * 100)
    offsets = np.arange(-lim, lim + 1)
    for p in find_peaks(e, distance=1000, height=np.median(e) * 16)[0]:
        start = max(0, int(p) - 10)
        t = start + int(abs(r[start : p + 10]).argmax())
        if not 4000 <= t <= len(f) - 4000:
            continue
        bank = windows(f[t - 30 - lim : t + 30 + lim], 60)
        cor = match(r[t - 30 : t + 30], bank)
        k = cor.argmax()
        h = int(offsets[k])
        d = round(h / (ratio - 1))
        j = d + h
        if (
            cor[k] >= 0.60
            and cor[k] - max(cor[abs(offsets - h) > 6]) >= 0.035
            and np.sum(bank[k] ** 2) >= minimum
            and abs(j) <= round(100 * full)
        ):
            yield t, d, j


def ordering(marks):
    rest = list(marks)
    output = []
    while rest:
        a = rest.pop(0)
        b = next(
            (
                other
                for other in rest
                if 10000 <= other[0] - a[0] <= 500000 and abs(other[2] - a[2]) >= 500
            ),
            None,
        )
        if b is not None:
            rest.remove(b)
            output.extend(((a, b), (b, a)))
    return output


def independently(q, r, fa, fb):
    ref = windows(fb, 80)
    values = [match(q, ref).max()]
    for control in (r, fa):
        bank = windows(control, 80)
        v = bank[match(q, bank).argmax()]
        coef = np.linalg.lstsq(v[:, None], q, rcond=None)[0][0]
        rem = q - coef * v
        values.append(
            match(rem, ref).max()
            if np.linalg.norm(rem) > 1e-12 * np.linalg.norm(q)
            else 0.0
        )
    return values


def rebuild(x, a, b, amp):
    # Build long aligned arrays once instead of cutting windows at each delay.
    def center(mark):
        t, d, _ = mark
        return x[:, t - d - 3000 : t - d + 3000] / np.sqrt(
            np.sum(x[1, t - 30 : t + 30] ** 2)
        )

    left = center(a)
    right = center(b)
    both = left + amp * right

    def ref(series, k):
        return series[2948 + k : 3052 + k]

    ra = ref(left[1], a[1])
    r = ref(both[1], a[1])
    fa = ref(both[2], a[2])
    fb = ref(both[2], b[2])
    q = left[0, 2960:3040]
    answers = [
        (both[0, 2960:3040], r),
        (q, r),
        (q + amp * left[0, 2952:3032], r),
        (q, ra),
    ]
    return np.array([independently(v, w, fa, fb) for v, w in answers]).T


def ceiling(groups):
    """Check all possible thresholds on positives by monotone bisection, exact weights."""
    candidates = np.unique(np.concatenate([v[:, 0] for v in groups]))

    def rate(k, cut):
        return sum(Fraction(int((g[:, k] >= cut).sum()), len(g)) for g in groups) / len(
            groups
        )

    lo = 0
    hi = len(candidates)
    while lo < hi:
        mid = (lo + hi) // 2
        if any(10 * rate(j, candidates[mid]) > 1 for j in (1, 2, 3)):
            lo = mid + 1
        else:
            hi = mid
    return 0.0 if lo == len(candidates) else float(rate(0, candidates[lo]))


def ideal():
    x = np.zeros((3, 30000))
    for t, d, j in [(5000, 0, 0), (20000, 12, 538)]:
        x[0, t - d] = x[1, t] = x[2, t - d + j] = 1
    yes, no, _, quiet = s["cases"](x, (5000, 0, 0), (20000, 12, 538), 0.25)
    inv = (no[0], 2 * quiet[1] - no[1], *no[2:])
    return [s["score"](*case)[1] for case in (quiet, no, yes, inv)]


def switch(old, new):
    return np.bincount(2 * old.astype(int) + new.astype(int), minlength=4).tolist()


def replace(r, t, offset, part):
    start = t - offset - 52
    cut = r[start : start + 104]
    if np.linalg.norm(cut) == 0:
        return None
    return cut * (np.linalg.norm(part) / np.linalg.norm(cut))


def diagnostic(x, orders, main):
    flags = main >= 0.55
    require(np.array_equal(main[:, [0, 2], 1], main[:, [0, 2], 3]), "raw/far drift")
    rows = []
    for i, (a, b) in enumerate(orders):
        c = orders[(i + 2) % len(orders)][1]
        _, drop, _, quiet = s["cases"](x, a, b, 0.25)
        q, r, fa, fb = drop
        ra = quiet[1]
        offset = b[1] - a[1]
        other = replace(x[1], c[0], offset, r - ra) if c not in (a, b) else None
        if other is None:
            continue
        changed = []
        for input_r in (ra + other, 2 * ra - r):
            v = s["score"](q, input_r, fa, fb)[1]
            require(
                abs(independently(q, input_r, fa, fb)[1] - v) < 1e-9, "switch score"
            )
            changed.append(int(v >= 0.55))
        rows.append([abs(offset) <= 12, flags[i, 1, 1], *changed])
    return np.asarray(rows, dtype=int).reshape(-1, 4)


def check(root):
    cfg = {g: (ratio, full) for g, _, _, ratio, full in s["inputs"](root)}
    checked = {}
    changes = {}
    panels = []

    def verify(group, x, marks, orders, scores):
        again = list(marks_from(x[1], x[2], *cfg[group]))
        require(marks == again and len(set(marks)) == len(marks), "marks")
        require(
            ordering(again) == orders and len({a for a, b in orders}) == len(orders),
            "orders",
        )
        alt = np.array(
            [[rebuild(x, a, b, k) for k in (0.25, 0.125, 0.5, 1)] for a, b in orders]
        )
        require(
            alt.shape == scores.shape and np.max(abs(alt - scores)) < 1e-9,
            "score drift",
        )
        require(np.array_equal(alt >= 0.55, scores >= 0.55), "decision drift")
        decision = alt[:, 0, 1] >= 0.55
        checked[group] = (
            len(marks),
            len(orders),
            scores.size,
            switch(decision[:, 3], decision[:, 1]),
            switch(decision[:, 1], decision[:, 0]),
        )
        changes[group] = diagnostic(x, orders, scores[:, 0])
        panels.append(scores)

    out = io.StringIO()
    with redirect_stdout(out):
        s["run"](root, verify)
    require(
        out.getvalue() == Path(__file__).with_name("scores.txt").read_text(),
        "report drift",
    )
    print("marks orders scores | quiet->dropout ; dropout->positive [00,01,10,11]")
    for group, items in checked.items():
        print(group, *items)
    print(
        "pooled",
        *(np.sum([v[i] for v in checked.values()], axis=0).tolist() for i in range(5)),
    )
    for k in range(4):
        for method in range(3):
            groups = [v[:, k, method] for v in panels]
            require(abs(ceiling(groups) - s["bound"](groups)) < 1e-12, "ceiling")
    print("all score differences <1e-9; decisions identical; all ceilings checked")
    print("ideal quiet/dropout/positive/reversed", *(f"{v:.6f}" for v in ideal()))
    print(
        "n, actual / substituted / sign-flipped reference alarms; full then <=12 and >12 ticks"
    )
    for label, code in [("all", None), ("inside", 1), ("outside", 0)]:
        group_rows = {
            g: rows if code is None else rows[rows[:, 0] == code]
            for g, rows in changes.items()
        }
        for g, rows in group_rows.items():
            print(label, g, len(rows), *rows[:, 1:].sum(0))
        for omit in [None, *group_rows]:
            parts = [
                z[:, 1:].mean(0) for g, z in group_rows.items() if len(z) and g != omit
            ]
            if parts:
                v = np.mean(parts, axis=0)
                print(
                    "omit",
                    omit,
                    "groups",
                    len(parts),
                    *(f"{w:.5f}" for w in v),
                    f"gap {v[0] - v[1]:+.5f}",
                )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
