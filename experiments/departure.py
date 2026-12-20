"""T01. How many tag departures have an annotated warning in time?"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from math import ceil, floor
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
# Same limits in file seconds as W02. The other files stop at record end.
RELEASE = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
           "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
           "sw119a": 33470, "sw119b": 31620}


class Call(NamedTuple):
    source: str
    row: int
    role: str
    other: bool
    start: float
    span: float | None
    shortest: float


def inputs(root, extra):
    with (HERE / "dive-events.csv").open(newline="") as stream:
        primary = {row["tag"] for row in csv.DictReader(stream)}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = root / name
        if name.startswith("S06/"):
            tag = "sw" + path.name[5:9]
            if not extra and tag not in primary:
                continue
        elif name not in ("S01/sperm-whale-dialogues.csv", "S22/dswp-2014-2016-retagged-maor-2025.csv"):
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong release: {name}")
        yield path


def read_calls(path, calls):
    source = path.parent.name
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            start = float(row["TsTo"])
            role = row["Whale"] if source == "S01" else row["Focal"] or "?"
            other = int(role) > 1 if source == "S01" else role == "0.0"
            gaps = [float(row[f"ICI{k}"]) for k in range(1, 5)] if int(row["nClicks"]) >= 5 else []
            span = sum(gaps) if gaps and min(gaps) > 0 else None
            calls[row["REC"][:6]].append(Call(source, i, role, other, start, span, min(gaps, default=0)))


def pressure(path, tag):
    data = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    fs = float(data["fs"])
    raw = data["p"]
    if tag in RELEASE:
        raw = raw[:int(fs * (RELEASE[tag] - 30))]
    if raw.ndim != 1 or fs not in (10, 12.5) or not np.isfinite(raw).all():
        raise ValueError(f"Check pressure and sampling rate on {tag}")
    raw[0] = raw[1]
    depth = median_filter(raw, 5, origin=2, mode="nearest")
    depth[:4] = np.nan
    return depth, fs


def visits(depth, fs, limit):
    # Runs include their left edge and exclude their right edge.
    edges = np.flatnonzero(np.diff(depth <= limit, prepend=False, append=False))
    return [(a, b) for a, b in edges.reshape(-1, 2) if b - a >= ceil(5 * fs)]


def departures(depth, fs):
    runs = visits(depth, fs, 10)
    minute, follow = int(60 * fs), int(300 * fs)
    for i, (_, exit_at) in enumerate(runs):
        if exit_at == len(depth):
            continue
        if exit_at - 2 * minute < 4 or exit_at + follow >= len(depth):
            yield exit_at, "incomplete"
            continue
        stop = runs[i + 1][0] if i + 1 < len(runs) else len(depth)
        trip = depth[exit_at:min(stop, exit_at + follow + 1)]
        crossings = np.flatnonzero(trip[:minute + 1] >= 30)
        if not len(crossings):
            yield exit_at, "no30"
            continue
        start = crossings[0]
        hold = ceil(10 * fs)
        if start + hold > len(trip) or trip[start:start + hold].min() <= 20:
            yield exit_at, "brief"
            continue
        yield exit_at, "deep" if trip.max() >= 100 else "short"


def marks(calls, time, depth, fs, details):
    flags = set()
    for source, row, role, other, start, span, shortest in calls:
        if -60 <= start - time < 60:
            flags.add("near")
            flags.add("startPre" if start < time else "startPost")
            if details and (span is None or start + span - time >= 60):
                print(f"  {source}:{row} role={role} first={start - time:+.6f}s")
        if span is None:
            continue
        lag = start + span - time
        fast = span < .5
        if fast and -62 <= lag < 2:
            flags.add("clock")
        if not -120 <= lag < 60:
            continue
        window = "earlier" if lag < -60 else "before" if lag < 0 else "after"
        flags.add(window if fast else "slow_" + window)
        moving = False
        if fast and window in ("before", "after"):
            flags.add(source + "_" + window)
            if shortest >= .002 and window == "before":
                flags.add("cleanBefore")
            if other:
                flags.add("other_" + window)
                moving = (depth[round((start-1)*fs)] - depth[round((start-6)*fs)]) / 5 >= .9
                if moving:
                    flags.add("descending_" + window)
        if details:
            print(f"  {source}:{row} role={role} fifth={lag:+.6f}s",
                  ("fast" if fast else "slow") + (" descending" if moving else ""))
    if "before" in flags or "earlier" in flags:
        flags.add("twoMinutes")
    if "before" in flags or "slow_before" in flags:
        flags.add("anyFive")
    if ("before" in flags) != ("after" in flags):
        flags.add("preOnly" if "before" in flags else "postOnly")
    return flags


def follow_up(tag, calls, depth, fs, exits, totals, details):
    ends = [b for _, b in visits(depth, fs, 5)]
    seen = set()
    for sample in exits:
        end = max((b for b in ends if b <= sample), default=0)
        if end - 60 * fs < 4:
            totals["noHistory"] += 1
            continue
        totals["repeated"] += end in seen
        seen.add(end)
        early = [c for c in calls if c.span is not None and c.span < .5
                 and -60 <= c.start + c.span - end / fs < 0]
        totals["fiveMetres"] += 1
        totals["earlyFast"] += bool(early)
        if details and early:
            print("5m", tag, sample, end,
                  [(c.source, c.row, round(c.start + c.span - float(end) / fs, 4)) for c in early])

    covered = defaultdict(set)
    for c in calls:
        if c.source != "S01" or not c.other:
            continue
        totals["other"] += 1
        if c.span is None:
            totals["noFive"] += 1
            continue
        fifth = c.start + c.span
        i = floor(fifth * fs)
        if i - 120 * fs < 4 or i + 360 * fs >= len(depth):
            totals["edge"] += 1
            continue
        if depth[i + 1 - ceil(5 * fs):i + 1].max() > 10:
            totals["notShallow"] += 1
            continue
        tempo = "fast" if c.span < .5 else "slow"
        hits = [s for s in exits if 0 < s / fs - fifth <= 60]
        totals[tempo] += 1
        totals[tempo + "Hits"] += bool(hits)
        covered[tempo].update(hits)
        if details:
            print("alarm", tag, c.row, tempo, *hits)
    for tempo, samples in covered.items():
        totals[tempo + "Exits"] += len(samples)


def verify(events):
    with (HERE / "departure-events.csv").open(newline="") as stream:
        reader = csv.reader(stream)
        next(reader)
        reference = [tuple(row) for row in reader]
    if sorted(events) != sorted(reference):
        diff = set(events).symmetric_difference(reference)
        raise ValueError(f"Check exits and window flags against the independent count: {sorted(diff)[:4]}")
    print(f"Verified {len(events)} primary departures against the independent count.")


def report(label, rows):
    days = defaultdict(list)
    for day, tag, deep, flags in rows:
        days[day].append(flags)
    print(f"\n{label}: {len(rows)} departures on {len(days)} dates")
    if not rows:
        return
    total = Counter()
    rates = {"before": [], "after": []}
    for day, events in sorted(days.items()):
        counts = Counter(k for flags in events for k in flags)
        total.update(counts)
        for key, values in rates.items():
            values.append(counts[key] / len(events))
        print(day, len(events), " ".join(f"{k}={counts[k]}" for k in
              ("before", "after", "preOnly", "postOnly", "slow_before", "slow_after", "near")))
    print("Totals:", " ".join(f"{k}={total[k]}" for k in sorted(total)))
    if total["near"]:
        print("Fast before among nearby starts:", sum("before" in f and "near" in f for *_, f in rows),
              "/", total["near"])
    for key, values in rates.items():
        if len(values) > 1:
            omitted = [(sum(values) - r) / (len(values) - 1) for r in values]
            print(f"{key} equal date {mean(values):.4f}, omit one {min(omitted):.4f} to {max(omitted):.4f}")


def main(root, extra, details):
    calls, files = defaultdict(list), {}
    for path in inputs(root, extra):
        if path.suffix == ".csv":
            read_calls(path, calls)
        else:
            files["sw" + path.name[5:9]] = path
    samples, exclusions = defaultdict(list), defaultdict(Counter)
    first = {}
    totals = Counter()
    events = []
    for tag, path in sorted(files.items()):
        day = datetime.strptime(path.name[2:4] + tag[2:5], "%y%j").date()
        if tag in ("sw114a", "sw103a"):
            group = tag
        elif day.isoformat() >= "2015-04-01":
            group = "spent"
        else:
            group = "primary"
            first[day] = min(first.get(day, tag), tag)
        depth, fs = pressure(path, tag)
        exits = list(departures(depth, fs))
        counts = Counter(reason for _, reason in exits)
        counts["exits"] = len(exits)
        trips = [(s, reason == "deep") for s, reason in exits if reason in ("deep", "short")]
        if details:
            for sample, reason in exits:
                if reason != "deep":
                    print("excluded", tag, sample, reason)
        for clock in (["S01", "S22"] if tag == "sw133a" else [None]):
            label = f"{tag} {clock}" if clock else group
            local = [c for c in calls[tag] if not clock or c.source == clock]
            for sample, deep in trips:
                if details:
                    print(label, tag, sample, "deep" if deep else "short")
                flags = marks(local, sample / fs, depth, fs, details)
                samples[label].append((day, tag, deep, flags))
                if label == "primary" and deep:
                    keys = ("before", "after", "slow_before", "slow_after",
                            "other_before", "other_after", "startPre", "startPost")
                    events.append((str(day), tag, str(sample), *(str(int(k in flags)) for k in keys)))
        if group == "primary":
            follow_up(tag, calls[tag], depth, fs, [s for s, deep in trips if deep], totals, details)
        exclusions[tag if tag == "sw133a" else group].update(counts)
        print(tag, dict(counts))
    verify(events)
    for label, counts in exclusions.items():
        print(label, dict(counts))
    print("Exploratory follow-up:", dict(totals))
    for label, rows in samples.items():
        deep = [r for r in rows if r[2]]
        report(label, deep)
        if label == "primary":
            report("first tag per date", [r for r in deep if r[1] == first[r[0]]])
            report("without 100 m requirement", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--extra", action="store_true", help="include all 23 tag files")
    parser.add_argument("--details", action="store_true", help="list exit samples and source rows")
    args = parser.parse_args()
    main(args.root, args.extra, args.details)
