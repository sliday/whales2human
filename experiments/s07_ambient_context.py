"""Score the frozen one-encounter S07 ambient-only negative control."""
import argparse
import csv
import hashlib
import importlib.util
import math
import wave
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
from sklearn.linear_model import LogisticRegression

FS = 120000
CLIPS = [i for i in range(1204, 1423) if i != 1390]
S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MANIFEST_SHA256 = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
WINDOW_START = 0.050
WINDOW_END = 0.450


def verify(root):
    manifest = Path(__file__).with_name("stereo-caller-label.sha256")
    if hashlib.sha256(manifest.read_bytes()).hexdigest() != MANIFEST_SHA256:
        raise ValueError("S07 manifest hash mismatch")
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, relative = line.split(maxsplit=1)
        path = root / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"S07 input hash mismatch: {relative}")
    table = root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    if hashlib.sha256(table.read_bytes()).hexdigest() != S19A_SHA256:
        raise ValueError("S19A input hash mismatch")


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def mapped_rows(path):
    selected = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            if line not in range(2, 220) or row.get("Tag") != "sw061b":
                continue
            selected.append({"line": line, "row": row})
    rec_order = []
    for item in sorted(selected, key=lambda x: x["line"]):
        rec = item["row"]["REC"]
        if rec not in rec_order:
            rec_order.append(rec)
    ordered = []
    for rec in rec_order:
        ordered.extend(sorted((x for x in selected if x["row"]["REC"] == rec),
                              key=lambda x: (int(number(x["row"].get("Whale"))), x["line"])))
    if len(ordered) != 218:
        raise ValueError(f"expected 218 S19A rows, got {len(ordered)}")
    output = []
    for clip, item in zip(CLIPS, ordered):
        row = item["row"]
        duration = number(row.get("Duration"))
        focal = number(row.get("Focal"))
        ts = number(row.get("TsTo"))
        if not math.isfinite(duration) or not math.isfinite(ts):
            raise ValueError(f"missing clock/duration on source line {item['line']}")
        count = int(number(row.get("nClicks")))
        clicks = [ts]
        for j in range(1, max(1, count)):
            gap = number(row.get(f"ICI{j}"))
            if not math.isfinite(gap) or gap <= 0:
                break
            clicks.append(clicks[-1] + gap)
        output.append({"clip": clip, "line": item["line"], "row": row,
                       "duration": duration, "focal": focal, "ts": ts,
                       "clicks": clicks})
    return output


def overlap_components(root):
    helper_path = Path(__file__).with_name("waveforms.py")
    spec = importlib.util.spec_from_file_location("s07_waveforms", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    files = {clip: root / "S07" / f"{clip}.wav" for clip in CLIPS}
    capture = StringIO()
    with redirect_stdout(capture):
        helper.overlap(files, False, groups_only=True)
    groups = {}
    for line in capture.getvalue().splitlines()[1:]:
        filename, group = line.split(",")
        groups[int(filename[:-4])] = int(group)
    if len(groups) != 218:
        raise ValueError("incomplete overlap component inventory")
    unique = {groups[k] for k in CLIPS}
    if len(unique) != 149:
        raise ValueError(f"expected 149 exact-overlap groups, got {len(unique)}")
    return groups


def read_window(path):
    with wave.open(str(path), "rb") as source:
        if (source.getnchannels(), source.getframerate(), source.getsampwidth()) != (2, FS, 2):
            raise ValueError(f"unexpected WAV format: {path.name}")
        nframes = source.getnframes()
        if nframes < int(WINDOW_END * FS):
            raise ValueError(f"short pre-roll: {path.name}")
        source.setpos(round(WINDOW_START * FS))
        raw = np.frombuffer(source.readframes(round((WINDOW_END-WINDOW_START)*FS)), dtype="<i2")
        if raw.size != round((WINDOW_END-WINDOW_START)*FS)*2:
            raise ValueError(f"short fixed ambient window: {path.name}")
        return raw.reshape(-1, 2).astype(np.float64)


def features(root, rows):
    sos = butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos")
    edges = 2000 * (45000 / 2000) ** (np.arange(9) / 8)
    nfft = 65536
    window = np.hanning(round((WINDOW_END-WINDOW_START)*FS))
    result = {}
    for item in rows:
        clip = item["clip"]
        path = root / "S07" / f"{clip}.wav"
        with wave.open(str(path), "rb") as source:
            duration = source.getnframes() / FS - 1.0
        if abs(duration - item["duration"]) > 2 / FS:
            raise ValueError(f"duration mismatch in clip {clip}")
        raw = read_window(path)
        filtered = sosfiltfilt(sos, raw, axis=0)
        fft_power = np.abs(np.fft.rfft(filtered * window[:, None], n=nfft, axis=0)) ** 2
        freq = np.fft.rfftfreq(nfft, 1/FS)
        x = [20*np.log10(max(float(np.sqrt(np.mean(raw[:, ch]**2))) / 32768, 1e-12))
             for ch in range(2)]
        total = np.sum(fft_power[(freq >= 2000) & (freq <= 45000)], axis=0)
        for ch in range(2):
            for lo, hi in zip(edges[:-1], edges[1:]):
                band = np.sum(fft_power[(freq >= lo) & (freq < hi), ch])
                x.append(float(band / total[ch]) if total[ch] > 0 else 0.0)
        result[clip] = np.asarray(x, dtype=float)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_root", type=Path)
    args = parser.parse_args()
    root = args.input_root.resolve()
    verify(root)
    rows = mapped_rows(root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
    groups = overlap_components(root)
    all_clicks = [t for row in rows for t in row["clicks"]]
    X = features(root, rows)
    eligible = []
    excluded_nonbinary = 0
    excluded_annotated = Counter()
    for row in rows:
        if row["focal"] not in (0.0, 1.0):
            excluded_nonbinary += 1
            continue
        if any(row["ts"] - WINDOW_END <= click <= row["ts"] - WINDOW_START
               for click in all_clicks):
            excluded_annotated[int(row["focal"])] += 1
            continue
        eligible.append((row["clip"], groups[row["clip"]], int(row["focal"]), X[row["clip"]]))
    component_ids = sorted({r[1] for r in eligible})
    if len(component_ids) < 100:
        raise ValueError(f"coverage-inconclusive: only {len(component_ids)} eligible components")
    y = np.asarray([r[2] for r in eligible], dtype=int)
    group = np.asarray([r[1] for r in eligible], dtype=int)
    Xall = np.vstack([r[3] for r in eligible])
    predictions = np.zeros(len(eligible), dtype=float)
    baseline = np.zeros(len(eligible), dtype=float)
    for held in component_ids:
        test = group == held
        train = ~test
        prevalence = float(np.mean(y[train]))
        baseline[test] = prevalence
        if len(np.unique(y[train])) < 2:
            predictions[test] = prevalence
            continue
        mean = np.mean(Xall[train], axis=0)
        sd = np.std(Xall[train], axis=0, ddof=0)
        sd[sd == 0] = 1.0
        train_x = (Xall[train] - mean) / sd
        test_x = (Xall[test] - mean) / sd
        model = LogisticRegression(penalty="l2", C=1, fit_intercept=True,
                                   class_weight=None, solver="liblinear", tol=1e-8,
                                   max_iter=10000, random_state=137)
        model.fit(train_x, y[train])
        predictions[test] = model.predict_proba(test_x)[:, 1]
    per_component = []
    for component in sorted(set(group.tolist())):
        mask = group == component
        base_loss = float(np.mean((baseline[mask] - y[mask]) ** 2))
        model_loss = float(np.mean((predictions[mask] - y[mask]) ** 2))
        per_component.append((component, int(np.sum(mask)), base_loss, model_loss,
                              base_loss-model_loss))
    gain = float(np.mean([r[4] for r in per_component]))
    positive = sum(r[4] > 0 for r in per_component)
    print(f"mapped_rows={len(rows)} eligible_rows={len(eligible)} components_total={len(set(groups.values()))} eligible_components={len(per_component)}")
    print(f"excluded_nonbinary={excluded_nonbinary} excluded_annotated_click={excluded_annotated.total()}")
    print(f"equal_component_brier_gain={gain:.12f} positive_components={positive}/{len(per_component)}")
    print(f"verdict={'positive' if gain >= .02 and positive >= 100 else 'failed' if gain <= 0 else 'inconclusive'}")
    size_histogram = Counter(Counter(groups.values()).values())
    eligible_size_histogram = Counter(row[1] for row in per_component)
    print("post_review_full_component_sizes=" +
          ",".join(f"{size}:{count}" for size, count in sorted(size_histogram.items())))
    print("post_review_eligible_component_sizes=" +
          ",".join(f"{size}:{count}" for size, count in sorted(eligible_size_histogram.items())))
    print(f"post_review_excluded_annotated_focal_0={excluded_annotated[0]} "
          f"excluded_annotated_focal_1={excluded_annotated[1]}")
    row_base_loss = float(np.mean((baseline - y) ** 2))
    row_model_loss = float(np.mean((predictions - y) ** 2))
    print(f"post_review_row_weighted_brier_baseline={row_base_loss:.12f} "
          f"ambient={row_model_loss:.12f} gain={row_base_loss-row_model_loss:.12f}")


if __name__ == "__main__":
    main()
