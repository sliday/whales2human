"""Norway transfer. Infer bearings separately on two four-channel buoys."""

from collections import Counter, defaultdict
from bisect import bisect_left, bisect_right
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy import signal, ndimage

MS = 100
HERE = Path(__file__).resolve().parents[1]
CHANNELS = ("A", "B", "C", "Top")


def events(raw):
    # #29 direction test. Shorten local maximum radius to two milliseconds.
    y = signal.sosfilt(
        signal.butter(4, (3000, 20000), btype="bandpass", fs=100000, output="sos"), raw
    )
    rms = np.sqrt(np.maximum(ndimage.uniform_filter1d(y[0] ** 2, 30), 0))
    floor = [np.median(rms[k - 50000 : k]) for k in range(50000, len(rms), 5000)]
    peaks = np.flatnonzero(rms == ndimage.maximum_filter1d(rms, 401))
    times = []
    delays = []
    for i in peaks:
        if i < 50020 or i >= len(rms) - 1500 or rms[i] < 3.5 * floor[(i - 50020) // 5000]:
            continue
        pos = [0]
        template = y[0, i - 120 : i + 120]
        for ch in y[1:]:
            w = ch[i - 152 : i + 152]
            cc = np.correlate(w, template)
            j = cc.argmax()
            if cc[j] < 0.60 * np.linalg.norm(template) * np.linalg.norm(w[j : j + 240]):
                break
            pos.append(j - 32)
        if len(pos) != 4:
            continue
        vector = pos - np.mean(pos)
        if not 16 <= np.linalg.norm(vector) <= 22:
            continue
        if any(np.linalg.norm(vector - v) <= 4 for v in delays[bisect_left(times, i - 4000) :]):
            continue
        times.append(int(i))
        delays.append(vector)
    return np.array(times, dtype=int), np.array(delays).reshape(-1, 4)


def support(t, d):
    result = []
    for i, s in enumerate(t):
        k = np.arange(bisect_left(t, s - 300000), bisect_right(t, s + 300000))
        rel = t[k] - s
        result.append(rel[(abs(rel) > 4000) & (np.linalg.norm(d[k] - d[i], axis=1) <= 4)])
    return result


def match(a, b):
    t, d = a
    u, e = b
    p, q = support(t, d), support(u, e)
    links = []
    for i, ti in enumerate(t):
        if len(p[i]) < 2:
            continue
        for j in range(bisect_left(u, ti - 85000), bisect_right(u, ti + 85000)):
            if len(q[j]) < 2:
                continue
            dif = q[j][None, :] - p[i][:, None]

            def hits(offset):
                # Ordered matching prevents double credit even if two supports compete.
                left, right = np.nonzero(abs(dif - offset) <= 400)
                prev_a = prev_b = -1
                n = 0
                for lft, rgt in zip(left, right):
                    if lft > prev_a and rgt > prev_b:
                        n += 1
                        prev_a, prev_b = lft, rgt
                return n

            same, shift = hits(0), hits(5000)
            if max(same, shift) >= 2:
                links.append((i, j, same, shift))
    return links


def analyze(views, links, required, control):
    good = [(i, j) for i, j, n, decoy in links if (decoy if control else n) >= required]
    x, y = Counter(i for i, j in good), Counter(j for i, j in good)
    eligible = [(i, j) for i, j in good if x[i] == y[j] == 1]
    count = Counter(links=len(eligible), timing=0, directions=0, isolated=0)
    found = []
    for side in [0, 1]:
        t, d = views[side]
        u, e = views[1 - side]
        seq = sorted((p[side], p[1 - side]) for p in eligible)
        for k, (i, j) in enumerate(seq):
            for m, n in seq[k + 1 :]:
                if t[m] - t[i] > 1000:
                    break
                if t[m] - t[i] <= 200 or abs(u[n] - u[j]) < 3000:
                    continue
                count["timing"] += 1
                if min(np.linalg.norm(d[i] - d[m]), np.linalg.norm(e[j] - e[n])) < 10:
                    continue
                count["directions"] += 1
                if any(np.sum(abs(u - u[h]) < 3000) > 1 for h in (j, n)):
                    continue
                count["isolated"] += 1
                found.append((t[i], side, i, j, m, n))
    used = set()
    out = []
    for tick, side, i, j, m, n in sorted(found):
        pair = {(side, i), (side, m), (1 - side, j), (1 - side, n)}
        if used.intersection(pair):
            continue
        used.update(pair)
        t, u = views[side][0], views[1 - side][0]
        out.append(dict(side=side, near=t[i], near2=t[m], far=u[j], far2=u[n]))
    count["kept"] = len(out)
    return count, out


def minute(task):
    directory, keys, h = task
    day = keys[0][:10]
    start = int(keys[0].split("_")[2])
    views = []
    data = []
    for key in keys:
        raw = np.load(directory / (key + ".npy"), allow_pickle=False)
        assert raw.shape == (4, 6000000) and sha256(raw.tobytes()).hexdigest() == h[key]
        views.append(events(raw))
        data.append(raw[0].copy())
    links = match(*views)
    report = dict(day=day, start=start, first=len(views[0][0]), other=len(views[1][0]))
    out = []
    waves = {}
    for name, required, ctrl in [("primary", 3, False), ("decoy", 3, True), ("two", 2, False)]:
        cnt, cases = analyze(views, links, required, ctrl)
        report.update({name + "_" + k: v for k, v in cnt.items()})
        for case in cases:
            r = dict(day=day, start=start, rule=name, **case)
            for label, ch in [("near", r["side"]), ("far", 1 - r["side"])]:
                if ch not in waves:
                    sos = signal.butter(4, (2000, 20000), btype="bandpass", fs=100000, output="sos")
                    waves[ch] = signal.sosfiltfilt(sos, data[ch])
                y = waves[ch]
                i = r[label]
                k = i - 50 + abs(y[i - 50 : i + 51]).argmax()
                for ms in [12, 6]:
                    z = y[k - ms * MS : k + ms * MS + 1]
                    ac = np.correlate(z, z, "full")[len(z) - 1 + 100 : len(z) + 1000]
                    r[label + str(ms)] = int(abs(ac).argmax() + 100)
            out.append(r)
    return report, out


def main(root, out):
    paths = [line.split() for line in (HERE / "array-pace.sha256").read_text().splitlines()]
    h = {p: s for s, p in paths}
    groups = defaultdict(list)
    for p in h:
        f, buoy, k, _ = p.split("_")
        groups[f, int(k)].append(p)
    tasks = [(root / "buoys", sorted(keys), h) for _, keys in sorted(groups.items())]
    assert len(tasks) == 16 and all(len(k) == 2 for _, k, h in tasks)
    summary = []
    allcases = []
    with ProcessPoolExecutor(2) as pool:
        for report, cases in pool.map(minute, tasks):
            summary.append(report)
            allcases.extend(cases)
    for date in sorted({r["day"] for r in summary}) + ["all"]:
        print(
            date,
            {
                k: sum(r[k] for r in summary if date == "all" or r["day"] == date)
                for k in list(report)[2:]
            },
        )
    print("cases", allcases)
    for filename, rows in [("buoy-minutes.csv", summary), ("buoy-cases.csv", allcases)]:
        with (out / filename).open("w", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=list(rows[0])
                if rows
                else "day start rule side near near2 far far2 near12 near6 far12 far6".split(),
            )
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
