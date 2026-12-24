"""Recount pressure votes by direct products, held choices by deletion, rates by weights."""

import csv
import sys
from collections import Counter
from fractions import Fraction
from math import sqrt
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo
import get


def local(y, at, n=25000):
    x = y[at : at + n]
    a = np.lib.stride_tricks.sliding_window_view(y[at + 60 : at + n + 250], n)
    assert a.shape == (191, n)
    v = np.einsum("ij,j->i", a, x) / np.sqrt(np.einsum("ij,ij->i", a, a) * (x @ x))
    assert np.isfinite(v).all()
    values = v.tolist()
    return 60 + values.index(min(values)), 60 + values.index(max(values))


def leave(v, j):
    h = 19.4
    depths = [h] + [h + 0.38 * sqrt(2 / 3)] * 3
    adjusted = [x * depths[j] / depths[k] for k, x in enumerate(v) if k != j]
    plain = list(v)
    del plain[j]
    return round(sorted(adjusted)[1]), sorted(plain)[1]


def independent(rows, j):
    if not rows:
        return None
    ns = Counter(x[0] for x in rows)
    weights = [Fraction(1, len(ns) * ns[x[0]]) for x in rows]
    assert sum(weights) == 1
    return tuple(
        float(sum(w * f(x[j]) for w, x in zip(weights, rows, strict=True)))
        for f in (lambda d: d < 11, lambda d: d)
    )


def bounds(hits, n, total):
    assert 0 <= hits <= n <= total and total
    return hits / total, (hits + total - n) / total


def find(x, y, base):
    # Circular products at these lags do not wrap: n+2500 samples supplied.
    n = len(x)
    a = y[base : base + n + 2500]
    assert len(a) == n + 2500
    dots = np.fft.irfft(np.fft.rfft(a) * np.fft.rfft(x, len(a)).conj(), len(a))[:2501]
    p = np.cumsum(np.r_[0.0, a * a])
    rho = dots / np.sqrt((p[n:] - p[:-n]) * (x @ x))
    assert np.isfinite(rho).all()
    v = abs(rho)
    assert not np.any((v[:-1] == v[1:]) & (v[1:] >= 0.15))
    maxima = (
        np.flatnonzero((v[1:-1] >= 0.15) & (v[1:-1] > v[:-2]) & (v[1:-1] > v[2:])) + 1
    )
    chosen = []
    for k in sorted(maxima, key=lambda j: -v[j]):
        if all(abs(k - j) >= 60 for j in chosen):
            chosen.append(int(k))
    chosen.sort()
    flip = int(rho[chosen[0]] * rho[chosen[1]] < 0) if len(chosen) > 1 else None
    return [k + base for k in chosen], flip


METHODS = ("spatial", "plain", "same_sign", "model", "negative", "drive")


def verify(root, rows):
    keys = [
        (i, t, k)
        for i in (0, 1, 4)
        for t in range(600000, 1000000, 25000)
        for k in ("Top", "A", "B", "C")
    ]
    assert len(rows) == len(keys) == len(set(keys))
    assert [(r["id"], r["start"], r["phone"]) for r in rows] == keys
    cursor = iter(rows)
    for i in (0, 1, 4):
        *pressure, speaker, position = get.files(root, i)
        y = list(map(echo.band, pressure))
        tx = echo.band(speaker)
        geo = np.fromfile(position, "<f8").reshape(3, -1)
        for t in range(600000, 1000000, 25000):
            r, h, z = geo[:, t // 100000]
            d = sqrt(r * r + (h - z) ** 2) * 100000 / 1450
            g = sqrt(r * r + (h + z) ** 2) * 100000 / 1450 - d
            lo, hi = zip(*(local(a, t + round(d)) for a in y), strict=True)
            drive = local(tx, t)[0]
            records = [next(cursor) for _ in y]
            first = []
            for j, (a, row) in enumerate(zip(y, records, strict=True)):
                expected = [*leave(lo, j), leave(hi, j)[0], round(g), lo[j], drive]
                assert (
                    expected == [row[m] for m in METHODS] and hi[j] == row["positive"]
                )
                base = t + (4000 if not i else round(d) - 1250)
                for shift in (0, 13700):
                    idx, sign = find(tx[t : t + 25000], a, base + shift)
                    p = idx[0] - t - shift if idx else None
                    gap = idx[1] - idx[0] if len(idx) > 1 else None
                    status = (
                        "missing"
                        if gap is None
                        else "first"
                        if abs(d - p) > 400
                        else "gap"
                        if abs(g - gap) > 30
                        else "ok"
                    )
                    if shift:
                        assert row["shift_peaks"] == len(idx) and row["sham"] == (
                            status == "ok"
                        )
                    else:
                        assert (p, gap, sign, status) == tuple(
                            row[m] for m in ("first", "gap", "flip", "status")
                        )
                        if status == "ok":
                            first.append(p)
            assert all(
                row["four"] == (len(first) == 4 and max(first) - min(first) <= 36)
                for row in records
            )
    print("all keys, votes, held forecasts, peaks and screens verified", len(rows))


def summarize(rows):
    print("hits/scored, weighted fraction, MAE ticks:", *METHODS)
    for i in (0, 1, 4):
        issued = [r for r in rows if r["id"] == i]
        clean = [r for r in issued if r["status"] == "ok"]
        for tag, subset in [
            ("all", clean),
            ("four", [r for r in clean if r["four"]]),
            ("opposite", [r for r in clean if r["flip"]]),
        ]:
            errs = [
                (r["start"], *(abs(r[m] - r["gap"]) for m in METHODS)) for r in subset
            ]
            out = []
            for j in range(1, len(METHODS) + 1):
                score = independent(errs, j)
                out.append(
                    f"{sum(e[j] <= 10 for e in errs)}/{len(errs)} "
                    + ("NA" if score is None else f"{score[0]:.6f} {score[1]:.6f}")
                )
            print(i, tag, len({e[0] for e in errs}), " | ".join(out))
            if tag == "all":
                h = sum(e[1] <= 10 for e in errs)
                print(
                    "spatial bounds {:.6f} {:.6f}".format(
                        *bounds(h, len(errs), len(issued))
                    ),
                    "changed hits",
                    sum((e[1] <= 10) != (e[2] <= 10) for e in errs),
                )


if __name__ == "__main__":
    with Path(sys.argv[2]).open() as stream:
        table = [
            {
                k: v if k in ("status", "phone") else int(v) if v else None
                for k, v in r.items()
            }
            for r in csv.DictReader(stream)
        ]
    verify(Path(sys.argv[1]), table)
    summarize(table)
