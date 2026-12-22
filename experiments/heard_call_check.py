"""Second implementation of the heard-call test, written from heard-call-plan.md alone."""
import argparse
import csv
import hashlib
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Suspected tag release times in file seconds, from dive.py. Stop 30 s before each.
RELEASE = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485, "sw106a": 30655,
           "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}
SECOND = 10_000  # coda starts have at most four decimals, so whole ticks keep "13 s" exact
VALUES = [f"{kind} {2 * b}-{2 * b + 2} s" for kind in ("vigour", "rotation") for b in range(4)]
VALUES += ["vertical speed", "pitch", "net swing", "net roll"]
NAMES = VALUES + ["unusual " + v for v in VALUES]


def load_movement(path, tag):
    """Depth, pitch, roll and heading as columns, plus acceleration, all at 10 Hz."""
    data = loadmat(path, variable_names=["p", "pitch", "roll", "head", "A", "fs"])
    fs = float(data["fs"].item())
    track = np.column_stack([data[f].ravel() for f in ("p", "pitch", "roll", "head")] + [data["A"]])
    if fs != 10:
        for angle in (1, 2, 3):
            good = np.isfinite(track[:, angle])
            track[good, angle] = np.unwrap(track[good, angle])
        old = np.arange(len(track)) / fs
        new = np.arange(int(old[-1] * 10) + 1) / 10
        track = np.column_stack([np.interp(new, old, column) for column in track.T])
    return track[:10 * (RELEASE[tag] - 30)] if tag in RELEASE else track


def orientation(row):
    """Rotation matrix H(head) P(pitch) Q(roll); its first column is the body axis."""
    (cp, cr, ch), (sp, sr, sh) = np.cos(row[1:4]), np.sin(row[1:4])
    return (np.array([[ch, -sh, 0], [sh, ch, 0], [0, 0, 1]])
            @ np.array([[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]])
            @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]))


def angles(first, second):
    """Whole-body rotation, swing of the body axis and roll about it, in degrees."""
    whole = 2 * np.arcsin(min(1, np.linalg.norm(second - first) / np.sqrt(8)))
    swing = 2 * np.arcsin(min(1, np.linalg.norm(second[:, 0] - first[:, 0]) / 2))
    turn = first.T @ second
    roll = abs(np.arctan2(turn[2, 1] - turn[1, 2], turn[1, 1] + turn[2, 2]))
    return np.degrees([whole, swing, roll])


def movement(track, k):
    """The twelve values for time-zero sample k."""
    def vigour(a, b):
        steps = [track[i, 4:] - track[i - 1, 4:] for i in range(k + 10 * a + 1, k + 10 * b + 1)]
        return np.log(np.sqrt(np.mean([step @ step for step in steps])))

    def rotation(a, b):
        whole = angles(orientation(track[k + 10 * a]), orientation(track[k + 10 * b]))[0]
        return np.log(1 + whole / (b - a))

    values = []
    for measure in (vigour, rotation):
        before = np.mean([measure(a, a + 1) for a in range(-5, 0)])
        values += [measure(a, a + 2) - before for a in (0, 2, 4, 6)]
    depth, pitch = track[:, 0], track[:, 1]
    values.append((depth[k + 80] - depth[k]) / 8 - (depth[k] - depth[k - 50]) / 5)
    values.append(pitch[k + 1:k + 81].mean() - pitch[k - 49:k + 1].mean())
    values += list(np.log(1 + angles(orientation(track[k]), orientation(track[k + 80]))[1:]))
    return values


def covered(track, k):
    return k >= 130 and k + 80 < len(track) and np.isfinite(track[k - 130:k + 81]).all()


def direction(track, k):
    speed = (track[k, 0] - track[k - 50, 0]) / 5
    return 1 if speed > 0.3 else -1 if speed < -0.3 else 0


def candidates(cue, track, starts, ends):
    """Comparison moments for one cue that pass every rule except spacing, nearest first."""
    k = cue // (SECOND // 10)
    for away in range(13, 601):
        for t, j in ((cue - away * SECOND, k - 10 * away), (cue + away * SECOND, k + 10 * away)):
            if (covered(track, j) and direction(track, j) == direction(track, k)
                    and abs(track[j, 0] - track[k, 0]) <= max(5, 0.25 * track[k, 0])
                    and not np.any((starts <= t + 8 * SECOND) & (ends >= t - 3 * SECOND))):
                yield t


def find_sets(codas, track, count):
    """Kept cues of one tag as (table row, time-zero samples with the call first)."""
    starts, ends = np.array([c[0] for c in codas]), np.array([c[1] for c in codas])
    wearer = np.array([c[2] == "1.0" for c in codas])
    cues = []
    for start, _, focal, clicks, row in codas:
        if focal != "0.0" or clicks < 3:
            continue
        count["non-wearer codas"] += 1
        if np.any((starts < start) & (ends >= start - 3 * SECOND)):
            count["followed another coda within 3 s"] += 1
        elif np.any(wearer & (starts >= start) & (starts <= start + 8 * SECOND)):
            count["wearer coda within 8 s"] += 1
        elif not covered(track, start // (SECOND // 10)):
            count["no movement"] += 1
        elif cues and start - cues[-1][0] < 13 * SECOND:
            count["overlapped an earlier cue"] += 1
        else:
            cues.append((start, row))
    used = [start for start, _ in cues]
    waiting = [candidates(start, track, starts, ends) for start, _ in cues]
    chosen = [[] for _ in cues]
    for _ in range(8):
        for moments, mine in zip(waiting, chosen):
            for t in moments:  # a moment refused once stays refused, so never look back
                if all(abs(t - u) >= 13 * SECOND for u in used):
                    used.append(t)
                    mine.append(t)
                    break
    count["too few comparisons"] += sum(len(mine) < 2 for mine in chosen)
    return [(row, [t // (SECOND // 10) for t in [start] + mine])
            for (start, row), mine in zip(cues, chosen) if len(mine) >= 2]


def shares(values):
    """For each member of a set, the share of the others it outranks on all 24 measures."""
    values = np.array(values)
    values = np.hstack([values, abs(values - np.median(values, axis=0))])
    if not np.isfinite(values).all():
        raise ValueError("A movement value is not finite")
    result = np.zeros_like(values)
    for i, j in permutations(range(len(values)), 2):
        gap = values[i] - values[j]  # 1e-9 keeps equal distances from a median tied despite rounding
        result[i] += np.where(abs(gap) < 1e-9, 0.5, gap > 0)
    return result / (len(values) - 1)


def test(sets, tracks, shift, rng, draws=9999):
    scored = [shares([movement(tracks[tag], k + shift) for k in ks]) for tag, _, ks in sets]
    calls = np.array([s[0] for s in scored])
    score = calls.mean(axis=0)
    farthest = abs(score - 0.5).max()
    null = [abs(np.mean([s[rng.integers(len(s))] for s in scored], axis=0) - 0.5).max()
            for _ in range(draws)]
    p = (1 + sum(value >= farthest - 1e-12 for value in null)) / (draws + 1)
    return calls, score, int(abs(score - 0.5).argmax()), farthest, p


def check_geometry():
    """A 30° roll is all roll, a 20° pitch is all swing, and both survive a steep posture."""
    for start in ((0, 0, 0), (1.4, 2, -3)):
        first = orientation(np.array((0, *start)))
        rolled = orientation(np.array((0, start[0], start[1] + np.pi / 6, start[2])))
        pitched = orientation(np.array((0, start[0] - np.pi / 9, start[1], start[2])))
        assert np.allclose(angles(first, rolled), (30, 0, 30), atol=1e-6)
        assert np.allclose(angles(first, pitched), (20, 20, 0), atol=1e-6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--details", action="store_true", help="one line per kept call")
    args = parser.parse_args()
    check_geometry()
    files = [line.split() for line in Path(__file__).with_name("heard-call.sha256").read_text().splitlines()]
    for digest, name in files:
        if hashlib.sha256((args.inputs / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} is not the version named in heard-call.sha256")
    with (args.inputs / "S19A/retag.csv").open(encoding="utf-8-sig", newline="") as stream:
        table = list(enumerate(csv.DictReader(stream), start=2))
    count, tracks, sets, dates = Counter(), {}, [], set()
    for name in sorted(name for _, name in files if name.endswith(".mat")):
        tag = "sw" + Path(name).name[5:9]
        codas = []
        for row, r in table:
            if r["Tag"] == tag:
                start = round(float(r["TsTo"]) * SECOND)
                gaps = sum(float(r[f"ICI{i}"]) for i in range(1, 41))
                codas.append((start, start + gaps * SECOND, r["Focal"], int(r["nClicks"]), row))
        tracks[tag] = load_movement(args.inputs / name, tag)
        found = find_sets(sorted(codas, key=lambda c: (c[0], c[4])), tracks[tag], count)
        sets += [(tag, row, ks) for row, ks in found]
        if found:
            dates.add(Path(name).name[2:8])
            print(f"{tag}: {len(found)} calls, {sum(len(ks) - 1 for _, ks in found)} comparisons")
    print("; ".join(f"{name} {n}" for name, n in count.items()))
    print(f"kept {len(sets)} calls from {len({s[0] for s in sets})} tags on {len(dates)} dates, "
          f"{sum(len(ks) - 1 for _, _, ks in sets)} comparisons")
    rng = np.random.default_rng(1)
    after, before = test(sets, tracks, 0, rng), test(sets, tracks, -80, rng)
    print(f"{'measure':27}  after  before")
    for name, a, b in zip(NAMES, after[1], before[1]):
        print(f"{name:27} {a:6.2%} {b:6.2%}")
    for label, (_, score, lead, farthest, p) in (("after", after), ("before", before)):
        print(f"{label}: {NAMES[lead]} leads at {score[lead]:.2%}, {farthest:.2%} from 50%, p = {p:.4f}")
    if args.details:
        for (tag, row, ks), call in zip(sets, after[0]):
            print(tag, row, len(ks) - 1, f"{call[after[2]]:.4f}")


if __name__ == "__main__":
    main()
