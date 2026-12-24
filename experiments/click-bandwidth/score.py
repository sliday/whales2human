"""Compare two restricted bands to a full-band lag on identical arrivals."""
import argparse
import base64
import csv
import hashlib
import io
import math
import sys
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import numpy as np
import soundfile as sf
from scipy.signal import butter, correlate, sosfiltfilt

HERE = Path(__file__).resolve().parent
ARCTIC_SHA256 = "7fc0d9ecb55946eedfc6088ac2657c9e331b61f1876cae34c6895b416ce822e5"


def recordings(directory, extension):
    manifest = "extension.tsv" if extension else "inputs.tsv"
    with (HERE / manifest).open() as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            path = directory / Path(row["object"]).name
            with path.open("rb") as audio:
                digest = base64.b64encode(hashlib.file_digest(audio, "md5").digest()).decode()
            if path.stat().st_size != int(row["bytes"]) or digest != row["md5_b64"]:
                raise ValueError(f"Different NOAA input {path.name}")
            with sf.SoundFile(path) as audio:
                rate = audio.samplerate
                start = int(row.get("offset_s", 0))
                seconds = int(row.get("duration_s", 120))
                if audio.frames < (start + seconds) * rate or audio.channels != 1:
                    raise ValueError(f"Expected sufficient mono audio in {path.name}")
                audio.seek(start * rate)
                pieces = ((audio.read(min(120, seconds - i) * rate), (start + i) * rate)
                          for i in range(0, seconds, 120))
                yield row["date_utc"], row["site"], path.name, rate, pieces

    if extension:
        return
    path = directory / "arctic.zip"
    with path.open("rb") as audio:
        if hashlib.file_digest(audio, "sha256").hexdigest() != ARCTIC_SHA256:
            raise ValueError("Different Svalbard supplement")
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if name.endswith(".wav"):
                samples, rate = sf.read(io.BytesIO(archive.read(name)))
                yield "undated", "Svalbard", Path(name).name, rate, [(samples, 0)]


def band(samples, rate, high):
    sos = butter(4, (3000, high), "bandpass", fs=rate, output="sos")
    return sosfiltfilt(sos, samples)


def lag(samples, rate, reference=False, direct=False):
    window = (samples - samples.mean()) * np.hanning(len(samples))
    energy = window @ window
    if energy == 0:
        return None
    first, last = math.ceil(.002 * rate), math.floor(.008 * rate)
    if direct:
        ac = np.array([window[:-k] @ window[k:] for k in range(first, last + 1)]) / energy
    else:
        zero = len(window) - 1
        ac = correlate(window, window, method="fft")[zero + first:zero + last + 1] / energy

    peaks = np.flatnonzero((ac[1:-1] > ac[:-2]) & (ac[1:-1] >= ac[2:]) & (ac[1:-1] >= .25)) + 1
    if not len(peaks):
        return None
    winner = peaks[np.argmax(ac[peaks])]
    if reference:
        competitors = peaks[np.abs(peaks - winner) * 4000 >= rate]
        if np.any(ac[winner] - ac[competitors] <= .05):
            return None
    return int(first + winner)


def candidate_centers(full_band, rate, site, counts, offset):
    amplitude = abs(full_band)
    step, radius = round(.250 * rate), round(.025 * rate)
    counts["blocks"] = len(amplitude) // step
    for start in range(0, counts["blocks"] * step, step):
        block = amplitude[start:start + step]
        center = start + int(np.argmax(block))
        if amplitude[center] <= 0 or amplitude[center] < 12 * np.median(block):
            counts["level"] += 1
        elif center < radius or center + radius >= len(amplitude):
            counts["edge"] += 1
        elif np.argmax(amplitude[center - radius:center + radius + 1]) != radius:
            counts["local"] += 1
        elif site == "DCPP-C" and 38 * rate <= 10 * ((offset + center) % (75 * rate)) <= 50 * rate:
            counts["phase"] += 1
        else:
            yield center


def hit(reference, estimate, rate):
    return estimate is not None and abs(reference - estimate) * 10_000 <= rate


def score(samples, rate, site, direct, offset):
    if samples.ndim != 1 or rate <= 30_000:
        raise ValueError("Expected one channel sampled above 30 kHz")
    views = [band(samples, rate, high) for high in (15_000, 11_000, 7_000)]
    counts = dict.fromkeys(("blocks", "level", "edge", "local", "phase", "no_reference"), 0)
    results = []
    radius = round(.016 * rate)
    for center in candidate_centers(views[0], rate, site, counts, offset):
        indices = slice(center - radius, center + radius + 1)
        ref = lag(views[0][indices], rate, reference=True, direct=direct)
        if ref is None:
            counts["no_reference"] += 1
            continue
        wide = lag(views[1][indices], rate, direct=direct)
        narrow = lag(views[2][indices], rate, direct=direct)
        results.append((offset + center, ref, wide, narrow))
    return counts, results


def planted():
    rate = 32_768
    center = round(.016 * rate)
    t = np.arange(-center, center + 1) / rate
    spacing = round(.004 * rate)
    pulse = np.exp(-(t / .00016) ** 2) * np.cos(2 * np.pi * 5_000 * t)
    samples = pulse + .8 * np.roll(pulse, spacing)
    for high in (15_000, 11_000, 7_000):
        view = band(samples, rate, high)
        for direct in (False, True):
            estimate = lag(view, rate, reference=high == 15_000, direct=direct)
            assert estimate == spacing, (estimate, spacing)
            assert lag(np.zeros_like(view), rate, direct=direct) is None


def summarize(rows, rate, column):
    successes = sum(hit(row[1], row[column], rate) for row in rows)
    absent = sum(row[column] is None for row in rows)
    miss = next((row for row in rows if not hit(row[1], row[column], rate)), None)
    locator = "" if miss is None else "/".join(str(value) if value is not None else "absent"
                                                for value in (miss[0], miss[1], miss[column]))
    return successes, absent, locator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?")
    parser.add_argument("--extension", action="store_true", help="Score the longer second panel")
    parser.add_argument("--direct", action="store_true", help="Recount using time-domain dot products")
    parser.add_argument("--planted", action="store_true", help="Run synthetic checks only")
    parser.add_argument("--arrivals", type=Path, help="Save scored locators to a local CSV")
    args = parser.parse_args()
    planted()
    if args.planted:
        print("Planted 4 ms spacing recovered in all bands with both algorithms.")
        return
    if args.directory is None:
        parser.error("supply a directory with the four FLACs and arctic.zip")

    report = csv.writer(sys.stdout, lineterminator="\n")
    report.writerow(["date", "site", "file", "rate_hz", "blocks", "level", "edge", "local",
                     "phase", "no_reference", "opportunities", "hits_11k", "absent_11k",
                     "first_miss_11k", "hits_7k", "absent_7k", "first_miss_7k"])
    arrivals = []
    gains = []
    for date, site, name, rate, pieces in recordings(args.directory, args.extension):
        counts = dict.fromkeys(("blocks", "level", "edge", "local", "phase", "no_reference"), 0)
        rows = []
        for samples, offset in pieces:
            piece_counts, piece_rows = score(samples, rate, site, args.direct, offset)
            for key, value in piece_counts.items():
                counts[key] += value
            rows.extend(piece_rows)
        wide, narrow = summarize(rows, rate, 2), summarize(rows, rate, 3)
        report.writerow([date, site, name, rate, *counts.values(), len(rows), *wide, *narrow])
        arrivals.extend((name, rate, *row) for row in rows)
        if date != "undated" and len(rows) >= 10:
            gains.append((date, site, wide[0] / len(rows), (wide[0] - narrow[0]) / len(rows)))

    if args.arrivals:
        with args.arrivals.open("w", newline="") as handle:
            output = csv.writer(handle)
            output.writerow(["file", "rate_hz", "center", "reference", "lag_11k", "lag_7k"])
            output.writerows(arrivals)
    if len(gains) < 3:
        print("Inconclusive, fewer than three eligible California dates.", file=sys.stderr)
        return
    at_target = sum(row[2] >= .9 for row in gains)
    date_gain = mean(row[3] for row in gains)
    sites = {row[1] for row in gains}
    site_gain = mean(mean(row[3] for row in gains if row[1] == site) for site in sorted(sites))
    print(f"Recovery target on {at_target}/{len(gains)} dates, mean gain {date_gain:+.4%}, "
          f"site-balanced gain {site_gain:+.4%}.", file=sys.stderr)
    for date, *_ in gains:
        omission = mean(row[3] for row in gains if row[0] != date)
        print(f"Omit {date}: {omission:+.4%}", file=sys.stderr)
    print("Target held." if at_target >= 3 and date_gain >= .10 else "Target failed.",
          file=sys.stderr)


if __name__ == "__main__":
    main()
