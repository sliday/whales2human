#!/usr/bin/env python3
"""Independent past-only buzz-rate check for the frozen exploratory T-89 plan."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import random
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

EXPECTED_SHA256 = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
EXPOSURES = {"SON 05", "MFAS", "LFAS", "LFAS-DS", "Killer whale sound PB"}
CONTROLS = {"Control approach", "Noise control PB"}
MIN_REFERENCES = 20
COVERAGE_EPISODES = 20
COVERAGE_TAGS = 6


@dataclass(frozen=True)
class Minute:
    source_row: int
    tag: str
    seconds: int
    buzz: int
    state: str
    experiment: str


@dataclass
class Episode:
    tag: str
    source_row: int
    label: str
    start: int
    minutes: list
    stratum: str = ""
    baseline_n: int | None = None
    baseline_b: int | None = None
    exclusion: str = ""
    expected: float | None = None

    @property
    def observed_minutes(self):
        return len(self.minutes)

    @property
    def observed(self):
        return sum(row.buzz for row in self.minutes)

    @property
    def kind(self):
        return "exposure" if self.label in EXPOSURES else "control"

    @property
    def scored(self):
        return not self.exclusion


def activity_bin(count):
    return str(count) if count < 2 else "2+"


def add_one_rate(n, b):
    return (b + 1) / (n + 2)


def load_minutes(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"tagid", "sfromtot", "buzz", "state", "experiment"}
        missing = required.difference(reader.fieldnames or ())
        if missing:
            raise ValueError("missing CSV fields: " + ", ".join(sorted(missing)))
        for source_row, raw in enumerate(reader, 2):
            seconds_float = float(raw["sfromtot"])
            seconds = round(seconds_float)
            if not math.isfinite(seconds_float) or abs(seconds_float - seconds) > 0.01:
                raise ValueError(f"non-integer minute time at source row {source_row}")
            buzz = int(raw["buzz"])
            if buzz not in (0, 1):
                raise ValueError(f"invalid buzz value at source row {source_row}")
            rows.append(Minute(source_row, raw["tagid"], seconds, buzz,
                               raw["state"], raw["experiment"]))
    return rows


def make_episodes(rows):
    episodes = []
    current = []
    for row in rows:
        if current and (row.tag != current[-1].tag or row.experiment != current[-1].experiment):
            if current[0].experiment in EXPOSURES | CONTROLS:
                episodes.append(Episode(current[0].tag, current[0].source_row,
                                        current[0].experiment, current[0].seconds, current))
            current = []
        current.append(row)
    if current and current[0].experiment in EXPOSURES | CONTROLS:
        episodes.append(Episode(current[0].tag, current[0].source_row,
                                current[0].experiment, current[0].seconds, current))
    return episodes


def build_index(rows):
    by_tag = defaultdict(dict)
    for row in rows:
        if row.seconds in by_tag[row.tag]:
            raise ValueError(f"duplicate minute for {row.tag} at {row.seconds}")
        by_tag[row.tag][row.seconds] = row
    return by_tag


def preceding_five(index, tag, seconds):
    previous = [index[tag].get(seconds - 60 * offset) for offset in range(1, 6)]
    if any(row is None for row in previous):
        return None
    return previous


def score_episodes(rows, mode="primary"):
    index = build_index(rows)
    episodes = make_episodes(rows)
    baseline_by_tag = defaultdict(list)
    for row in rows:
        if row.experiment == "Baseline":
            baseline_by_tag[row.tag].append(row)

    for episode in episodes:
        run_has_gap = any(b.seconds - a.seconds != 60
                          for a, b in zip(episode.minutes, episode.minutes[1:]))
        previous = preceding_five(index, episode.tag, episode.start)
        if previous is not None:
            episode.stratum = activity_bin(sum(row.buzz for row in previous))

        if run_has_gap:
            episode.exclusion = "uncertain boundaries"
            continue
        if previous is None:
            episode.exclusion = "fewer than 5 preceding minutes"
            continue

        prior_state = previous[0].state if mode == "state" else None
        references = []
        for row in baseline_by_tag[episode.tag]:
            if row.seconds >= episode.start:
                continue
            if mode == "recent" and row.seconds < episode.start - 120 * 60:
                continue
            ref_previous = preceding_five(index, row.tag, row.seconds)
            if ref_previous is None:
                continue
            if activity_bin(sum(item.buzz for item in ref_previous)) != episode.stratum:
                continue
            if mode == "state" and ref_previous[0].state != prior_state:
                continue
            references.append(row)

        episode.baseline_n = len(references)
        episode.baseline_b = sum(row.buzz for row in references)
        if len(references) < MIN_REFERENCES:
            episode.exclusion = "fewer than 20 reference minutes"
            continue
        episode.expected = episode.observed_minutes * add_one_rate(
            episode.baseline_n, episode.baseline_b)
    return episodes


def sign_flip_p(tag_totals):
    values = [(observed - expected) / math.sqrt(expected)
              for observed, expected in tag_totals]
    if not values:
        return None
    observed_sum = sum(values)
    if len(values) <= 20:
        assignments = itertools.product((-1.0, 1.0), repeat=len(values))
        sums = (sum(value * sign for value, sign in zip(values, signs))
                for signs in assignments)
        total = 1 << len(values)
    else:
        rng = random.Random(0)
        sums = (sum(value * rng.choice((-1.0, 1.0)) for value in values)
                for _ in range(100000))
        total = 100000
    tail = sum(test_sum <= observed_sum + 1e-12 for test_sum in sums)
    return tail / total


def percentile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def summarize(episodes, kind):
    selected = [episode for episode in episodes if episode.kind == kind and episode.scored]
    by_tag = defaultdict(lambda: [0, 0.0, 0])
    by_label = defaultdict(lambda: [0, 0.0, 0])
    for episode in selected:
        for totals in (by_tag[episode.tag], by_label[episode.label]):
            totals[0] += episode.observed
            totals[1] += episode.expected
            totals[2] += 1
    tag_items = sorted(by_tag.items())
    tag_totals = [(totals[0], totals[1]) for _, totals in tag_items]
    total_o = sum(item[0] for item in tag_totals)
    total_e = sum(item[1] for item in tag_totals)
    ratio = total_o / total_e if total_e else None
    p_value = sign_flip_p(tag_totals)

    bootstrap = []
    if tag_totals:
        rng = random.Random(0)
        for _ in range(10000):
            sampled = [tag_totals[rng.randrange(len(tag_totals))] for _ in tag_totals]
            sampled_e = sum(item[1] for item in sampled)
            bootstrap.append(sum(item[0] for item in sampled) / sampled_e)
        interval = (percentile(bootstrap, 0.025), percentile(bootstrap, 0.975))
    else:
        interval = (None, None)

    leave_one_out = []
    for omitted in range(len(tag_totals)):
        retained = tag_totals[:omitted] + tag_totals[omitted + 1:]
        retained_e = sum(item[1] for item in retained)
        if retained_e:
            leave_one_out.append((tag_items[omitted][0],
                                  sum(item[0] for item in retained) / retained_e))

    return {
        "episodes": selected,
        "by_tag": tag_items,
        "by_label": sorted(by_label.items()),
        "O": total_o,
        "E": total_e,
        "ratio": ratio,
        "p": p_value,
        "interval": interval,
        "loo": leave_one_out,
    }


def fmt(value, digits=6):
    if value is None:
        return "NA"
    if isinstance(value, int):
        return str(value)
    return f"{value:.{digits}f}"


def print_group(name, summary, out):
    print(f"[{name}]", file=out)
    print(f"scored_periods\t{len(summary['episodes'])}", file=out)
    print(f"scored_tags\t{len(summary['by_tag'])}", file=out)
    print(f"total_O\t{summary['O']}", file=out)
    print(f"total_E\t{fmt(summary['E'], 12)}", file=out)
    print(f"O/E\t{fmt(summary['ratio'])}", file=out)
    print(f"sign_flip_p\t{fmt(summary['p'])}", file=out)
    print(f"bootstrap_95%\t{fmt(summary['interval'][0])}\t{fmt(summary['interval'][1])}", file=out)
    if summary["loo"]:
        values = [value for _, value in summary["loo"]]
        print(f"leave_one_tag_out_range\t{fmt(min(values))}\t{fmt(max(values))}", file=out)
        for tag, value in summary["loo"]:
            print(f"omit_{tag}\t{fmt(value)}", file=out)
    else:
        print("leave_one_tag_out_range\tNA\tNA", file=out)
    print("tag\tperiods\tO\tE\tO/E", file=out)
    for tag, (observed, expected, periods) in summary["by_tag"]:
        print(f"{tag}\t{periods}\t{observed}\t{fmt(expected, 12)}\t{fmt(observed / expected)}", file=out)
    print("label\tperiods\tO\tE\tO/E", file=out)
    for label, (observed, expected, periods) in summary["by_label"]:
        print(f"{label}\t{periods}\t{observed}\t{fmt(expected, 12)}\t{fmt(observed / expected)}", file=out)


def meets_effect(summary):
    return (summary["ratio"] is not None and summary["ratio"] <= 2 / 3
            and summary["p"] is not None and summary["p"] < 0.05)


def exposure_coverage_ceiling(rows):
    index = build_index(rows)
    baseline_tags = {row.tag for row in rows if row.experiment == "Baseline"}
    starts = [episode for episode in make_episodes(rows)
              if episode.kind == "exposure"
              and preceding_five(index, episode.tag, episode.start) is not None]
    zero_baseline = sum(episode.tag not in baseline_tags for episode in starts)
    return len(starts), zero_baseline, len(starts) - zero_baseline


def verdict(exposure, control):
    coverage = (len(exposure["episodes"]) >= COVERAGE_EPISODES
                and len(exposure["by_tag"]) >= COVERAGE_TAGS)
    control_meets = meets_effect(control)
    if not coverage:
        return "inconclusive for coverage"
    exposure_precision = (meets_effect(exposure)
                          and exposure["interval"][1] < 1
                          and exposure["loo"]
                          and all(value < 1 for _, value in exposure["loo"]))
    if exposure_precision and control_meets:
        return "confounded"
    if exposure_precision:
        return "pass"
    return "not sensitive enough at this sample"


def print_analysis(label, episodes, out, coverage_ceiling=None):
    exposure = summarize(episodes, "exposure")
    control = summarize(episodes, "control")
    print(f"===== {label} =====", file=out)
    print_group("exposure", exposure, out)
    print_group("control", control, out)
    if coverage_ceiling is not None:
        observable, zero_baseline, structural_max = coverage_ceiling
        print(f"COVERAGE_CEILING {structural_max}/{observable} "
              f"({zero_baseline} starts on zero-Baseline tags)", file=out)
    print(f"verdict\t{verdict(exposure, control)}", file=out)
    if len(control["by_tag"]) < COVERAGE_TAGS:
        print("control_limitation\ttoo few control tags to exclude confounding reliably", file=out)
    return exposure, control


def emit_episodes(episodes, out):
    print("tag\tsource_row\tlabel\tstart_seconds\tinitial_stratum\tobserved_minutes\t"
          "baseline_n\tbaseline_b\tO\tE\texclusion", file=out)
    for episode in sorted(episodes, key=lambda item: (item.tag, item.start)):
        expected = "" if episode.expected is None else f"{episode.expected:.12f}"
        baseline_n = "" if episode.baseline_n is None else str(episode.baseline_n)
        baseline_b = "" if episode.baseline_b is None else str(episode.baseline_b)
        print(f"{episode.tag}\t{episode.source_row}\t{episode.label}\t{episode.start}\t"
              f"{episode.stratum}\t{episode.observed_minutes}\t{baseline_n}\t{baseline_b}\t"
              f"{episode.observed}\t{expected}\t{episode.exclusion}", file=out)


def self_test():
    def row(tag, seconds, buzz=0, experiment="Baseline", state="1"):
        return Minute(0, tag, seconds, buzz, state, experiment)

    assert [activity_bin(value) for value in (0, 1, 2, 5)] == ["0", "1", "2+", "2+"]
    assert add_one_rate(20, 0) == 1 / 22
    assert add_one_rate(20, 20) == 21 / 22

    # Exactly 20 matching past references are eligible; future references are not.
    rows = [row("w", second, buzz=1 if second % 120 == 0 else 0)
            for second in range(0, 1500, 60)]
    rows += [row("w", 1500, experiment="SON 05")]
    rows += [row("w", second, buzz=1) for second in range(1560, 2760, 60)]
    episode = score_episodes(rows)[0]
    assert episode.baseline_n == 20, episode.baseline_n
    assert episode.baseline_b == 10
    assert not episode.exclusion

    # Nineteen references fail; a gap in an episode fails its boundaries.
    short_rows = rows[1:]
    short_episode = score_episodes(short_rows)[0]
    assert short_episode.baseline_n == 19, (short_episode.baseline_n, short_episode.exclusion)
    assert short_episode.exclusion == "fewer than 20 reference minutes"
    gap_rows = rows[:27] + rows[28:]
    gap_rows[26] = row("w", 1620, experiment="SON 05")
    gap_episode = score_episodes(gap_rows)[0]
    assert gap_episode.exclusion == "uncertain boundaries"

    # Future matching baselines cannot restore an otherwise insufficient reference.
    future_only = [row("w", second, experiment="Pre") for second in range(0, 360, 60)]
    future_only += [row("w", 360, experiment="SON 05")]
    future_only += [row("w", second, buzz=1 if second % 120 == 0 else 0)
                    for second in range(420, 2220, 60)]
    future_episode = score_episodes(future_only)[0]
    assert future_episode.baseline_n == 0
    assert future_episode.exclusion == "fewer than 20 reference minutes"

    # Starts on tags with no Baseline anywhere reduce the structural ceiling.
    no_baseline = [row("new", second, experiment="Pre") for second in range(0, 360, 60)]
    no_baseline += [row("new", 360, experiment="SON 05")]
    assert exposure_coverage_ceiling(rows + no_baseline) == (2, 1, 1)

    # Prior state is part of both episode and reference strata.
    state_rows = [row("w", second, buzz=0, state="1") for second in range(0, 1500, 60)]
    state_rows += [row("w", 1500, experiment="SON 05", state="1")]
    state_episode = score_episodes(state_rows, mode="state")[0]
    assert state_episode.stratum == "0"
    assert state_episode.baseline_n == 20

    assert sign_flip_p([(0, 1), (0, 1)]) == 0.25
    assert sign_flip_p([(2, 1), (2, 1)]) == 1.0
    assert sign_flip_p([(0, 1), (2, 1)]) == 0.75
    print("self-test: all checks passed", file=sys.stderr)


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", help="S23 spermwhale_sonar_state_series.csv")
    parser.add_argument("--episodes", action="store_true", help="write per-episode TSV to stdout")
    parser.add_argument("--self-test", action="store_true", help="run synthetic correctness checks")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.self_test:
        self_test()
        if not args.csv:
            return 0
    if not args.csv:
        raise SystemExit("CSV path is required unless --self-test is used alone")
    digest = hashlib.sha256(Path(args.csv).read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}")
    print(f"source_sha256\t{digest}", file=sys.stderr)
    rows = load_minutes(args.csv)
    primary = score_episodes(rows)
    if args.episodes:
        emit_episodes(primary, sys.stdout)
    print_analysis("primary", primary, sys.stderr,
                   coverage_ceiling=exposure_coverage_ceiling(rows))
    for mode, label in (("recent", "sensitivity: 120-minute reference"),
                        ("state", "sensitivity: prior-state stratum")):
        print_analysis(label, score_episodes(rows, mode=mode), sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
