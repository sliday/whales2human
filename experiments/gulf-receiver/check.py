"""Independent check of the zero result. Run after audit.py verifies inputs."""
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

root = Path(sys.argv[1])


def report(name, digest):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return subprocess.check_output(["pdftotext", "-layout", path, "-"], text=True)


def km(a, b):
    x, y = np.radians(a)
    u, v = np.radians(b)
    h = math.sin((u-x)/2)**2 + math.cos(x)*math.cos(u)*math.sin((y-v)/2)**2
    return 12742 * math.asin(math.sqrt(h))


def stations():
    s = report("s.pdf", "f858a523f1846c17bfddfa57a5fbe4b9c631e886640c7c71140beb51b0728c8a")
    r = report("r.pdf", "a8284701ce8ec9759d5b60fbecc566ebe2fb95a73fc19cd69e61e3c1f1d1b247")
    row = re.search(r"Canyon SHRU\s+(\d+).\s+([\d.]+)' N.*\n\s*(\d+).\s+([\d.]+)' W", s)
    a, b, c, d = map(float, row.groups())
    canyon = (a+b/60, -c-d/60)
    site = re.search(r"S6\s+DEP01\s+RH401\s+([\d.]+)\s+(-[\d.]+)", r)
    s6 = tuple(map(float, site.groups()))
    print("reports km", round(km(canyon, s6), 3))
    for file, pos in (("s.json", canyon), ("r.json", s6)):
        meta = json.loads((root / file).read_text())["DEPLOYMENT"]
        raw = [float(meta[k]) for k in ("DEPLOY_LAT", "DEPLOY_LON")]
        print(file, "literal, swapped errors km", round(km(raw, pos), 3),
              round(km(raw[::-1], pos), 3))


def marks():
    with (root / "votes.csv").open() as f:
        for _, _, kind, _, hour, start, n, yes in list(csv.reader(f))[1:]:
            if (kind, hour, yes) != ("loud", "2018-07-09T10:55:00", "2"):
                continue
            if n not in ("4", "5") or not 265 <= float(start) < 306:
                continue
            with (root / "g.csv").open() as g:
                gaps, = [r[-1] for r in csv.reader(g) if r[:4] == [hour, start, n, "coda"]]
            tenths = [int(start.replace(".", ""))]
            for gap in gaps.split():
                tenths.append(tenths[-1] + int(gap.replace(".", "")))
            yield [round(t/10) for t in tenths]


def check(name, start, duration, ref, templates):
    path = root / name
    info = subprocess.check_output(["metaflac", "--show-sample-rate", "--show-bps",
                                    "--show-total-samples", "--show-channels", path])
    fs, bits, samples, channels = map(int, info.split())
    print(name, fs, bits, samples, channels)
    raw = subprocess.check_output([
        "flac", "-ds", "--force-raw-format", "--endian=little", "--sign=signed",
        f"--skip={fs*start}", f"--until={fs*(start+duration)}", "-c", path])
    if bits == 24:
        u = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        pcm = ((u[:, 0] << 8) | (u[:, 1] << 16) | (u[:, 2] << 24)) >> 8
    else:
        pcm = np.frombuffer(raw, "<i2")
    b, a = signal.butter(4, [4000/fs, 8000/fs], btype="bandpass")
    for x in pcm.reshape(-1, channels).T:
        peak = np.zeros(duration*1000)
        np.maximum.at(peak, np.arange(len(x))*1000//fs, abs(signal.filtfilt(b, a, x)))
        strong = np.flatnonzero(peak >= 5*np.median(peak))
        possible = {int(t) + ref*1000 + k for t in strong for k in range(-3, 4)}
        print("bins", len(strong))
        for n in (4, 5):
            best = []
            for times in templates:
                if len(times) != n:
                    continue
                # Allow every call its own arbitrary lag in the whole extract.
                lags = {t - c for t in possible for c in times} if channels == 4 else {0}
                best.append(max(sum(c+lag in possible for c in times) for lag in lags))
            print(n, "best click counts", sorted(best), "calls", sum(k >= n-1 for k in best))


stations()
templates = list(marks())
check("rh.flac", 260, 50, 260, templates)
check("shru.flac", 8400, 292, 139, templates)
