"""Secondary question: matched minute positions with depth margins fixed."""

import sys
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair as p


def law(n, k, m):
    return np.array(
        [comb(k, r) * comb(n - k, m - r) / comb(n, m) for r in range(min(k, m) + 1)]
    )


def labels(z, v, phase):
    band = (z // 100).astype(int)
    return band * 3 + (v > 10).astype(int) - (v < -10).astype(int) if phase else band


def data(track, i, n):
    z = track.z[i : i + n + 1]
    return (z[1:] + z[:-1]) / 2, np.diff(z), track.m[i : i + n].astype(bool)


def stats(pmf, hits, expected):
    assert (
        abs(pmf.sum() - 1) < 1e-10 and abs(np.arange(len(pmf)) @ pmf - expected) < 1e-9
    )
    lo, hi = np.searchsorted(pmf.cumsum(), [0.025, 0.975])
    return f"{hits} {expected:.5f} {lo} {hi} {pmf[hits:].sum():.6f}"


def compare(runs, swap, phase):
    total = free = 0
    counts = np.zeros(2, dtype=int)
    expected = np.zeros(2)
    pmfs = [np.ones(1), np.ones(1)]
    diff = []
    for row in runs:
        z, v, m = row[swap]
        d, _, fixed = row[1 - swap]
        keys = labels(z, v, phase)
        total += len(m)
        near = abs(z - d) <= 100
        targets = [fixed, fixed & near]
        actual = np.array([sum(t & m) for t in targets])
        counts += actual
        ev = np.zeros(2)
        for k in np.unique(keys):
            loc = keys == k
            n = int(loc.sum())
            h = int(m[loc].sum())
            if 0 < h < n:
                free += n
            for i, t in enumerate(targets):
                good = int(t[loc].sum())
                pmfs[i] = np.convolve(pmfs[i], law(n, good, h))
                ev[i] += good * h / n
        if not phase:
            direct = [
                sum(np.mean(m[(z // 100) == (u // 100)]) for u in z[t]) for t in targets
            ]
            np.testing.assert_allclose(ev, direct, atol=1e-10)
        expected += ev
        diff.append((actual[1] - ev[1]) / len(m))
    print(
        "ab"[swap],
        "band+phase" if phase else "band",
        free,
        total,
        *(stats(*x) for x in zip(pmfs, counts, expected, strict=True)),
        f"{np.mean(diff):+.7f}",
    )
    return free >= 0.25 * total, pmfs[1][counts[1] :].sum() <= 0.05


def main(path):
    a, base = p.read(path)
    out = []
    for shift in (0, -20, 20):
        b = base._replace(t=base.t + shift * 10)
        keep = p.eligible(a, b, p.spans(a, b))
        runs = [(data(a, i, n), data(b, j, n)) for i, j, n in keep]
        print("shift", shift, "runs", len(runs))
        if not shift:
            print(
                "run marked counts and median depths a,b; close both; all-combination hits and denominator"
            )
            for no, ((z, _, m), (d, _, f)) in enumerate(runs, 1):
                gap = abs(z[m, None] - d[f])
                print(
                    no,
                    m.sum(),
                    f"{np.median(z[m]):.1f}",
                    f.sum(),
                    f"{np.median(d[f]):.1f}",
                    sum(m & f & (abs(z - d) <= 100)),
                    sum(m & f),
                    (gap <= 100).sum(),
                    gap.size,
                )
        print(
            "shuffled cells free n; both and close [actual expected lo hi upper-tail]; run-weighted close surplus/minute"
        )
        for phase in [False, True]:
            for swap in [0, 1]:
                out.append(compare(runs, swap, phase))
        if not shift:
            before = [
                r
                for r, (i, j, n) in zip(runs, keep, strict=True)
                if max(a.t[i + n], b.t[j + n]) <= p.CEE
            ]
            print("pre-exposure runs", len(before))
            for phase in [False, True]:
                for swap in [0, 1]:
                    compare(before, swap, phase)
    print(
        "timing:",
        "insufficient support"
        if not all(x for x, y in out)
        else "robust"
        if all(y for x, y in out)
        else "not robust",
    )


if __name__ == "__main__":
    main(sys.argv[1])
