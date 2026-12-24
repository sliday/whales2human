"""T-2574. Run with python3 -I experiments/hawaii-neighbour/score.py. Add --cases for individual errors."""

import csv
import hashlib
import importlib.util
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import log
from pathlib import Path
from statistics import median

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BIN, MS = 1_000_000, 20_000  # 10 s in time ticks, 1 ms in delay ticks
FILES = {
    "beat-pace-trains.txt": "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398",
    "beat_pace.py": "363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2",
    "hawaii-coda-effect-clicks.txt": "3851cb7e8315a95fc26818d81e75218a1eb765d272f47a72d2602bb289952b93",
    "hawaii-coda-effect-detections.csv": "85209eb8d27aaa40946683d54ae32dab389302ac045e5b0bece9205d348ee071",
}


def inputs():
    for name, sha in FILES.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"Version mismatch for {name}")
    spec = importlib.util.spec_from_file_location("bp", ROOT / "beat_pace.py")
    bp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bp)
    return bp


def primary():
    days = defaultdict(list)
    for line in (ROOT / "beat-pace-trains.txt").read_text().splitlines():
        left, right = line.split(" | ")
        day, name, *ticks = left.split()
        start, *delays = right.split()
        way = {int(start) + i: int(d) for i, d in enumerate(delays) if d != "-"}
        days[day].append((name, np.cumsum(list(map(int, ticks))).tolist(), way))
    for day, tracks in days.items():
        yield day, day, tracks


def challenge(bp, cutoff=None):
    with (ROOT / "hawaii-coda-effect-detections.csv").open() as f:
        meta = {r["date"] + "-" + r["detection"]: r for r in csv.DictReader(f)}
    tables = {}
    for line in (ROOT / "hawaii-coda-effect-clicks.txt").read_text().splitlines():
        key, sha, *rows = line.split()
        x = np.array([r.split("/") for r in rows], dtype=np.int64).reshape(-1, 2)
        x[:, 0] = x[:, 0].cumsum()
        if sha != meta[key]["table_sha256"] or hashlib.sha256(x.astype("<i4").tobytes()).hexdigest() != sha:
            raise SystemExit(f"Bad decoded table {key}")
        if key[:10] not in ("2017-07-15", "2017-09-19"):
            assert meta[key]["by_encounter"] == "held out"
            tables[key] = x
    # Join by date or by encounter, including transitive links.
    group = {k: k[:10] for k in tables}
    for key in tables:
        dates = {group[k] for k in tables if meta[k]["encounter"] == meta[key]["encounter"]}
        group = {k: min(dates) if v in dates else v for k, v in group.items()}
    for key, x in tables.items():
        if cutoff is not None:
            x = x[x[:, 0] < cutoff]
        tracks = []
        for n, idx in enumerate(bp.follow(x[:, 0] / 1e5, x[:, 1] / 1e4)):
            t, z = x[idx].T
            bins = t // BIN
            way = {int(b): int(2 * np.median(z[bins == b])) for b in np.unique(bins)}
            tracks.append((str(n), t[np.r_[True, np.diff(t) > 3000]].tolist(), way))
        yield group[key], key, tracks


def available(t):
    """Earliest boundary at which being in the upstream track file is guaranteed."""
    gaps = [b - a for a, b in zip(t, t[1:])]
    starts = Counter()
    for k in range(len(gaps) - 5):
        m = median(gaps[max(k - 5, 0):k + 6])
        if 30_000 < m < 200_000 and 4 * abs(gaps[k] - m) < m:
            starts[t[k] // BIN] += 1
            if starts[t[k] // BIN] == 5 and len(t) >= 18:
                return t[max(k + 6, 17)] // BIN + 1
    return None


@dataclass
class History:
    name: str
    old: float
    last: float
    delay: tuple
    gaps: np.ndarray


def histories(tracks, counts):
    past, observed = defaultdict(list), {}
    for name, ticks, way in tracks:
        first = available(ticks)
        by_bin = defaultdict(list)
        for t in ticks:
            by_bin[t // BIN].append(t)
        for b, clicks in by_bin.items():
            gaps = [v - u for u, v in zip(clicks, clicks[1:]) if 30_000 <= v - u <= 200_000]
            if len(gaps) >= 8:
                lo, hi = np.percentile([log(g / 1e5) for g in gaps], [25, 75])
                observed[name, b] = hi - lo
        for b in by_bin:
            if b < 1 or (name, b) not in observed:
                continue
            counts["last"] += 1
            if (name, b - 1) not in observed or b not in way or b - 1 not in way:
                counts["one"] += 1
            elif first is None or b + 1 < first:
                counts["early"] += 1
            else:
                past[b + 1].append(History(name, observed[name, b - 1], observed[name, b],
                                          (way[b - 1], way[b]), np.diff(by_bin[b - 1] + by_bin[b])))
    return past, observed


def copy(a, b):
    # Any alignment of contiguous strings. Only gaps from the past 20 seconds.
    hit = np.abs(a.gaps[:, None] - b.gaps) < 150
    for lag in range(12 - len(a.gaps), len(b.gaps) - 11):
        d = hit.diagonal(lag)
        if d.sum() >= 10 and np.convolve(d, np.ones(12), "valid").max() >= 10:
            return True
    return False


def distance(a, b):
    return tuple(abs(x - y) for x, y in zip(a.delay, b.delay))


def select(b, tracks, counts):
    rank = sorted([(distance(a, b)[1], a) for a in tracks if min(distance(a, b)) >= MS],
                  key=lambda row: row[0])
    if len(rank) < 2:
        counts["few"] += 1
        return
    near, a = rank[0]
    far, c = rank[-1]
    if near == rank[1][0] or far == rank[-2][0] or far - near < MS or min(distance(a, c)) < MS:
        counts["rank"] += 1
        return
    pairs = list(combinations((a, b, c), 2))
    if any(copy(x, y) for x, y in pairs):
        counts["copy"] += 1
        return
    wide = min(min(distance(x, y)) for x, y in pairs) >= 2 * MS and distance(a, b)[0] < distance(c, b)[0]
    return a, c, wide


def errors(y, b, a, c):
    near, far = 0.9 * b.last + 0.1 * a, 0.9 * b.last + 0.1 * c
    return np.abs(y - np.array([b.last, (b.old + b.last) / 2, near, far, (near + far) / 2]))


def evaluate(tables):
    counts, rows = defaultdict(Counter), defaultdict(list)
    for group, key, tracks in tables:
        n = counts[group]
        n["tracks"] += len(tracks)
        n["clicks"] += sum(len(t) for _, t, _ in tracks)
        past, observed = histories(tracks, n)
        for j in sorted(past):
            for b in past[j]:
                selected = select(b, past[j], n)
                if selected is None:
                    continue
                a, c, wide = selected
                side = "higher" if a.last > c.last else "lower"
                n[side] += 1
                label = f"{key} t={10*j} B/A/C={b.name}/{a.name}/{c.name}"
                y = observed.get((b.name, j))
                if y is None:
                    n["missing_" + side] += 1
                    if "--cases" in sys.argv:
                        print(label, "missing")
                    continue
                err = errors(y, b, a.last, c.last)
                later = None
                if (a.name, j + 1) in observed and (c.name, j + 1) in observed:
                    later = errors(y, b, observed[a.name, j + 1], observed[c.name, j + 1])
                rows[group].append((err, wide, later, label))
                if "--cases" in sys.argv:
                    print(label, "old,B,A,C,target", b.old, b.last, a.last, c.last, y, "errors", *err)
    return counts, rows


def gain(m):
    return np.array([100 * (1 - m[2] / v) if v else -np.inf for v in m])


def summary(tables):
    counts, rows = evaluate(tables)
    supported = []
    print("Errors in order persistence, two-bin, near, far, scene")
    for group, n in counts.items():
        attempted = n["higher"] + n["lower"]
        qualified = n["last"] - n["one"] - n["early"]
        assert qualified == n["few"] + n["rank"] + n["copy"] + attempted
        assert attempted == len(rows[group]) + n["missing_lower"] + n["missing_higher"]
        print(group, dict(n), "qualified", qualified, "attempted", attempted, "scored", len(rows[group]))
        if not rows[group]:
            continue
        e = np.array([r[0] for r in rows[group]])
        delta = e[:, 2] - e[:, 4]
        print("  MAE", e.mean(axis=0), "wins/losses/ties", sum(delta < 0), sum(delta > 0), sum(delta == 0))
        print("  largest excess", delta.max(), rows[group][delta.argmax()][3])
        if len(e) >= 20:
            supported.append(group)
    print("Totals", dict(sum(counts.values(), Counter())), "supported", supported)
    print("Groups", len(counts), "scored", sum(map(len, rows.values())))
    if not supported:
        print("Insufficient support")
        return
    means = np.array([np.mean([r[0] for r in rows[g]], axis=0) for g in supported])
    avg = means.mean(axis=0)
    print("Equal-group MAE", avg, "gains (%)", gain(avg))
    if len(means) < 3:
        print("Insufficient support")
    else:
        omit = np.array([gain(np.delete(means, i, axis=0).mean(axis=0)) for i in range(len(means))])
        print("Omission min", omit.min(axis=0), "max", omit.max(axis=0))
        ok = gain(avg)[4] >= 1 and np.delete(np.vstack([omit, gain(avg)]), 2, axis=1).min() > 0
        print("Passed" if ok else "Failed")
    for test in ("wide", "matched", "later"):
        values, sizes = [], []
        for g in supported:
            subset = [later if test == "later" else err for err, wide, later, _ in rows[g]
                      if (wide if test == "wide" else later is not None)]
            sizes.append(len(subset))
            if subset:
                values.append(np.mean(subset, axis=0))
        if values:
            m = np.mean(values, axis=0)
            print(test, sizes, "near", m[2], "scene", m[4], "gain (%)", gain(m)[4])
        else:
            print(test, "no cases")


if __name__ == "__main__":
    np.set_printoptions(precision=9)
    tracker = inputs()
    print("Primary")
    summary(primary())
    print("Challenge")
    summary(challenge(tracker))
