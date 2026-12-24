"""Replay the frozen bottom echo comparison."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.io import loadmat

FILES = {
    "data": ("whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    "dive": ("diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    "echo": ("echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
}
OFFSETS = (-2, -0.04, 0, 0.04, 2)
SPEEDS = (1480, 1500, 1530)
PRIMARY = (1, 2)
MODELS = ("beam", "vertical", "fixed", "reversed")


def inputs(root):
    tables = []
    for suffix, (key, digest) in FILES.items():
        path = root / f"sw17_196a_{suffix}.mat"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256: {path.name}")
        tables.append(loadmat(path, struct_as_record=False, squeeze_me=True)[key].ravel())
    if any(len(table) != 27 for table in tables):
        raise ValueError("Unexpected dive count")
    return zip(*tables)


def opportunities(root):
    counts = Counter()
    groups = {}
    for dive_id, (whale, dive, echo) in enumerate(inputs(root), 1):
        raw_clicks = np.ravel(whale.CLclean)
        if (whale.dive_no != dive_id or echo.dive_no != dive_id
                or dive.name != "sw17_196a"
                or not np.array_equal(raw_clicks, np.ravel(echo.CLclean), equal_nan=True)):
            raise ValueError(f"Unexpected dive identity or clock: {dive_id}")
        cells = np.ravel(echo.bottom)
        if not cells.size or (cells.dtype.kind == "f" and np.isnan(cells).all()):
            counts["missing_bottom_dives"] += 1
            continue
        if cells.dtype.kind != "O":
            raise ValueError(f"Unexpected bottom field: {dive_id}")
        counts["bottom_cells"] += len(cells)
        depth = np.ravel(dive.depth_data)
        pitch = np.ravel(dive.pitch_data)
        duration = dive.dive_end - dive.dive_start
        if (dive.depth_fs != 25 or len(depth) != len(pitch)
                or abs(len(depth) - 25 * duration) > 1.00001):
            counts["sensor_dive_cells"] += len(cells)
            continue
        grid = dive.dive_start + np.arange(len(depth)) / 25
        clicks = np.sort(raw_clicks[np.isfinite(raw_clicks)])
        candidates = []
        for ordinal, cell in enumerate(cells, 1):
            cell = np.asarray(cell)
            if cell.ndim != 2 or cell.shape[0] < 2 or cell.shape[1] != 3:
                counts["shape"] += 1
                continue
            t, lag = cell[[0, -1], :2].T
            if not np.isfinite([t, lag]).all() or min(lag) <= 0:
                counts["invalid_endpoint"] += 1
                continue
            lower = clicks.searchsorted(t - 0.001, side="left")
            upper = clicks.searchsorted(t + 0.001, side="right")
            if not np.all(upper - lower == 1) or lower[0] >= lower[1]:
                counts["click_join"] += 1
                continue
            arrival = t + lag
            if not 0.5 <= t[1] - t[0] <= 8 or arrival[0] >= arrival[1]:
                counts["chronology"] += 1
                continue
            lookup = t + np.asarray(OFFSETS)[:, None]
            z = np.interp(lookup, grid, depth, left=np.nan, right=np.nan)
            p = np.interp(lookup, grid, pitch, left=np.nan, right=np.nan)
            if not np.isfinite([z, p]).all():
                counts["sensor_samples"] += 1
                continue
            if not np.all((-85 <= p) & (p <= -12)) or not np.all(abs(p[:, 1] - p[:, 0]) >= 4):
                counts["angle"] += 1
                continue
            a1, a2 = np.sin(np.deg2rad(-p)).T
            depth_change = z[:, 0] - z[:, 1]
            r1, r2 = (np.asarray(SPEEDS)[:, None] * lag / 2).T[:, :, None]
            axis_height = r1 * a1 + depth_change
            vertical_range = r1 + depth_change
            if np.any(axis_height <= 0) or np.any(vertical_range <= 0):
                counts["clearance"] += 1
                continue
            predictions = np.stack([
                axis_height / a2, vertical_range, np.broadcast_to(r1, axis_height.shape),
                axis_height * a2 / a1**2,
            ], axis=-1)
            error = abs(predictions - r2[..., None])
            candidates.append((arrival[1], t[0], ordinal, p[PRIMARY[1], 1] > p[PRIMARY[1], 0], error))
        retained = []
        end = -np.inf
        for arrival, start, ordinal, rising, error in sorted(candidates, key=lambda row: row[:3]):
            if start > end + 0.002:
                end = arrival
                retained.append((ordinal, rising, error))
            else:
                counts["overlap"] += 1
        if len(retained) >= 2:
            groups[dive_id] = retained
        else:
            counts["small_dive_cells"] += len(retained)
    return counts, groups


def comparison(counts, groups):
    size = sum(map(len, groups.values()))
    result = {"flow": dict(sorted(counts.items())), "tracks": size, "dives": len(groups)}
    if sum(n for k, n in counts.items() if k not in {"bottom_cells", "missing_bottom_dives"}) + size != counts["bottom_cells"]:
        raise ValueError("Cell disposition does not reconcile")
    if not groups:
        return {**result, "verdict": "unresolved"}
    case_ids = "\n".join(f"{dive}:{row[0]}" for dive, rows in groups.items() for row in rows)
    all_errors = np.array([row[2] for rows in groups.values() for row in rows])
    rises = np.array([row[1] for rows in groups.values() for row in rows])
    dive_errors = np.array([np.mean([row[2] for row in rows], axis=0) for rows in groups.values()])
    primary = dive_errors[:, *PRIMARY, :]
    gains = primary[:, 1:] - primary[:, :1]
    equal = dive_errors.mean(axis=0)
    conditions = equal[..., 1:] - equal[..., :1]
    rng = np.random.default_rng(1793)
    draws = gains[rng.integers(0, len(groups), size=(1999, len(groups)))].mean(axis=1)
    limits = np.quantile(np.column_stack((draws, draws.min(axis=1))), [0.025, 0.975], axis=0)
    omit = (gains.sum(axis=0) - gains) / (len(groups) - 1) if len(groups) > 1 else []
    verdict = "unresolved"
    if size >= 60 and len(groups) >= 6:
        if (np.min(conditions[PRIMARY]) >= 3 and limits[0, 3] > 0
                and np.min(conditions) > 0 and np.min(omit) > 0):
            verdict = "beam"
        elif limits[1, 0] < 0 and np.max(conditions[..., 0]) < 0 and np.max(omit[:, 0]) < 0:
            verdict = "vertical"
    by_pitch = {}
    for name, mask in (("up", rises), ("down", ~rises)):
        errors = all_errors[mask][:, *PRIMARY, :]
        by_pitch[name] = {"n": len(errors), "mae": errors.mean(axis=0).tolist() if len(errors) else []}
    result.update(
        selection_sha256=sha256(case_ids.encode()).hexdigest(),
        primary_mae=equal[PRIMARY].tolist(),
        pooled_mae=all_errors[:, *PRIMARY, :].mean(axis=0).tolist(),
        primary_gains=conditions[PRIMARY].tolist(),
        by_dive={str(dive): {"n": len(groups[dive]), "gains": row.tolist()}
                 for dive, row in zip(groups, gains)},
        by_pitch=by_pitch, intervals=limits.T.tolist(),
        omit_ranges=np.stack((omit.min(axis=0), omit.max(axis=0)), axis=-1).tolist() if len(omit) else [],
        sensitivity=conditions.tolist(), verdict=verdict,
    )
    return result


def write_cases(path, groups):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("dive", "cell", "pitch_up", *MODELS))
        for dive, rows in groups.items():
            for ordinal, rising, error in rows:
                writer.writerow((dive, ordinal, int(rising), *error[PRIMARY]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    counts, groups = opportunities(args.inputs)
    if args.cases:
        write_cases(args.cases, groups)
    print(json.dumps(comparison(counts, groups), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
