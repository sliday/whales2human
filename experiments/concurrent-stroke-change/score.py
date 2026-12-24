"""Compare concurrent stroke agreement with phase-matched nonconcurrent dives."""
import argparse
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import warnings

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import rdata


DIGESTS = (
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
)
PAIRS = (
    ("2005-07-18", "sw05_199a", "sw05_199b", None),
    ("2017-07-01", "sw17_182a", "sw17_182b", "2017-07-01T22:18:00+00:00"),
    ("2017-07-05", "sw17_186a", "sw17_186b", "2017-07-06T04:12:00+00:00"),
    ("2019-08-29", "sw19_241a", "sw19_241b", None),
    ("2019-09-02", "sw19_244a", "sw19_245a", None),
    ("2019-09-12", "sw19_255b", "sw19_255c", None),
    ("2019-09-16", "sw19_259a", "sw19_259b", None),
)
LIMITS = (3, 8, 100, 30)


@dataclass(frozen=True)
class Window:
    clock: float
    row: int
    start: float
    end: float
    context: tuple
    sign: int


@dataclass(frozen=True)
class Case:
    first: Window
    second: Window
    substitute_first: Window
    substitute_second: Window

    def values(self):
        a, b = self.first.sign, self.second.sign
        return a * b, a * self.substitute_second.sign, self.substitute_first.sign * b

    def rows(self):
        values = self.values()
        return [self.first.row, self.second.row, self.substitute_first.row,
                self.substitute_second.row, *values]


def read_inputs(paths):
    releases = []
    for path, digest in zip(paths, DIGESTS):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected input digest for {path.name}")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            releases.append(rdata.read_rda(path))
    return releases


def load_windows(release, tag, cutoff):
    old = not tag.startswith("sw19")
    tab = release["mtab"]
    tag_field, clock_field, strokes_field = (
        ("Tag_ID", "Start_UTC", "fl_rate") if old else ("ind", "datetime", "fluken")
    )
    selected = np.flatnonzero(tab[tag_field].astype(str) == tag)
    times = tab[clock_field].to_numpy(float)
    rows = selected[np.argsort(times[selected])]
    t = times[rows]
    if not len(t) or not np.all(np.diff(t) == 60):
        raise ValueError(f"Invalid minute grid on {tag}")

    depth = tab["depth_first"].to_numpy(float)[rows]
    strokes = tab[strokes_field].to_numpy(float)[rows]
    baseline = ((tab["Session"] == "Baseline").fillna(False).to_numpy(bool)
                if old else np.asarray(release["fitBool_baseline"], dtype=bool))
    valid = baseline[rows] & np.isfinite(depth) & np.isfinite(strokes) & (strokes >= 0)
    if cutoff:
        valid &= t + 60 <= datetime.fromisoformat(cutoff).timestamp()

    deep = np.isfinite(depth) & (depth >= 20)
    edges = np.flatnonzero(deep[1:] != deep[:-1]) + 1
    windows = {}
    anchors = []
    for start, end in zip(edges, edges[1:]):
        if not deep[start] or not np.isfinite(depth[[start - 1, end]]).all():
            continue
        for center in range(start + 8, end - 7):
            if depth[center] < 200 or not valid[center - 3:center + 3].all():
                continue
            before = sum(strokes[center - 3:center])
            after = sum(strokes[center:center + 3])
            context = (center - start, end - center, depth[center],
                       (depth[center] - depth[center - 3]) / 3)
            window = Window(float(t[center]), int(rows[center]) + 1, float(t[start]),
                            float(t[end]), context, int(np.sign(after - before)))
            windows[window.clock] = window
            if (center - start - 8) % 6 == 0:
                anchors.append(window)

    return t.tolist(), windows, anchors


def nearest(times, clock):
    p = bisect_left(times, clock)
    return min(times[max(0, p - 1):p + 1], key=lambda time: (abs(time - clock), time))


def choose_replacement(removed, kept, options):
    ranked = []
    for candidate in options:
        if candidate.start < kept.end and kept.start < candidate.end:
            continue
        gaps = tuple(abs(x - y) / limit for x, y, limit in zip(removed.context, candidate.context, LIMITS))
        if max(gaps) <= 1:
            ranked.append((sum(gaps), candidate.clock, candidate))
    return min(ranked)[2] if ranked else None


def match(first, second, shift):
    _, a_windows, anchors = first
    b_times, b_windows, _ = second
    matched = {}
    eligible = 0
    for a in anchors:
        t = nearest(b_times, a.clock)
        if abs(t - a.clock) > 30:
            continue
        b = b_windows.get(t + shift)
        if b is None:
            continue
        eligible += 1
        other_a = choose_replacement(a, b, a_windows.values())
        other_b = choose_replacement(b, a, b_windows.values())
        if other_a is not None and other_b is not None:
            matched[a.row] = Case(a, b, other_a, other_b)
    return matched, eligible


def date_summary(cases):
    dives = defaultdict(list)
    values = []
    for case in cases.values():
        value = case.values()
        values.append(value)
        dives[case.first.start, case.second.start].append(value)
    info = {"windows": len(cases), "dive_pairs": len(dives)}
    if not dives:
        return info
    observed, keep_first, keep_second = np.mean(
        [np.mean(group, axis=0) for group in dives.values()], axis=0
    )
    control = (keep_first + keep_second) / 2
    info.update(observed=observed, keep_first=keep_first, keep_second=keep_second,
                control=control, gain=observed - control,
                observed_signs=[sum(v[0] == sign for v in values) for sign in (-1, 0, 1)],
                control_signs=[sum(col.count(sign) for col in zip(*(v[1:] for v in values)))
                               for sign in (-1, 0, 1)],
                paired_direction=[
                    sum(int(np.sign(2 * v[0] - v[1] - v[2])) == sign for v in values)
                    for sign in (-1, 0, 1)])
    return info


def aggregate(dates):
    with_cases = {d: v for d, v in dates.items() if v["windows"]}
    return {
        "windows": sum(v["windows"] for v in with_cases.values()),
        "dive_pairs": sum(v["dive_pairs"] for v in with_cases.values()),
        "dates": len(with_cases),
        **{field: float(np.mean([v[field] for v in with_cases.values()])) if with_cases else None
           for field in ("observed", "control", "gain")},
    }


def score(paths):
    releases = read_inputs(paths)
    dates = {}
    common = {shift: {} for shift in (-60, 0, 60)}
    all_cases = {}
    for date, a, b, cutoff in PAIRS:
        release = releases[int(a.startswith("sw19"))]
        first, second = (load_windows(release, tag, cutoff) for tag in (a, b))
        results = {shift: match(first, second, shift) for shift in common}
        nominal, eligible = results[0]
        dates[date] = date_summary(nominal) | {"eligible": eligible, "anchors": len(first[2])}
        rows = results[-60][0].keys() & nominal.keys() & results[60][0].keys()
        for shift, (cases, _) in results.items():
            common[shift][date] = date_summary({row: case for row, case in cases.items() if row in rows})
        all_cases[date] = {str(shift): [case.rows() for case in cases.values()]
                           for shift, (cases, _) in results.items()}

    totals = aggregate(dates)
    effects = np.array([v["gain"] for v in dates.values() if v["windows"]])
    interval = None
    if len(effects):
        draws = np.random.default_rng(354).choice(effects, (10000, len(effects)), replace=True)
        interval = np.quantile(draws.mean(axis=1), [.025, .975]).tolist()
    omissions = {
        date: aggregate({d: v for d, v in dates.items() if d != date})["gain"]
        for date, info in dates.items() if info["windows"]
    }
    common_totals = {str(shift): aggregate(per_date) for shift, per_date in common.items()}
    coverage = (
        totals["dive_pairs"] >= 30
        and sum(v["dive_pairs"] >= 2 for v in dates.values()) >= 5
        and all(v["dive_pairs"] >= 20 and v["dates"] >= 5 for v in common_totals.values())
    )
    supported = (coverage and totals["gain"] >= .10 and interval[0] > 0
                 and all(gain > 0 for gain in omissions.values())
                 and all(common_totals[str(s)]["gain"] > 0 for s in (-60, 60)))
    verdict = "supported" if supported else "unsupported" if coverage else "inconclusive coverage"
    return {"verdict": verdict, "total": totals, "interval": interval, "dates": dates,
            "without_date": omissions, "clock_common": common_totals}, all_cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("early", type=Path)
    parser.add_argument("late", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    report, cases = score([args.early, args.late])
    print(json.dumps(report, indent=2))
    if args.private_cases:
        args.private_cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
