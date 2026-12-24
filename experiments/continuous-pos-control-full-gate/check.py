"""Cross-check sixteen frozen draws with scalar histories and a second offset solver."""
from itertools import groupby
import math
from pathlib import Path
import runpy

REPLAY = runpy.run_path(str(Path(__file__).with_name("replay.py")))
PARENT = REPLAY["PARENT"]

import numpy as np


def reference_windows(tags):
    source = {}
    for tag in tags:
        block = 0
        ordered = []
        for index, row in enumerate(tag.rows):
            if not row.t_step_ok:
                block += 1
            ordered.append((block, row.label, index))
        candidates = [
            [index for _, _, index in entries]
            for (_, label), entries in groupby(ordered, key=lambda item: item[:2])
            if label == "baseline"
        ]
        if candidates:
            longest = max(candidates, key=len)
            if len(longest) >= 25:
                source.setdefault(tag.cluster, {})[tag.tag] = [tag.rows[i] for i in longest[:46]]
    return source


def generator(stream, replicate):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence((1417, stream, replicate))))


def reference_planted(windows, data, replicate, r):
    select = generator(0, replicate)
    thinning = generator(1, replicate)
    result = []
    for archive, (available, (groups, models), size) in enumerate(zip(windows, data, (7, 12, 9))):
        keys = sorted(available)
        choices = np.sort(select.choice(len(keys), size, replace=False))
        for index in choices:
            key = keys[index]
            design, endpoint = [], []
            for tag in sorted(available[key]):
                rows = available[key][tag]
                buzz = [item.buzz for item in rows]
                positives = [i for i, val in enumerate(buzz) if i >= 5 and val]
                for minute, uniform in zip(positives, thinning.random(len(positives))):
                    buzz[minute] = int(uniform < r)
                for i in range(5, len(rows)):
                    d1, d2, d5 = [max(0., rows[i - lag].depth) for lag in (1, 2, 5)]
                    design.append([
                        buzz[i - 1], buzz[i - 2], sum(buzz[i - 5:i - 2]) / 3,
                        math.log1p(d1), (d1 - d2) / 100, (d1 - d5) / 400, abs(d1 - d2) / 100,
                    ])
                    endpoint.append(buzz[i])
            model = models[key]
            coefficients = model.w[1:]
            offsets = []
            for b1, b2, b35, depth, v1, v4, av in design:
                features = np.array([b1, b2, b35, depth, (depth - model.mean_ld)**2, v1, v4, av])
                scaled = (features[model.keep] - model.mu) / model.sd
                offsets.append(max(-35., min(35., model.w[0] + math.fsum(scaled * coefficients))))
            result.append((archive, key, np.asarray(endpoint), np.asarray(offsets)))
    return result


def probability(z):
    return 1 / (1 + np.exp(-np.minimum(np.maximum(z, -35.), 35.)))


def fit_offset(z, y):
    low, high = -float(len(y)), float(len(y))
    for _ in range(60):
        mid = (low + high) / 2
        if math.fsum(probability(z + mid) - y) + mid > 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2


def logloss(values, y):
    p = np.minimum(np.maximum(values, 1e-12), 1 - 1e-12)
    return -math.fsum(math.log(p1 if label else 1 - p1) for p1, label in zip(p, y))


def reference_assess(rows, replicate):
    counts = []
    losses = []
    for i, (source, key, y, z) in enumerate(rows):
        p = probability(z)
        counts.append((sum(y), math.fsum(p), math.fsum(p * (1 - p))))
        other = [(y1, z1) for j, (s, _k, y1, z1) in enumerate(rows) if s == source and j != i]
        offset = fit_offset(np.concatenate([pair[1] for pair in other]),
                            np.concatenate([pair[0] for pair in other]))
        losses.append(logloss(p, y) - logloss(probability(z + offset), y))
    gain = math.fsum(losses) / sum(len(row[2]) for row in rows)
    o, e, v = zip(*counts)
    ratio = sum(o) < math.fsum(e)
    omission = all(sum(o) - o_i < math.fsum(e) - e_i for o_i, e_i in zip(o, e))
    z = [(o_i - e_i) / math.sqrt(v_i) for o_i, e_i, v_i in counts]
    observed = math.fsum(z)
    signs = generator(2, replicate).integers(0, 2, (4096, len(counts)))
    tail = sum(math.fsum(value if bit else -value for bit, value in zip(row, z))
               <= observed + 1e-12 for row in signs)
    p = (tail + 1) / 4097
    boot = generator(3, replicate).integers(0, len(counts), (1000, len(counts)))
    values = sorted(sum(o[i] for i in row) / math.fsum(e[i] for i in row) for row in boot)
    floor = int(.975 * (len(values) - 1))
    upper = values[floor] + (.975 * (len(values) - 1) - floor) * (values[floor + 1] - values[floor])
    return (ratio, p < .05, upper < 1, omission, gain > 0), p, upper, gain, o, e, v


def main():
    args = REPLAY["arguments"]()
    sources = REPLAY["load_sources"](args)
    ref_windows = [reference_windows(tags) for tags in sources]
    data = REPLAY["prepare"](sources)
    for index, (windows, (groups, models)) in enumerate(zip(ref_windows, data)):
        assert sorted(windows) == sorted(groups)
        for key, cluster in windows.items():
            actual = {window.tag: window for window in groups[key]}
            assert sorted(cluster) == sorted(actual)
            for tag, rows in cluster.items():
                expected = [(row.buzz, row.depth) for row in rows]
                np.testing.assert_array_equal(actual[tag].buzz, [pair[0] for pair in expected])
                assert len(actual[tag].features) == len(rows) - 5
        print(f"Window reconstruction {index + 1}: {len(windows)} clusters")
    largest = 0.
    for replicate in range(8):
        panel = REPLAY["panel_draw"](data, replicate)
        resamples = REPLAY["samples"](replicate, len(panel))
        for r in (1., .75):
            expected = reference_planted(ref_windows, data, replicate, r)
            actual = REPLAY["plant_and_predict"](panel, r)
            for item, ref in zip(actual, expected):
                assert item[:2] == ref[:2]
                np.testing.assert_array_equal(item[2], ref[2])
                np.testing.assert_allclose(item[3], ref[3], atol=1e-12, rtol=0)
            ref = reference_assess(expected, replicate)
            comparison = REPLAY["assess"](actual, resamples)
            assert ref[0] == comparison[0]
            np.testing.assert_allclose(ref[1:4], comparison[1:4], atol=1e-12, rtol=0)
            np.testing.assert_allclose(ref[4:], comparison[4:], atol=1e-12, rtol=0)
            largest = max(largest, abs(ref[3] - comparison[3]))
    print(f"Checked 16 paired decisions and all five conditions; maximum loss-gain difference {largest:.3g}")


if __name__ == "__main__":
    main()
