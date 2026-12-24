"""Recount nominal forecasts from S130 using integer columns and exact losses."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from pypdf import PdfReader
from scipy.signal import find_peaks


def extract(doc, page):
    objects = doc.pages[page-1]["/Resources"]["/XObject"].values()
    img, = [v.get_object() for v in objects if v.get_object()["/Subtype"] == "/Image"]
    rgb = np.frombuffer(img.get_data(), dtype=np.uint8).reshape(2149, 1946, 3)
    r, g, b = rgb[420, 999:1800].astype(int).T
    for series in (14*(r-g)+51*(g-b), 38*(g-b)-30*(r-g)):
        peaks, _ = find_peaks(series/2062, height=.16, prominence=.10, wlen=5)
        yield list(map(int, peaks+35))


def period(marks, ms):
    gaps = sorted(y-x for x, y in pairwise(marks[-4:]))
    if len(gaps) == 3 and gaps[0]*ms >= 50 and gaps[2]*ms <= 600:
        return gaps[1]


def recount(scene, tracks, left, right, duration):
    ms = F(1000*duration, right-left)
    errors = []
    matches = 0
    for name in tracks:
        other, = set(tracks) - {name}
        for j, t in enumerate(tracks[name], 1):
            if (right-t)*ms < 600:
                continue
            past = [v for v in tracks[name][:j] if v >= left]
            incoming = [v for v in tracks[other] if v >= left and (t-v)*ms >= 100]
            b, p = period(past, ms), period(incoming, ms)
            if not b or not p or (t-incoming[-1])*ms > 600:
                continue
            # Find nearest projected half-beat by explicit enumeration.
            a = incoming[-1]
            centers = [F(a)+F(p, 2)+k*p for k in range(1+(t+b-a)//p+1)]
            offsets = [c-(t+b) for c in centers]
            distance = min(map(abs, offsets))
            d = sum(h for h in offsets if abs(h) == distance)
            d = min(b, max(-b, d))
            if j == len(tracks[name]) or tracks[name][j] >= right:
                continue
            y = tracks[name][j]-t
            if y*ms > 600:
                continue
            loc = (scene, name, j)
            assert recorded.pop(loc) == (tracks[other].index(a)+1, b, d, y), loc
            matches += y == b
            errors.append((F(abs(b-y))*ms, abs(b+F(d)/4-y)*ms,
                           abs(b+F(d)/10000-y)*ms))
    baseline, step, tiny = map(mean, zip(*errors))
    print(scene, len(errors), "exact repeats", matches, "MAEs and slope",
          *[round(float(v), 5) for v in (baseline, step, (tiny-baseline)*10000)])


pdf, output = map(Path, sys.argv[1:])
assert sha256(pdf.read_bytes()).hexdigest() == "7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa"
recorded = {}
for line in output.read_text().splitlines():
    if line.startswith("case "):
        w = line.split()
        key = (int(w[1]), w[2], int(w[3]))
        assert key not in recorded
        recorded[key] = (int(w[5]), F(w[11]), F(w[12]), F(w[14]))
doc = PdfReader(pdf)
for scene, page, x0, x1, duration in [(3, 37, 91.5, 834.5, 14), (4, 32, 38.5, 766, 18),
                                     (8, 16, 38.5, 800, 22), (9, 34, 91.5, 834.5, 14)]:
    names = ("Ali", "Daren") if scene in (3, 8) else ("Daren", "Ali")
    recount(scene, dict(zip(names, extract(doc, page))), F(x0), F(x1), duration)
assert not recorded
