"""Reconstruct the ten prefixes, then test split trains and stereo controls."""

import runpy
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path
from statistics import median

import numpy as np

AUDIO = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "stereo_band_input.py")
)
CASES = (421, 582, 862, 955, 962, 965, 991, 1166, 1169, 1173)
MS = D(".001")
CUT = D(".10")
FS = 120000


def read(root):
    data, clips = AUDIO["load"](root)  # checks the entire pinned manifest first
    rows, marks = {}, {}
    with (root / AUDIO["TABLE"]).open(encoding="utf-8-sig") as src:
        for i, row in enumerate(DictReader(src), 2):
            if i not in data:
                continue
            rows[i] = row
            t = D(row["TsTo"])
            marks[i] = []
            for j in range(1, 42):
                if j > 1:
                    gap = D(row[f"ICI{j - 1}"] or 0)
                    if gap <= 0:
                        break
                    t += gap
                p = D(row.get(f"IPI{j}") or 0)
                marks[i].append((t, p if 0 < p < 20 else None))
    return rows, marks, clips


def spacing(marks):
    if marks and all(p for _, p in marks):
        return median(p for _, p in marks)


def close(times, t):
    return bisect_right(times, t + 10 * MS) - bisect_left(times, t - 10 * MS) > 1


def copy_possible(a, b):
    small, large = sorted((a, b), key=len)
    for k in range(len(large) - len(small) + 1):
        diff = [u - v for (u, _), (v, _) in zip(small, large[k:])]
        if diff and max(abs(d - diff[0]) for d in diff) <= MS:
            return True
    return False


def decide(i, rows, marks, deadline, delay):
    # Input has already been censored. Do not look up the candidate Whale fields.
    a, c = [[m for m in marks[j] if m[0] + delay < deadline] for j in (i, i + 1)]
    onset = min(marks[j][0][0] for j in (i, i + 1))
    times = sorted(t for train in marks.values() for t, _ in train)
    history = defaultdict(list)
    for j, train in marks.items():
        start = train[0][0]
        if j in (i, i + 1) or not onset - 60 <= start < onset:
            continue
        role = "B" if D(rows[j]["Focal"]) else rows[j]["Whale"]
        if role != "B" and rows[j]["REC"] != rows[i]["REC"]:
            continue
        values = [p for t, p in train if t + delay < onset and p]
        if len(values) >= 3:
            history[role].append((start, j, median(values)))
    prior = {r: sorted(v)[-3:] for r, v in history.items()}
    refs = {r: median(p for _, _, p in v) for r, v in prior.items()}

    def pick(value):
        if value is not None and refs:
            dist = {r: abs(p - value) for r, p in refs.items()}
            best = min(dist.values())
            choices = [r for r in refs if dist[r] == best]
            if len(choices) == 1:
                return choices[0]

    x, y = spacing(a), spacing(c)
    trio = [x, y, refs.get("B")]
    diffs = [(min(u, v), max(u, v)) for u, v in combinations(trio, 2) if u and v]
    margin = min(v - u for u, v in diffs) if len(diffs) == 3 else None
    conflict = any(close(times, t) for t, _ in a + c)
    copy = copy_possible(a, c)
    enough = min(len(a), len(c)) >= 2 and not conflict and not copy
    early, late = sorted([a, c], key=lambda train: train[0][0] if train else deadline)
    return {
        "size": (len(a), len(c)),
        "leads": [tuple((deadline - t) / MS for t, _ in z) for z in (a, c)],
        "nearest": min(
            (abs(t - u) / MS for (t, _), (u, _) in product(a, c)), default=None
        ),
        "overlap": bool(early and late and early[-1][0] > late[0][0]),
        "conflict": conflict,
        "copy": copy,
        "trio": trio,
        "half": any(abs(2 * u - v) <= CUT for u, v in diffs),
        "raw": margin is not None and margin > CUT,
        "passed": enough and margin is not None and margin > CUT,
        "robust": enough and margin is not None and (margin - CUT) * 120 > 2,
        "votes": (pick(x), pick(y)),
        "refs": refs,
        "support": {r: [j for _, j, _ in v] for r, v in prior.items()},
    }


def num(x):
    return "-" if x is None else f"{x:.5f}"


def censor(marks, i, t, end):
    return {
        j: [m for m in train if m[0] < end]
        for j, train in marks.items()
        if j != i + 2 and train[0][0] < min(t, end)
    }


def events(rows, marks):
    for shift, wait in [(0, 10), (-1, 10), (1, 10), (0, 50)]:
        print("deadline shift, wait (ms)", shift, wait)
        count = Counter()
        for i in CASES:
            t = marks[i + 2][0][0]
            assert [D(rows[j]["Focal"]) for j in range(i, i + 3)] == [0, 0, 1]
            end = t + shift * MS
            seen = censor(marks, i, t, end)
            d = decide(i, rows, seen, end, wait * MS)
            # Delete every future click, mask unfinished measurements and
            # remove the target labels and all full-row summary fields.
            stripped = {
                j: [
                    (u, p if u + wait * MS < end else None) for u, p in train if u < end
                ]
                for j, train in marks.items()
                if train[0][0] < end
            }
            blind = {
                j: {
                    key: rows[j][key]
                    for key in (
                        ("REC",) if j in (i, i + 1) else ("REC", "Focal", "Whale")
                    )
                }
                for j in seen
            }
            assert d == decide(i, blind, censor(stripped, i, t, end), end, wait * MS)
            labels = (rows[i]["Whale"], rows[i + 1]["Whale"])
            valid = (
                rows[i]["REC"] == rows[i + 1]["REC"]
                and labels[0] != labels[1]
                and all(r in d["refs"] for r in labels)
            )
            scores = {
                k: d[k] for k in ("raw", "passed", "robust", "half", "copy", "conflict")
            }
            scores.update(
                history=valid,
                hit=valid and labels == d["votes"],
                swap=valid and labels[::-1] == d["votes"],
            )
            count.update(scores)
            print(
                i,
                d["size"],
                *(num(x) for x in d["trio"]),
                labels,
                d["votes"],
                *(k for k in scores if scores[k]),
            )
            if shift == 0 and wait == 10:
                print(
                    "  leads ms",
                    [[num(u) for u in z] for z in d["leads"]],
                    "nearest",
                    num(d["nearest"]),
                    "overlap",
                    d["overlap"],
                    "support",
                    d["support"],
                    {r: num(x) for r, x in d["refs"].items()},
                )
                print(
                    "  retrospective",
                    *(
                        num(
                            median(
                                D(rows[j][f"IPI{k}"])
                                for k in range(1, 41)
                                if 0 < D(rows[j][f"IPI{k}"] or 0) < 20
                            )
                        )
                        for j in range(i, i + 3)
                    ),
                )
                if i == 1166:
                    n, m = d["size"]
                    print(
                        "1167 IPI offsets from earlier B (ms)",
                        [p - d["refs"]["B"] for _, p in seen[1167][:m]],
                    )
                    delta = abs(d["trio"][0] - d["trio"][1])
        print(count)
    return n, m, delta


def coverage(marks, clips):
    for pad in (0, 2 * MS):
        spans = []
        for j in sorted(clips, key=lambda j: marks[j][0][0]):
            left = marks[j][0][0] - D(".5")
            right = left + D(len(clips[j])) / FS + pad
            left -= pad
            if spans and left <= spans[-1][1]:
                left, right = spans[-1][0], max(right, spans.pop()[1])
            spans.append((left, right))
        print(
            "coverage pad",
            pad,
            len(spans),
            "spans",
            sum(b - a for a, b in spans),
            "last edge",
            spans[-1][1],
        )
        for i in CASES:
            t = marks[i + 2][0][0]
            overlap = sum(max(0, min(b, t) - max(a, t - 1)) for a, b in spans)
            print(
                i,
                "covered",
                overlap,
                "gap",
                min(max(0, t - 1 - b, a - t) for a, b in spans),
            )
            assert not overlap, "Freeze a target path check before inspecting audio"


def splits(rows, marks, n, m, delta):
    print("split lengths and observed difference", n, m, delta)
    for role in (0, 1):
        gaps = []
        for j, z in marks.items():
            if D(rows[j]["Focal"]) != role or z[0][0] >= marks[1166][0][0]:
                continue
            z = [v for v in z if v[0] + 10 * MS < marks[1168][0][0]]
            if len(z) >= n + m and spacing(z[: n + m]):
                gaps.append(abs(spacing(z[:n]) - spacing(z[n : n + m])))
            else:
                gaps.append(None)
        g = [v for v in gaps if v is not None]
        print(
            "focal",
            role,
            "all valid >cut >=observed",
            len(gaps),
            len(g),
            sum(v > CUT for v in g),
            sum(v >= delta for v in g),
        )


def measure(raw, center, crowded, counts):
    frame = raw[center - 1440 : center + 1200].astype(float)
    if len(frame) != 2640:
        counts["edge"] += 1
        return None, None
    sound = frame - frame.mean(axis=0)
    floor = np.median(abs(sound), axis=0)
    level = abs(sound).sum(axis=1)
    primary = 1200 + level[1200:1681].argmax()
    threshold = level[primary] / 2
    earlier = level[240:1200].max() >= threshold
    early = next(
        (
            k
            for k in range(1200, 1681)
            if level[k] > level[k - 1] and level[k] >= max(level[k + 1], threshold)
        ),
        primary,
    )
    counts.update(
        total=1,
        near=int(crowded),
        prior=int(earlier),
        shift=int(abs(primary - early) > 30),
    )

    def delay(k, picker):
        win = slice(k - 60, k + 60)
        lag, corr = AUDIO["m1"](sound[win])
        if crowded:
            reason = "near"
        elif abs(frame[win]).max() >= 32767:
            reason = "clip"
        elif np.any(abs(sound[win]).max(axis=0) < 10 * floor):
            reason = "weak"
        elif corr < 0.70:
            reason = "corr"
        elif picker == "early" and earlier:
            reason = "prior"
        else:
            counts[picker + "_ok"] += 1
            return lag * 1e6 / (FS * 32)
        counts[picker + "_" + reason] += 1

    return delay(primary, "primary"), delay(early, "early")


def contrast(series, i, j, n, m, picker, tail=False):
    a, b = series[i], series[j]
    if tail:
        a, b = a[n:], b[m:]
    else:
        a, b = a[:n], b[n if i == j else 0 :][:m]
    x, y = [[d[picker] for d in z if d[picker] is not None] for z in (a, b)]
    enough = min(len(x), len(y)) >= 3 if tail else (len(x), len(y)) == (n, m)
    if enough:
        return median(x) - median(y)


def split_alarm(clips, marks, times, delays):
    """Post hoc check of a split involving just one displaced click."""
    left, right = clips[22], clips[23]
    shift = round((marks[23][0][0] - marks[22][0][0]) * FS)
    (offset,) = [
        k
        for k in range(shift - 10, shift + 11)
        if np.array_equal(left[k : k + len(right)], right[: len(left) - k])
    ]
    t = marks[22][4][0]
    k = 60000 + round((t - marks[22][0][0]) * FS)
    assert np.array_equal(
        left[k - 1440 : k + 1200], right[k - offset - 1440 : k - offset + 1200]
    )
    repeated = measure(right, k - offset, close(times, t), Counter())
    assert repeated == delays[22][4]
    for picker, value in enumerate(repeated):
        refs = [
            [
                d[picker]
                for (u, _), d in zip(marks[j], delays[j], strict=True)
                if u + 10 * MS <= t and d[picker] is not None
            ]
            for j in (22, 23)
        ]
        print(
            "split alarm",
            offset,
            picker,
            value,
            [len(z) for z in refs],
            [
                abs(value - median(z)) if len(z) >= 3 and value is not None else None
                for z in refs
            ],
        )


def stereo(rows, marks, clips, n, m):
    times = sorted(t for z in marks.values() for t, _ in z)
    quality = Counter()
    delays = {}
    for i, raw in clips.items():
        first = marks[i][0][0]
        delays[i] = [
            measure(raw, 60000 + round((t - first) * FS), close(times, t), quality)
            for t, _ in marks[i]
        ]
    print("quality", quality)
    split_alarm(clips, marks, times, delays)
    for i in (22, 42, 43, 140, 141, 178, 204, 205):
        print("first five delay pairs", i, delays[i][:5])
    groups = defaultdict(list)
    for i, j in combinations(sorted(clips, key=lambda j: marks[j][0][0]), 2):
        if (
            rows[i]["REC"] != rows[j]["REC"]
            or not 0 < marks[j][0][0] - marks[i][0][0] <= 1
        ):
            continue
        key = ("outside", "mixed", "wearer")[
            int(D(rows[i]["Focal"]) + D(rows[j]["Focal"]))
        ]
        groups[key].append((i, j))
    groups["split"] = [(i, i) for i in sorted(clips)]
    for key in ("outside", "mixed", "wearer", "split"):
        print("stereo", key, len(groups[key]))
        stats = Counter()
        for i, j in groups[key]:
            a = marks[i][:n]
            b = marks[j][n if i == j else 0 :][:m]
            ipi = (
                spacing(a) - spacing(b)
                if len(a) == n and len(b) == m and spacing(a) and spacing(b)
                else None
            )
            p, e = (contrast(delays, i, j, n, m, k) for k in (0, 1))
            tail = None if i == j else contrast(delays, i, j, n, m, 0, True)
            hit = ipi is not None and abs(ipi) > CUT

            def sep(x):
                return x is not None and abs(x) > 4

            stats.update(
                ipi=int(ipi is not None),
                hit=int(hit),
                p=int(p is not None),
                e=int(e is not None),
                p_sep=int(sep(p)),
                e_sep=int(sep(e)),
                both=int(sep(p) and sep(e) and p * e > 0),
            )
            for name, x in (("primary", p), ("early", e), ("tail", tail)):
                if x is not None and ipi is not None:
                    stats[name, hit, sep(x)] += 1
            if sep(p) and sep(tail):
                stats["tail sign", p * tail > 0] += 1
            if i != j or hit or sep(p) or sep(e):
                print(
                    " ",
                    i,
                    j,
                    "IPI ms",
                    num(ipi),
                    "primary early tail us",
                    num(p),
                    num(e),
                    num(tail),
                )
        print(dict(stats))


if __name__ == "__main__":
    rows, marks, clips = read(Path(sys.argv[1]))
    coverage(marks, clips)
    n, m, delta = events(rows, marks)
    splits(rows, marks, n, m, delta)
    stereo(rows, marks, clips, n, m)
