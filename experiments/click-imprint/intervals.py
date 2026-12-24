"""Replay the RC comparison in intervals-plan.md using only primitive XDR vectors."""

import gzip
import struct
import sys
from hashlib import file_digest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import maker

OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"


def audit_columns(path):
    with open(path, "rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != OSF:
            raise ValueError("Need OSF g698z experiment_clean.RData v1")
    base = 527381899
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", data) == (0x313, 17)

    def strings(pos, count):
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos += 8
            yield data[pos : pos + size] if size >= 0 else b""
            pos += max(size, 0)

    n = 53567

    def vector(start, dtype):
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    names = list(strings(534988661 - base + 8, 17))
    assert names[:5] == [b"ind", b"sfromtot", b"GMTtime", b"duration", b"label"]
    assert names[8] == b"label_orig"
    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = list(strings(levels + 8, 44))
    assert tags[:4] == [b"sw05_196a", b"sw05_199a", b"sw05_199b", b"sw05_199c"]
    assert tags[28:30] == [b"sw19_241a", b"sw19_241b"]
    ids = vector(527381907, ">i4")
    t, utc, dur = [vector(start, ">f8") for start in (527596981, 528025525, 528454145)]
    labels = np.array(list(strings(528882689 - base + 8, n)))
    raw = np.array(list(strings(531172005 - base + 8, n)))
    return ids, t, utc, dur, labels, raw


def intervals(path):
    ids, t, utc, dur, labels, raw = audit_columns(path)
    rc = labels == b"RC"
    full, narrow = [], []
    for num, origin in enumerate([1567067566.040627, 1567071796.0406263], 29):
        tag = ids == num
        offset = (utc - t)[tag]
        ref = np.median(offset)
        assert abs(ref - origin) <= 1 and max(abs(offset - ref)) <= 1
        assert np.array_equal(rc[tag], np.isin(raw[tag], [b"soc", b"cs", b"sc"]))
        valid = tag & rc & np.isfinite(dur) & (dur > 0)
        pairs = np.column_stack((t, t + dur))
        full.append(pairs[valid])
        narrow.append(pairs[valid & (raw == b"soc")])
        print(
            "code rows RC positive soc",
            num,
            tag.sum(),
            rc[tag].sum(),
            valid.sum(),
            len(narrow[-1]),
        )
    son = [t[(ids == k) & (labels == b"SON")] for k in (29, 30)]
    return full, narrow, son


def side(x, y):
    return np.select([x > y, x < y], ["a", "b"], default="-")


def exterior(t, x):
    i, j = [np.argmin(abs(t - u)) for u in x[[0, -1]]]
    assert max(abs(t[[i, j]] - x[[0, -1]])) < 1e-8 and i >= 1 and j + 1 < len(t)
    d = np.r_[t[i] - t[:i], t[j + 1 :] - t[j]]
    return (
        [t[i] - t[i - 1], t[j + 1] - t[j]],
        [np.median(np.diff(t[i : i + 4])), np.median(np.diff(t[j - 3 : j + 1]))],
        sum(d <= 3),
        len(np.unique(np.ceil(d[:i][d[:i] <= 30])))
        + len(np.unique(np.ceil(d[i:][d[i:] <= 30]))),
    )


def rivals(tags, groups):
    gaps, pace, count, bins = [
        np.array(v).reshape(len(groups), 2, -1)
        for v in zip(*(exterior(t, x) for g in groups for t, x in zip(tags, g.T)))
    ]
    yield "occupied", side(*bins[:, :, 0].T)
    yield "minimum", side(*(-gaps.min(2)).T)
    yield "maximum", side(*(-gaps.max(2)).T)
    yield "product", side(*(-gaps.prod(2)).T)
    yield "count", side(*count[:, :, 0].T)
    typical = [np.median(np.delete(pace, i, axis=0), axis=0) for i in range(len(gaps))]
    d = abs(np.log(gaps / typical))
    votes = np.any((d < 0.1) & (d[:, ::-1] > 0.2), axis=2)
    yield "generic", side(*votes.T)


def coverage(g, rc, part, pad, shift):
    states = []
    for t, rows in zip(g.T, rc):
        start, end = rows.T
        lo = (t[-1] if part == "last" else t[0]) + shift - pad
        hi = (t[0] if part == "first" else t[-1]) + shift + pad
        if np.any((start <= lo) & (hi < end)):
            states.append("Y")
        elif np.any((start <= hi) & (lo < end)):
            states.append("?")
        else:
            states.append("N")
    return {"YN": "a", "NY": "b", "YY": "=", "NN": "-"}.get("".join(states), "?")


def boundaries(tags, rc):
    print("tag end shift n within .01 .10 .50 seconds median")
    for name, t, rows in zip("ab", tags, rc):
        for label, col in zip(("start", "end"), rows.T):
            x = col[(col >= t[0] + 10) & (col <= t[-1] - 10)]
            for shift in (-10, 0, 10):
                v = x + shift
                j = np.searchsorted(t, v).clip(1, len(t) - 1)
                d = np.minimum(abs(t[j] - v), abs(t[j - 1] - v))
                print(
                    name,
                    label,
                    shift,
                    len(d),
                    *(sum(d <= e) for e in (0.01, 0.10, 0.50)),
                    f"{np.median(d):.6f}",
                )


def main(clicks, archive):
    full, narrow, _ = intervals(archive)
    table = maker.read(clicks)
    a, b = [table[k][0] for k in maker.TEST[:2]]
    offset = maker.TEST[2]
    chains = maker.bouts(a, b + offset)
    groups = [
        np.column_stack((t, t + d - offset)) for t, d in (chain.T for chain in chains)
    ]
    edge = np.array([maker.maker(a, b + offset, g) or "-" for g in chains])
    others = dict(rivals((a, b), groups))
    known = edge != "-"
    disputes = known & (others["occupied"] != "-") & (edge != others["occupied"])
    print(
        "trains pairs named disputes",
        len(groups),
        sum(map(len, groups)),
        sum(known),
        np.flatnonzero(disputes) + 1,
    )
    starts = np.array([g[0, 0] for g in groups])
    centers = np.array([np.median(g[:, 0]) for g in groups])[known]
    blocks = np.cumsum(np.diff(starts, prepend=starts[0]) > 600)
    original = np.full(len(groups), -1)
    original[known] = np.cumsum(np.diff(centers, prepend=centers[0]) > 600)

    def count(mask):
        return (len(set(blocks[mask])), len(set(original[mask])))

    print("blocks", 1 + max(blocks), 1 + max(original))
    print(
        "block IDs, first/median, for each dispute",
        *(f"{x + 1}/{y + 1}" for x, y in zip(blocks[disputes], original[disputes])),
    )
    print("edge", "".join(edge))
    print("occupied", "".join(others["occupied"]))

    def ref(rc, part="first", pad=0, shift=0):
        return np.array([coverage(g, rc, part, pad, shift) for g in groups])

    for name, rc in [("RC", full), ("soc", narrow)]:
        print(
            name,
            "part pad shift | all a b both neither partial | named matches eligible | disputes wins losses winning blocks (two definitions)",
        )
        for part, pad, shift in [("first", 0, s) for s in (0, -120, -30, 30, 120)] + [
            ("last", 0, 0),
            ("first", 3, 0),
            ("first", 10, 0),
            ("whole", 0, 0),
            ("whole", 3, 0),
            ("whole", 10, 0),
        ]:
            c = ref(rc, part, pad, shift)
            use = known & np.isin(c, ["a", "b"])
            hit = c == edge
            print(
                part,
                pad,
                shift,
                "|",
                *(sum(c == k) for k in "ab=-?"),
                "|",
                sum(use & hit),
                sum(use),
                "|",
                sum(disputes & hit),
                sum(disputes & use & ~hit),
                *count(disputes & hit),
            )
            if not shift and name == "RC":
                print("     ", "".join(c))
    first, last, clear = ref(full), ref(full, "last"), ref(full, pad=3)
    eligible = known & np.isin(first, ["a", "b"])
    print(
        "reference A/B named, then disputes",
        *(sum(m & eligible & (first == x)) for m in (known, disputes) for x in "ab"),
    )
    print("first-mark net wins omitting one block, min max")
    for which in (blocks, original):
        net = [
            sum(disputes & (which != i) & (first == edge))
            - sum(disputes & (which != i) & (first == others["occupied"]))
            for i in set(which[disputes])
        ]
        print(min(net), max(net))
    print(
        "rule | matches attempts (named, unnamed) | errors resolved by edge on last, clear, blocks | errors on named"
    )
    for name, pred in others.items():
        use = (pred != "-") & np.isin(first, ["a", "b"])
        miss = known & use & (pred != first)
        keep = miss & (clear == edge)
        print(
            name,
            "|",
            *(
                v
                for mask in [known, ~known]
                for v in [sum(use & mask & (first == pred)), sum(use & mask)]
            ),
            "|",
            sum(miss & (last == edge)),
            sum(keep),
            *count(keep),
            "|",
            np.flatnonzero(miss) + 1,
        )
    boundaries((a, b), full)


if __name__ == "__main__":
    main(*sys.argv[1:])
