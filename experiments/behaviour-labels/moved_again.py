"""A second rule for where the tag moved on the whale. Written after seeing the data, so not blind.

    python3 moved_again.py S06_FOLDER

Compares the median resting posture at the surface before and after each dive. Prints totals only."""
import csv, sys
import numpy as np
from scipy.ndimage import median_filter, percentile_filter, uniform_filter1d as mean
import labels

STEP_DEG = 10       # neighbouring rests that differ by this much, and do not come back, are a step
BOUT_S = 200        # shortest rest used for a step
unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
angle = lambda a, b: float(np.degrees(np.arccos(np.clip(unit(a) @ unit(b), -1, 1))))
UP = np.array([0, 0, 1.])


def load(folder, tag):
    """Depth and direction of gravity, one row per second on the whale."""
    raw, fs = labels.read(folder, tag)
    p, A = raw["p"], raw["Aw"].copy()
    p = labels.fill(p, ~np.isfinite(p) | (p < -5) | (p > 1300))
    p = median_filter(p, int(5 * fs) | 1)
    A = labels.fill(A, ~np.isfinite(A).all(1))
    on, off = (int(labels.TAGS[tag][k]) for k in ("on_whale_s", "off_whale_s"))
    a, b = int(on * fs), min(int(off * fs), len(p))
    n = int((b - a) // fs)
    edge = np.round(np.arange(n + 1) * fs).astype(int)
    second = lambda x: (np.add.reduceat(x[a:a + edge[-1]], edge[:-1], axis=0).T / np.diff(edge)).T
    P = second(p)
    low = P[:n // 5 * 5].reshape(-1, 5).min(1)
    zero = np.clip(percentile_filter(low, 2, size=361, mode="nearest"), -3, 1.5)
    return on, P - np.interp(np.arange(n), np.arange(len(low)) * 5 + 2.5, zero), unit(second(A))


def rests(P, g):
    """(start, end, seconds used, median posture) of each stay between dives below 10 m."""
    smooth, edges, out = unit(mean(g, 10, axis=0)), [0], []
    for a, b in labels.runs(P > 10):
        edges += [a, b]
    edges.append(len(P))
    for a, b in zip(edges[::2], edges[1::2]):
        i = np.arange(a + 20 * (a > 0), b - 20 * (b < len(P)))
        if len(i) < 60:
            continue
        i = i[(P[i] < 2) & (smooth[i, 2] > .5)]
        if len(i) >= 60:
            out.append((a, b, len(i), unit(np.median(g[i], 0))))
    return out


def mark(P, g):
    """Seconds in a dive with a step, or between steps with a posture more than TILT_DEG off level."""
    every = rests(P, g)
    big, steps = [r for r in every if r[2] >= BOUT_S], []
    for i, (x, y) in enumerate(zip(big, big[1:])):
        size = angle(x[3], y[3])
        back = i + 2 < len(big) and angle(big[i + 2][3], x[3]) < size / 2
        if size >= STEP_DEG and not back:
            steps.append((x[1], y[0], size))
    marked, tilted = np.zeros(len(P), bool), np.zeros(len(P), bool)
    edges = [0] + [v for s in steps for v in s[:2]] + [len(P)]
    for a, b in zip(edges[::2], edges[1::2]):
        part = [r for r in every if a <= r[0] and r[1] <= b]
        if part:
            off = angle(sum(min(r[2], 600) * r[3] for r in part), UP)
            marked[a:b], tilted[a:b] = off > labels.TILT_DEG, 7.5 < off <= labels.TILT_DEG
    for a, b, _ in steps:
        marked[a:b] = True
    return steps, marked, tilted


def main(folder):
    card = {t: [] for t in labels.TAGS}
    for r in csv.DictReader(open(labels.HERE / "bouts.csv")):
        if r["tag_position"] == "moved":
            card[r["tag"]].append((int(r["start_s"]), int(r["end_s"])))
    total = np.zeros(4)
    print("tag, hours marked here, hours moved in bouts.csv, both, hours 7.5 to 15 degrees off | steps: last second before, first second after, degrees")
    for tag in sorted(labels.TAGS):
        on, P, g = load(folder, tag)
        steps, marked, tilted = mark(P, g)
        first = np.zeros(len(P), bool)
        for a, b in card[tag]:
            first[max(a - on, 0):max(b - on, 0)] = True
        row = np.array([marked.sum(), first.sum(), (marked & first).sum(), tilted.sum()]) / 3600
        total += row
        if row.any():
            print(tag, *(f"{v:.2f}" for v in row), "|", "; ".join(f"{a + on} {b + on} {d:.0f}" for a, b, d in steps))
    print("all", *(f"{v:.1f}" for v in total))


if __name__ == "__main__":
    main(sys.argv[1])
