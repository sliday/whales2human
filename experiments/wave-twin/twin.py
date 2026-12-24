"""Timing-defined links; no cross-channel similarity at selection."""

import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
from scipy import signal


def peaks(x):
    energy = np.convolve(x * x, np.ones(20), mode="same")
    idx = signal.find_peaks(energy, height=16 * np.median(energy), distance=1000)[0]
    refined = [
        int(t - 10 + np.argmax(abs(x[t - 10 : t + 10])))
        for t in idx
        if 10 <= t <= len(x) - 10
    ]
    return [t for t in refined if 4000 <= t <= len(x) - 4000]


def links(q, r, f, ratio, full):
    scale = int(Decimal(str(ratio)) * 100)
    span = int(Decimal(str(full)) * 100)
    edges = []
    candidates = 0
    for x in q:
        near = r[bisect_left(r, x - 80) : bisect_right(r, x + 80)]
        if not near:
            continue
        (y,) = near
        candidates += 1
        for z in f[bisect_left(f, x - span) : bisect_right(f, x + span)]:
            if abs((z - x) * 100 - scale * (y - x)) <= 20000:
                edges.append((x, y, z))
    a = Counter(v[0] for v in edges)
    b = Counter(v[2] for v in edges)
    keep = [v for v in edges if a[v[0]] == b[v[2]] == 1]
    return keep, (len(q), len(r), len(f), candidates, len(edges), len(keep))


def pairs(rows):
    out = []
    used = set()
    for i, a in enumerate(rows):
        if i in used:
            continue
        for j in range(i + 1, len(rows)):
            b = rows[j]
            gap = b[0] - a[0]
            if gap > 300000:
                break
            if j not in used and gap >= 10000 and abs(b[2] - a[2] - gap) <= 20:
                out.append((a, b))
                used.add(j)
                break
    return out


def powers(x):
    return abs(np.fft.rfft((x - x.mean()) * np.hanning(100))[3:20]) ** 2


def contrast(a, b):
    def shape(x):
        p = powers(x)
        if p.sum() == 0:
            return np.full(17, np.nan)
        v = np.log(np.maximum(p / p.sum(), 1e-12))
        return v - v.mean()

    return shape(b) - shape(a)


def choice(u, v):
    d = u @ v
    return 0.5 if not np.isfinite(d) or abs(d) <= 1e-9 else float(d > 0)


class Result(NamedTuple):
    ticks: tuple
    scores: tuple
    clip: bool
    close: bool


def assign(s, raw, matched):
    out = []

    def cuts(pair, k, dt=0):
        return [s[k, x[k] + dt - 50 : x[k] + dt + 50] for x in pair]

    for i, pair in enumerate(matched):
        q, r, f = [contrast(*cuts(pair, k)) for k in range(3)]
        levels = np.array([[powers(x).sum() for x in cuts(pair, k)] for k in [0, 2]])
        level = 0.5
        close = False
        if np.min(levels) > 0:
            level = (1 + np.prod(np.sign(levels[:, 1] - levels[:, 0]))) / 2
            close = bool(np.all(abs(10 * np.log10(levels[:, 1] / levels[:, 0])) <= 1))
        clip = any(
            np.max(abs(raw[5 * t - 250 : 5 * t + 250, k].astype(int))) >= 32760
            for x in pair
            for k, t in enumerate(x)
        )
        shifts = [
            choice(contrast(*cuts(pair, 0, d)), contrast(*cuts(pair, 2, d)))
            for d in [-1200, 1200]
        ]
        rotation = (
            0.5
            if len(matched) == 1
            else choice(q, contrast(*cuts(matched[(i + 1) % len(matched)], 2)))
        )
        out.append(
            Result(
                pair,
                (choice(q, f), level, choice(q, r), *shifts, rotation),
                clip,
                close,
            )
        )
    return out


def sources(ranks=(4, 5)):
    for rank in ranks:
        lines = Path(__file__).with_name(f"rank{rank}.tsv").read_text().splitlines()
        if len(lines) != 5:
            raise ValueError("panel")
        for line in lines:
            date, q, r, f, ratio, full, digest, url = line.split("\t")
            yield (
                rank,
                date,
                tuple(map(int, [q, r, f])),
                ratio,
                full,
                digest,
                Path(url).name,
            )


def read_audio(path, digest, channels):
    with path.open("rb") as fp:
        if hashlib.file_digest(fp, "sha256").hexdigest() != digest:
            raise ValueError("digest")
    with sf.SoundFile(path) as f:
        if (f.frames, f.channels, f.samplerate, f.subtype) != (
            30000000,
            6,
            500000,
            "PCM_16",
        ):
            raise ValueError("format")
        raw = f.read(dtype="int16")[:, channels]
    sos = signal.butter(4, [3000, 20000], btype="bandpass", fs=500000, output="sos")
    s = np.empty((3, 6000000))
    for i in range(3):
        s[i] = signal.sosfilt(sos, raw[:, i])[::5]
    return raw, s


def analyze(directory, item):
    _rank, _date, channels, ratio, full, digest, name = item
    raw, s = read_audio(directory / name, digest, channels)
    rows, flow = links(*map(peaks, s), ratio, full)
    matched = pairs(rows)
    return flow, assign(s, raw, matched)


def summarize(data):
    groups = defaultdict(list)
    for (_, date), rows in data.items():
        if rows:
            groups[date].append(np.mean([r.scores for r in rows], axis=0))
    if not groups:
        return np.full(6, np.nan)
    return np.mean([np.mean(v, axis=0) for v in groups.values()], axis=0)


def subset(data, keep):
    return {k: [x for x in v if keep(x)] for k, v in data.items()}


def sizes(data):
    counts = Counter()
    for (_, date), rows in data.items():
        counts[date] += len(rows)
    return counts


def views(data):
    for rank in [4, 5]:
        yield f"rank{rank}", {k: v for k, v in data.items() if k[0] == rank}
    for date in sizes(data):
        yield f"omit{date}", {k: v for k, v in data.items() if k[1] != date}


def verdict(data):
    missed = subset(data, lambda x: x.scores[1] == 0)
    n, m = sizes(data), sizes(missed)
    if (
        sum(n.values()) < 150
        or sum(v >= 15 for v in n.values()) < 4
        or sum(m.values()) < 30
        or sum(v > 0 for v in m.values()) < 3
    ):
        return "inconclusive"
    a, b, _, *sham = summarize(data)
    stable = all(s[0] > s[1] for s in (summarize(part) for _, part in views(data)))
    ok = (
        a >= 0.65
        and a - b >= 0.05 - 1e-12
        and a - max(sham) >= 0.10 - 1e-12
        and stable
        and summarize(missed)[0] >= 0.60
    )
    return "pass" if ok else "fail"


def table(label, data):
    rows = [x for v in data.values() for x in v]
    w = sum(x.scores[0] > x.scores[1] for x in rows)
    l = sum(x.scores[0] < x.scores[1] for x in rows)
    print(
        label,
        len(rows),
        sum(n > 0 for n in sizes(data).values()),
        w,
        l,
        *[f"{v:.4f}" for v in summarize(data)],
    )


def report(data):
    print(
        "label N groups shape>level shape<level shape level near earlier later rotate"
    )
    for label, keep in [
        ("all", lambda x: True),
        ("wrong-level", lambda x: x.scores[1] == 0),
        ("close", lambda x: x.close),
    ]:
        d = subset(data, keep)
        table(label, d)
        for date in sizes(d):
            table(date, {k: v for k, v in d.items() if k[1] == date})
        for key, part in views(d):
            table(key, part)
        counts = [
            Counter(x.scores[i] for rows in d.values() for x in rows) for i in range(6)
        ]
        print("pooled hit/miss/tie", *[f"{c[1]}/{c[0]}/{c[0.5]}" for c in counts])
    print("verdict", verdict(data))
    print("shape errors: q event ticks, asterisk denotes tie")
    for (rank, date), rows in data.items():
        print(
            rank,
            date,
            *(
                f"{a[0]}:{b[0]}" + ("*" if score[0] == 0.5 else "")
                for (a, b), score, _, _ in rows
                if score[0] != 1
            ),
        )


def main(directory):
    data = {}
    print(
        "rank date q r f near edges unique pairs clip shape level near earlier later rotate (points)"
    )
    for item in sources():
        k = item[:2]
        if k in data:
            raise ValueError("duplicate key")
        flow, rows = analyze(directory, item)
        data[k] = rows
        print(
            *k,
            *flow,
            len(rows),
            sum(x.clip for x in rows),
            *(float(sum(x.scores[i] for x in rows)) for i in range(6)),
            flush=True,
        )
    report(data)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
