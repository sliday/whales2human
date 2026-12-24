"""Independent source reconstruction and direct Fourier check of edge scores."""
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

RATE = 120000
WINDOW = 120
FILES = tuple(i for i in range(1204, 1423) if i != 1390)
KEEP = (2, 15, 30, 45, 60)


def fnum(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def exact_source(root):
    manifest = Path(__file__).with_name("stereo-caller-label.sha256").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != \
            "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383":
        raise ValueError("S07 manifest hash mismatch")
    for item in manifest.decode("utf-8").splitlines():
        digest, name = item.split(maxsplit=1)
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"changed S07 input: {name}")
    table_path = root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    if hashlib.sha256(table_path.read_bytes()).hexdigest() != \
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("changed S19A input")
    with table_path.open(encoding="utf-8-sig", newline="") as inp:
        table = list(csv.DictReader(inp))
    rows = []
    for line_number, row in enumerate(table, 2):
        if not (2 <= line_number <= 219 and row.get("Tag") == "sw061b"):
            continue
        nclicks = int(fnum(row.get("nClicks")))
        marks = [fnum(row["TsTo"])]
        for col in range(1, min(40, nclicks - 1) + 1):
            interval = fnum(row.get(f"ICI{col}"))
            if interval <= 0:
                break
            marks.append(marks[-1] + interval)
        rows.append((line_number, row["REC"], int(fnum(row["Whale"])),
                     marks, fnum(row["Duration"])))
    deployment_order = []
    for row in rows:
        if row[1] not in deployment_order:
            deployment_order.append(row[1])
    sorted_rows = []
    for rec in deployment_order:
        sorted_rows.extend(sorted((r for r in rows if r[1] == rec), key=lambda r: (r[2], r[0])))
    if len(sorted_rows) != len(FILES):
        raise ValueError(f"row/file map differs: {len(sorted_rows)} rows")
    mapping = list(zip(FILES, sorted_rows))
    clip_for_line = {row[0]: clip for clip, row in mapping}
    return mapping, clip_for_line


def overlap_ids(root):
    helper_path = Path(__file__).with_name("waveforms.py")
    spec = importlib.util.spec_from_file_location("waveforms", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    paths = {i: root / "S07" / f"{i}.wav" for i in FILES}
    output = StringIO()
    with redirect_stdout(output):
        helper.overlap(paths, False, groups_only=True)
    groups = {}
    for entry in output.getvalue().splitlines()[1:]:
        name, group = entry.split(",")
        groups[int(name[:-4])] = int(group)
    if len(groups) != 218:
        raise ValueError("overlap grouping not complete")
    return groups


def load_audio(path):
    with wave.open(str(path), "rb") as src:
        if (src.getframerate(), src.getnchannels(), src.getsampwidth()) != (RATE, 2, 2):
            raise ValueError(f"unexpected audio format for {path.name}")
        return np.frombuffer(src.readframes(src.getnframes()), "<i2").reshape(-1, 2).copy()


def direct_corr(x, y):
    if len(x) != WINDOW or len(y) != WINDOW:
        raise ValueError("wrong analysis-window length")
    tap = np.hanning(WINDOW)
    u, v = (x - x.mean()) * tap, (y - y.mean()) * tap
    period, oversample = 2 * WINDOW, 32
    q = np.arange(-WINDOW * oversample, WINDOW * oversample + 1)
    allowed = np.abs(q) <= 153
    cross = np.conj(np.fft.rfft(u, period)) * np.fft.rfft(v, period)
    harmonics = np.arange(1, period // 2 + 1)
    phases = np.exp(2j * np.pi * np.outer(q[allowed] / (period * oversample), harmonics))
    # The original length-240 Nyquist coefficient becomes an ordinary positive
    # frequency after the 32x inverse transform; count its conjugate too.
    value = (cross[0].real + 2 * np.real(phases @ cross[1:])) / period
    norm = math.sqrt(float(u @ u) * float(v @ v))
    return float(np.max(np.abs(value)) / norm) if norm else 0.0


def padded(local, edge, side, pad):
    omitted = WINDOW // 2 - edge
    if side == "left":
        retained, widths = local[WINDOW // 2 - edge:], (omitted, 0)
    else:
        retained, widths = local[:WINDOW // 2 + edge], (0, omitted)
    if omitted == 0:
        return retained
    if pad == "zero":
        return np.pad(retained, (widths, (0, 0)), mode="constant", constant_values=0)
    return np.pad(retained, (widths, (0, 0)), mode="reflect")


def build_pairs(root, component):
    mapping, _ = exact_source(root)
    other_marks = defaultdict(list)
    for clip, row in mapping:
        for mark in row[3]:
            other_marks[clip].append((row[0], mark))
    filt = butter(4, [2000, 45000], fs=RATE, btype="bandpass", output="sos")
    found = []
    for clip, row in mapping:
        raw = load_audio(root / "S07" / f"{clip}.wav").astype(np.int32)
        filtered = sosfiltfilt(filt, raw.astype(float), axis=0)
        if abs(len(raw) / RATE - row[4] - 1) > 2 / RATE:
            raise ValueError(f"duration differs for {clip}")
        envelope = np.abs(filtered[:, 0]) + np.abs(filtered[:, 1])
        magnitude = np.abs(raw)
        kept_marks = []
        for mark in row[3]:
            anchor = round((mark - row[3][0] + 0.5) * RATE)
            if any(abs(mark - t) <= 0.003 for other_line, t in other_marks[clip]
                   if other_line != row[0]):
                continue
            lo, hi = max(0, anchor - 240), min(len(filtered), anchor + 241)
            center = lo + int(np.argmax(envelope[lo:hi]))
            if center < WINDOW // 2 or center + WINDOW // 2 > len(filtered):
                continue
            if np.max(magnitude[center - 60:center + 61]) >= 0.999 * 32767:
                continue
            kept_marks.append((center, float(envelope[center]), mark))
        peaks, _ = find_peaks(envelope, distance=240)
        candidates = []
        for center in peaks:
            if center < 60 or center + 60 > len(filtered):
                continue
            if np.max(magnitude[center - 60:center + 61]) >= 0.999 * 32767:
                continue
            marked_nearby = False
            for other_clip, other_row in mapping:
                if other_clip != clip:
                    continue
                for t in other_row[3]:
                    expected = round((t - other_row[3][0] + 0.5) * RATE)
                    if abs(center - expected) < 360:
                        marked_nearby = True
                        break
                if marked_nearby:
                    break
            if not marked_nearby:
                candidates.append((int(center), float(envelope[center])))
        used = set()
        for center, amp, mark_time in sorted(kept_marks, key=lambda rec: rec[2]):
            possible = []
            for index, (alt_center, alt_amp) in enumerate(candidates):
                if index in used or alt_amp <= 0:
                    continue
                db = abs(20 * math.log10(alt_amp / amp))
                if db <= 3:
                    possible.append((db, abs(alt_center - center), alt_center, index))
            if not possible:
                continue
            _, _, alt_center, index = min(possible)
            used.add(index)
            found.append((clip, component[clip], center, alt_center, filtered))
    if len(found) != 289 or len({row[1] for row in found}) != 76:
        raise ValueError(f"pair replay differs: {len(found)} pairs, {len({r[1] for r in found})} components")
    return found


def expected_records(root):
    component = overlap_ids(root)
    pairs = build_pairs(root, component)
    references = defaultdict(list)
    changed = defaultdict(lambda: defaultdict(list))
    for _, group, mark, decoy, wave_data in pairs:
        windows = (wave_data[mark - 60:mark + 60], wave_data[decoy - 60:decoy + 60])
        reference = direct_corr(windows[0][:, 0], windows[0][:, 1]) - \
                    direct_corr(windows[1][:, 0], windows[1][:, 1])
        references[group].append(reference)
        for side in ("left", "right"):
            for pad in ("zero", "reflect"):
                for edge in KEEP:
                    a = padded(windows[0], edge, side, pad)
                    b = padded(windows[1], edge, side, pad)
                    contrast = direct_corr(a[:, 0], a[:, 1]) - direct_corr(b[:, 0], b[:, 1])
                    changed[(side, pad, edge)][group].append(contrast)
    ref = {group: float(np.median(vals)) for group, vals in references.items()}
    rows = {}
    for (side, pad, edge), groups in changed.items():
        group_score = {g: float(np.median(vals)) for g, vals in groups.items()}
        changes = {g: group_score[g] - ref[g] for g in group_score}
        flips = sum(ref[g] * group_score[g] < 0 for g in group_score)
        nonzero = sum(ref[g] != 0 for g in group_score)
        med_signed = float(np.median(list(changes.values())))
        med_abs = float(np.median([abs(x) for x in changes.values()]))
        key = f"{side}:{pad}:{edge}"
        for group in sorted(groups):
            rows[(key, group)] = (len(groups[group]), ref[group], group_score[group], changes[group],
                                  abs(changes[group]), int(ref[group] * group_score[group] < 0),
                                  int(ref[group] != 0), med_signed, med_abs, flips, nonzero)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    expected = expected_records(args.root)
    actual = {}
    with args.result.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            key = (f"{row['side']}:{row['padding']}:{row['kept_samples']}", int(row["component"]))
            actual[key] = (int(row["pairs"]), float(row["reference_contrast"]),
                           float(row["condition_contrast"]), float(row["change"]),
                           float(row["absolute_change"]), int(row["sign_flip"]),
                           int(row["reference_nonzero"]), float(row["median_signed_change"]),
                           float(row["median_absolute_change"]), int(row["sign_flips"]),
                           int(row["nonzero_reference_components"]))
    if expected.keys() != actual.keys():
        raise SystemExit(f"row mismatch: expected {len(expected)}, found {len(actual)}")
    max_error = 0.0
    for key, truth in expected.items():
        got = actual[key]
        if (truth[0], truth[5], truth[6], truth[9], truth[10]) != \
                (got[0], got[5], got[6], got[9], got[10]):
            raise SystemExit(f"count/sign mismatch in {key}")
        max_error = max(max_error, *(abs(float(a) - float(b)) for a, b in zip(truth[1:5], got[1:5])),
                        abs(truth[7] - got[7]), abs(truth[8] - got[8]))
    if max_error > 1e-10:
        raise SystemExit(f"direct Fourier check differs by {max_error:.3g}")
    print(f"Independent source and Fourier check passed: {len(expected)} component-condition rows, "
          f"max numeric difference {max_error:.3g}.")


if __name__ == "__main__":
    main()
