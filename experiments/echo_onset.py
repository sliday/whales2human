from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


def recording(directory):
    manifest = Path(__file__).with_name("sonar-prefix") / "inputs.sha256"
    files = {
        name: digest
        for digest, name in (
            line.split() for line in manifest.read_text().splitlines() if line.strip()
        )
    }
    tables = []
    for stem, field in (("echo", "echo"), ("data", "whale")):
        path = directory / f"sw17_196a_{stem}.mat"
        if sha256(path.read_bytes()).hexdigest() != files[path.name]:
            raise ValueError(f"Wrong release for {path.name}")
        tables.append(loadmat(path, simplify_cells=True)[field])
    if not all(len(rows) == 27 for rows in tables):
        raise ValueError("Expected 27 dive records")
    for d, (e, w) in enumerate(zip(*tables), 1):
        times = w["CLclean"]
        if not (
            e["dive_no"] == w["dive_no"] == d
            and np.array_equal(e["CLclean"], times)
            and np.all(np.diff(times) > 0)
        ):
            raise ValueError(f"Clock mismatch in dive {d}")
        traces = e["prey"]
        if np.isscalar(traces):
            if not np.isnan(traces):
                raise ValueError("Unexpected trace field")
            traces = []
        yield d, times, traces, w


def match(t, traces, w):
    onsets = np.zeros(t.size, int)
    ends = np.zeros_like(onsets)
    for trace in traces:
        first, last = t.searchsorted(trace[[0, -1], 0])
        onsets[first] += 1
        ends[last] += 1
    total = onsets.cumsum() - ends.cumsum() + ends
    old = total - onsets
    regular = np.isin(t, w["CLreg"])
    gaps = np.diff(t) * 1000
    bad = (gaps < 150) | (gaps > 1500)
    good = (
        np.flatnonzero(
            (np.convolve(regular.astype(int), np.ones(7), "valid") == 7)
            & (np.convolve(bad, np.ones(6), "valid") == 0)
        )
        + 3
    )
    starts = good[onsets[good] > 0]
    controls = good[onsets[good] == 0]
    prev = np.convolve(gaps, np.ones(3) / 3, "valid")
    features = np.column_stack(
        (
            np.interp(t, w["CLreg"], w["CLreg_depth"]),
            w["pitch_per_click"],
            np.r_[np.zeros(3), prev],
            np.r_[0, gaps],
        )
    )
    # Negative values mean shortening. The third column is entirely before onset.
    change = np.zeros((len(t), 3))
    change[good] = np.column_stack(
        (
            prev[good] - prev[good - 3],
            gaps[good] - gaps[good - 1],
            gaps[good - 1] - gaps[good - 2],
        )
    )
    matched = {}
    for rule, counts, scale in [
        ("old", old, 1),
        ("total", total, 1),
        ("tight", old, 0.5),
    ]:
        free = np.ones(t.size, bool)
        pairs = {}
        for i in starts:
            lo, hi = np.searchsorted(t[controls], [t[i] - 90, t[i] + 90], side="left")
            pool = controls[max(lo - 1, 0) : hi + 1]
            dt = abs(t[pool] - t[i])
            pool = pool[free[pool] & (dt >= 5) & (dt <= 90) & (old[pool] == counts[i])]
            delta = (features[pool] - features[i]) / [30, 10, 25, 25]
            cost = np.where((abs(delta) <= scale).all(1), (delta**2).sum(1), np.inf)
            if np.isfinite(cost).any():
                j = pool[cost.argmin()]
                free[j] = False
                pairs[i] = (j, change[i] - change[j])
        matched[rule] = pairs
    shared = matched["old"].keys() & matched["total"].keys()
    for rule in ["old", "total"]:
        matched["shared_" + rule] = {i: matched[rule][i] for i in sorted(shared)}
    return np.count_nonzero(onsets), len(starts), matched


def main(directory):
    results = {}
    print("dive traces starts eligible rule matched mean3_ms")
    for d, t, traces, w in recording(directory):
        if not len(traces):
            print(d, "no trace arrays")
            continue
        n, m, sets = match(t, traces, w)
        for rule, pairs in sets.items():
            a = np.array([v for j, v in pairs.values()])
            print(
                d,
                len(traces),
                n,
                m,
                rule,
                len(a),
                round(a[:, 0].mean(), 4) if len(a) else "NA",
            )
            if len(a):
                results.setdefault(rule, []).append(a)
            if "--pairs" in sys.argv:
                for i, (j, v) in pairs.items():
                    print("pair", rule, d, t[i], t[j], *v)
    print("rule dives pairs pooled3 mean3 mean1 lead lower upper omit_min omit_max")
    for rule, groups in results.items():
        means = np.array([a.mean(0) for a in groups])
        effect = means[:, 0]
        omit = (effect.sum() - effect) / (len(effect) - 1)
        boot = np.random.default_rng(77).choice(effect, (10000, len(effect))).mean(1)
        pooled = np.concatenate(groups)
        print(
            rule,
            len(groups),
            len(pooled),
            *np.round(
                [
                    pooled[:, 0].mean(),
                    *means.mean(0),
                    *np.percentile(boot, [2.5, 97.5]),
                    omit.min(),
                    omit.max(),
                ],
                5,
            ),
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
