"""Verify monitored playback support and independently reconstruct each pressure score."""

import csv
import sys
from fractions import Fraction
from itertools import combinations, product
from math import ceil
from pathlib import Path

import numpy as np
from scipy.signal import correlate

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs
from detect import band


def cross(x, y):
    d = np.linalg.norm(x) * np.linalg.norm(y)
    if not 0 < d < np.inf:
        raise ValueError("no drive")
    v = abs(correlate(x, y, "full", method="fft")) / d
    j = int(v.argmax()) - len(y) + 1
    check = (
        abs(
            x[max(j, 0) : min(len(y) + j, len(x))]
            @ y[max(0, -j) : min(len(y), len(x) - j)]
        )
        / d
    )
    assert abs(v.max() - check) < 1e-10
    return v.max()


def peak(x, y, at):
    if at < 400 or at + 400 + len(x) > len(y):
        raise ValueError("short witness")
    z = y[at - 400 : at + 400 + len(x)]
    e = np.r_[0, np.cumsum(z * z)]
    d = np.sqrt((x @ x) * (e[len(x) :] - e[: -len(x)]))
    if not ((d > 0) & np.isfinite(d)).all():
        raise ValueError("silent witness")
    cc = abs(correlate(z, x, "valid", method="fft")) / d
    j = int(cc.argmax())
    seg = z[j : j + len(x)]
    assert abs(cc[j] - abs(seg @ x) / np.linalg.norm(seg) / np.linalg.norm(x)) < 1e-10
    return cc[j]


def rebuild(x, y, m):
    if m == "single":
        z = x
    elif m == "raw":
        z = x + y
    else:
        gain = {"equal": 1.0, "weak": 10 ** (-0.6)}[m] * np.sqrt(
            np.sum(x * x) / np.sum(y * y)
        )
        z = x + gain * y
    z = z.T.reshape(10, 2500, 4)
    wave = np.fft.fft(z * np.hanning(2500)[None, :, None], axis=1)
    keep = (np.fft.fftfreq(2500, 1 / 100000) >= 3000) & (
        np.fft.fftfreq(2500, 1 / 100000) <= 22000
    )
    assert keep.sum() == 476

    def calc(n):
        p = np.linalg.svd(wave[:, keep, :n].swapaxes(0, 1), compute_uv=False) ** 2
        return p[:, 1:].sum() / p.sum()

    return calc(4), calc(2)


def best(pos, single, same):
    if not all(len(v) > 0 and np.isfinite(v).all() for v in (pos, single, same)):
        raise ValueError("support")
    t = max(sorted(v, reverse=True)[len(v) // 20] for v in (single, same))
    assert any(20 * sum(x >= t for x in v) > len(v) for v in (single, same))

    def count(v, c):
        return sum(x > c for x in v)

    ok = [
        c
        for c in set(pos + single + same)
        if all(count(v, c) * 20 <= len(v) for v in (single, same))
    ]
    assert min(ok) == t and count(pos, t) == max(count(pos, c) for c in ok)
    return t, count(pos, t), count(single, t), count(same, t)


def usable(hits, shams, flagged):
    return (
        min(hits) >= 12
        and 20 * shams <= 16 * len(hits)
        and all(20 * bad <= n for bad, n in flagged)
    )


def passes(rates):
    return rates[0] >= 0.75 and max(rates[1:]) <= 0.05


def control(root, day):
    shots = range(len(inputs.schedule(day)[1]))
    cuts = {}
    drives = {}
    seen = []
    shifted = []
    for i in shots:
        *pp, v, r = inputs.files(root, day, i)
        x = np.array([band(np.fromfile(p, "<f4")) for p in pp])
        voltage = band(np.fromfile(v, "<f4"))
        dist = np.fromfile(r, "<f8")
        h = s = 0
        for j in range(16):
            start = 100000 + j * 25000
            at = start + round(dist[j // 4] * 100000 / 1450)
            cuts[i, j] = x[:, at : at + 25000]
            w = voltage[start : start + 25000]
            drives[i, j] = w

            def match(offset, w=w, at=at, x=x):
                return sum(peak(w, z, at + offset) >= 0.15 for z in x) >= 3

            h += int(match(0))
            s += int(match(13700))
        seen.append(h)
        shifted.append(s)
    print(day, "support/16", *seen, "sham/16", *shifted)
    flagged = []
    for same in (True, False):
        peaks = [
            cross(drives[i, j], drives[b, j + 8])
            for i, b in product(shots, repeat=2)
            if (i == b) == same
            for j in range(8)
        ]
        bad = sum(z > 0.10 for z in peaks)
        flagged.append((bad, len(peaks)))
        print(
            "drive",
            "same" if same else "cross",
            bad,
            len(peaks),
            "max",
            f"{max(peaks):.6f}",
        )
    return cuts, usable(seen, sum(shifted), flagged)


MODES = ("raw", "equal", "weak")


def reconstruct(cuts, n):
    table = {}
    for (a, j), x in cuts.items():
        table["single", a, a, j] = rebuild(x, None, "single")
        if j < 8:
            for b in range(n):
                for m in MODES:
                    table[m, a, b, j] = rebuild(x, cuts[b, j + 8], m)
    return table


def verify_day(table, issued, threshold):
    assert table.keys() == issued.keys()
    for key, s in table.items():
        vals, flags = issued[key]
        assert np.isfinite(s).all() and max(abs(np.array(s) - vals)) < 5.01e-10
        assert tuple(int(z > t) for z, t in zip(s, threshold, strict=True)) == flags
    print("verified scores and decisions", len(table))


def column(t, k, m, c=False):
    return [val[k] for (mode, a, b, j), val in t.items() if mode == m and (a != b) == c]


def calibrate(t):
    def edge(x):
        return sorted(x)[ceil(0.95 * len(x)) - 1]

    return [max(edge(column(t, k, m)) for m in ("single", *MODES)) for k in (0, 1)]


def breakdown(t, issued, k, cut, n):
    p = {key: value[0] for key, value in issued.items()}
    s = column(t, k, "single")
    rows = []
    for m in MODES:
        pos = column(t, k, m, True)
        same = column(t, k, m)
        top, h, u, v = best(pos, s, same)
        assert best(column(p, k, m, True), column(p, k, "single"), column(p, k, m))[
            1:
        ] == (h, u, v)
        print(
            ("four", "two")[k],
            m,
            "bound",
            f"{top:.6f}",
            h,
            len(pos),
            "alarms",
            u,
            len(s),
            v,
            len(same),
        )

        def rate(vals):
            return sum(float(x) > cut for x in vals) / len(vals)

        ranks = []
        for a, b in combinations(range(n), 2):
            for j in range(8):
                margin = [
                    t[m, i, z, j][k] - t[m, r, r, j][k]
                    for i, z in ((a, b), (b, a))
                    for r in (a, b)
                ]
                ranks.append(min(margin) > 0)
        rows.append([rate(pos), rate(s), rate(same), np.mean(ranks)])
    return np.array(rows)


def main(root, src):
    inputs.verify(src, (inputs.HERE / "calls.sha256").read_text().split()[0])
    byday = {d: {} for d in inputs.DATES}
    with src.open() as f:
        for day, m, a, b, j, x, y, p, q in list(csv.reader(f))[1:]:
            key = m, int(a), int(b), int(j)
            assert key not in byday[day]
            byday[day][key] = ([float(x), float(y)], (int(p), int(q)))
    support = []
    rates = []
    gains = []
    for day, issued in byday.items():
        cuts, ok = control(root, day)
        support.append(ok)
        n = len(inputs.schedule(day)[1])
        t = reconstruct(cuts, n)
        if day == "jan":
            threshold = calibrate(t)
        verify_day(t, issued, threshold)
        if day != "jan":
            crossed = [
                flags
                for (m, a, b, _), (_, flags) in issued.items()
                if m == "raw" and a != b
            ]
            gains.append(Fraction(sum(p - q for p, q in crossed), len(crossed)))
            rates.append(
                [breakdown(t, issued, k, cut, n) for k, cut in enumerate(threshold)]
            )
    print("equal dates: sensitivity, single alarm, same alarm, rectangle rate")
    means = np.mean(rates, axis=0)
    for k, sensor in enumerate(("four", "two")):
        for mode, row in zip(MODES, means[k], strict=True):
            print(sensor, mode, *(f"{v:.6f}" for v in row))
    success = all(passes(day[0][0, :3]) for day in rates)
    print(
        "support",
        all(support),
        "digital gate",
        success,
        "four added value",
        success and sum(gains) / len(gains) >= Fraction(1, 20),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
