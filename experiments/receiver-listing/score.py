"""Reconstruct the paired-tag listing opportunity set and test support."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
from itertools import accumulate, product
from math import ceil, isfinite
import os
from pathlib import Path
from statistics import mean

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.io import loadmat


HERE = Path(__file__).resolve().parent
METADATA = HERE.parent / "behaviour-labels"
RETAG_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = {
    "119": ("2014-04-29", "sw14_119a", "sw14_119b"),
    "078": ("2015-03-19", "sw15_078a", "sw15_078c"),
    "090": ("2015-03-31/04-01", "sw15_090a", "sw15_090b"),
    "091": ("2015-03-31/04-01", "sw15_091a", "sw15_091b"),
}
TAGS = {tag for _, *tags in PAIRS.values() for tag in tags}
SKIPS = {"sw15_078c": 16346, "sw15_091a": 6432}
FS = 10
LIMITS = np.array([60, .15, 10, 10, .3, .3])


@dataclass(frozen=True)
class Call:
    row: int
    t: float
    focal: str
    gaps: tuple
    complete: bool

    @property
    def span(self):
        return sum(self.gaps)


def read_table(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def verify(path, expected):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Unexpected release: {path.name}")


def read_calls(path):
    verify(path, RETAG_HASH)
    lookup = {tag[:2] + tag[5:]: tag for tag in TAGS}
    calls = defaultdict(list)
    for row, item in enumerate(read_table(path), 2):
        tag = lookup.get(item["Tag"])
        if tag is None:
            continue
        try:
            t = float(item["TsTo"])
        except ValueError:
            continue
        if not isfinite(t):
            continue
        n = int(item["nClicks"]) if item["nClicks"].isdigit() else 0
        gaps = []
        for k in range(1, min(n, 41)):
            try:
                value = float(item[f"ICI{k}"])
            except ValueError:
                break
            if not isfinite(value) or value <= 0:
                break
            gaps.append(value)
        focal = item["Focal"]
        complete = 4 <= n <= 41 and len(gaps) == n - 1 and focal in ("0.0", "1.0")
        calls[tag].append(Call(row, t, focal, tuple(gaps), complete))
    return {tag: sorted(rows, key=lambda r: (r.t, r.row)) for tag, rows in calls.items()}


def compatible(a, b):
    return (
        a.complete and b.complete and len(a.gaps) == len(b.gaps)
        and all(abs(x-y) <= .002 for x, y in zip(a.gaps, b.gaps))
    )


def valid_span(tag, low, high, wear):
    on, off = wear[tag]
    if low < on + 30 or high >= off - 30:
        return False
    if tag in SKIPS and low <= SKIPS[tag] <= high:
        return False
    return tag != "sw14_119b" or high < 1019.2 or low > 1023.2


def anchors(a_tag, b_tag, a_rows, b_rows, parity, wear, nonfocal):
    bins = defaultdict(list)
    calibration = (row for row in a_rows if row.row % 2 != parity
                   and (not nonfocal or row.focal == "0.0"))
    for a, b in product(calibration, b_rows):
        if compatible(a, b):
            bins[round(b.t - a.t)].append((a, b))
    ranked = sorted(bins.values(), key=len, reverse=True)
    if not ranked or len(ranked[0]) < 5 or (len(ranked) > 1 and len(ranked[1]) == len(ranked[0])):
        return []
    links = ranked[0]
    a_count = Counter(a.row for a, _ in links)
    b_count = Counter(b.row for _, b in links)
    result = [(a, b) for a, b in links
              if a_count[a.row] == b_count[b.row] == 1
              and valid_span(a_tag, a.t, a.t + a.span, wear)
              and valid_span(b_tag, b.t, b.t + b.span, wear)]
    return sorted(result, key=lambda pair: (pair[0].t, pair[0].row))


def project(a_tag, b_tag, a, marks, wear):
    before = [(x, y) for x, y in marks if 1 < a.t - x.t <= 180]
    after = [(x, y) for x, y in marks if 1 < x.t - a.t <= 180]
    if not before or not after:
        return None
    left, right = before[-1], after[0]
    d0, d1 = (y.t - x.t for x, y in (left, right))
    if abs(d1 - d0) > .15:
        return None
    predicted = a.t + mean((d0, d1))
    if not valid_span(a_tag, left[0].t, right[0].t + right[0].span, wear):
        return None
    if not valid_span(b_tag, min(left[1].t, predicted),
                      max(right[1].t + right[1].span, predicted), wear):
        return None
    return predicted, left, right


def collisions(rows):
    clicks = sorted((t, row.row) for row in rows for t in accumulate(row.gaps, initial=row.t))
    conflicts = set()
    for i, (t, row) in enumerate(clicks):
        j = i+1
        while j < len(clicks) and clicks[j][0] - t <= .002:
            if row != clicks[j][1]:
                conflicts.update((row, clicks[j][1]))
            j += 1
    return conflicts


@dataclass
class Signal:
    a_tag: str
    b_tag: str
    call: Call
    b_time: float
    other: Call | None
    brackets: tuple

    @property
    def listing(self):
        return int(self.other is not None)


def signals(a_tag, b_tag, a_rows, b_rows, wear, radius, nonfocal):
    counts = Counter()
    selected = []
    a_conflicts, b_conflicts = collisions(a_rows), collisions(b_rows)
    b_times = [b.t for b in b_rows]
    for parity in (0, 1):
        marks = anchors(a_tag, b_tag, a_rows, b_rows, parity, wear, nonfocal)
        targets = [a for a in a_rows if a.row % 2 == parity and a.complete and a.focal == "1.0"]
        counts["focal"] += len(targets)
        projections = {}
        for a in targets:
            result = project(a_tag, b_tag, a, marks, wear)
            if result:
                projections[a.row] = result

        reverse = Counter()
        options = {}
        for a in targets:
            if a.row not in projections:
                continue
            t, _, _ = projections[a.row]
            nearby = b_rows[bisect_left(b_times, t-radius):bisect_right(b_times, t+radius)]
            options[a.row] = nearby
            reverse.update(b.row for b in nearby if compatible(a, b))

        for a in targets:
            if a.row not in projections:
                counts["clock"] += 1
                continue
            b_time, left, right = projections[a.row]
            nearby = options[a.row]
            b = nearby[0] if nearby else None
            if a.row in a_conflicts or (b and b.row in b_conflicts):
                counts["collision"] += 1
                continue
            if b and (len(nearby) != 1 or not compatible(a, b) or b.focal != "0.0"
                      or reverse[b.row] != 1):
                counts["ambiguous"] += 1
                continue
            counts[f"class{int(b is not None)}"] += 1
            selected.append(Signal(a_tag, b_tag, a, b_time, b,
                                   tuple(x.row for pair in (left, right) for x in pair)))
    return selected, counts


def load_sensors(folder):
    pins = {name: sha for sha, name in (line.split() for line in
            (METADATA / "inputs.sha256").read_text().splitlines())}
    sensors = {}
    for tag in sorted(TAGS):
        name = f"{tag}prh10.mat"
        path = folder / name
        verify(path, pins[name])
        data = loadmat(path, variable_names=["A", "p", "fs"], squeeze_me=True)
        if data["fs"] != FS or data["A"].shape != (len(data["p"]), 3):
            raise ValueError(f"Unexpected native sensor format: {tag}")
        sensors[tag] = data["A"], data["p"]
    return sensors


def sample(t):
    return ceil(t * FS - 1e-8)


def covered(tag, t, span, sensors, wear, moved, past):
    a, p = sensors[tag]
    lo = sample(t - 10.5)
    high = t - .5 if past else max(t + 5.5, t + span + 5)
    hi = sample(high)
    start = lo - 50
    if start < 0 or hi > len(p) or not valid_span(tag, start/FS, high, wear):
        return "attachment"
    if any(start/FS < stop and high > begin for begin, stop in moved.get(tag, ())):
        return "position"
    depth = p[start:hi]
    if not (np.isfinite(a[lo:hi]).all() and np.isfinite(depth).all()):
        return "nonfinite"
    previous = np.lib.stride_tricks.sliding_window_view(depth, 51)
    if (np.any(depth < -5) or np.any(depth > 1300)
            or np.any(abs(previous[:, -1] - np.median(previous[:, :-1], axis=1)) > 8)):
        return "pressure"
    return None


def feature(data, t):
    p = data[1]
    current = p[sample(t - 2):sample(t - 1)].mean()
    earlier = p[sample(t - 7):sample(t - 6)].mean()
    return current, (current-earlier)/5


def vectors(acc, end):
    return np.stack([acc[sample(end+k):sample(end+k+1)].mean(axis=0) for k in (-3, -2, -1)])


def norms_ok(data, t):
    n = np.linalg.norm(vectors(data[0], t-1), axis=1)
    return np.all((n >= .5) & (n <= 1.5))


def angular(data, end):
    v = vectors(data[0], end)
    sizes = np.linalg.norm(v, axis=1)
    if np.any((sizes < .5) | (sizes > 1.5)):
        return float("nan")
    v = v / sizes[:, None]
    return float(np.degrees(np.arccos(np.clip((v[:-1] * v[1:]).sum(axis=1), -1, 1))).sum())


def greedy(rows):
    viable = []
    for a, b in product((r for r in rows if r[0].listing), (r for r in rows if not r[0].listing)):
        s, t = a[0], b[0]
        if s.a_tag != t.a_tag or len(s.call.gaps) != len(t.call.gaps):
            continue
        distance = abs(a[1] - b[1]) / LIMITS
        if np.all(distance <= 1):
            viable.append((float(distance.sum()), s.call.row, t.call.row, a, b))
    taken, matched = set(), []
    for _, i, j, a, b in sorted(viable, key=lambda x: x[:3]):
        if i not in taken and j not in taken:
            taken.update((i, j))
            matched.append((a[0], b[0]))
    return matched


def details_csv(path, records):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("kind", "panel", "group", "a_tag", "b_tag", "a_row", "status",
                         "b_row", "b_time", "left_a", "left_b", "right_a", "right_b",
                         "t", "span", "a_depth", "b_depth", "a_speed", "b_speed"))
        writer.writerows(records)


def run(calls, sensors, wear, moved, *, badge, shift=0, radius=.25, nonfocal=False, past=False,
        audit=None):
    grouped = defaultdict(list)
    for panel, (group, a_tag, b_tag) in PAIRS.items():
        selected = []
        count = Counter()
        for a, b in ((a_tag, b_tag), (b_tag, a_tag)):
            initial, counts = signals(a, b, calls[a], calls[b], wear, radius, nonfocal)
            count.update(counts)
            for event in initial:
                source = event.call.t
                t = event.b_time + shift
                span = event.call.span
                reason = (covered(a, source, span, sensors, wear, moved, past)
                          or covered(b, event.b_time, span, sensors, wear, moved, past))
                if reason is None and not (norms_ok(sensors[a], source) and norms_ok(sensors[b], t)):
                    reason = "norm"
                if reason:
                    count[reason] += 1
                    if audit is not None:
                        audit.append(("screen", panel, group, a, b, event.call.row, reason,
                                      event.other.row if event.other else "", t, *event.brackets))
                    continue
                ad, av = feature(sensors[a], source)
                bd, bv = feature(sensors[b], t)
                count[f"ready{event.listing}"] += 1
                vector = np.array([source, span, ad, bd, av, bv])
                selected.append((event, vector))
                if audit is not None:
                    audit.append(("eligible", panel, group, a, b, event.call.row, event.listing,
                                  event.other.row if event.other else "", t, *event.brackets,
                                  *vector))
        matches = greedy(selected)
        grouped[group].extend(matches)
        if audit is not None:
            for event, control in matches:
                audit.append(("match", panel, group, event.a_tag, event.b_tag, event.call.row,
                              "", control.call.row))
        fields = ("focal", "clock", "collision", "ambiguous", "class1", "class0",
                  "attachment", "position", "nonfinite", "pressure", "norm", "ready1", "ready0")
        print(badge, panel, *(count[k] for k in fields), len(matches))
    n = sum(map(len, grouped.values()))
    enough = n >= 10 and min(map(len, grouped.values())) >= 2
    print(badge, "encounter_pairs", "/".join(str(len(x)) for x in grouped.values()), "total", n,
          "support", "pass" if enough else "fail")
    return grouped, enough


def leakage_check(calls, sensors, wear):
    checked = 0
    for _, a_tag, b_tag in PAIRS.values():
        for a, b in ((a_tag, b_tag), (b_tag, a_tag)):
            events, _ = signals(a, b, calls[a], calls[b], wear, .25, False)
            for event in events:
                original = sensors[b]
                t = event.b_time
                if sample(t-7) < 0 or sample(t+1) >= len(original[1]):
                    continue
                # Cut the arrays just after the final feature sample and poison all later samples in the shortened copy.
                start, end, cut = sample(t-8), sample(t+1), sample(t-1)
                truncated = tuple(x[start:end].copy() for x in original)
                for x in truncated:
                    x[cut-start:] = float("nan")
                local_t = t - start / FS
                if not all(np.isfinite(feature(original, t))):
                    continue
                assert np.allclose(feature(original, t), feature(truncated, local_t), atol=1e-12, rtol=0)
                assert np.allclose(vectors(original[0], t-1),
                                   vectors(truncated[0], local_t-1), equal_nan=True, atol=1e-12, rtol=0)
                checked += 1
    assert checked
    print("past features unchanged after corrupting later samples", checked)


def contrasts(grouped, sensors, shift, past):
    scores = []
    for group, matches in grouped.items():
        values = []
        a_values = []
        post_values = []
        for a, b in matches:
            results = [
                angular(sensors[x.b_tag], x.b_time+shift-1) for x in (a, b)
            ]
            controls = [angular(sensors[x.a_tag], x.call.t-1) for x in (a, b)]
            values.append(np.log1p(results[1]) - np.log1p(results[0]))
            a_values.append(np.log1p(controls[1]) - np.log1p(controls[0]))
            if not past:
                followup = [angular(sensors[x.b_tag], x.b_time+x.call.span+4) for x in (a, b)]
                if np.isfinite(followup).all():
                    post_values.append(np.log1p(followup[1]) - np.log1p(followup[0]))
        avg = mean(values)
        scores.append(avg)
        print(group, "pre", round(avg, 6), "source", round(mean(a_values), 6),
              "post", round(mean(post_values), 6) if post_values else None, len(post_values))
    estimate = mean(scores)
    leave_one = [mean(v for j, v in enumerate(scores) if j != i) for i in range(len(scores))]
    tail = sum(mean(v*s for v, s in zip(scores, signs)) >= estimate-1e-12
               for signs in product((-1, 1), repeat=len(scores)))
    print("mean", round(estimate, 6), "leave-one", [round(x, 6) for x in leave_one],
          "encounter sign-flip", f"{tail}/{2**len(scores)}")
    return estimate, scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s06", type=Path, required=True)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    calls = read_calls(args.retag)
    metadata = read_table(METADATA / "deployments.csv")
    wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in metadata}
    moved = defaultdict(list)
    for r in read_table(METADATA / "bouts.csv"):
        if r["tag_position"] == "moved":
            moved[r["tag"]].append((int(r["start_s"]), int(r["end_s"])))
    sensors = load_sensors(args.s06)
    print("variant panel focal clock collision ambiguous class1 class0 attachment position",
          "nonfinite pressure norm ready1 ready0 pairs")
    records = [] if args.audit else None
    variants = [
        ("primary", moved, {}),
        ("past-only", moved, {"past": True}),
        ("ignore-moved", {}, {}),
        ("earlier", moved, {"shift": -.5}),
        ("later", moved, {"shift": .5}),
        ("wider", moved, {"radius": .5}),
        ("nonfocal-anchors", moved, {"nonfocal": True}),
    ]
    results = []
    for badge, position, options in variants:
        results.append(run(calls, sensors, wear, position, badge=badge,
                           audit=records if badge == "primary" else None, **options))
    if args.audit:
        details_csv(args.audit, records)
    leakage_check(calls, sensors, wear)
    if not results[0][1]:
        print("Inconclusive: registered support floor unmet; motion contrast not scored.")
        return
    decisions = []
    for (badge, _, options), (groups, enough) in zip(variants, results):
        if enough:
            print(badge)
            decisions.append(contrasts(groups, sensors, options.get("shift", 0),
                                       options.get("past", False)))
        else:
            decisions.append(None)
    estimate, group_means = decisions[0]
    quality = decisions[1:5]
    verdict = "failed direction" if estimate <= 0 else "inconclusive"
    if estimate >= .1 and min(group_means) > 0 and all(x and x[0] > 0 for x in quality):
        verdict = "supported"
    print("Verdict", verdict)


if __name__ == "__main__":
    main()
