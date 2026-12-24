"""Nominate on three channels, then exchange intact packets on the other three."""

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wave-twin"))
import twin as t
import verify as v


def pair(events, p, check=False):
    out = []
    if check:
        left = list(range(len(events)))
        while left:
            i = left.pop(0)
            x, _, z = events[i]
            for j in left:
                a, _, b = events[j]
                if (
                    10000 <= a - x <= 300000
                    and abs(z - x - b + a) <= 20
                    and all(
                        0 < min(u, w) and max(u, w) <= min(u, w) * 10**0.1
                        for u, w in zip(p[i], p[j], strict=True)
                    )
                ):
                    out.append((i, j))
                    left.remove(j)
                    break
        return out
    taken = set()
    for i, (x, _, z) in enumerate(events):
        if i in taken or min(p[i]) <= 0:
            continue
        for j in range(i + 1, len(events)):
            a, _, b = events[j]
            if a - x > 300000:
                break
            if (
                j in taken
                or a - x < 10000
                or abs((b - a) - (z - x)) > 20
                or min(p[j]) <= 0
            ):
                continue
            if max(abs(10 * np.log10(p[j] / p[i]))) <= 1:
                out.append((i, j))
                taken.add(j)
                break
    return out


def spares(channels):
    q, r, f = channels
    if (
        len(set(channels)) != 3
        or not set(channels) <= set(range(6))
        or q // 3 != r // 3
        or f // 3 == q // 3
    ):
        raise ValueError("channel layout")
    return tuple(
        i
        for end in (q // 3, f // 3)
        for i in range(6)
        if i // 3 == end and i not in channels
    )


def cuts(x, times, check=False):
    if check:
        peak = np.array(
            [max(range(t - 160, t + 161), key=lambda i: abs(x[i])) for t in times]
        )
        return np.stack([x[t - 50 : t + 50] for t in peak]), peak
    peak = times - 160 + abs(x[times[:, None] + np.arange(-160, 161)]).argmax(axis=1)
    return x[peak[:, None] + np.arange(-50, 50)], peak


ROT = np.exp((2j * np.pi / 100) * np.outer(np.arange(3, 20), np.arange(100)))


def bins(x, check=False):
    a = x - x.mean(axis=1, keepdims=True)
    z = a @ v.DFT.T if check else np.fft.rfft(a * np.hanning(100), axis=1)[:, 3:20]
    norm = np.linalg.norm(z, axis=1, keepdims=True)
    return z / np.where(norm > 0, norm, 1)


def compare(x, y, check=False):
    def peak(b):
        if check:
            return abs((b @ ROT).real).max(axis=1)
        z = np.zeros((len(b), 51), complex)
        z[:, 3:20] = b
        return abs(np.fft.irfft(z, axis=1) * 50).max(axis=1)

    power = (abs(x) * abs(y)).sum(axis=1)
    return np.column_stack((peak(x.conj() * y), power, peak(x.conj() * y.conj())))


def grid(u, v, w, check=False):
    if check:
        out = np.zeros((len(u) // 2, 3, 2, 2))
        for side in (v, w):
            for i in range(2):
                for j in range(2):
                    out[:, :, i, j] += compare(u[i::2], side[j::2], True) / 2
        return out
    idx = np.arange(len(u)).reshape(-1, 2)
    x = np.repeat(u, 2, axis=0)
    cols = np.tile(idx, (1, 2)).ravel()
    values = (compare(x, v[cols]) + compare(x, w[cols])) / 2
    return values.reshape(-1, 2, 2, 3).transpose(0, 3, 1, 2)


def edge(data, check=False):
    files = Counter(g for g, _ in data if len(data[g, _]))
    masses = Counter()
    for (group, rank), x in data.items():
        if not len(x):
            continue
        weight = F(1, 2 * len(files) * files[group] * len(x))
        if check:
            for m in x:
                masses[int(m[1, 0])] += weight
                masses[int(m[0, 1])] += weight
        else:
            for z, n in Counter(x[:, [0, 1], [1, 0]].ravel()).items():
                masses[int(z)] += int(n) * weight
    if sum(masses.values()) != 1:
        raise ValueError("no valid weights")
    use = F(0)
    for z in sorted(masses, reverse=not check):
        use += masses[z]
        if use >= F(9, 10) if check else use > F(1, 10):
            return z
    raise ArithmeticError("no cap")


def stats(x, cut, check=False):
    if check:
        rows = []
        for (a, b), (c, d) in x.tolist():
            rows.append(
                (
                    (int(a - b > c - d) + int(a - b >= c - d)) / 2,
                    ((a > cut) + (d > cut)) / 2,
                    ((b > cut) + (c > cut)) / 2,
                    int(min(a, d) > cut >= max(b, c)),
                )
            )
        return np.mean(rows, axis=0)
    pos = x[:, [0, 1], [0, 1]]
    neg = x[:, [0, 1], [1, 0]]
    diff = pos.sum(axis=1) - neg.sum(axis=1)
    return np.array(
        [
            0.5 + 0.5 * np.sign(diff).mean(),
            (pos > cut).mean(),
            (neg > cut).mean(),
            ((pos.min(axis=1) > cut) & (neg.max(axis=1) <= cut)).mean(),
        ]
    )


def average(data, cut, check=False):
    by = defaultdict(list)
    for (g, _), x in data.items():
        if len(x):
            by[g].append(stats(x, cut, check))
    if not by:
        raise ValueError("no rows")
    if check:
        return sum(y / (len(by) * len(part)) for part in by.values() for y in part)
    return np.mean([np.mean(rows, axis=0) for rows in by.values()], axis=0)


def training():
    for rank, date, channels, ratio, span, digest, name in t.sources((4, 5, 6, 7)):
        yield (date, rank), channels, ratio, span, digest, name


def nominate(s, ratio, span, check):
    marks = list(map(t.peaks, s))
    events, flow = t.links(*marks, ratio, span)

    def select(points, alt):
        levels = np.empty((len(points), 2))
        for col, k in enumerate([0, 2]):
            waves = [s[k, tick[k] - 50 : tick[k] + 50] for tick in points]
            if waves:
                levels[:, col] = (
                    v.features(waves)[1] if alt else [t.powers(x).sum() for x in waves]
                )
        return np.asarray(
            [points[i] for p in pair(points, levels, alt) for i in p], int
        ).reshape(-1, 3)

    ticks = select(events, False)
    if check:
        alt = list(map(v.marks, s))
        assert alt == marks
        other = v.independent(alt, ratio, span, links_only=True)
        assert other == events and len(set(events)) == len(events)
        np.testing.assert_array_equal(select(other, True), ticks)
    return ticks, flow


SCALE = 10**8
METHODS = ("wave", "mag", "reverse", "before", "after")


def measure(x, raw, loc, check=False):
    if not len(loc):
        return np.empty((0, 5, 2, 2), dtype=np.int64), 0, 0
    blocks = []
    empty = clip = 0
    for shift in (0, -1200, 1200):
        z = []
        alt = []
        for k, col in enumerate((0, 2, 2)):
            center = loc[:, col] + shift
            u, pos = cuts(x[k], center)
            z.append(bins(u))
            if not shift:
                empty += int(np.sum(~np.any(z[-1], axis=1)))
                clip += sum(
                    int(
                        abs(raw[5 * j - 250 : 5 * j + 250, k].astype(int)).max()
                        >= 32760
                    )
                    for j in pos
                )
            if check:
                u2, p2 = cuts(x[k], center, True)
                np.testing.assert_array_equal(pos, p2)
                alt.append(bins(u2, True))
        mat = grid(*z)
        if not np.all(np.isfinite(mat)):
            raise ArithmeticError("nonfinite")
        if check:
            mat2 = grid(*alt, True)
            np.testing.assert_allclose(mat2, mat, atol=1e-10, rtol=0)
            np.testing.assert_array_equal(np.rint(mat * SCALE), np.rint(mat2 * SCALE))
        blocks.append(mat[:, :1] if shift else mat)
    return np.rint(np.concatenate(blocks, axis=1) * SCALE).astype(np.int64), empty, clip


def transfers(pinned=True):
    hashes = {}
    if pinned:
        lines = (HERE / "test.sha256").read_text().splitlines()
        hashes = {name: digest for digest, name in map(str.split, lines)}
        assert len(lines) == len(hashes) == 30
    for line in (HERE / "selection.tsv").read_text().splitlines():
        g, k, _, q, r, f, ratio, span, md, url = line.split("\t")
        name = Path(url).name
        digest = hashes.pop(name) if pinned else None
        yield (g, int(k)), (int(q), int(r), int(f)), ratio, span, digest, name, md
    assert not hashes


def load(args, select=nominate):
    root, item, check = args
    key, channels, ratio, span, digest, name, *original = item
    path = root / name
    for algo, want in zip(("sha256", "md5"), (digest, *original)):
        with path.open("rb") as fh:
            if hashlib.file_digest(fh, algo).hexdigest() != want:
                raise ValueError(name)
    with sf.SoundFile(path) as inp:
        if (inp.frames, inp.channels, inp.samplerate, inp.subtype) != (
            30000000,
            6,
            500000,
            "PCM_16",
        ):
            raise ValueError("bad format")
        raw = inp.read(dtype="int16")
    sos = signal.butter(4, [3000, 20000], btype="bandpass", fs=500000, output="sos")

    def process(which):
        s = np.empty((3, 6000000))
        for i, k in enumerate(which):
            s[i] = signal.sosfilt(sos, raw[:, k])[::5]
        return s

    loc, flow = select(process(channels), ratio, span, check)
    other = spares(channels)
    return key, loc, process(other), raw[:, other], flow


def analyze(args):
    key, loc, x, raw, flow = load(args)
    grid_scores, empty, clip = measure(x, raw, loc, args[2])
    return key, loc, grid_scores, (*flow, empty, clip)


def counts(x, cut):
    d = x[:, 0, 0] + x[:, 1, 1] - x[:, 0, 1] - x[:, 1, 0]
    p = x[:, [0, 1], [0, 1]] > cut
    n = x[:, [0, 1], [1, 0]] > cut
    return tuple(
        int(v)
        for v in (
            (d > 0).sum(),
            (d == 0).sum(),
            (d < 0).sum(),
            p.sum(),
            n.sum(),
            (p.all(axis=1) & ~n.any(axis=1)).sum(),
        )
    )


def verdict(groups, sizes, train_n):
    if train_n != 5 or sum(n >= 3 for n in sizes) < 8 or sum(sizes) < 100:
        return "LOW", "LOW"
    means = np.mean(groups, axis=0)[:, 0]
    wins = sum(g[0, 0] > g[1, 0] for g in groups)
    good = (
        means[0] >= 0.70 - 1e-12
        and means[0] - means[1] >= 0.05 - 1e-12
        and means[0] - max(means[2:]) >= 0.1 - 1e-12
        and 3 * wins >= 2 * len(groups)
    )
    robust = True
    for omit in range(-1, len(groups)):
        z = np.mean([g for i, g in enumerate(groups) if i != omit], axis=0)
        good = good and z[0, 0] - z[1, 0] > 1e-12
        robust = robust and z[0, 1] >= 0.5 - 1e-12 and z[0, 2] <= 0.1 + 1e-12
    return tuple("PASS" if b else "FAIL" for b in (good, robust))


def one(data, k):
    return {key: x[:, k] for key, x in data.items()}


def train_edges(data, check):
    cuts = [edge(one(data, i)) for i in range(len(METHODS))]
    if check:
        assert cuts == [edge(one(data, i), True) for i in range(len(METHODS))]
    return cuts


def scored(data, cuts, check):
    values = []
    for i, cut in enumerate(cuts):
        x = one(data, i)
        a = average(x, cut)
        if check:
            np.testing.assert_allclose(a, average(x, cut, True), atol=1e-12, rtol=0)
        values.append(a)
    return np.array(values)


def switches(data):
    z = np.concatenate(list(data.values()))
    d = z[:, :, 0, 0] + z[:, :, 1, 1] - z[:, :, 0, 1] - z[:, :, 1, 0]
    return [
        (
            int(((d[:, 0] > 0) & (d[:, i] < 0)).sum()),
            int(((d[:, 0] < 0) & (d[:, i] > 0)).sum()),
        )
        for i in range(1, len(METHODS))
    ]


def report(rows, cuts, check, train_n):
    print("file group rank q r f candidates edges links unpaired pairs empty clipped")
    data = {}
    for key, loc, x, flow in rows:
        assert (
            len(loc) == 2 * len(x)
            and key not in data
            and len(set(loc[:, 0])) == len(loc)
        )
        data[key] = x
        print("file", *key, *flow[:6], flow[5] - len(loc), len(x), *flow[6:])
    groups = sorted({g for (g, _), x in data.items() if len(x)})
    print("rates: forced true_accept false_accept both_true_neither_false")
    if not groups:
        print("decision LOW LOW")
        return

    def show(label, part, thresholds=cuts):
        score = scored(part, thresholds, check)
        for name, line in zip(METHODS, score, strict=True):
            print(label, name, *(f"{v:.6f}" for v in line))
        return score

    print("raw: win tie loss true_accept false_accept both_true_neither_false")
    totals = np.concatenate(list(data.values()))
    for i, m in enumerate(METHODS):
        print("all", m, *counts(totals[:, i], cuts[i]))
    print("wave strict wins/losses against mag reverse before after", *switches(data))
    n = []
    per = []
    for g in groups:
        sub = {k: y for k, y in data.items() if k[0] == g}
        n.append(sum(map(len, sub.values())))
        print("support", g, n[-1])
        per.append(show("group " + g, sub))
    overall = show("mean", data)
    np.testing.assert_allclose(overall, np.mean(per, axis=0), atol=1e-12, rtol=0)
    if train_n is not None:
        if len(groups) > 1:
            for j, g in enumerate(groups):
                omit = show("omit " + g, {k: y for k, y in data.items() if k[0] != g})
                np.testing.assert_allclose(
                    omit, np.delete(per, j, axis=0).mean(axis=0), atol=1e-12, rtol=0
                )
        post = train_edges(data, check)
        print("hindsight edges", *post)
        show("hindsight", data, post)
        print("decision", *verdict(per, n, train_n))
        print(
            "miss group rank qA qB method:order(+/-/=),accept AA AB BA BB; only imperfect methods"
        )
        for (g, k), loc, x, _ in rows:
            for (a, b), matrix in zip(loc[:, 0].reshape(-1, 2), x, strict=True):
                errors = []
                for name, cell, cut in zip(METHODS, matrix, cuts, strict=True):
                    win, tie, *_, ok = counts(cell[None, :, :], cut)
                    if not ok:
                        sign = "+" if win else "=" if tie else "-"
                        errors.append(
                            name
                            + ":"
                            + sign
                            + "".join(str(int(z > cut)) for z in cell.flat)
                        )
                if errors:
                    print("miss", g, k, a, b, *errors)


def args(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--jobs", type=int, choices=[1, 2, 3], default=1)
    return parser.parse_args(argv)


def main(argv):
    config = args(argv)

    def run(items):
        inputs = [(config.data, item, config.check) for item in items]
        if config.jobs == 1:
            return list(map(analyze, inputs))
        with ProcessPoolExecutor(config.jobs) as pool:
            return list(pool.map(analyze, inputs))

    panel = list(training())
    first = run(panel)
    data = {k: x for k, _, x, _ in first}
    assert len(data) == len(first) == 20
    cuts = train_edges(data, config.check)
    print("strict edges", *cuts, flush=True)
    report(first, cuts, config.check, None)
    if config.calibrate:
        return
    if cuts != list(map(int, (HERE / "edges.txt").read_text().split())):
        raise ValueError("calibration changed")
    other = list(transfers())
    assert len({k[0][0] for k in other}) == 15
    assert len({item[5] for item in panel + other}) == 50
    assert not {item[5][5:13] for item in panel} & {item[5][5:13] for item in other}
    print("transfer", flush=True)
    report(
        run(other), cuts, config.check, len({g for (g, _), x in data.items() if len(x)})
    )


if __name__ == "__main__":
    main(sys.argv[1:])
