"""Audit missing listings on another receiver. Estimated offsets never enter prediction."""

from decimal import Decimal
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import read, panel, complete, MAIN, S


def anchors(a, b):
    def usable(v):
        return len(v.gaps) == v.count - 1 and min(v.gaps) > 0

    pairs = [
        (u.start, v.start)
        for u in a.calls
        if usable(u)
        for v in b.calls
        if u.count == v.count
        and usable(v)
        and all(abs(x - y) < Decimal(".002") for x, y in zip(u.gaps, v.gaps))
    ]
    return np.array(pairs, dtype=np.int64).reshape(-1, 2)


def estimate(pairs):
    if len(pairs) < 5:
        return None
    lag = pairs[:, 0] - pairs[:, 1]
    count = (abs(np.subtract.outer(lag, lag)) < S // 2).sum(axis=1)
    if max(count) < 5:
        return None
    return np.median(lag[abs(lag - lag[np.argmax(count)]) < S // 2])


def observed(tag, stream, left, right):
    if tag == "078c" and right >= 16316 * S:
        return False
    if tag == "091a" and left <= 6462 * S and right >= 6402 * S:
        return False
    return complete(stream.span(left, right), stream.cut, left, right)


def audit(rows, k, a, l, b):
    data = anchors(a, b)
    seed = estimate(data)
    if seed is None:
        return []
    out = []
    for r in rows:
        if r["tag"] != k:
            continue
        t = r["t"]
        use = (abs(data[:, 0] - t) > 55 * S) & (abs(data[:, 1] + seed - t) > 55 * S)
        shift = estimate(data[use])
        if shift is None or abs(shift - seed) > S // 2:
            continue
        if not observed(k, a, t - 35 * S, t + 20 * S):
            continue
        if not observed(
            l, b, int(np.floor(t - 35 * S - shift)), int(np.ceil(t + 20 * S - shift))
        ):
            continue

        def hits(d, left, right):
            return [v for v in b.calls if t + left * S < v.start + d <= t + right * S]

        second = [bool(hits(shift + j * S, 1, 19)) for j in (-1, 0, 1)]
        gap = [bool(hits(shift + j * S, -4, -1)) for j in (-1, 0, 1)]
        strict = r["strict"] and b.inside_deep_bounds(t - 35 * S - shift, t + 20 * S - shift)
        out.append((r["line"][0], int(not r["any"]), *second, *gap, strict))
        if r["any"] or not second[1]:
            continue
        older = data[(data[:, 0] < t - 55 * S) & (data[:, 1] + seed < t - 55 * S)]
        past = estimate(older)
        current = hits(shift, 1, 19)
        recent = data[abs(data[:, 0] - data[:, 1] - shift) < S // 2, 0]
        n = len(set(recent[(recent >= t - 35 * S) & (recent <= t - 5 * S)]))
        print(
            "main",
            k,
            r["line"],
            "other",
            l,
            [v.line for v in current],
            "strict",
            strict,
            "recent anchors",
            n,
            "wearer labels",
            [v.role for v in current],
            "main below 2 m depth threshold at projected marks",
            [int(a.depth(round(v.start + shift)) < 2) for v in current],
            "other below threshold",
            [int(b.depth(v.start) < 2) for v in current],
        )
        if past is None:
            print("no earlier calibration")
            continue
        close = older[abs(older[:, 0] - older[:, 1] - past) < S // 2]
        print(
            "earlier-only distinct starts",
            len(set(close[:, 0])),
            len(set(close[:, 1])),
            "offset change in s",
            round((past - shift) / S, 4),
            "lines inside by 2 s",
            [v.line for v in hits(past, 2, 18)],
        )
    return out


def compare(streams, rows):
    joined = []
    for k in MAIN:
        for l in sorted(streams):
            if l == k or streams[k].day != streams[l].day:
                continue
            v = audit(rows, k, streams[k], l, streams[l])
            if v:
                print("aligned", k, l, len(v), "empty", sum(r[1] for r in v))
                joined.extend(v)
    strict = [v for v in joined if v[-1]]
    print(
        "strict aligned, empty, peer marks in empty",
        len({v[0] for v in strict}),
        len({v[0] for v in strict if v[1]}),
        len({v[0] for v in strict if v[1] and v[3]}),
    )
    print(
        "unique aligned, empty",
        len({v[0] for v in joined}),
        len({v[0] for v in joined if v[1]}),
    )
    print(
        "another mark when empty, clock shift -1 0 +1",
        [len({v[0] for v in joined if v[1] and v[i]}) for i in range(2, 5)],
    )
    print(
        "another mark during initial gap, -1 0 +1",
        [len({v[0] for v in joined if v[i]}) for i in range(5, 8)],
    )


if __name__ == "__main__":
    streams, bad = read(*map(Path, sys.argv[1:]))
    compare(streams, panel(streams, bad, MAIN))
