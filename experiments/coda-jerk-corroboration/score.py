"""Compare two physical signatures of coda-adjacent jerk in S06."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
from pathlib import Path
import random
from statistics import mean

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat


HERE = Path(__file__).resolve().parent
PIN = {
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "wear": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
}
EXCLUDE = {"078c", "091a", "133a", "133b", "134a"}
CORRECT = {"106b", "114b", "119b"}
GROUP = {"2015-04-01": "2015-03-31", "2015-04-10": "2015-04-07"}
CLASSES = ("quiet", "brief", "persistent", "unclassified")


def verify(path, pin):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != pin:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def decimal(value):
    number = Decimal(value)
    if not number.is_finite():
        raise ValueError("nonfinite number")
    return number


@dataclass(frozen=True)
class Call:
    line: int
    start: Decimal
    end: Decimal
    focal: int

    @property
    def length(self):
        return self.end - self.start

    def windows(self, shift=0):
        start = self.start + shift
        return ((start - 1 - self.length, start - 1), (start, self.end + shift))


def annotations(retag, dialogues):
    known = defaultdict(list)
    for row in rows(dialogues):
        key = row["REC"][:6], decimal(row["TsTo"]), int(row["nClicks"])
        known[key].append(int(row["Whale"]))

    count = Counter()
    tagged = defaultdict(list)
    marks = defaultdict(list)
    candidates = []
    keys = Counter()
    for line, row in enumerate(rows(retag), 2):
        tag = row["Tag"]
        try:
            start = decimal(row["TsTo"])
        except (InvalidOperation, ValueError):
            count["mark"] += 1
            continue
        marks[tag].append((start, line))
        try:
            n = int(decimal(row["nClicks"]))
        except (InvalidOperation, ValueError):
            count["mark"] += 1
            continue
        key = tag, start, n
        keys[key] += 1
        end = start
        valid = True
        for i in range(1, n):
            try:
                gap = decimal(row[f"ICI{i}"])
                if gap <= 0:
                    raise ValueError("nonpositive interval")
            except (InvalidOperation, KeyError, ValueError):
                valid = False
                break
            end += gap
            marks[tag].append((end, line))
        if not valid or not 3 <= n <= 28 or not Decimal(".35") <= end - start <= Decimal("2.50"):
            count["mark"] += 1
            continue
        candidates.append((key, line, end, row["Focal"]))

    for key, line, end, focal in candidates:
        tag, start, _ = key
        roles = known[key]
        if keys[key] != 1 or len(roles) != 1 or not focal:
            count["label"] += 1
            continue
        focal = int(decimal(focal))
        role = roles[0]
        if focal not in (0, 1) or role < 1 or focal != int(role == 1):
            count["label"] += 1
            continue
        tagged[tag].append(Call(line, start, end, focal))

    for tag_marks in marks.values():
        tag_marks.sort()
    return tagged, marks, count


@dataclass(frozen=True)
class Recording:
    tag: str
    day: str
    wear: tuple
    path: Path

    def data(self):
        result = loadmat(self.path, variable_names=("A", "M", "p", "fs"))
        a, m, p = result["A"], result["M"], result["p"].ravel()
        if result["fs"].item() != 10 or a.shape != m.shape or a.shape != (len(p), 3):
            raise ValueError(f"Unexpected sample grid in {self.path.name}")
        if self.tag[2:] in CORRECT:
            m[:, 0] *= -1
        return a, m, p


def setup(args):
    verify(args.retag, PIN["retag"])
    verify(args.dialogues, PIN["dialogues"])
    wear_path = HERE.parent / "behaviour-labels" / "deployments.csv"
    verify(wear_path, PIN["wear"])
    wear = {
        row["tag"]: (int(row["on_whale_s"]) + 30, int(row["off_whale_s"]) - 30)
        for row in rows(wear_path)
    }
    manifest = {
        name: pin for pin, name in (line.split() for line in
        (wear_path.parent / "inputs.sha256").read_text(encoding="utf-8").splitlines())
    }
    staged = sorted(args.s06.glob("sw*.mat"))
    if args.extra is not None:
        staged.extend(sorted(args.extra.glob("sw*.mat")))
    if not staged:
        raise ValueError("No S06 MAT files")
    result = {}
    for path in staged:
        verify(path, manifest[path.name])
        name = path.name[:9]
        tag = "sw" + name[5:]
        if tag[2:] in EXCLUDE:
            continue
        if tag in result:
            raise ValueError(f"Duplicate S06 file for {tag}")
        day = datetime.strptime(name[:8], "sw%y_%j").date().isoformat()
        result[tag] = Recording(tag, day, wear[name], path)
    return result, len(staged)


def indices(bounds):
    return math.ceil(bounds[0] * 10), math.floor(bounds[1] * 10)


def slice_ticks(bounds):
    lo, hi = indices(bounds)
    return slice(lo, hi + 1)


def good(data, pause, wear, shift=0):
    a, m, p = data
    start, end = pause.start + shift, pause.end + shift
    if not wear[0] <= start - 61 or not end + 2 <= wear[1]:
        return "wear"
    span = slice_ticks((start - 61, end + 2))
    if span.start < 0 or span.stop > len(p):
        return "wear"
    if not (all(np.isfinite(x[span]).all() for x in data)
            and all(np.any(x[span] != 0, axis=1).all() for x in (a, m))):
        return "sensor"
    if any(np.any(p[slice_ticks(bounds)] < 1) for bounds in pause.windows(shift)):
        return "depth"
    return None


def norm(vector):
    return float(np.linalg.norm(vector))


def angle(left, right):
    cosine = np.dot(left, right) / (norm(left) * norm(right))
    return float(np.degrees(np.arccos(np.clip(cosine, -1, 1))))


def stable(vector, reference, tolerance):
    return abs(norm(vector) / norm(reference) - 1) <= tolerance


class Grid:
    def __init__(self, a, m, stride=1, phase=0):
        self.a = a[phase::stride]
        self.m = m[phase::stride]
        self.stride = stride
        self.phase = phase
        self.jerk = np.r_[np.nan, np.linalg.norm(np.diff(self.a, axis=0), axis=1) * (10 / stride)]

    def section(self, lo, hi):
        first = -((self.phase - lo) // self.stride)
        last = (hi - self.phase) // self.stride
        return slice(first, last + 1)

    def reference(self, start):
        lo = math.ceil((start - 60) * 10)
        hi = math.ceil((start - 10) * 10) - 1
        return float(np.quantile(self.jerk[self.section(lo, hi)], .95))

    def score(self, window, threshold):
        part = self.section(*indices(window))
        i = part.start + int(np.argmax(self.jerk[part]))
        peak = float(self.jerk[i])
        if peak <= threshold:
            return "quiet", peak
        tick = self.phase + self.stride * i
        endpoints = [self.section(tick + a, tick + b) for a, b in ((-9, -4), (4, 9), (10, 15))]
        a0, a1, a2 = (self.a[part].mean(axis=0) for part in endpoints)
        m0, m1, m2 = (self.m[part].mean(axis=0) for part in endpoints)
        if any(not np.any(v) for v in (a0, a1, a2, m0, m1, m2)):
            return "unclassified", peak

        local_m = self.m[self.section(tick - 2, tick + 2)]
        transient = max(norm(v - a0) for v in self.a[i-1:i+1]) >= .03 * norm(a0)
        if (transient
                and all(angle(v, a0) <= 2 and stable(v, a0, .03) for v in (a1, a2))
                and all(angle(v, m0) <= 1 and stable(v, m0, .01) for v in (m1, m2, *local_m))):
            return "brief", peak

        dip = angle(a0, m0)
        if (all(angle(v, m0) >= 2 for v in (m1, m2))
                and angle(m2, m1) <= 1
                and all(stable(a, a0, .03) and stable(m, m0, .01)
                        and abs(angle(a, m) - dip) <= 2 for a, m in ((a1, m1), (a2, m2)))):
            return "persistent", peak
        return "unclassified", peak


def overlaps(marks, call):
    for a, b in call.windows():
        start = bisect_left(marks, (a, 0))
        stop = bisect_right(marks, (b, math.inf))
        if any(line != call.line for _, line in marks[start:stop]):
            return True
    return False


def scores(recording, calls, marks, data, collect):
    a, m, p = data
    grids = {"native": Grid(a, m), "5 Hz phase 0": Grid(a, m, 2), "5 Hz phase 1": Grid(a, m, 2, 1)}
    native = grids["native"]
    exclusions = Counter()
    records = []
    for call in calls:
        if failure := good(data, call, recording.wear):
            exclusions[failure] += 1
            continue
        threshold = native.reference(call.start)
        pre, near = call.windows()
        (before, peak), (during, _) = native.score(pre, threshold), native.score(near, threshold)
        depth = float(np.median(p[slice_ticks(pre)]))
        stratum = (depth >= 4, call.length >= 1, peak >= .5 * threshold)
        record = {
            "tag": recording.tag, "day": recording.day, "focal": call.focal,
            "line": call.line, "native": (before, during), "stratum": stratum,
        }
        if not overlaps(marks, call):
            record["no competing marks"] = before, during
        if recording.tag[2:] not in CORRECT:
            record["no sign corrections"] = before, during
        shifted = call.windows(-6)
        if all(np.all(p[slice_ticks(bounds)] >= 1) for bounds in shifted):
            record["placebo"] = tuple(native.score(bounds, threshold)[0] for bounds in shifted)
        for label, grid in grids.items():
            if label != "native":
                q = grid.reference(call.start)
                record[label] = tuple(grid.score(bounds, q)[0] for bounds in (pre, near))
        for delta in map(Decimal, ("-.2", "-.1", ".1", ".2")):
            if good(data, call, recording.wear, delta) is None:
                q = native.reference(call.start + delta)
                record[f"clock {delta:+} s"] = tuple(
                    native.score(bounds, q)[0] for bounds in call.windows(delta))
        records.append(record)
    collect.extend(records)
    return exclusions


def implants(recording, data):
    a, m, p = data
    original = Grid(a, m)
    on, off = recording.wear
    enrolled = 0
    counts = Counter()
    for t in range(5, min(off - 1, len(p) // 10), 10):
        i = t * 10
        if t - 61 < on or i + 21 > len(p):
            continue
        full = slice(i - 610, i + 21)
        if (not all(np.isfinite(x[full]).all() for x in data)
                or not all(np.any(x[full] != 0, axis=1).all() for x in (a, m))
                or not np.all(p[i-20:i+21] >= 1)):
            continue
        q = original.reference(t)
        if max(original.jerk[i-10:i+16]) > q:
            continue
        a0, m0 = a[i-9:i-3].mean(axis=0), m[i-9:i-3].mean(axis=0)
        if not np.any(a0) or not np.any(m0) or not 30 <= angle(a0, m0) <= 150:
            continue

        offset = i - 610
        center = 61
        local_a, local_m = a[full], m[full]
        impulse_one, impulse_two = local_a.copy(), local_a.copy()
        impulse_one[610] += .2 * a0
        impulse_two[610:612] += .2 * a0
        axis = np.cross(a0, m0)
        axis /= norm(axis)
        theta = np.radians(20)

        def rotate(channel):
            step = channel.copy()
            tail = channel[610:]
            step[610:] = (tail * np.cos(theta) + np.cross(axis, tail) * np.sin(theta)
                          + np.outer(tail @ axis, axis) * (1 - np.cos(theta)))
            return step

        variants = {
            "quiet": (local_a, local_m), "one sample": (impulse_one, local_m),
            "two samples": (impulse_two, local_m), "rotation": (rotate(local_a), rotate(local_m)),
        }
        for name, pair in variants.items():
            for stride, phase in ((1, 0), (2, 0), (2, 1)):
                grid = Grid(*pair, stride, (phase - offset) % stride)
                result, _ = grid.score((center, Decimal("61.4")), grid.reference(center))
                counts[name, stride, phase, result] += 1
        enrolled += 1
        if enrolled == 20:
            break
    return counts


def summarize(records, view="native", stratify=False):
    counts = defaultdict(Counter)
    tags = defaultdict(list)
    for record in records:
        if view in record:
            role = record["focal"]
            tags[record["day"], record["tag"]].append(record)
            for stage, result in enumerate(record[view]):
                counts[record["day"]][role, stage, result] += 1
    days = defaultdict(list)
    support = defaultdict(Counter)
    for (day, tag), calls in tags.items():
        strata = defaultdict(list)
        for call in calls:
            strata[call["stratum"] if stratify else ()].append(call)
        effects = []
        for values in strata.values():
            by_role = {role: [v[view] for v in values if v["focal"] == role] for role in (0, 1)}
            if not all(by_role.values()):
                continue
            support[GROUP.get(day, day)].update({r: len(v) for r, v in by_role.items()})
            effects.append(tuple(
                mean((near == kind) - (pre == kind) for pre, near in by_role[1])
                - mean((near == kind) - (pre == kind) for pre, near in by_role[0])
                for kind in ("brief", "persistent")
            ))
        if effects:
            days[day].append(tuple(map(mean, zip(*effects))))
    grouped = defaultdict(list)
    for day, effects in days.items():
        grouped[GROUP.get(day, day)].append(tuple(map(mean, zip(*effects))))
    group_scores = {
        key: tuple(map(mean, zip(*values))) for key, values in sorted(grouped.items())
        if min(support[key][0], support[key][1]) >= 10
    }
    return group_scores, counts, support


def effect(groups):
    if not groups:
        return None
    brief, persistent = map(mean, zip(*groups.values()))
    return [brief, persistent, brief - persistent]


def report(records, failures, control, files):
    groups, counts, support = summarize(records)
    values = [brief - persistent for brief, persistent in groups.values()]
    rng = random.Random(20261224)
    interval = (np.quantile([mean(rng.choices(values, k=len(values))) for _ in range(10000)], (.025, .975)).tolist()
                if values else None)
    variants = {}
    for name in sorted({k for record in records for k in record} - {"day", "tag", "focal", "line", "stratum", "native"}):
        panel, _, _ = summarize(records, name)
        variants[name] = [len(panel), effect(panel)]
    adjusted, _, _ = summarize(records, stratify=True)
    variants["shared strata"] = [len(adjusted), effect(adjusted)]
    common = [r for r in records if "placebo" in r]
    placebo_control = effect(summarize(common)[0])
    checks = []
    for kind, desired in (("quiet", "quiet"), ("one sample", "brief"), ("two samples", "brief"), ("rotation", "persistent")):
        for stride, phase in ((1, 0), (2, 0), (2, 1)):
            tally = {label: control[kind, stride, phase, label] for label in CLASSES}
            checks.append({"kind": kind, "stride": stride, "phase": phase, **tally,
                           "required": kind not in ("quiet", "one sample") or (kind == "one sample" and stride == 1),
                           "correct": tally[desired], "total": sum(tally.values())})
    omissions = {day: effect({k: v for k, v in groups.items() if k != day}) for day in groups}
    primary = effect(groups)
    clock_effects = [result[1][2] for name, result in variants.items()
            if name.startswith("clock ") and result[0] >= 8]
    implants_pass = all(c["total"] >= 40 and c["correct"] * 5 >= c["total"] * 4
                        for c in checks if c["required"])
    decision = "inconclusive"
    if len(groups) >= 8 and implants_pass:
        if interval[1] < .05:
            decision = "target ruled out"
        elif (primary[2] >= .05 and interval[0] > 0 and all(v[2] > 0 for v in omissions.values())
              and len(clock_effects) == 4 and min(clock_effects) > 0 and placebo_control is not None
              and variants["placebo"][0] >= 8 and variants["placebo"][1][2] < placebo_control[2]):
            decision = "selective enrichment supported"
    return {
        "decision": decision, "implant_gate_pass": implants_pass,
        "files_verified": files, "excluded": dict(failures), "rows": len(records),
        "counts": {date: {" ".join(map(str, key)): value for key, value in sorted(table.items())}
                   for date, table in sorted(counts.items())},
        "support": {key: dict(value) for key, value in sorted(support.items())},
        "groups": groups, "estimates": primary, "interval": interval, "leave_group_out": omissions,
        "variants": variants, "native_on_placebo_rows": placebo_control, "implants": checks,
    }


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s06", "retag", "dialogues"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--extra", type=Path)
    parser.add_argument("--cases", type=Path, help="Optional private output for row-locator review")
    return parser.parse_args()


def run(args):
    recordings, files = setup(args)
    calls, marks, failures = annotations(args.retag, args.dialogues)
    results = []
    control = Counter()
    failures["tag"] = sum(len(values) for tag, values in calls.items() if tag not in recordings)
    for tag, recording in recordings.items():
        data = recording.data()
        failures.update(scores(recording, calls[tag], marks[tag], data, results))
        control.update(implants(recording, data))
    if args.cases is not None:
        args.cases.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report(results, failures, control, files), indent=2))


if __name__ == "__main__":
    run(arguments())
