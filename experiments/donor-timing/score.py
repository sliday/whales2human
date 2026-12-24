"""Blocked comparison of named and anonymous buzz timing on two spent trios."""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

DIGESTS = (
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
)
MINUTE = 600
HOUR = 60 * MINUTE


@dataclass
class Track:
    t: np.ndarray
    row: np.ndarray
    depth: np.ndarray
    base: np.ndarray
    marks: np.ndarray


@dataclass
class Case:
    tag: str
    t: int
    hour: int
    row: int
    donor_rows: tuple
    x: list
    timing: tuple
    swap: bool
    deep: bool
    y: int


def read(path, newer):
    release = rdata.read_rda(path)
    mtab = release["mtab"]
    if newer:
        mtab = mtab.assign(base=release["fitBool_baseline"])
        id_col, clock, cue = "ind", "datetime", "BUZZ_pres"
        tags = ("sw19_255b", "sw19_255c", "sw19_255d")
    else:
        mtab = mtab.assign(base=mtab.Session == "Baseline")
        id_col, clock, cue = "Tag_ID", "Start_UTC", "nBUZZ"
        tags = ("sw05_199a", "sw05_199b", "sw05_199c")

    tracks = {}
    for tag in tags:
        rows = mtab[mtab[id_col] == tag].sort_values(clock)
        t, depth, cue_value = rows[[clock, "depth_first", cue]].to_numpy(
            float, na_value=np.nan
        ).T
        ticks = np.rint(10 * t).astype(np.int64)
        if (not len(t) or not np.isfinite(t).all() or
                np.max(abs(t - ticks / 10)) > .0001 or
                np.any(np.diff(ticks) != MINUTE)):
            raise ValueError(f"irregular minute grid for {tag}")
        if not newer:
            hhmmss = dict(a=(11, 5, 47), b=(12, 43, 15), c=(14, 57, 12))[tag[-1]]
            expected = datetime(2005, 7, 18, *hhmmss, tzinfo=timezone.utc).timestamp()
            elapsed = rows.sfromtot.to_numpy(float, na_value=np.nan)
            if not np.isfinite(elapsed).all() or np.max(abs(t - elapsed - expected)) > .2:
                raise ValueError(f"recording origin differs for {tag}")
        base = rows.base.to_numpy(bool, na_value=False)
        valid = np.isin(cue_value, (0, 1)) if newer else np.isfinite(cue_value) & (cue_value >= 0)
        marks = np.where(base & valid, cue_value > 0, np.nan)
        tracks[tag] = Track(ticks, rows.index.to_numpy(int), depth, base, marks)
    return tracks


def donor_bins(track, anchor):
    j = np.searchsorted(track.t, anchor - 2 * MINUTE, side="right") - 1
    if j < 2 or track.t[j] + MINUTE <= anchor - 2 * MINUTE:
        return None
    return slice(j, j - 3 if j >= 3 else None, -1)


def cases(tracks, sham=False):
    out, drops = [], Counter()
    origin = min(track.t[0] for track in tracks.values())
    for tag, recipient in tracks.items():
        if tag.endswith("255d"):
            continue
        donors = [(name, track) for name, track in sorted(tracks.items()) if name != tag]
        for i, t in enumerate(recipient.t):
            depth = recipient.depth[i-3:i+1] if i >= 3 else []
            history = recipient.marks[i-3:i] if i >= 3 else []
            if i < 3 or not np.isfinite(depth).all() or not np.isfinite(history).all():
                drops[tag, "B history"] += 1
                continue
            if not np.isfinite(recipient.marks[i]):
                drops[tag, "B outcome"] += 1
                continue

            anchor = t + 6 * MINUTE if sham else t
            windows = [donor_bins(donor, anchor) for _, donor in donors]
            if None in windows:
                drops[tag, "donor timing"] += 1
                continue
            marks = np.array([donor.marks[window] for (_, donor), window in zip(donors, windows)])
            if not np.isfinite(marks).all():
                drops[tag, "donor marks"] += 1
                continue

            z = depth[-1]
            move = z - depth[0]
            x = [z, z - depth[-2], move, *history, (t - origin) / MINUTE]
            for name, donor in donors:
                if name.endswith("255d"):
                    continue
                j = np.searchsorted(donor.t, t, side="right") - 1
                if j < 3 or not (donor.base[j] and donor.base[j-3]):
                    break
                a, b = donor.depth[[j, j-3]]
                if not np.isfinite([a, b]).all():
                    break
                x.extend((a, a - b, abs(a - z)))
            else:
                a, c = marks
                donor_totals = marks.sum(axis=1)
                x.extend(a + c)
                x.extend((marks[:, j] * marks[:, k]).sum() for j, k in ((0, 1), (0, 2), (1, 2)))
                x.extend(donor_totals)
                d = a - c
                timing = (d[0] - d[1], d[2] - d[1])
                swap = donor_totals[0] == donor_totals[1] and any(timing)
                rows = tuple(tuple(donor.row[window]) for (_, donor), window in zip(donors, windows))
                out.append(Case(tag, t, (t - origin) // HOUR, recipient.row[i], rows,
                                x, timing, swap, z >= 100 and move > -50, int(recipient.marks[i])))
                continue
            drops[tag, "donor geometry"] += 1
    return origin, out, drops


def fit(train, y, test):
    mean, scale = train.mean(axis=0), train.std(axis=0)
    scale[scale == 0] = 1
    design = np.column_stack((np.ones(len(train)), (train - mean) / scale))

    def objective(beta):
        eta = design @ beta
        slopes = beta[1:]
        loss = (np.logaddexp(0, eta) - y * eta).mean() + .01 * (slopes @ slopes)
        gradient = (design.T @ (expit(eta) - y)) / len(y)
        gradient[1:] += .02 * slopes
        return loss, gradient

    result = minimize(objective, np.zeros(design.shape[1]), jac=True, method="L-BFGS-B",
                      options={"maxiter": 1000, "ftol": 1e-12, "gtol": 1e-8})
    if not result.success:
        raise RuntimeError(result.message)
    return expit(result.x[0] + ((test - mean) / scale) @ result.x[1:])


def forecasts(origin, rows):
    result, omitted = {}, Counter()
    for tag in sorted(set(row.tag for row in rows)):
        by_tag = [row for row in rows if row.tag == tag]
        t = np.array([row.t for row in by_tag])
        hour = np.array([row.hour for row in by_tag])
        y = np.array([row.y for row in by_tag])
        x = np.array([row.x for row in by_tag])
        full = np.column_stack((x, np.array([row.timing for row in by_tag])))
        for block in sorted(set(hour)):
            start = origin + block * HOUR
            train = (t < start - 5 * MINUTE) | (t >= start + HOUR + 5 * MINUTE)
            test = hour == block
            if len(set(y[train])) < 2:
                omitted[tag, block] = int(test.sum())
                continue
            p_base = fit(x[train], y[train], x[test])
            changed = full[test].copy()
            changed[:, -2:] *= -1
            n = int(test.sum())
            p_timing = fit(full[train], y[train], np.concatenate((full[test], changed)))
            for row, a, b, c in zip(np.array(by_tag, dtype=object)[test], p_base,
                                    p_timing[:n], p_timing[n:]):
                result[row.tag, row.row] = (row, a, b, c if row.swap else np.nan)
    return result, omitted


def summary(label, records, swap=False):
    if not records:
        print(label, "no scored rows")
        return np.nan
    a = np.array([(row.y, p, q, s) for row, p, q, s in records])
    first, second = (3, 2) if swap else (1, 2)
    reference = np.mean((a[:, first] - a[:, 0]) ** 2)
    updated = np.mean((a[:, second] - a[:, 0]) ** 2)
    positives = [row for row, *_ in records if row.y]
    print(label, f"{len(positives)}/{len(records)} positives in {len(set(r.hour for r in positives))} hours",
          f"loss {reference:.9f} {updated:.9f} gain {reference - updated:+.9f}")
    return reference - updated


def record_details(writer, panel, view, records):
    if writer is None:
        return
    for row, p, q, swapped in records:
        writer.writerow((panel, view, row.tag, row.t, row.hour, row.row,
                         *row.donor_rows[0], *row.donor_rows[1], *row.timing,
                         int(row.swap), int(row.deep), row.y, p, q, swapped,
                         (p - row.y)**2, (q - row.y)**2, (swapped - row.y)**2))


def report(panel, tracks, writer):
    origin, rows, drops = cases(tracks)
    nominal, omitted = forecasts(origin, rows)
    records = list(nominal.values())
    print(panel, "nominal exclusions", *sorted(drops.items()))
    print(panel, "fold omissions", *sorted(omitted.items()))
    summary(panel + " nominal", records)
    summary("timing-informative", [r for r in records if any(r[0].timing)])
    summary("constrained swap", [r for r in records if r[0].swap], swap=True)
    summary("deep and not strongly rising", [r for r in records if r[0].deep])
    record_details(writer, panel, "nominal", records)
    for attr in ("tag", "hour"):
        values = sorted(set(getattr(r[0], attr) for r in records))
        for value in values:
            summary(f"{attr} {value}", [r for r in records if getattr(r[0], attr) == value])
        gains = [summary(f"omit {attr} {value}",
                         [r for r in records if getattr(r[0], attr) != value]) for value in values]
        if gains:
            print(f"omit {attr} range", f"{min(gains):+.9f} {max(gains):+.9f}")

    _, sham_rows, sham_drops = cases(tracks, sham=True)
    print(panel, "sham exclusions", *sorted(sham_drops.items()))
    common = {(r.tag, r.row) for r in rows} & {(r.tag, r.row) for r in sham_rows}
    original, original_omitted = forecasts(origin, [r for r in rows if (r.tag, r.row) in common])
    sham, sham_omitted = forecasts(origin, [r for r in sham_rows if (r.tag, r.row) in common])
    print(panel, "common fold omissions", sorted(original_omitted.items()), sorted(sham_omitted.items()))
    common = sorted(original.keys() & sham.keys())
    for view, output in (("original common", original), ("sham common", sham)):
        matched = [output[k] for k in common]
        summary(view, matched)
        record_details(writer, panel, view, matched)

    for offsets in product((-50, 50), repeat=2):
        shifted = {tag: replace(track, t=track.t + offset)
                   for (tag, track), offset in zip(tracks.items(), (0, *offsets))}
        shifted_origin, shifted_rows, shifted_drops = cases(shifted)
        scored, shifted_omitted = forecasts(shifted_origin, shifted_rows)
        print("clock exclusions", offsets, sorted(shifted_drops.items()), sorted(shifted_omitted.items()))
        summary(f"clock {offsets}", list(scored.values()))
        record_details(writer, panel, f"clock {offsets}", list(scored.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s148m", type=Path)
    parser.add_argument("s160w", type=Path)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    paths = (args.s148m, args.s160w)
    for path, expected in zip(paths, DIGESTS):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"input digest does not match {path.name}")
    if args.details:
        with args.details.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(("panel", "view", "tag", "tick", "hour", "target_row",
                             "a0", "a1", "a2", "c0", "c1", "c2", "recent", "old",
                             "swap", "deep", "y", "baseline", "timing", "swapped",
                             "base_error", "timing_error", "swap_error"))
            for newer, path in enumerate(paths):
                report(("2005", "2019")[newer], read(path, newer), writer)
    else:
        for newer, path in enumerate(paths):
            report(("2005", "2019")[newer], read(path, newer), None)


if __name__ == "__main__":
    main()
