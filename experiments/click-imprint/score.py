"""T-2648. Predict the other tag's next sample. See plan.md for the two tests."""

import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import click_motion as source  # noqa: E402

NS = 1_000_000_000
STEP = NS // 10
SHIFTS = (0, -17, 17, -0.25, 0.25)


def ns(t):
    return np.rint(t * NS).astype(np.int64)


def unit(x):
    scale = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.where(scale > 0, scale, 1)


def completions(a, b):
    """Match ends, including short runs below the retrospective chain minimum."""
    if min(len(a), len(b)) < 5:
        return np.array([], dtype=np.int64)
    lo, hi = (np.searchsorted(b[:-4], a[:-4] + s) for s in (-3, 3))
    size = hi - lo
    i = np.repeat(np.arange(len(lo)), size)
    j = np.arange(len(i)) + np.repeat(lo + size - size.cumsum(), size)
    ga, gb = np.diff(a), np.diff(b)
    ok = np.ones(len(i), dtype=bool)
    for k in range(4):
        ok &= (ga[i + k] > 0.2) & (np.abs(ga[i + k] - gb[j + k]) < 0.002)
    return np.sort(ns(np.maximum(a[i[ok] + 4], b[j[ok] + 4])))


def history(marks, t):
    n = np.searchsorted(ns(marks), t)
    regular = np.r_[False, (np.diff(marks) >= 0.25) & (np.diff(marks) <= 1.5)]
    return (
        (n >= 5)
        & (t - ns(marks)[n - 1] <= NS)
        & np.logical_and.reduce([regular[n - k] for k in range(1, 5)])
    )


def veto(matches, t):
    return np.searchsorted(matches, t) > np.searchsorted(matches, t - 60 * NS)


def counts(marks, t, edges):
    indices = np.searchsorted(ns(marks), t[:, None] - edges)
    return indices[:, :-1] - indices[:, 1:]


def bins(marks, t):
    return counts(marks, t, np.arange(11) * STEP)


def verify_cutoff(streams, speaker, when):
    t = np.array([when], dtype=np.int64)

    def extract(rows):
        return np.r_[
            history(rows[speaker], t),
            veto(completions(*rows), t),
            *(
                np.r_[bins(x, t)[0], counts(x, t, np.array([0, 2, 10]) * NS)[0]]
                for x in rows
            ),
        ]

    past = [x[ns(x) < when] for x in streams]
    at = [np.r_[x, when / NS] for x in past]
    assert np.array_equal(extract(streams), extract(past))
    assert np.array_equal(extract(at), extract(past))


def loss(x, y, train):
    xt, yt = x[train], y[train]
    avg, center, std = xt.mean(0), yt.mean(0), xt.std(0)
    z = (x - avg) / np.where(std > 0, std, 1)
    fit = z[train]
    beta = np.linalg.solve(
        fit.T @ fit + 0.001 * len(xt) * np.eye(x.shape[1]), fit.T @ (yt - center)
    )
    return ((y[~train] - center - z[~train] @ beta) ** 2).sum(1)


def gain(base, extra):
    return 100 * (1 - extra.sum() / base.sum())


def forecast(t, index, split, a, b, sensors):
    train = t < split
    if min(train.sum(), (~train).sum()) < 1000:
        print("  insufficient calibration/test", train.sum(), (~train).sum())
        return np.full(7, np.nan)
    coarse = [counts(x, t, np.array([0, 2, 10]) * NS) for x in (a, b)]

    # d[0] is the second difference ending at sample 2.
    def models(raw):
        d = unit(raw)
        past = d[index[:, None] - np.arange(2, 12)].reshape(len(t), 30)
        y = d[index - 1]
        assert np.isfinite(past).all() and np.isfinite(y).all()
        reduced = np.column_stack([past, *coarse])
        base = np.column_stack([reduced, bins(b, t)])

        def extra(delay):
            return loss(np.column_stack([base, bins(a, t - delay)]), y, train)

        return loss(base, y, train), extra, lambda: loss(reduced, y, train)

    base, extra, reduced = models(sensors[0])
    full = extra(0)
    wins, ties = (int(np.sum(full < base)), int(np.sum(full == base)))
    print(
        "  calibration/test",
        train.sum(),
        len(base),
        "SSE base/full",
        f"{base.sum():.6f}",
        f"{full.sum():.6f}",
        "wins/losses/ties",
        wins,
        len(base) - wins - ties,
        ties,
    )
    own = gain(reduced(), base)
    delays = [gain(base, extra(delay)) for delay in (17 * NS, NS // 4, STEP, -STEP)]
    mag, add, _ = models(sensors[1])
    return np.array([gain(base, full), own, *delays, gain(mag, add(0))])


def direction(tags, streams, sensors, offsets, mid, limits, matches, receiver):
    b = streams[receiver]
    a = streams[1 - receiver]
    name = tags[receiver]
    index = np.arange(len(sensors[0]) + 2)
    t = index * STEP + ns(offsets[receiver])
    if name == "sw15_091a":
        t += (index > 64320) * 11_230_000_000
    wear = (t >= ns(limits[0] + 48)) & (t <= ns(limits[1] - 48))
    if tags[0] == "sw15_091a":
        wear &= (t < ns(6432.0 - 18)) | (t > ns(6443.23 + 18))
    split = ns(mid)
    sides = wear & (np.abs(t - split) > 60 * NS)
    active = sides & history(a, t)
    use = active & ~veto(matches, t)
    print(
        name,
        "grid/wear/sides/regular/clean",
        len(t),
        wear.sum(),
        sides.sum(),
        active.sum(),
        use.sum(),
    )
    verify_cutoff(streams, 1 - receiver, t[use & (t > split)][0])
    values = forecast(t[use], index[use], split, a, b, sensors)
    all_rows = values[0]
    if np.any(active != use):
        print("  without veto")
        all_rows = forecast(t[active], index[active], split, a, b, sensors)[0]
    return np.r_[values, all_rows]


def native(tag, t):
    if tag == "sw15_091a":
        if t[0] > 6443.23 + 18:
            return t - 11.23
        if t[-1] >= 6432 - 18:
            return None
    return t


def vector(d, t, rate=10):
    at = rate * (t[None, :] + np.array(SHIFTS)[:, None])
    i = np.floor(at).astype(int)
    # d[i-1] is centered on i.
    ix = i[:, :, None] + np.arange(-3, 2)
    f = (at - i)[:, :, None, None]
    x = d[ix] * (1 - f) + d[ix + 1] * f
    assert ix.min() >= 0 and ix.max() + 1 < len(d) and np.isfinite(x).all()
    return unit(x.reshape(len(SHIFTS), len(t), -1)).mean(1)


def template(v):
    x = v[:, 0] - v[:, 1:3].mean(1)
    cov = np.cov(x.T, bias=True)
    size = x.shape[1]
    cov += np.eye(size) * (0.1 * cov.trace() / size)
    w = np.linalg.solve(cov, x.mean(0))
    assert w @ cov @ w > 0
    return w / np.sqrt(w @ cov @ w)


def reversed_gaps(t):
    decoy = t.copy()
    decoy[1:-1] = t[0] + t[-1] - t[-2:0:-1]
    return decoy


def votes(v, w, mirrored):
    # rows × tag × sensor × shift × coordinate
    own = np.einsum("ntskc,tsc->ntsk", v, w)

    def swapped(sign):
        return np.einsum("ntc,tc->nt", v[:, :, 0, 0] * sign, w[::-1, 0])

    flip = np.tile([-1, 1, 1], 5) if mirrored else 1
    scores = np.dstack([own[:, :, 0], own[:, :, 1, 0], swapped(1), swapped(flip)])
    return 0.5 + 0.5 * np.sign(scores[:, 0] - scores[:, 1])


def listing(tags, streams, sensors, offset, mid, records):
    edge = source.edge
    chains = edge.bouts(*streams)
    spans = [(c[0, 0] - 60, c[-1, 0] + 60) for c in chains]

    def features(times):
        v = []
        for tag, t, ds in zip(tags, times, sensors, strict=True):
            t = native(tag, t)
            if t is None:
                return "skip"
            on, off, _ = records[tag]
            if t[0] < on + 48 or t[-1] > off - 48:
                return "wear"
            v.append([vector(d, t) for d in ds])
        return np.array(v)

    blocks = [[], []]
    for j, clicks in enumerate(streams):
        g = np.diff(clicks)
        lost = dict(remainder=0, near=0, wear=0, skip=0, buffer=0)
        for run in np.split(clicks, np.flatnonzero((g < 0.25) | (g > 1.5)) + 1):
            n, r = divmod(len(run), 48)
            lost["remainder"] += r
            for t in run[: 48 * n].reshape(n, 48):
                if any(t[0] <= hi and t[-1] >= lo for lo, hi in spans):
                    lost["near"] += 1
                    continue
                v = features((t, t - offset))
                if isinstance(v, str):
                    lost[v] += 1
                elif t[-1] < mid - 60:
                    blocks[0].append((j, v, t))
                elif t[0] > mid + 60:
                    blocks[1].append((j, v, t))
                else:
                    lost["buffer"] += 1
        print(tags[j], "marks", len(clicks), lost)

    weights, hits, order = [], [[], []], [[], []]
    sizes = np.array(
        [np.bincount([j for j, _, _ in side], minlength=2) for side in blocks]
    )
    print("  early/late by list", sizes)
    mirrored = tags[1] == "sw14_119b"
    for side, size in zip(blocks, sizes, strict=True):
        if size.min() < 20:
            weights.append(None)
            continue
        vv = np.stack([v for _, v, _ in side])
        tag = np.array([j for j, _, _ in side])
        weights.append(
            np.array(
                [[template(vv[tag == k, k, s]) for s in range(2)] for k in range(2)]
            )
        )
    for side, w in zip(blocks, weights[::-1], strict=True):
        if w is None:
            print("  no opposite calibration for", len(side), "blocks")
            continue
        result = votes(np.stack([v for _, v, _ in side]), w, mirrored)
        for (j, v, t), x in zip(side, result, strict=True):
            hits[j].append(x if j == 0 else 1 - x)
            decoy = reversed_gaps(t)
            fake = features((decoy, decoy - offset))
            margin = np.einsum("tkc,tc->tk", (v - fake)[:, 0, :3], w[:, 0])
            order[j].append(0.5 + 0.5 * np.sign(margin[[j, 1 - j]].ravel()))
    rates = []
    for tag, rows, comparisons in zip(tags, hits, order, strict=True):
        print(tag, "hits of", len(rows), np.sum(rows, 0))
        if rows:
            print(
                "  order on listing, other (each real, -17, +17)",
                np.sum(comparisons, 0),
            )
            rates.append(np.r_[np.mean(rows, 0), np.mean(comparisons, 0)])
    for k, c in enumerate(chains, 1):
        name = edge.maker(*streams, c)
        v = features((c[:, 0], c.sum(1) - offset))
        if isinstance(v, str):
            print("lost chain", k, v)
            continue
        w = weights[int((c[0, 0] + c[-1, 0]) / 2 < mid)]
        if w is None:
            print("lost chain", k, "no calibration")
            continue
        row = votes(v[None], w, mirrored)[0]
        print(
            "chain",
            k,
            len(c),
            name,
            "votes",
            *("1" if x == 1 else "2" if x == 0 else "=" for x in row[:-1]),
        )
    if sizes.min() < 20:
        print("  insufficient two-way calibration")
        return np.full(14, np.nan)
    return np.mean(rates, 0)


def summarize(title, rates):
    print(title)
    rates = np.array(rates)
    print("dates", rates)
    if not np.isfinite(rates).all():
        print("Five-date requirement unmet. Descriptive complete dates only.")
        assert np.isnan(rates[-1]).all() and np.isfinite(rates[:-1]).all()
        rates = rates[:-1]
    print("equal date", rates.mean(0))
    print("without each", (rates.sum(0) - rates) / (len(rates) - 1))
    print(
        "090+091 together",
        np.mean([rates[0], rates[1], rates[2:4].mean(0), *rates[4:]], 0),
    )


def main(path, folder):
    with Path(path).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != source.edge.SHA256:
            raise ValueError("clall.txt checksum mismatch")
    if not __debug__:
        raise RuntimeError("Enable assertions for the S06 pins")
    records = source.sensors(folder)
    marks = source.next_click.read(path, records)
    forecasts, lists = [], []
    for first, second, offset in source.PAIRS:
        tags = (first, second)
        streams = marks[first], marks[second] + offset
        matches = completions(*streams)
        sensors = []
        for tag in tags:
            m = loadmat(Path(folder) / f"{tag}prh10.mat", variable_names=["M"])["M"]
            assert m.shape == (len(records[tag][2]) + 2, 3)
            sensors.append((records[tag][2], np.diff(m.astype(float), 2, axis=0)))
        on, off, _ = records[first]
        start, end, _ = records[second]
        limits = (
            max(on, start + offset),
            min(off + (11.23 if first == "sw15_091a" else 0), end + offset),
        )
        mid = sum(limits) / 2
        print(first, "matched fives", len(matches))
        rows = [
            direction(tags, streams, sensors[j], (0.0, offset), mid, limits, matches, j)
            for j in range(2)
        ]
        print("by B", np.array(rows))
        forecasts.append(np.mean(rows, 0))
        lists.append(listing(tags, streams, sensors, offset, mid, records))
    summarize(
        "gain %: A, own, delay17, delay.25, delay.1, advance.1, M, no veto", forecasts
    )
    summarize(
        "accuracy: real, -17, +17, -.25, +.25, M, swap, swap 119b reversed",
        [x[:8] for x in lists],
    )
    summarize("order: listing, other (each real, -17, +17)", [x[8:] for x in lists])


if __name__ == "__main__":
    np.set_printoptions(precision=8, linewidth=140, suppress=True)
    main(*sys.argv[1:])
