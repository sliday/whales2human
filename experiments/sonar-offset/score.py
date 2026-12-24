import argparse
from datetime import datetime, timezone
from hashlib import sha256
import os
from pathlib import Path
import random
from statistics import mean
import warnings

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
import rdata

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
TAGS = (
    "sw16_130a", "sw16_134b", "sw16_135a", "sw16_136a", "sw17_180a",
    "sw17_182b", "sw17_184a", "sw17_186b", "sw17_188a", "sw17_191a",
)
ACTIVE = {"CAS", "CAS2", "HPAS", "MPAS"}
FIELDS = ("RC_prop", "depth_first", "fl_rate")


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S148M input SHA-256")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message='Missing constructor for R class "POSIX')
        return rdata.read_rda(path)


def choose_passes(schedule):
    focal = schedule[schedule.Focal]
    passes = focal[focal.Session.isin(ACTIVE | {"NS"})]
    if (
        not np.isfinite(passes[["Start_UTC", "End_UTC"]]).to_numpy().all()
        or (passes.End_UTC <= passes.Start_UTC).any()
        or passes.Start_UTC.duplicated().any()
    ):
        return [], "invalid or conflicting pass schedule"
    active = passes[passes.Session.isin(ACTIVE)]
    if active.empty:
        return [], "no scheduled focal active pass"
    controls = passes[(passes.Session == "NS") & (passes.End_UTC <= active.Start_UTC.iloc[0])]
    if controls.empty:
        return [], "no preceding focal NS"
    # End-time ties use the later start. The pinned records contain none.
    control = controls.sort_values(["End_UTC", "Start_UTC"]).iloc[-1]
    selected = [("NS", control)]
    selected.extend(
        ("first" if number == 0 else "repeat", row)
        for number, (_, row) in enumerate(active.iterrows())
    )
    return selected, None


def windows(record, boundary):
    return [
        record[(record.Start_UTC >= boundary + low)
               & (record.Start_UTC + 60 <= boundary + high)]
        for low, high in ((-600, -120), (120, 600))
    ]


def assess(record, schedule, event):
    end = event.End_UTC
    if not 2340 <= end - event.Start_UTC <= 2460:
        return (), None, "duration outside [2340,2460]"
    other = schedule.drop(event.name)
    clashes = other[(other.Session != "Baseline")
                    & (np.maximum(other.Start_UTC, end - 1800)
                       < np.minimum(other.End_UTC, end + 600))]
    if not clashes.empty:
        return (), None, "overlap with " + ",".join(map(str, clashes.Session))

    sides = windows(record, end) + windows(record, end - 1200)
    valid = [side[np.isfinite(side.RC_prop) & side.RC_prop.between(0, 60)] for side in sides]
    counts = tuple(map(len, valid))
    if any(side.Start_UTC.duplicated().any() for side in sides):
        return counts, None, "duplicate candidate minute start"
    if any(len(side) < 7 or not (np.diff(side.Start_UTC) == 60).all() for side in valid):
        return counts, None, "insufficient consecutive annotated minutes"
    values = {}
    for field in FIELDS:
        if all(np.isfinite(side[field]).all() for side in valid):
            before, after, inner_before, inner_after = [side[field].mean() for side in valid]
            values[field] = (after - before, inner_after - inner_before)
    return counts, values, None


def components(episodes, field):
    """First, repeat and NS components on a common set of dates."""
    by_type = {}
    for kind, values in episodes:
        if field in values:
            by_type.setdefault(kind, []).append(values[field])
    if not {"NS", "first", "repeat"}.issubset(by_type):
        return None
    return tuple(
        tuple(mean(column) for column in zip(*by_type[kind]))
        for kind in ("first", "repeat", "NS")
    )


def paired(components_by_kind):
    first, repeat, ns = (end - interior for end, interior in components_by_kind)
    return first - ns, repeat - ns


def fmt(numbers):
    return " ".join(f"{number:+.6f}" for number in numbers)


def summarize(results):
    n = len(results)
    print(f"Complete encounter dates: {n}/{len(TAGS)}")
    if n < 8:
        print("Decision: insufficient coverage")
        return
    for field in FIELDS:
        cohort = [(tag, report[field]) for tag, report in results if report[field] is not None]
        print(f"\n{field}: {len(cohort)} dates; pairs are D(end), D(interior)")
        if not cohort:
            continue
        for tag, data in cohort:
            print(tag, " | ".join(fmt(value) for value in data), "| paired", fmt(paired(data)))
        print("Equal-date components:",
              " | ".join(fmt(map(mean, zip(*group))) for group in zip(*(data for _, data in cohort))))
        if field != "RC_prop":
            continue
        changes = [paired(data) for _, data in cohort]
        point = tuple(map(mean, zip(*changes)))
        real = [mean(data[i][0] for _, data in cohort) for i in (0, 1)]
        gen = random.Random(0)
        draws = [tuple(map(mean, zip(*gen.choices(changes, k=n)))) for _ in range(10_000)]
        ci = [(sorted(column)[249], sorted(column)[9749]) for column in zip(*draws)]
        print("Paired mean:", fmt(point))
        print("95% intervals:", " | ".join(map(fmt, ci)))
        omitted = []
        for i, (tag, _) in enumerate(cohort):
            estimate = tuple(map(mean, zip(*(changes[:i] + changes[i + 1:]))))
            omitted.append(estimate)
            print("Omit", tag, fmt(estimate))
        supported = (min(real) > 0 and all(low > 0 for low, _ in ci)
                     and all(min(values) > 0 for values in omitted))
        print("Decision:", "localized rebound supported" if supported else "localized rebound unsupported")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    data = load(parser.parse_args().input)
    sessions = data["etab"][["Tag_ID", "Session", "Start_UTC", "End_UTC", "Focal"]].drop_duplicates()
    minutes = data["mtab"]
    results = []
    totals = {"NS": [0, 0], "first": [0, 0], "repeat": [0, 0]}
    for tag in TAGS:
        schedule = sessions[sessions.Tag_ID == tag].sort_values("Start_UTC")
        record = minutes[minutes.Tag_ID == tag].sort_values("Start_UTC")
        date = datetime.fromtimestamp(
            schedule.loc[schedule.Session == "Tagging", "Start_UTC"].min(), timezone.utc
        ).date()
        chosen, issue = choose_passes(schedule)
        if issue:
            print(tag, date, "excluded:", issue)
            continue
        usable = []
        for number, (kind, event) in enumerate(chosen):
            totals[kind][0] += 1
            counts, values, issue = assess(record, schedule, event)
            prefix = f"{tag} {date} {number} {kind} {event.Session} {counts}"
            if issue:
                print(prefix, "excluded:", issue)
                continue
            totals[kind][1] += 1
            print(prefix, "D", fmt(values["RC_prop"]))
            usable.append((kind, values))
        report = {field: components(usable, field) for field in FIELDS}
        if report["RC_prop"] is not None:
            results.append((tag, report))
        else:
            print(tag, "excluded: needs first active, repeat active and NS")
    print("Eligible / considered:", " ".join(
        f"{key} {eligible}/{considered}" for key, (considered, eligible) in totals.items()
    ))
    summarize(results)


if __name__ == "__main__":
    main()
