"""Same-waveform time order and independent checks on the weaker May evidence."""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, correlate

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import U, load, may, manifest, checked
from acoustics import decode


def align(x, y):
    """Find an exact B-in-A stereo offset without looking at any onset timestamp."""
    raw = x.tobytes()
    cand = set()
    for s in range(0, len(y) - 4095, 2048):
        pattern = y[s : s + 4096].tobytes()
        start = raw.find(pattern)
        if start < 0:
            continue
        if raw.find(pattern, start + 1) >= 0:
            continue
        if start % 4:
            continue
        cand.add(start // 4 - s)
    good = []
    for o in sorted(cand):
        left = max(0, o)
        right = min(len(x), len(y) + o)
        if right - left >= 8192 and np.array_equal(
            x[left:right], y[left - o : right - o]
        ):
            good.append((o, right - left))
    if len(good) != 1:
        return None
    o, n = good[0]
    i = max(0, o)
    # Cross-correlate the whole common first-channel segment against the entire
    # second crop, normalizing at each possible offset with exact window energy.
    a = x[i : i + n, 0].astype(float)
    b = y[:, 0].astype(float)
    dot = correlate(b, a, mode="valid", method="fft")
    energy = np.r_[0, np.cumsum(b * b)]
    norm = dot / np.sqrt((a @ a) * np.maximum(1, energy[n:] - energy[:-n]))
    assert np.argmax(norm) == i - o and abs(norm.max() - 1) < 1e-8
    return o, n


def raw_peak(path):
    rate, x = wavfile.read(path)
    assert rate == 120000 and x.dtype == np.int16 and x.shape[1] == 2
    bands = []
    for band in [(2000, 45000), (4000, 20000)]:
        b = butter(4, band, fs=rate, btype="bandpass", output="sos")
        bands.append(
            np.abs(sosfiltfilt(b, x.astype(float) / 32768, axis=0)).sum(axis=1)
        )
    return x, bands


def index(r, k):
    return round((r["t"][k] - r["start"] + 0.5) * 120000)


def peaks(r, k, bands):
    j = index(r, k)
    return np.array([j - 240 + np.argmax(b[j - 240 : j + 241]) for b in bands])


def stereo(root, out):
    reader = load("stereo_caller_label")
    reader.verify(root)
    codes = reader.load_rows(root / reader.S19A_NAME)
    reader.clusters(codes)
    links = {c["line"]: i for i, c in reader.join_clips(codes)}
    targets, others = reader.targets(codes, "J737")
    quality = defaultdict(list)
    with (out / "stereo-details.csv").open() as h:
        for r in csv.DictReader(h):
            quality[int(r["B"])].append(int(r["apart"]))
    result = Counter()
    details = []
    for b in targets:
        cues = [a for a in others if b["start"] - 1 < a["start"] <= b["start"]]
        if not cues:
            continue
        result["join"] += 1
        if len(cues) != 1:
            result["more_than_one"] += 1
            continue
        a = cues[0]
        ia, ib = links[a["line"]], links[b["line"]]
        x, xa = raw_peak(root / "S07" / f"{ia}.wav")
        y, xb = raw_peak(root / "S07" / f"{ib}.wav")
        match = align(x, y)
        if match is None:
            result["no_unique_pcm"] += 1
            continue
        offset, n = match
        result["unique_pcm"] += 1
        assert len(quality[b["line"]]) == 8
        robust = all(quality[b["line"]])
        result["stable_delay"] += robust
        delta = offset - (b["start"] - a["start"]) * 120000
        result["ordering_error_over_2ms"] += int(abs(delta) > 240)
        for k in (1, 2):
            if len(a["t"]) < k + 1:
                result["missing_mark"] += 1
                continue
            name = f"A{k + 1}_"
            margins = peaks(a, k, xa) - peaks(b, 0, xb) - offset
            m = margins.min()
            mixed = any(
                abs(rr["t"][j] - cc["t"][ii]) <= 0.010
                for rr, j in [(b, 0), (a, k)]
                for cc in codes
                if rr["line"] != cc["line"]
                for ii in range(len(cc["t"]))
            )
            result[name + "earlier"] += int(m > 0)
            result[name + "20ms"] += int(m > 2400)
            passes = bool(m > 2400 and robust)
            result[name + "robust"] += passes
            result[name + "clean"] += passes and not mixed
            details.append(
                dict(
                    B=b["line"],
                    A=a["line"],
                    k=k + 1,
                    stable=int(robust),
                    mixed=int(mixed),
                    offset=offset,
                    common=n,
                    table_error_frames=delta,
                    margin1_ms=margins[0] / 120,
                    margin2_ms=margins[1] / 120,
                    strong=int(passes and not mixed),
                )
            )
    with (out / "sample-audit.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(details[0]))
        w.writeheader()
        w.writerows(details)
    for k in (2, 3):
        chosen = [
            min(r["margin1_ms"], r["margin2_ms"])
            for r in details
            if r["k"] == k and r["strong"]
        ]
        if chosen:
            result[f"A{k}_range_ms"] = [min(chosen), max(chosen)]
            result[f"A{k}_median_ms"] = float(np.median(chosen))
    return result


def monaural(root, out):
    m = may(root)
    roster = defaultdict(list)
    for i, j in enumerate(m.first):
        t = m.times[j]
        options = [z for z, num in m.other[m.idx[j]] if t - U <= z[0] < t]
        if options:
            roster[m.idx[j]].append((m.target[i], t, options[-1]))
    pins = manifest("may-audio.sha256")
    res = defaultdict(Counter)
    for key, cases in roster.items():
        fn = "S04/" + key + ".flac"
        fs, raw = decode(checked(root / fn, pins[fn]))
        for low, hi in [(2000, 20000), (4000, 18000)]:
            x = np.abs(
                sosfiltfilt(
                    butter(4, [low, hi], btype="bandpass", output="sos", fs=fs), raw
                )
            )
            median = np.median(x)

            def measure(t):
                k = round(t * fs / U)
                w = round(0.002 * fs)
                if k - w < 0 or k + w >= len(x):
                    return None
                pos = k - w + int(np.argmax(x[k - w : k + w + 1]))
                r = round(0.0005 * fs)
                return (
                    pos,
                    x[pos],
                    np.max(abs(raw[max(0, pos - r) : pos + r + 1])) >= 0.999,
                )

            for _, t, a in cases:
                for role, v in zip(("B1", "A1", "A2", "A3"), [t, *a[:3]]):
                    c = res[f"{low}_{role}"]
                    c["total"] += 1
                    hit = measure(v)
                    if hit is None:
                        c["edge"] += 1
                        continue
                    pos, h, clipped = hit
                    c["clipped"] += int(clipped)
                    c["below"] += int(h < 8 * median)
                    c["primary"] += int(h >= 8 * median and not clipped)
                    controls = [
                        measure(v + j * U // 1000) for j in range(-50, 51, 5) if j
                    ]
                    valid = [z[1] for z in controls if z is not None]
                    if len(valid) != 20:
                        continue
                    c["with_controls"] += 1
                    c["strongest"] += int(h > max(valid))
                    c["above_median"] += int(h > np.median(valid))
                    c["beats"] += sum(int(h > u) for u in valid)
    return res


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    s = stereo(args.data, args.out)
    print("Stereo", s, flush=True)
    m = monaural(args.data, args.out)
    print("Mono", m, flush=True)
    (args.out / "wavecheck.json").write_text(
        json.dumps(
            dict(S07=s, S04=m),
            sort_keys=True,
            indent=2,
            default=lambda v: v.item(),
            allow_nan=False,
        )
        + "\n"
    )
