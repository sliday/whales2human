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


def scenes(t, traces, knots_only):
    from collections import defaultdict

    returns = defaultdict(list)
    for x in traces:
        indices = t.searchsorted(x[:, 0])
        if not np.array_equal(t[indices], x[:, 0]) or np.any(np.diff(indices) <= 0):
            raise ValueError("Unexpected annotation times")
        if knots_only:
            for i, y in zip(indices, x[:, 1]):
                returns[i].append(y)
        else:
            for a, b in zip(indices, indices[1:]):
                for i in range(a, b):
                    returns[i].append(np.interp(t[i], x[:, 0], x[:, 1]))
            returns[indices[-1]].append(x[-1, 1])
    last = -np.inf
    for i in sorted(returns):
        y = sorted(returns[i])
        if len(y) < 3 or t[i] - last < 10:
            continue
        triple = np.diff([0, *y[:3]])
        if min(triple) >= 0.001:
            yield t[i], triple
            last = t[i]


def windows(t, snaps, lo, hi):
    gaps = np.diff(t)
    runs = np.column_stack([gaps[:-2], gaps[1:-1], gaps[2:]])
    valid = ((runs >= 0.001) & (runs <= 1)).all(axis=1)
    for start, pattern in snaps:
        allowed = valid & (t[:-3] >= start + lo) & (t[3:] <= start + hi)
        if allowed.any():
            yield pattern, runs[allowed]


def rotation_costs(rows, scaled):
    patterns = np.array([p for p, _ in rows])
    if scaled:
        patterns = patterns / patterns.sum(1, keepdims=True)
    costs = []
    for i, (_, block) in enumerate(rows):
        if scaled:
            block = block / block.sum(1, keepdims=True)
        distances = abs(block[:, None, :] - patterns).sum(2).min(0)
        # Shift k pairs window i with pattern i-k modulo the dive size.
        costs.append(distances[(i - np.arange(len(rows))) % len(rows)])
    return np.mean(costs, axis=0)


def main(directory):
    dives = list(recording(directory))
    for knots in [False, True]:
        rng = np.random.default_rng(42)
        samples = [(d, t, list(scenes(t, traces, knots))) for d, t, traces, _ in dives]
        print("knots only", knots, "scenes", sum(len(s) for _, _, s in samples))
        for lo, hi in [(30, 120), (120, 300)]:
            groups = []
            for d, t, s in samples:
                rows = list(windows(t, s, lo, hi))
                print("coverage", lo, d, len(s), len(rows))
                if len(rows) >= 3:
                    groups.append((d, rows))
            if len(groups) < 2:
                print("insufficient coverage", lo)
                continue
            for scaled in [False, True]:
                obs = []
                null = []
                draws = []
                for d, rows in groups:
                    v = rotation_costs(rows, scaled)
                    obs.append(v[0])
                    null.append(v[1:].mean())
                    draws.append(v[rng.integers(len(v), size=20000)])
                    print("dive", lo, scaled, d, len(rows), obs[-1], null[-1])
                effect = np.subtract(obs, null)
                omit = (effect.sum() - effect) / (len(effect) - 1)
                tail = (1 + sum(np.mean(draws, axis=0) <= np.mean(obs))) / 20001
                print(
                    "summary",
                    lo,
                    scaled,
                    len(groups),
                    sum(len(rows) for _, rows in groups),
                    np.mean(obs),
                    np.mean(null),
                    tail,
                    omit.min(),
                    omit.max(),
                )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
