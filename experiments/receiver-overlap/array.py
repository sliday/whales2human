"""Time and leading waveform only for links. Scoring follows assignment."""

from collections import Counter
import csv
from concurrent.futures import ProcessPoolExecutor
from hashlib import file_digest
from pathlib import Path
import sys
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import read

MS = 72
M = Path(__file__).resolve().parents[1] / "vertical.sha256"


def peaks(x):
    rms = np.sqrt(np.maximum(ndimage.uniform_filter1d(x * x, 18), 0))
    p = signal.find_peaks(rms, distance=2 * MS, height=8 * np.median(rms))[0]
    p = p[(p > 100 * MS) & (p < len(x) - 100 * MS)]
    p = p + abs(x[p[:, None] + np.arange(-11, 12)]).argmax(axis=1) - 11
    v = x[p[:, None] + np.arange(-36, 37)]
    return p, v / np.linalg.norm(v, axis=1)[:, None]


def link(a, b, shift):
    ta, u = a
    tb, v = b
    edges = []
    for i, t in enumerate(ta):
        lo, hi = np.searchsorted(tb, [t - shift - 55 * MS, t - shift + 55 * MS + 1])
        for j in range(lo, hi):
            score = abs(np.correlate(u[i], v[j], "full")[58:87]).max()
            if score >= 0.75:
                edges.append((score, i, j))
    left, right = {}, {}
    for s, i, j in sorted(edges, reverse=True):
        left.setdefault(i, j)
        right.setdefault(j, i)
    return {i: j for i, j in left.items() if right[j] == i}


def triples(events, shift):
    a, b, c = events
    ab, ac = link(a, b, shift), link(a, c, shift)
    times = [
        [a[0][i], b[0][ab[i]] + shift, c[0][ac[i]] + shift] for i in sorted(ab.keys() & ac.keys())
    ]
    return np.asarray(times, dtype=int).reshape(-1, 3)


def candidates(t):
    delays = t - t[:, 0:1]

    def support(i):
        d = abs(t[:, 0] - t[i, 0])
        return int(
            np.sum((d >= 30 * MS) & (d <= 3000 * MS) & (abs(delays - delays[i]).max(axis=1) <= MS))
        )

    for i, a in enumerate(t):
        for j in range(i + 1, np.searchsorted(t[:, 0], a[0] + 120 * MS + 1)):
            b = t[j]
            sep = abs(b - a)
            close = np.where((sep > 2 * MS) & (sep <= 10 * MS))[0]
            if not len(close) or sep.max() < 30 * MS:
                continue
            c = close[np.argmin(sep[close])]
            f = sep.argmax()
            k, other_i = (i, j) if a[c] < b[c] else (j, i)
            other = (abs(t[:, f] - a[f]) < 30 * MS) | (abs(t[:, f] - b[f]) < 30 * MS)
            span = max(np.ptp(a), np.ptp(b))
            yield dict(
                first=k,
                second=other_i,
                close=c + 3,
                far=f + 3,
                gap=sep[c],
                far_gap=sep[f],
                span=span,
                support1=support(k),
                support2=support(other_i),
                others=int(other.sum() - 2),
            )


def period(x, t, ms):
    z = x[t - ms * MS : t + ms * MS + 1]
    return int(abs(np.correlate(z, z, "full")[len(z) - 1 + MS : len(z) + 10 * MS]).argmax() + MS)


def process(args):
    n, file, h = args
    with file.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == h
    rate, raw = read(file, mmap=True)
    assert rate == 288000 and raw.shape[1] == 5
    band = signal.butter(4, [2000, 20000], btype="bandpass", output="sos", fs=rate)
    waves = [signal.sosfiltfilt(band, raw[:, c].astype(float))[::4].copy() for c in (2, 3, 4)]
    ev = [peaks(x) for x in waves]
    t = triples(ev, 0)
    fake = triples(ev, 500 * MS)
    pairs = list(candidates(t))
    counts = dict(
        file=n,
        p3=len(ev[0][0]),
        p4=len(ev[1][0]),
        p5=len(ev[2][0]),
        triples=len(t),
        decoy=len(fake),
        decoy_pairs=len(list(candidates(fake))),
        pairs=len(pairs),
    )
    for r in pairs:
        r["file"] = n
        r["geometry"] = int(r["span"] <= 55 * MS)
        r["stable"] = int(r["geometry"] and min(r["support1"], r["support2"]) >= 2)
        r["screen"] = int(r["stable"] and r["others"] == 0)
        for label in ("first", "second"):
            a = t[r[label]]
            for k, clk in enumerate(a):
                r[label + str(k + 3)] = int(clk)
            for view in ("close", "far"):
                k = r[view] - 3
                for ms in (12, 6):
                    r[f"{label}_{view}_{ms}"] = period(waves[k], a[k], ms)
    for k in ["geometry", "stable", "screen"]:
        counts[k] = sum(r[k] for r in pairs)
    return counts, pairs


def save(path, rows):
    with path.open("w", newline="") as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def main(root, out):
    out.mkdir(exist_ok=True, parents=True)
    paths = [line.split() for line in M.read_text().splitlines()]
    tasks = [(i, root / "receiver" / p, h) for i, (h, p) in enumerate(paths, 1)]
    counts = []
    rows = []
    with ProcessPoolExecutor(3) as pool:
        for report, pairs in pool.map(process, tasks):
            counts.append(report)
            rows.extend(pairs)
            print(report, flush=True)
    save(out / "array-files.csv", counts)
    save(out / "array-events.csv", rows)
    print("Totals", {k: sum(r[k] for r in counts) for k in counts[0] if k != "file"})
    for group in ("all", "geometry", "stable", "screen"):
        selected = [r for r in rows if group == "all" or r[group]]
        print(
            group,
            len(selected),
            "events",
            len(set((r["file"], r[k]) for r in selected for k in ("first", "second"))),
            "distinct triples",
        )
        if not selected:
            continue
        for label in ("first", "second"):
            for ms in (12, 6):
                a, b = np.array(
                    [[r[f"{label}_{k}_{ms}"] for k in ("close", "far")] for r in selected]
                ).T
                print(
                    label,
                    ms,
                    Counter((int(x > 7 * MS), int(y > 7 * MS)) for x, y in zip(a, b)),
                    "fraction change",
                    round(np.mean(a > 7 * MS) - np.mean(b > 7 * MS), 5),
                    "lag difference ms",
                    round(np.mean(a - b) / MS, 5),
                )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
