"""L029. Forecast the next matching four-click spectrum on S62R."""

import csv
import sys
from collections import Counter, defaultdict
from itertools import pairwise, product
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, fftconvolve, firwin, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_shortage as pulse

FS = 96000
# 1500 Hz is exactly bin 32. Keep 3 and 6 kHz in the upper band.
BINS = np.ceil(32 * 2 ** (np.arange(25) / 8)).astype(int)
assert list(BINS[::8]) == [32, 64, 128, 256]
HANN = np.hanning(288)
HIGH = butter(4, 800, fs=FS, btype="highpass", output="sos")
FIR = firwin(801, [1200, 22000], fs=FS, pass_zero=False)


class Row(NamedTuple):
    i: int
    start: int
    ready: int
    ipi: float
    x: np.ndarray


def second_ipi(y, marks):
    z = fftconvolve(y, FIR, "same")
    envelopes = []
    for i in marks:
        j = i - 192 + abs(z[i - 192 : i + 384]).argmax()
        env = np.convolve(abs(z[j : j + 720]), np.ones(9) / 9, "same")
        if env.max() <= 0:
            return None
        envelopes.append(env / env.max())
    a = np.array([*envelopes, np.mean(envelopes, axis=0)])
    shifts = np.arange(172, 480)
    # Pearson correlation for each overlap from its separate sums and cross-product.
    sx = np.cumsum(a, axis=1)
    xx = np.cumsum(a * a, axis=1)
    n = a.shape[1] - shifts
    left, right = sx[:, n - 1], sx[:, [-1]] - sx[:, shifts - 1]
    lvar = xx[:, n - 1] - left**2 / n
    rvar = xx[:, [-1]] - xx[:, shifts - 1] - right**2 / n
    if np.any(lvar <= 0) or np.any(rvar <= 0):
        return None
    cross = np.array([np.correlate(v, v, "full")[len(v) - 1 + shifts] for v in a])
    corr = (cross - left * right / n) / np.sqrt(lvar * rvar)
    best = shifts[np.argmax(corr, axis=1)] / 96
    if np.sum(abs(best[:-1] - best[-1]) < 0.06) >= 3:
        return float(best[-1])
    return None


def profile(y, marks):
    band = pulse.bandpass(y, FS)
    hp = sosfiltfilt(HIGH, y)
    frames = []
    for i in marks:
        j = i - 192 + abs(band[i - 192 : i + 384]).argmax()
        if np.sum(abs(y[j - 96 : j + 192]) > 0.99) >= 2:
            return None
        frames.append([hp[j - 96 : j + 192], *hp[j - 2880 : j - 1728].reshape(4, 288)])
    spec = abs(np.fft.rfft(np.array(frames) * HANN, n=2048, axis=-1)) ** 2 / 288
    levels = np.stack([spec[:, :, l:h].mean(2) for l, h in pairwise(BINS)], axis=2)
    s = levels[:, 0]
    q = np.median(levels[:, 1:].mean(1), axis=0)
    if q.sum() <= 0 or np.median(s.sum(1)) < 10 * q.sum():
        return None
    db = 10 * np.log10(np.maximum(np.maximum(s - q, 0.1 * s), 1e-30))
    med = np.median(db - db.mean(axis=1, keepdims=True), axis=0)
    p, agree, used = pulse.coda_ipi(band, FS, [m / FS for m in marks])
    return (
        med - med.mean(),
        (p if used == 4 and agree >= 0.75 else None),
        second_ipi(y, marks),
    )


def extract(folder, name, pins, counts):
    def path(ext):
        v = f"Remote/{name}.{ext}"
        return pulse.checked(folder / v, pins[v])

    raw = xlrd.open_workbook(path("xls")).sheet_by_index(0)
    allstarts = {}
    streams = [[], []]
    seen = set()
    with sf.SoundFile(path("WAV")) as f:
        assert f.samplerate == FS
        for i in range(1, raw.nrows + 1):
            t = tuple(
                round(z * FS)
                for z in raw.row_values(i - 1)
                if isinstance(z, float) and z > 0
            )
            if len(t) < 2:
                continue
            allstarts[i] = t[0]
            t = t[:4]
            if (
                len(t) < 4
                or any(a >= b for a, b in pairwise(t))
                or t[0] < 4800
                or t[3] + 4800 >= len(f)
            ):
                counts["short_or_boundary"] += 1
                continue
            if t in seen:
                counts["duplicate"] += 1
                continue
            seen.add(t)
            pos = t[0] - 4800
            f.seek(pos)
            data = f.read(t[-1] + 4801 - pos, always_2d=True).mean(1)
            result = profile(data, [k - pos for k in t])
            if result is None:
                counts["quality"] += 1
                continue
            counts["measured"] += 1
            x, *ipis = result
            for stream, p in zip(streams, ipis, strict=True):
                if p is not None:
                    stream.append(Row(i, t[0], t[-1] + 5760, p, x))
    return allstarts, streams


def forecasts(stream):
    chosen = set()
    for a in sorted(stream, key=lambda r: (r.ready, r.i)):
        past = sorted(
            [r for r in stream if r.ready <= a.ready and r.i != a.i],
            key=lambda r: (r.start, r.i),
        )
        before = [r for r in past if r.ready <= a.start]
        if not before:
            continue
        b = before[-1]
        if b.i in chosen or abs(b.ipi - a.ipi) < 0.10 or a.start - b.ready > 15 * FS:
            continue
        if any(r.start > b.start and abs(r.ipi - b.ipi) <= 0.05 for r in past):
            continue
        chosen.add(b.i)
        recent = [r for r in past if r.ready >= a.ready - 60 * FS]
        own = [r.x for r in recent if abs(r.ipi - b.ipi) <= 0.05][-3:]
        h = np.mean(own, 0) if own else b.x
        g = np.mean([r.x for r in recent], 0) if recent else b.x
        other = [r for r in recent if abs(r.ipi - a.ipi) <= 0.05]
        d = other[-1].x if other else g
        anchor = 0.70 * b.x + 0.20 * h
        preds = [
            b.x,
            0.80 * b.x + 0.20 * h,
            anchor + 0.1 * g,
            anchor + 0.1 * a.x,
            anchor + 0.1 * d,
            anchor + 0.1 * (2 * g - a.x),
        ]
        yield b, a, other[-1].i if other else 0, np.array(preds)


def trials(name, group, starts, stream):
    known = {r.i for r in stream}
    ordered = sorted(stream, key=lambda r: (r.start, r.i))
    for b, a, old, p in forecasts(stream):
        t = a.ready
        y = next(
            (
                r
                for r in ordered
                if t <= r.start < t + 15 * FS and abs(r.ipi - b.ipi) <= 0.05
            ),
            None,
        )
        if y is None:
            yield (name, group, b.i, a.i, old, t, 0, 0, False, False), None
            continue
        missed = any(t <= s < y.start and i not in known for i, s in starts.items())
        yield (
            (name, group, b.i, a.i, old, t, y.i, y.start, missed, y.start - t < 9600),
            np.mean((p - y.x) ** 2, axis=1),
        )


def key(info):
    return info[0], info[2], info[3], info[6]


def report(items, common):
    scored = [(v, c) for v, c in items if c is not None]

    def show(tag, sample):
        if not sample:
            print(tag, "empty")
            return
        files = defaultdict(list)
        groups = defaultdict(list)
        for v, c in sample:
            files[v[1], v[0]].append(c)
        for (group, _), cost in files.items():
            groups[group].append(np.mean(cost, axis=0))
        means = np.array([np.mean(x, axis=0) for x in groups.values()])
        print(
            tag,
            len(sample),
            len(files),
            len(groups),
            *[f"{s:.7f}" for s in means.mean(0)],
        )
        return means[:, 2] - means[:, 3]

    print("sample n files groups copy own context update earlier reverse")
    delta = show("all", scored)
    if not scored:
        return
    for group in sorted({v[1] for v, c in scored}):
        show(group, [(v, c) for v, c in scored if v[1] == group])
    show("resolved", [(v, c) for v, c in scored if not v[8]])
    show("guard", [(v, c) for v, c in scored if not v[9]])
    show("matched", [(v, c) for v, c in scored if key(v) in common])
    print(
        "real earlier",
        sum(v[4] > 0 for v, c in scored),
        "unique targets",
        len({(v[0], v[6]) for v, c in scored}),
    )
    flips = [np.dot(s, delta) for s in product([-1, 1], repeat=len(delta))]
    print(
        "gain",
        delta.mean(),
        "wins",
        int((delta > 0).sum()),
        "tail",
        np.mean(np.array(flips) >= delta.sum() - 1e-12),
    )
    if len(delta) > 1:
        left = (delta.sum() - delta) / (len(delta) - 1)
        print("deletions", min(left), max(left))
    gain = np.array([c[2] - c[3] for v, c in scored])
    print("help hurt", int((gain > 0).sum()), int((gain < 0).sum()))
    v, c = scored[gain.argmin()]
    print("miss", *v, c[2], c[3])


def main(folder, out):
    pins = pulse.manifest("paired-opening.sha256")
    names = sorted(Path(s).stem for s in pins if s.endswith(".WAV"))
    assert len(names) == 33
    groups = pulse.merged(set(map(pulse.encounter, names)))
    counts = Counter()
    items = [[], []]
    for name in names:
        starts, streams = extract(folder, name, pins, counts)
        for j, stream in enumerate(streams):
            counts[f"stream{j}"] += len(stream)
            items[j].extend(trials(name, groups[pulse.encounter(name)], starts, stream))
    print("flow", dict(counts))
    common = set.intersection(
        *[{key(v) for v, c in pairs if c is not None} for pairs in items]
    )
    with out.open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["method", "file", "group", "b", "a", "old", "sample", "y", "start", "unresolved", "fast", "copy", "own", "context", "update", "earlier", "reverse"]
        )
        for name, pairs in zip(("primary", "second"), items, strict=True):
            print(name, len(pairs), "missing", sum(c is None for _, c in pairs))
            for v, c in pairs:
                w.writerow([name, *v, *([None] * 6 if c is None else c)])
            report(pairs, common)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
