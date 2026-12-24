"""Offline acoustic diagnostics: unlabelled-band peaks and two-channel delay.
None of the waveform features enters a prospective probability.
"""

import argparse
from collections import Counter, defaultdict
import csv
import json
import sys
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import U, checked, manifest, load, may


def decode(flac):
    with flac.open("rb") as f:
        header = f.read(42)
    assert header[:4] == b"fLaC" and header[4] & 127 == 0
    fields = int.from_bytes(header[18:26], "big")
    fs = fields >> 44
    n = fields & (2**36 - 1)
    assert ((fields >> 41) & 7) == 0 and 42000 < fs < 250000, (flac.name, fs, fields)
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-protocol_whitelist",
        "file,pipe",
        "-i",
        str(flac),
        "-map",
        "0:a:0",
        "-f",
        "f32le",
        "pipe:1",
    ]
    x = np.frombuffer(subprocess.check_output(args), dtype="<f4")
    assert len(x) == n and np.isfinite(x).all()
    return fs, x


def maywave(root, output):
    c = may(root)
    roster = {k: [] for k in manifest("may-audio.sha256") if k.endswith(".flac")}
    details = []
    result = {}
    for i, j in enumerate(c.first):
        t = c.times[j]
        cues = [(m, n) for m, n in c.other[c.idx[j]] if t - U <= m[0] < t]
        if not cues:
            continue
        roster["S04/" + c.idx[j] + ".flac"].append((t, cues, c.target[i]))
    pins = manifest("may-audio.sha256")
    n_files = Counter()
    for path, pairs in sorted(roster.items()):
        fs, x = decode(checked(root / path, pins[path]))
        n_files[fs] += 1
        for low, high in [(2000, 20000), (4000, 18000)]:
            tag = str(low)
            r = result.setdefault(tag, Counter())
            y = np.abs(
                sosfiltfilt(
                    butter(4, [low, high], btype="band", output="sos", fs=fs), x
                )
            )
            floor = np.median(y)

            def peak(time):
                k = round(time * fs / U)
                r2 = round(0.002 * fs)
                if k - r2 < 1 or k + r2 >= len(x):
                    return None
                p = int(np.argmax(y[k - r2 : k + r2 + 1])) + k - r2
                h = round(0.0005 * fs)
                if (
                    y[p] < 8 * floor
                    or np.max(abs(x[max(0, p - h) : p + h + 1])) >= 0.999
                ):
                    return None
                return p

            for t, options, who in pairs:
                marks, num = options[-1]
                hits = [peak(t)] + [peak(m) for m in marks[:3]]
                hits.extend([None] * (4 - len(hits)))
                ready = any(len(m) >= 3 and m[2] < t for m, _ in options)
                early = not ready
                r["joins"] += 1
                r["early"] += early
                r["multiple"] += len(options) > 1
                for k, name in enumerate(["B1", "A1", "A2", "A3"]):
                    r[name] += int(hits[k] is not None)
                strict = bool(
                    early
                    and all(hits[k] is not None for k in [0, 1, 3])
                    and hits[3] - hits[0] > 0.004 * fs
                    and not any(
                        len(m) >= 3 and m[2] <= t + U // 250 for m, _ in options[:-1]
                    )
                )
                r["verified_order"] += int(strict)
                r["all_three"] += int(strict and hits[2] is not None)
                r["all_three_before_B1"] += int(
                    all(q is not None for q in hits) and max(hits[1:]) < hits[0]
                )
                for m in [t, *marks[:3]]:
                    r["probes"] += 1
                    r["pass"] += int(peak(m) is not None)
                    for offset in (-50, -25, 25, 50):
                        r["shift_probes"] += 1
                        r["shift_pass"] += int(peak(m + offset * U // 1000) is not None)
                details.append([path, who, num, tag, int(early), int(strict), *hits])
    with (output / "may-peaks.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(
            [
                "record",
                "target",
                "donor",
                "band",
                "early",
                "support",
                "B1",
                "A1",
                "A2",
                "A3",
            ]
        )
        w.writerows(details)
    return {
        "rates": {str(k): v for k, v in n_files.items()},
        "files": len(roster),
        "bands": result,
    }


def stereo(root, out):
    src = load("stereo_caller_label")
    src.verify(root)
    rows = src.load_rows(root / src.S19A_NAME)
    src.clusters(rows)
    tg, cues = src.targets(rows, "J737")
    stats = defaultdict(Counter)
    lags = defaultdict(dict)
    for clip, r in src.join_clips(rows):
        fs, a = wavfile.read(root / "S07" / f"{clip}.wav")
        assert fs == 120000 and a.dtype == np.int16 and a.shape[1] == 2
        assert abs(len(a) - fs * (1 + r["duration"])) <= 2.5
        x = a.astype(float) / 32768
        for low, high in [(2000, 45000), (4000, 20000)]:
            y = sosfiltfilt(
                butter(4, [low, high], fs=fs, btype="bandpass", output="sos"), x, axis=0
            )
            base = np.median(np.abs(y), axis=0)
            for level in (3, 10):
                name = f"{low}_{level}"
                ds = []
                for u in r["t"]:
                    obs = stats[name]
                    obs["all"] += 1
                    ds.append(None)
                    center = round((u - r["start"] + 0.5) * fs)
                    if center - 240 < 1200 or center + 241 > len(y) - 1200:
                        continue
                    if any(
                        abs(z - u) < level / 1000
                        for rr in rows
                        if rr["line"] != r["line"]
                        for z in rr["t"]
                    ):
                        continue
                    p = (
                        center
                        - 240
                        + np.argmax(np.abs(y[center - 240 : center + 241]).sum(axis=1))
                    )
                    if np.abs(x[p - 60 : p + 61]).max() >= 0.999:
                        continue
                    if not (np.abs(y[p - 3 : p + 4]).max(axis=0) > 10 * base).all():
                        continue
                    tau, cc, edge = src.delay_m1(y[p - 60 : p + 60])
                    if edge or cc < 0.7:
                        continue
                    ds[-1] = tau
                    obs["pass"] += 1
                lags[name][r["line"]] = ds
    anchor = set()
    with (out / "S19A-events.csv").open() as f:
        for z in csv.DictReader(f):
            if z["cell"] == "1":
                anchor.add(int(z["target"]))
    result = {}
    details = []
    for name, by in lags.items():
        r = Counter()

        def value(v, first):
            ds = by[v["line"]]
            if first:
                return ds[0]
            ok = [a for a in ds if a is not None]
            return float(np.median(ok)) if len(ok) >= 3 else None

        for b in tg:
            lst = [a for a in cues if b["start"] - 1 < a["start"] <= b["start"]]
            if not lst:
                continue
            r["joins"] += 1
            for k in (2, 3):
                early = not any(
                    len(a["t"]) >= k and a["t"][k - 1] < b["start"] for a in lst
                )
                for first in (False, True):
                    prefix = f"k{k}_" + ("first" if first else "full")
                    differences = [
                        abs(value(a, first) - value(b, first))
                        for a in lst
                        if value(a, first) is not None and value(b, first) is not None
                    ]
                    strong = bool(differences and max(differences) > 4)
                    r[prefix + "_measured"] += bool(differences)
                    r[prefix + "_apart"] += strong
                    r[prefix + "_early"] += early
                    r[prefix + "_early_measured"] += early and bool(differences)
                    r[prefix + "_early_apart"] += early and strong
                    r[prefix + "_early_in_main"] += (
                        early and strong and b["line"] in anchor
                    )
                    if k == 3:
                        details.append(
                            [
                                name,
                                b["line"],
                                int(first),
                                int(early),
                                int(strong),
                                max(differences) if differences else "",
                                int(b["line"] in anchor),
                            ]
                        )
        result[name] = {**stats[name], **r}
    with (out / "stereo-details.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(["band", "B", "first_only", "early", "apart", "diff", "main_early"])
        w.writerows(details)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    s = stereo(args.data, args.out)
    print("STEREO", s["2000_3"], flush=True)
    m = maywave(args.data, args.out)
    print("MAY", m, flush=True)
    (args.out / "acoustics.json").write_text(
        json.dumps(
            {"S04": m, "S07": s}, indent=2, sort_keys=True, default=lambda x: x.item()
        )
        + "\n"
    )
