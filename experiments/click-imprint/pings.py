"""An external clock estimate with its failed controls. See pings-plan.md."""

import gzip
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intervals import coverage, intervals, maker, rivals


def schedule(path):
    # Read the primitive RLdata columns from the same hash-checked file.
    with gzip.open(path) as stream:
        data = stream.read(6600000)
    assert data[2666795:2666801] == b"RLdata"
    n = 18180

    def numbers(pos):
        assert struct.unpack_from(">I", data, pos - 4)[0] == n
        return np.frombuffer(data, ">f8", count=n, offset=pos)

    def strings(pos):
        assert struct.unpack_from(">II", data, pos) == (16, n)
        pos += 8
        out = []
        for _ in range(n):
            flag, size = struct.unpack_from(">Ii", data, pos)
            pos += 8
            assert flag & 255 == 9 and -1 <= size <= 160
            out.append(data[pos : pos + max(size, 0)])
            pos += max(size, 0)
        return out, pos

    stride = 8 + 8 * n
    utc = numbers(2666809 + stride + 8)
    wav, end = strings(2957781 + 3 * stride)
    signal, _ = strings(end)
    distance = numbers(4636757 + 7 * stride + 8)
    sides = []
    for tag in maker.TEST[:2]:
        ids = sorted(
            [i for i, w in enumerate(wav) if w.startswith(tag.encode())],
            key=utc.__getitem__,
        )
        keys = [(utc[i], signal[i]) for i in ids]
        assert len(set(keys)) == len(ids) == 363
        assert all(len({s for _, s in keys[i : i + 121]}) == 1 for i in (0, 121, 242))
        if not sides:
            common = keys
        assert keys == common
        sides.append(distance[ids] * 1000)
    t = np.array([u for u, _ in common]) - 1567067566.040627
    return [s.decode("ascii") for u, s in common], t, sides


def pair(t, distances, son):
    sides = []
    for tag, starts, offset, r in zip(
        maker.TEST[:2], son, [0, 4230], distances, strict=True
    ):
        near = abs(starts[None, :] + offset - (t + r / 1500)[:, None]) <= 7
        i, j = np.where(near & (near.sum(0) == 1) & (near.sum(1)[:, None] == 1))
        times = np.full(363, np.nan)
        times[i] = starts[j] + offset
        print(tag, "SON starts, unique matches", len(starts), len(i))
        sides.extend([times, r])
    return np.column_stack([t, *sides]).reshape(3, 121, 5)


def rank(rows, c=1500, after=0, shift=0, late=False, ignore=False):
    t, a, ra, b, rb = rows.T
    use = np.isfinite(a + b) & (t >= t[0] + after)
    ea = a - t - np.roll(ra, -shift) * (not ignore) / c
    eb = b - t - np.roll(rb, -shift) * (not ignore) / c
    return np.column_stack([t, ea - eb, (ea + eb) * (-1 if late else 1)])[use]


def chosen(x, pct=10):
    return np.sort(np.argsort(x[:, 2], kind="stable")[: (len(x) * pct + 99) // 100])


def center(x, pct=10):
    return np.median(x[chosen(x, pct), :2], axis=0)


def rotations(x):
    idx = (chosen(x)[None, :] + np.arange(len(x))[:, None]) % len(x)
    return np.median(x[idx, :2], axis=1)


def minimum_error(x, lo, hi):
    t, z = x[:, :2].T
    i, j = np.triu_indices(len(t), 1)
    q = np.clip((z[i] - z[j]) / (t[i] - t[j]), lo * 1e-6, hi * 1e-6)
    return np.ptp(z - t * np.r_[q, lo * 1e-6, hi * 1e-6][:, None], axis=1).min() / 2


def main(clicks, archive):
    full, _, son = intervals(archive)
    _, t, distances = schedule(archive)
    obs = pair(t, distances, son)
    score_clocks(maker.read(clicks), full, obs)


def score_clocks(table, full, obs):
    a, b = [table[k][0] for k in maker.TEST[:2]]
    chains = maker.bouts(a, b + 4230)
    groups = [np.column_stack((t, t + d - 4230)) for t, d in (g.T for g in chains)]
    edge = np.array([maker.maker(a, b + 4230, g) or "-" for g in chains])
    activity = dict(rivals((a, b), groups))["occupied"]
    rc = np.array([coverage(g, full, "first", 0, 0) for g in groups])
    t, lag = np.array([np.median(g, 0) for g in chains]).T

    def agrees(delay, ref):
        return (delay * np.select([ref == "a", ref == "b"], [1, -1], default=0)) > 0

    known = edge != "-"
    dispute = known & (activity != "-") & (activity != edge)
    print(
        "zero extra: edge / activity on named / RC on all",
        agrees(lag, edge).sum(),
        sum(known & agrees(lag, activity)),
        agrees(lag, rc).sum(),
    )

    def score(first, last, mid):
        at, a0 = first[..., 0], first[..., 1]
        bt, b0 = last[..., 0], last[..., 1]
        mt, z = mid[..., 0], mid[..., 1]
        q = (b0 - a0) / (bt - at)
        diff = z - (a0 + q * (mt - at))
        corrected = lag + a0[..., None] + q[..., None] * (t - at[..., None])
        return (
            agrees(corrected, edge).sum(-1),
            agrees(corrected, rc).sum(-1),
            diff,
            corrected,
        )

    print(
        "after speed percent ppm middle_error edge activity RC | inside named / agree / clear / clear disputes | clear total"
    )
    passes = []
    stable = known.copy()
    within = known.copy()
    for after in (0, 1200):
        for c in [1450, 1500, 1550]:
            sessions = [rank(x, c, after) for x in obs]
            for frac in [5, 10, 20, 50, 100] if c == 1500 else [5, 10, 20]:
                x, y, z = [center(s, frac) for s in sessions]
                ed, au, d, dt = score(x, z, y)
                q = (z[1] - x[1]) / (z[0] - x[0])
                w = (t - x[0]) / (z[0] - x[0])
                inside = known & (w >= 0) & (w <= 1)
                clear = known & (
                    abs(dt)
                    > (abs(1 - w) + abs(w)) * (2 * (0.1 + 100 / c) + 0.02 + 15 / 1400)
                )
                hit = agrees(dt, edge)
                rival = sum(known & agrees(dt, activity))
                n = sum(inside & clear & hit & dispute)
                print(
                    after,
                    c,
                    frac,
                    f"{q * 1e6:.3f} {d:.6f}",
                    ed,
                    rival,
                    au,
                    "|",
                    sum(inside),
                    sum(inside & hit),
                    sum(inside & clear),
                    n,
                    "|",
                    sum(clear),
                )
                if frac <= 20:
                    stable &= clear & hit
                    within &= inside
                    passes.append(
                        abs(d) <= 0.1
                        and ed > max(rival, agrees(lag, edge).sum())
                        and n >= 2
                    )
    print("early settings passing", sum(passes), len(passes))
    print(
        "always clear and agree, within, disputes within",
        sum(stable),
        sum(stable & within),
        np.flatnonzero(stable & within & dispute) + 1,
    )
    sessions = list(map(rank, obs))
    selected = [x[chosen(x)] for x in sessions]
    print("paired / selected", list(map(len, sessions)), list(map(len, selected)))
    print(
        "min error for ±50, nonpositive, 15..25 ppm",
        *[
            round(float(minimum_error(np.vstack(selected), u, v)), 6)
            for u, v in [(-50, 50), (-50, 0), (15, 25)]
        ],
    )
    first, mid, last = map(center, sessions)
    print("anchor corrections", *[round(float(x[1]), 6) for x in [first, mid, last]])
    for x, y, z in [(first, last, mid), (first, mid, last), (mid, last, first)]:
        ed, au, d, corr = score(x, y, z)
        print("anchors", round(x[0]), round(y[0]), ed, au, round(float(d), 6))
    corr = score(first, last, mid)[-1]
    w = (t - first[0]) / (last[0] - first[0])
    interior = (w >= 0) & (w <= 1)
    for mask in (interior, ~interior):
        bound = np.where(known & mask, abs(corr) / (abs(1 - w) + abs(w)), np.inf)
        print("margin stretch", round(float(bound.min()), 6), bound.argmin() + 1)
    for args in [{"shift": s} for s in (-30, -1, 1, 30)] + [
        {"late": True},
        {"ignore": True},
    ]:
        x, y, z = [center(rank(v, **args)) for v in obs]
        ed, au, d, _ = score(x, z, y)
        print("alternative", args, ed, au, round(float(d), 6))

    print("deletions k trials min_edge n45 min_RC n48 max_error n45_with_middle")
    for k in [1, 4]:
        results = []
        for j, x in enumerate(sessions):
            targets = np.arange(len(x)) if k == 1 else chosen(x)
            for start in range(len(targets) + 1 - k):
                pts = [first, mid, last]
                pts[j] = center(np.delete(x, targets[start : start + k], axis=0))
                out = score(pts[0], pts[2], pts[1])
                if out[0] < 45:
                    print(
                        "exception session, indices, lost edge",
                        j + 1,
                        targets[start : start + k] + 1,
                        np.flatnonzero(known & ~agrees(out[3], edge)) + 1,
                    )
                results.append(out[:3])
        ed, au, d = np.array(results).T
        print(
            "deletions",
            k,
            len(ed),
            min(ed),
            sum(ed == 45),
            min(au),
            sum(au == 48),
            max(abs(d)),
            sum((ed == 45) & (abs(d) <= 0.1)),
        )
    a, b, c = map(rotations, sessions)
    ed, au, d, _ = score(a[:, None, None, :], c[None, :, None, :], b[None, None, :, :])
    good = abs(d) <= 0.1
    print("rotations", ed.size, d.size, "middle", good.sum())
    for label, mask in zip(
        ("edge", "RC", "both"), [ed == 45, au == 48, (ed == 45) & (au == 48)]
    ):
        print(
            label,
            "pairs",
            mask.sum(),
            "triple",
            np.broadcast_to(mask, d.shape).sum(),
            "with middle",
            (mask & good).sum(),
        )


if __name__ == "__main__":
    main(*sys.argv[1:])
