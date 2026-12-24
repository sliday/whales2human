"""Usage: python3 -s -E experiments/california_second_look_around.py DATA_DIR AllDetections_wGPS.csv
       python3 -s -E experiments/california_second_look_around.py --species AllDetections_wGPS.csv

What lies around the nine leads: the source of the table "What the surroundings show" in california-codas.md. Descriptive, read
after the marks, and it classifies nothing. Its clicks are the finder's, which drops many in a busy file: a silence here can be
false, see california_second_look_trains.py. Run california_second_look.py DATA_DIR S19A.csv first: this reads its item sounds,
its recordings, the finder's tables in DATA_DIR/held-out and NOAA's published detections (S285A). Prints for each lead
- the clicks within 45 s at its elevation (0.3 ms), with their level;
- the finder's other runs, within 3 s at another elevation and anywhere in the file at this one;
- NOAA's detections within 30 min on this buoy, and the nearest of species other than sperm, blue and fin whales;
- the energy of its clicks by band at the recorder's own rate, over the noise, beside other clicks of like level;
- whether its clicks have a surface copy: a companion at one lag (4 to 400 ms) and one other delay, against 400 random places.
The last check is repeated on the planted codas, where the copies are known. Needs numpy, scipy and the flac command.

--species needs no sound. For each lead it prints all of NOAA's detections of other toothed whales within 6 h, in minutes from
the lead, and the nearest one of each kind in the whole record of the buoy. It ends with an error if the table of the
surroundings in california-codas.md does not name a kind found within 6 h in the row of that lead.
"""

import csv
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

import california_second_look as sl

BANDS = [(2, 5), (5, 10), (10, 15), (15, 20), (20, 30), (30, 45), (45, 60), (60, 100)]  # kHz
PAGE = Path(__file__).parents[1] / "theories/current/california-codas.md"
NOT_OTHER = ("Pm", "Bp", "Bm")  # sperm, fin and blue whales
BALEEN = ("Mn", "Ba", "Er", "B. borealis")
NAMES = {  # as the page calls them
    "BB": "Baird's beaked whale", "ZC": "Cuvier's beaked whale", "MS": "Stejneger's beaked whale", "MC": "Hubbs' beaked whale",
    "BW": "beaked whale, kind unknown", "BW43": "beaked whale BW43", "BWC": "beaked whale BWC", "UO": "dolphin whistles",
    "Lo": "Pacific white-sided dolphin", "Gg": "Risso's dolphin", "NBHF": "porpoise or like",
}


def when(stem):
    m = re.search(r"(20\d{6})_(\d{6})$", stem) or re.search(r"\.(\d{6})(\d{6})$", stem)
    return datetime.strptime((m[1] + m[2])[-12:], "%y%m%d%H%M%S")


def copies(c, times, delay):
    """The largest number of clicks with a companion at one lag and one other delay, that lag (ms) and that delay."""
    best = (0, 0, 0)
    k = c[np.abs(c[:, 2] - delay) > 0.3]
    pairs = [(b[0] - v, b[2], i) for i, v in enumerate(times) for b in k[(k[:, 0] > v + 0.004) & (k[:, 0] < v + 0.4)]]
    for lag, d, _ in pairs:
        n = len({i for a, e, i in pairs if abs(a - lag) < 0.0025 and abs(e - d) < 0.12})
        if n > best[0]:
            best = (n, round(1000 * lag, 1), round(d, 2))
    return best


def spectrum(flac, times):
    """Energy by band in dB over the noise 3 to 7 ms before each click."""
    raw = flac.read_bytes()
    fs = int.from_bytes(raw[18:26], "big") >> 44
    flags = ["-d", "-c", "-s", "-F", "--force-raw-format", "--endian=little", "--sign=signed"]
    x = np.frombuffer(subprocess.run(["flac", *flags, str(flac)], capture_output=True, check=False).stdout, "<i2").reshape(-1, 2)[:, 0].astype(float)
    n = int(0.001 * fs)
    f, w = np.fft.rfftfreq(n, 1 / fs), np.hanning(n)
    out = []
    for some in times:
        s, b = [], []
        for q in (int(t * fs) for t in some):
            if q - 8 * n >= 0 and q + n <= len(x):
                s.append(np.abs(np.fft.rfft(x[q - n // 2 : q - n // 2 + n] * w)) ** 2)
                b += [np.abs(np.fft.rfft(x[q - k * n : q - k * n + n] * w)) ** 2 for k in range(3, 8)]
        r = np.mean(s, 0) / np.median(b, 0) * np.log(2)
        out.append(" ".join(f"{10 * np.log10(max(np.mean(r[(f >= a * 1e3) & (f < b * 1e3)]), 0.01)):.0f}" for a, b in BANDS))
    return out


def detections(path):
    with open(path, newline="") as f:
        return [r for r in csv.DictReader(f) if r["DriftName"][:4] in ("PASC", "CCES")]


def here(noaa, file):
    """NOAA's detections on the buoy of this file: kind, start and end (None if not given), min from the start of the file."""
    drift, number = file.split("-")[2].split("_")
    name, at = f"{drift.upper()}_{int(number):03d}", when(file)
    for r in noaa:
        if r["DriftName"] == name:
            a, b = (None if v in ("", "NA") else (datetime.fromisoformat(v[:19]) - at).total_seconds() / 60 for v in (r["UTC"], r["end"]))
            yield r["species"], a, b


def listed(noaa, file):
    near, nearest = Counter(), {}
    for kind, gap, end in here(noaa, file):
        if -30 <= gap <= 32 or (end is not None and gap <= 0 <= end):
            near[kind] += 1
        if kind not in NOT_OTHER and abs(gap) < 360:
            nearest.setdefault(kind, []).append(gap)
    sides = {s: [f"{x:+.0f}" for x in (max((g for g in v if g <= 0), default=None), min((g for g in v if g > 0), default=None)) if x is not None] for s, v in nearest.items()}
    return f"  NOAA within 30 min or spanning the file: {dict(near)}", f"  NOAA, other species, nearest start before and after within 6 h, min: {sides or 'none'}"


def species(noaa):
    rows = dict(re.findall(r"^\| (\d+) (\|.*)$", PAGE.read_text().split("What the surroundings show")[1].split("\n\n")[1], re.M))
    unnamed = []
    for it in sorted((r for r in sl.rd(sl.ITEMS) if r["kind"] == "lead"), key=lambda r: int(r["lead"])):
        kinds, lead = {}, float(it["start_s"]) / 60
        for kind, a, b in here(noaa, it["file"]):
            if kind not in NOT_OTHER + BALEEN:
                kinds.setdefault(kind, []).append((a - lead, (a if b is None else b) - lead))
        print(f"clip {it['lead']}, {it['file']}")
        close = {k: [(a, b) for a, b in v if a < 360 and b > -360] for k, v in kinds.items()}
        for k in sorted(k for k, v in close.items() if v):
            before, over, after = ([x for x in close[k] if t(x)] for t in (lambda x: x[1] < 0, lambda x: x[0] <= 0 <= x[1], lambda x: x[0] > 0))
            parts = [f"{len(v)} {w}, {min(a for a, _ in v):+.1f} to {max(b for _, b in v):+.1f} min" for w, v in (("before", before), ("over the lead", over), ("after", after)) if v]
            print(f"  within 6 h: {NAMES[k]}: " + "; ".join(parts))
            if NAMES[k].lower() not in rows[it["lead"]].lower():
                unnamed.append(f"{it['lead']}: {NAMES[k]}")
        if not any(close.values()):
            print("  within 6 h: none")
        print("  nearest in the whole record, h:", "; ".join(f"{NAMES[k]} {min((0 if a <= 0 <= b else a if a > 0 else b for a, b in v), key=abs) / 60:+.1f}" for k, v in sorted(kinds.items())) or "none")
    if unnamed:
        raise SystemExit("not named on the page: " + ", ".join(unnamed))
    print("every kind found within 6 h is named in the row of its lead on the page")


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    if sys.argv[1] == "--species":
        return species(detections(sys.argv[2]))
    data, rng = Path(sys.argv[1]), np.random.default_rng(3)
    noaa = detections(sys.argv[2])
    items = [r for r in sl.rd(sl.ITEMS) if r["kind"] in ("lead", "real")]
    print("bands of the energy line, kHz:", *(f"{a}-{b}" for a, b in BANDS), end="\n\n")
    for it in sorted(items, key=lambda r: (r["kind"], int(r["lead"]), int(r["number"]))):
        z = np.load(data / "second-look" / f"item{int(it['number']):02d}.npz")
        c, t, d = z["c"], z["row"], float(z["delay"])
        if len(t) < 3:
            continue
        n, lag, other = copies(c, t, d)
        chance = []
        for _ in range(400):
            s = rng.uniform(0, float(z["seconds"]) - (t[-1] - t[0]) - 0.5) - t[0]
            if abs(s) > 1:
                chance.append(copies(c, t + s, d)[0])
        p = (1 + sum(v >= n for v in chance)) / (1 + len(chance))
        copy = f"copy of {n} of {len(t)} clicks after {lag} ms at {other} ms, p {p:.3f}"
        if it["kind"] == "real":
            print(f"planted coda, item {it['number']}, {float(it['level_db']):.0f} dB, {'copy planted after ' + it['copy_after_ms'] + ' ms' if it['copy_after_ms'] else 'no copy planted'}: {copy}")
            continue
        print(f"clip {it['lead']}, {it['file']} at {float(it['start_s']):.2f} s, delay {d:.2f} ms")
        same = c[(np.abs(c[:, 2] - d) <= 0.3) & (np.abs(c[:, 0] - t[0]) < 45)]
        print("  clicks at this elevation, s from the first (dB):", " ".join(f"{a - t[0]:+.2f}({b:.0f})" for a, b in same[:, :2]))
        with np.load(data / "held-out" / f"{it['file']}.npz") as h:
            runs = list(zip(h["codas"], h["gaps"], strict=True))
        a, b = float(it["start_s"]), float(it["end_s"])
        for name, some in (
            ("within 3 s at another elevation", [r for r in runs if r[0][0] < b + 3 and r[0][1] > a - 3 and abs(r[0][3] - d) > 0.5]),
            ("in the file at this elevation", [r for r in runs if abs(r[0][3] - d) <= 0.3 and abs(r[0][0] - a) > 0.1]),
        ):
            print(f"  finder runs {name}:", "; ".join(f"{q[0] - a:+.2f} s, {q[3]:.2f} ms, gaps {g}" for q, g in some) or "none")
        print("\n".join(listed(noaa, it["file"])))
        level = float(it["level_found_db"])
        like = c[(np.abs(c[:, 1] - level) < 4) & (np.abs(c[:, 2] - d) > 0.3), 0][:400]
        flac = next(q for q in (data / "second-look").glob("*.flac") if it["file"].endswith(q.stem))
        print("  energy by band, dB: lead {} | others {}".format(*spectrum(flac, (t, like))))
        print(f"  {copy}\n")


if __name__ == "__main__":
    main()
