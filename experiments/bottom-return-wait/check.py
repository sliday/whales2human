"""Recount chronology by direct mark lookup and re-fit the primary contrast."""
from collections import Counter, defaultdict
from hashlib import sha256
import os
from pathlib import Path
import sys

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.linalg import lstsq


def read(root, stem, variable, digest):
    file = root / f"sw17_196a_{stem}.mat"
    assert sha256(file.read_bytes()).hexdigest() == digest
    return loadmat(file, squeeze_me=True, struct_as_record=False)[variable]


def pitch_controls(pitch, k):
    time = np.linspace(-10, 0, 251)
    v = pitch[k - 250:k + 1]
    best_sse = np.inf
    results = []
    for rate in np.arange(10, 31, 2) / 100:
        angle = 2 * np.pi * rate * time
        design = np.stack([time * 0 + 1, time, np.cos(angle), np.sin(angle)], axis=1)
        c = lstsq(design, v, lapack_driver="gelsd")[0]
        sse = sum((v - design @ c) ** 2)
        best_sse = min(sse, best_sse)
        results.append((sse, c, rate))
    c, rate = next((c, rate) for sse, c, rate in results if sse <= best_sse + 1e-12)
    return [*c, np.linalg.norm(c[-2:]), rate]


def independent_rows(root):
    click = read(root, "data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    motion = read(root, "dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6")
    return_marks = read(root, "echo", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf")
    assert len(click) == len(motion) == len(return_marks) == 27
    order = []
    panel = defaultdict(list)
    for dive_id, (w, d, e) in enumerate(zip(click, motion, return_marks), 1):
        assert w.dive_no == e.dive_no == dive_id and d.name == "sw17_196a"
        assert np.array_equal(w.dive_oldno, e.dive_oldno)
        t = np.array(sorted(float(v) for v in np.atleast_1d(w.CLclean) if np.isfinite(v)))
        s = np.array(sorted(float(v) for v in np.atleast_1d(e.CLclean) if np.isfinite(v)))
        if len(set(t)) != len(t) or len(set(s)) != len(s):
            continue
        bottom = np.atleast_1d(e.bottom)
        if bottom.dtype.kind != "O":
            assert not len(bottom) or np.isnan(bottom).all()
            continue
        by_click = defaultdict(dict)
        for j, track in enumerate(bottom.ravel(), 1):
            if not np.size(track):
                continue
            for k, raw in enumerate(np.atleast_2d(track), 1):
                emission, delay = raw[:2]
                if not np.isfinite(emission) or not np.isfinite(delay) or delay <= 0:
                    continue
                a = np.flatnonzero(np.abs(t - emission) <= .001)
                b = np.flatnonzero(np.abs(s - emission) <= .001)
                if len(a) == len(b) == 1 and abs(t[a[0]] - s[b[0]]) <= .001:
                    by_click[a[0]].setdefault((emission, delay), (b[0], j, k))
        start, end = d.dive_start, d.dive_end
        for i in sorted(by_click):
            table = by_click[i]
            if len(table) != 1:
                continue
            (emission, delay), (b, track, knot) = next(iter(table.items()))
            if not (0 < i < len(t) - 1 and 0 < b < len(s) - 1):
                continue
            if any(abs(t[i + j] - s[b + j]) > .001 for j in (-1, 0, 1)):
                continue
            arrival = emission + delay
            window = list(t[i - 1:i + 2]) + list(s[b - 1:b + 2]) + [arrival]
            if min(window) < start + 30 or max(window) >= end - 30:
                continue
            pre, post = t[i] - t[i - 1], t[i + 1] - t[i]
            if min(pre, post) < .2 or max(pre, post) > 2.5:
                continue
            order.append((dive_id, i + 1, track, knot, arrival - t[i + 1]))
            if min(pre, post) < .3 or arrival - t[i] > .29 or min(i, b) < 5:
                continue
            former, mirrored = t[i - 5:i], s[b - 5:b]
            past = np.diff(former)
            if (min(former[0], mirrored[0]) < start + 30 or max(former[-1], mirrored[-1]) >= end - 30
                    or max(abs(former - mirrored)) > .001 or min(past) < .2 or max(past) > 2.5):
                continue
            p, z = np.atleast_1d(d.pitch_data), np.atleast_1d(d.depth_data)
            if d.depth_fs != 25 or len(p) != len(z) or abs(len(p) - round((end - start) * 25) - 1) > 1:
                continue
            ii = [int(np.floor(25 * (t[i] - start + lag))) for lag in (-2, -.04, 0, .04, 2)]
            if not all(250 <= k < len(p) and k / 25 < end - start for k in ii):
                continue
            if not all(np.isfinite(p[k - 250:k + 1]).all() and np.isfinite(z[[k, k - 50]]).all()
                       and z[k] > 100 for k in ii):
                continue
            k = ii[2]
            features = [*np.log(past), *pitch_controls(p, k), z[k], z[k] - z[k - 50]]
            panel[dive_id, int((t[i] - start) // 120)].append([delay, post, pre, *features])
    return order, panel


def estimate(panel):
    panels = {k: np.array(v) for k, v in panel.items() if len(v) >= 4}
    totals = Counter()
    for (dive, _), values in panels.items():
        totals[dive] += len(values)
    panels = {k: v for k, v in panels.items() if totals[k[0]] >= 10}
    dives = {n for n, _ in panels}
    centered = np.concatenate([rows - rows.mean(axis=0) for rows in panels.values()])
    weights = np.concatenate([np.full(len(v), 1 / (len(dives) * totals[k[0]])) for k, v in panels.items()])
    weighted = centered * np.sqrt(weights)[:, None]
    controls = weighted[:, 3:]
    scales = np.linalg.norm(controls, axis=0)
    use = scales > 1e-12
    x = controls[:, use] / scales[use]
    delay = weighted[:, 0] - x @ lstsq(x, weighted[:, 0], cond=1e-10, lapack_driver="gelsd")[0]
    design = np.column_stack([x, weighted[:, 0]])
    slopes = lstsq(design, weighted[:, 1:3], cond=1e-10, lapack_driver="gelsd")[0][-1]
    return len(centered), len(dives), len(panels), np.linalg.norm(delay), slopes[0], slopes[1]


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: check.py INPUT_DIR")
    order, panel = independent_rows(Path(sys.argv[1]))
    late = [(sum(v[-1] > threshold for v in order),
             len({v[0] for v in order if v[-1] > threshold})) for threshold in (0, .01, .025)]
    worst = max(order, key=lambda v: v[-1])
    rem = min(late[1][0] - sum(v[0] == d and v[-1] > .01 for v in order) for d in range(1, 28))
    n, dives, cells, rms, post, pre = estimate(panel)
    print("Independent chronology:", len(order), "late and affected dives:", late, "minimum left:", rem)
    print("Largest reversal (dive click track knot margin):", worst)
    print(f"Independent landmark: {n} events, {dives} dives, {cells} cells; residual delay RMS {rms:.9f} s")
    print(f"Post {100*post:.9f}, pre {100*pre:.9f}, directional {100*(post-pre):.9f} ms per 100 ms")
    assert len(order) == 4523 and late == [(202, 21), (197, 20), (194, 20)] and rem == 155
    assert worst[:4] == (23, 69, 1, 2) and abs(worst[-1] - .4094348958606133) < 1e-9
    assert (n, dives, cells) == (2263, 20, 207)
    assert np.allclose([rms, post, pre], [.003239453, -.17043585381, .01746744954], rtol=0, atol=1e-8)


if __name__ == "__main__":
    main()
