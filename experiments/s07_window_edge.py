"""Rebuild the frozen S07 pair set and audit local window padding sensitivity."""
import argparse
import csv
import hashlib
import importlib.util
import math
import wave
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

FS = 120000
CLIPS = [i for i in range(1204, 1423) if i != 1390]
K_VALUES = (2, 15, 30, 45, 60)
PADS = ("zero", "reflect")
SIDES = ("left", "right")
MANIFEST = Path(__file__).with_name("stereo-caller-label.sha256")
MANIFEST_SHA256 = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def verify(root):
    manifest = MANIFEST.read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST_SHA256:
        raise ValueError("S07 manifest hash mismatch")
    for line in manifest.decode("utf-8").splitlines():
        digest, relative = line.split(maxsplit=1)
        path = root / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"input hash mismatch: {relative}")
    table = root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    expected = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if hashlib.sha256(table.read_bytes()).hexdigest() != expected:
        raise ValueError("S19A input hash mismatch")


def mapped_rows(path):
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            if line not in range(2, 220) or row.get("Tag") != "sw061b":
                continue
            count = int(number(row.get("nClicks")))
            gaps = []
            for index in range(1, 41):
                if len(gaps) >= count - 1:
                    break
                gap = number(row.get(f"ICI{index}"))
                if gap <= 0:
                    break
                gaps.append(gap)
            if count < 1:
                continue
            times = [number(row["TsTo"])]
            for gap in gaps:
                times.append(times[-1] + gap)
            rows.append({"line": line, "rec": row["REC"],
                         "whale": int(number(row["Whale"])),
                         "times": times, "duration": number(row["Duration"])})
    recs = []
    for row in sorted(rows, key=lambda item: item["line"]):
        if row["rec"] not in recs:
            recs.append(row["rec"])
    ordered = []
    for rec in recs:
        ordered.extend(sorted((row for row in rows if row["rec"] == rec),
                              key=lambda item: (item["whale"], item["line"])))
    if len(ordered) != 218:
        raise ValueError(f"expected 218 mapped S19A rows, got {len(ordered)}")
    return list(zip(CLIPS, ordered))


def read_wav(path):
    with wave.open(str(path), "rb") as source:
        if (source.getnchannels(), source.getframerate(), source.getsampwidth()) != (2, FS, 2):
            raise ValueError(f"unexpected WAV format: {path.name}")
        data = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
        return data.reshape(-1, 2).copy()


def overlap_components(root):
    helper_path = Path(__file__).with_name("waveforms.py")
    spec = importlib.util.spec_from_file_location("waveforms", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    files = {clip: root / "S07" / f"{clip}.wav" for clip in CLIPS}
    capture = StringIO()
    with redirect_stdout(capture):
        helper.overlap(files, False, groups_only=True)
    components = {}
    for line in capture.getvalue().splitlines()[1:]:
        filename, group = line.split(",")
        components[int(filename[:-4])] = int(group)
    if len(components) != 218:
        raise ValueError("incomplete exact-overlap component inventory")
    return components


def ncc(left, right):
    count = len(left)
    if count != 120 or len(right) != count:
        raise ValueError("NCC requires two 120-sample windows")
    taper = np.hanning(count)
    a = (left - left.mean()) * taper
    b = (right - right.mean()) * taper
    length = 2 * count
    oversample = 32
    cross = np.fft.irfft(np.conj(np.fft.rfft(a, length)) *
                         np.fft.rfft(b, length), length * oversample) * oversample
    cross = np.r_[cross[-count * oversample:], cross[:count * oversample + 1]]
    lags = np.arange(-count * oversample, count * oversample + 1) / oversample / FS * 1e6
    allowed = np.abs(lags) <= 40.0
    denominator = math.sqrt(float(a @ a) * float(b @ b))
    return float(np.max(np.abs(cross[allowed])) / denominator) if denominator else 0.0


def padded_window(window, side, pad, keep):
    missing = 60 - keep
    if side == "left":
        crop = window[60 - keep:]
        widths = (missing, 0)
    else:
        crop = window[:60 + keep]
        widths = (0, missing)
    if not missing:
        return crop
    if pad == "zero":
        return np.pad(crop, (widths, (0, 0)), mode="constant", constant_values=0)
    return np.pad(crop, (widths, (0, 0)), mode="reflect")


def rebuild_pairs(root, components):
    joined = mapped_rows(root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
    sos = butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos")
    pairs = []
    counts = defaultdict(int)
    for clip, row in joined:
        raw = read_wav(root / "S07" / f"{clip}.wav")
        if abs(len(raw) / FS - 1.0 - row["duration"]) > 2 / FS:
            raise ValueError(f"duration mismatch in clip {clip}")
        filtered = sosfiltfilt(sos, raw.astype(float), axis=0)
        joint = np.abs(filtered[:, 0]) + np.abs(filtered[:, 1])
        magnitude = np.abs(raw.astype(np.int32))
        marks = []
        for time in row["times"]:
            counts["marked"] += 1
            anchor = round((time - row["times"][0] + 0.5) * FS)
            ambiguous = any(
                abs(time - other_time) <= 0.003
                for other_clip, other_row in joined if other_clip == clip and other_row["line"] != row["line"]
                for other_time in other_row["times"])
            if ambiguous:
                counts["ambiguous"] += 1
                continue
            low, high = max(0, anchor - 240), min(len(filtered), anchor + 241)
            center = low + int(np.argmax(joint[low:high]))
            if center < 60 or center + 60 > len(filtered):
                counts["edge"] += 1
                continue
            if np.max(magnitude[center - 60:center + 61]) >= 0.999 * 32767:
                counts["clipped"] += 1
                continue
            marks.append((center, float(joint[center]), time))
        peaks, _ = find_peaks(joint, distance=240)
        decoys = []
        for center in peaks:
            if center < 60 or center + 60 > len(filtered):
                continue
            if np.max(magnitude[center - 60:center + 61]) >= 0.999 * 32767:
                continue
            near_mark = any(
                abs(center - round((time - other_row["times"][0] + 0.5) * FS)) < 360
                for _, other_row in joined for time in other_row["times"]
                if _ == clip)
            if near_mark:
                continue
            decoys.append((int(center), float(joint[center])))
        counts["decoy_candidates"] += len(decoys)
        used = set()
        for center, amplitude, time in sorted(marks, key=lambda item: item[2]):
            options = [(abs(20 * math.log10(level / amplitude)), abs(decoy_center - center),
                        decoy_center, index) for index, (decoy_center, level) in enumerate(decoys)
                       if index not in used and level > 0 and
                       abs(20 * math.log10(level / amplitude)) <= 3]
            if not options:
                counts["unmatched_mark"] += 1
                continue
            _, _, decoy_center, index = min(options)
            used.add(index)
            pairs.append((clip, components[clip], center, decoy_center, filtered))
            counts["paired"] += 1
        counts["unmatched_decoy"] += max(0, len(decoys) - len(used))
    if len(pairs) != 289 or len({pair[1] for pair in pairs}) != 76:
        raise ValueError(f"fixed pair replay mismatch: {len(pairs)} pairs, "
                         f"{len({pair[1] for pair in pairs})} components")
    return pairs, counts


def score(root):
    verify(root)
    components = overlap_components(root)
    pairs, counts = rebuild_pairs(root, components)
    per_condition = defaultdict(lambda: defaultdict(list))
    reference = defaultdict(list)
    for clip, component, mark, decoy, filtered in pairs:
        mark_window = filtered[mark - 60:mark + 60]
        decoy_window = filtered[decoy - 60:decoy + 60]
        mark_reference = ncc(mark_window[:, 0], mark_window[:, 1])
        decoy_reference = ncc(decoy_window[:, 0], decoy_window[:, 1])
        reference[component].append(mark_reference - decoy_reference)
        for side in SIDES:
            for pad in PADS:
                for keep in K_VALUES:
                    mark_cut = padded_window(mark_window, side, pad, keep)
                    decoy_cut = padded_window(decoy_window, side, pad, keep)
                    mark_score = ncc(mark_cut[:, 0], mark_cut[:, 1])
                    decoy_score = ncc(decoy_cut[:, 0], decoy_cut[:, 1])
                    condition = f"{side}:{pad}:{keep}"
                    per_condition[condition][component].append(mark_score - decoy_score)
    reference_median = {group: float(np.median(values)) for group, values in reference.items()}
    records = []
    for condition, groups in sorted(per_condition.items()):
        side, pad, keep_text = condition.split(":")
        keep = int(keep_text)
        edge_us = keep / FS * 1e6
        group_changes = {}
        group_scores = {}
        for component, values in groups.items():
            group_scores[component] = float(np.median(values))
            group_changes[component] = group_scores[component] - reference_median[component]
        flips = sum(reference_median[g] * group_scores[g] < 0 for g in groups)
        nonzero = sum(reference_median[g] != 0 for g in groups)
        median_signed = float(np.median(list(group_changes.values())))
        median_absolute = float(np.median([abs(x) for x in group_changes.values()]))
        for component in sorted(groups):
            records.append((condition, side, pad, keep, edge_us, component, len(groups[component]),
                            reference_median[component], group_scores[component],
                            group_changes[component], abs(group_changes[component]),
                            int(reference_median[component] * group_scores[component] < 0),
                            int(reference_median[component] != 0), median_signed,
                            median_absolute, flips, nonzero))
    return records, counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    records, counts = score(args.root)
    writer = csv.writer(__import__("sys").stdout, lineterminator="\n")
    writer.writerow(("condition", "side", "padding", "kept_samples", "edge_distance_us",
                     "component", "pairs", "reference_contrast", "condition_contrast",
                     "change", "absolute_change", "sign_flip", "reference_nonzero",
                     "median_signed_change", "median_absolute_change", "sign_flips",
                     "nonzero_reference_components"))
    for record in records:
        writer.writerow(record)
    if args.details:
        print("# counts", ",".join(f"{key}={counts[key]}" for key in
                                   ("marked", "ambiguous", "edge", "clipped", "decoy_candidates",
                                    "paired", "unmatched_mark", "unmatched_decoy")),
              file=__import__("sys").stderr)


if __name__ == "__main__":
    main()
