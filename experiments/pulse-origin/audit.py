"""Reconstruct #1808 alarms, test winning frames and paired substitutions."""

import math
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
import xlrd
from scipy.special import expit

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "audible-start"))
from audio import db, features, learn

PANELS = [
    ["140a_2", "140a_3", "140a_15", "140a_16"]
    + [f"140b_{i}" for i in [11, 12, 13, 14, 25]],
    [f"143a_{i}" for i in [1, 2, 3, 4, 5, 6, 7, 9]],
]
PAIRS = [("140a_15", "140b_19", 1.190), ("140a_16", "140b_21", -18.280)]
FS = 60000
CUTS = [-10, -2, 0, 2, 10]


def load(root):
    hashes = {}
    for fname in ("inputs", "may-audio", "sensor-shape"):
        for line in (EXP / (fname + ".sha256")).read_text().splitlines():
            if "Coda_" in line:
                digest, path = line.split()
                hashes[Path(path).name] = digest
    waves, rows = {}, {}
    for name in sorted(PANELS[0] + PANELS[1] + [b for _, b, _ in PAIRS]):
        stem = root / ("sw" + name.replace("_", "_Coda_"))
        for ext in (".xls", ".flac"):
            f = stem.with_suffix(ext)
            if sha256(f.read_bytes()).hexdigest() != hashes[f.name]:
                raise ValueError(f)
        sheet = xlrd.open_workbook(str(stem) + ".xls").sheet_by_index(0)
        rows[name] = {}
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            times = tuple(sorted(Fraction(v) for v in r[4:] if v != ""))
            assert len(times) == r[0] and r[1] in (0, 1)
            rows[name][i + 1] = int(r[1]), times
        wave, rate = sf.read(str(stem) + ".flac")
        assert rate == FS and wave.ndim == 1
        waves[name] = wave
        print(
            "input",
            name,
            len(wave),
            len(rows[name]),
            sum(len(ts) for _, ts in rows[name].values()),
        )
    return waves, rows


def recurrence(wave, peak, ts, other=None):
    # Difference index i uses samples i-1 and i.
    lag = peak - ts[0] * FS
    if not -120 <= lag <= 1800 or len(ts) < 3:
        return "-"
    template = np.diff(wave[peak - 31 : peak + 30])
    medians = []
    for shift in (0, -360, 360):
        values = []
        for mark in (ts if other is None else other)[1:]:
            p = round(mark * FS + lag) + shift
            if p - 151 < 0 or p + 150 > len(wave):
                return "-"
            candidates = np.lib.stride_tricks.sliding_window_view(
                np.diff(wave[p - 151 : p + 150]), 60
            )
            denom = np.linalg.norm(template) * np.linalg.norm(candidates, axis=1)
            values.append(
                max(abs(candidates @ template) / np.where(denom > 0, denom, np.inf))
            )
        medians.append(median(values))
    real, left, right = medians
    return "{:.3f}/{:.3f}/{:.3f}{}".format(
        real,
        left,
        right,
        "*" if real >= 0.6 and real >= max(left, right) + 0.1 else "",
    )


def inspect(wave, rows, levels, t, target, js, k):
    b = target[0]
    frame = wave[600 * k : 600 * (k + 1)]
    diff = abs(np.diff(frame))
    i = int(diff.argmax())
    peak = 600 * k + i + 1
    marks = [
        ("B" if role else "A") + f"{r}.{n + 1}"
        for r, (role, ts) in rows.items()
        for n, m in enumerate(ts)
        if abs(m * FS - peak) <= 120
    ]
    a2 = any(
        not role
        and t - 80 <= ts[0] * 100 < t - 20
        and len(ts) > 1
        and abs(ts[1] * FS - peak) <= 120
        for role, ts in rows.values()
    )
    kept = []
    for ms in CUTS:
        end = max(0, math.ceil(b * FS) + 60 * ms - 600 * k)
        p = db(abs(np.diff(frame[:end])).max() ** 2) if end >= 2 else -np.inf
        kept.append(
            int(p > levels[k, 1] + 12 and any(abs(p - levels[j, 0]) <= 12 for j in js))
        )
    j = min(js)
    h = int(100 * b)
    flags = "".join(
        s
        for s, ok in [
            ("A", a2),
            ("C", max(abs(frame)) >= 0.999),
            (
                "R",
                any(
                    diff[abs(np.arange(len(diff)) - i) >= 60]
                    >= diff[i] * 10 ** (-6 / 20)
                ),
            ),
            ("L", j + 6 <= h <= j + 45 and levels[h, 0] > levels[j, 0] + 12),
        ]
        if ok
    )
    print(
        t,
        j,
        k,
        len(js),
        f"{float((peak - FS * b) / 60):.3f}",
        "".join(map(str, kept)),
        ",".join(marks) or "-",
        flags or "-",
        recurrence(wave, peak, target),
    )
    return np.array(kept)


def forecast(waves, rows):
    data = {}
    for name in sorted(PANELS[0] + PANELS[1]):
        x, levels = features(waves[name])
        y = np.zeros(len(x))
        for role, ts in rows[name].values():
            if role == 0:
                y[int(ts[0] * 100)] = 1
        data[name] = x, levels, y
    for day, names in enumerate(PANELS):
        model = learn(data, sorted(PANELS[1 - day]))
        counts = Counter()
        totals = {s: np.zeros(len(CUTS), int) for s in ["early", "late"]}
        byfile = {}
        for name in sorted(names):
            x, levels, _ = data[name]
            scores = expit(model(x))
            scores[:100] = 0
            starts = sorted(ts for role, ts in rows[name].values() if role)
            print(name, "t j k ties peak-b(ms) prefix marks flags repeat/left/right")
            byfile[name] = np.zeros(1 + len(CUTS), int)
            for t in range(300, len(x) - 19, 20):
                prev = [100 * ts[0] for ts in starts if 100 * ts[0] < t]
                if not prev or not 100 <= t - prev[-1] <= 800:
                    continue
                counts["ticks"] += 1
                targets = [ts for ts in starts if t <= 100 * ts[0] < t + 20]
                if not targets:
                    continue
                js = [j for j in range(t - 80, t - 20) if scores[j] >= 0.01]
                counts["partial"] += int(any(j + 45 >= len(x) for j in js))
                hits = {}
                for j in js:
                    for k in range(j + 6, min(j + 46, len(x))):
                        p, noise = levels[k, :2]
                        if p > noise + 12 and abs(p - levels[j, 0]) <= 12:
                            hits.setdefault(k, []).append(j)
                            break
                if not hits:
                    counts["failed" if js else "none"] += 1
                    continue
                k = min(hits)
                state = "late" if k + 1 > t else "early"
                counts[state] += 1
                print(state, end=" ")
                keep = inspect(
                    waves[name], rows[name], levels, t, targets[0], hits[k], k
                )
                totals[state] += keep
                if state == "late":
                    byfile[name] += np.r_[1, keep]
                    print("alarms", name, t, *js)
                    neighbors = [
                        ts for ts in starts if ts != targets[0] and len(ts) >= 3
                    ]
                    other = min(neighbors, key=lambda ts: abs(ts[0] - targets[0][0]))
                    peak = (
                        600 * k
                        + 1
                        + int(
                            abs(np.diff(waves[name][600 * k : 600 * k + 600])).argmax()
                        )
                    )
                    print(
                        "neighbor",
                        float(other[0] - targets[0][0]),
                        recurrence(waves[name], peak, targets[0], other),
                    )
        print(names[0][:3], counts, totals)
        assert counts["late"] == [8, 4][day]
        for name, v in byfile.items():
            print("omit", name, np.r_[counts["late"], totals["late"]] - v)


def pick(wave, mark):
    c = round(mark * FS)
    segment = wave[c - 121 : c + 121]
    assert len(segment) == 242
    d = abs(np.diff(segment))
    i = int(d.argmax())
    candidates = np.flatnonzero(
        (d >= d[i] * 10 ** (-6 / 20)) & (abs(np.arange(len(d)) - i) >= 60)
    )
    a = np.r_[i, candidates] + c - 120
    return np.array([a[0], a.min(), a.max()]), max(abs(segment)) >= 0.999


def contrast(x, y, elapsed):
    change, lo, hi = y - x[[0, 2, 1]]
    margin = 1 + 150e-6 * float(elapsed) * FS
    return np.array(
        [abs(change), max(0, lo - margin, -hi - margin), max(abs(lo), abs(hi)) + margin]
    )


def controls(waves, rows, a, b, offset):
    links = [
        (r, s)
        for r, (_, x) in rows[a].items()
        for s, (_, y) in rows[b].items()
        if len(x) == len(y) >= 5
        and abs(y[2] - x[2] - Fraction(str(offset))) <= Fraction(3, 100)
        and all(
            abs(u - v) <= Fraction(1, 500)
            for u, v in zip(np.diff(x[2:]), np.diff(y[2:]))
        )
    ]
    left, right = map(Counter, zip(*links))
    unique = [(r, s) for r, s in links if left[r] == right[s] == 1]
    print(
        a,
        b,
        "rows",
        len(rows[a]),
        len(rows[b]),
        "links",
        len(links),
        "unique",
        len(unique),
    )
    retained = {}
    for r, s in unique:
        role, x = rows[a][r]
        other, y = rows[b][s]
        anchors = [
            (u[-1], i, j, median(np.subtract(v[2:], u[2:])))
            for i, j in unique
            for u, v in [(rows[a][i][1], rows[b][j][1])]
            if u[-1] < x[0] and v[-1] < y[0]
        ]
        if not anchors:
            print("no anchor", r, s)
            continue
        _, i, j, center = max(anchors)
        delays, clips = [], []
        for m, n in zip(x[:2], y[:2]):
            p, c = pick(waves[a], m)
            q, d = pick(waves[b], n)
            delays.append(q - p[[0, 2, 1]])
            clips.append(c or d)
        if any(abs(dt[0] - FS * center) > 1800 for dt in delays):
            print("outside", r, s)
            continue
        print(
            "linked",
            r,
            s,
            "anchor",
            i,
            j,
            "delay ms",
            np.round(np.array(delays)[:, 0] / 60, 3),
        )
        retained[r] = role, other, x, delays, clips
    for strict in (False, True):
        records = []
        for r, (role, other, x, d, c) in retained.items():
            if strict and role == other:
                continue
            candidates = [
                (abs(x[0] - y[0]), s)
                for s, (f, g, y, _, _) in retained.items()
                if f != role and (not strict or f != g) and abs(x[0] - y[0]) <= 30
            ]
            if not candidates:
                continue
            _, s = min(candidates)
            _, _, y, e, h = retained[s]
            same = contrast(d[0], d[1], x[1] - x[0])
            swap = contrast(d[0], e[1], abs(y[1] - x[0]))
            clean = not (any(c) or h[1])
            wins = [same[0] < swap[0], same[2] < swap[1], same[2] + 840 < swap[1]]
            records.append([1, *wins, clean, *[clean and w for w in wins]])
            print(
                "opposite" if strict else "all",
                r,
                s,
                "clean" if clean else "clip",
                np.round(same / 60, 3),
                np.round(swap / 60, 3),
            )
        print(
            "both opposite" if strict else "all",
            "N raw robust slip, clean repeat",
            np.sum(records, axis=0) if records else [0] * 8,
        )


if __name__ == "__main__":
    waves, rows = load(Path(sys.argv[1]) / "S04")
    forecast(waves, rows)
    for pair in PAIRS:
        controls(waves, rows, *pair)
