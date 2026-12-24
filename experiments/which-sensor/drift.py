"""A clue thought of after the score: where would each repair have taken the whale? Not planned, exploratory.
Usage: python3 -B experiments/which-sensor/drift.py S06_PY S06_DIR

Dead reckoning at a steady 1.2 m/s through the water below 10 m, magnetic declination 14.7 degrees west. Dominica lies east of the whales.
Rule set before looking: a repair that ends more than 25 km east of the tagging point is out, for that is land."""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import which_sensor as w
from scipy.stats import t as student


def east(path, blame="acc"):
    m = w.s06.loadmat(path, blame=blame)
    fs = float(np.squeeze(m["fs"]))
    head, pitch, depth = (np.ravel(m[k]).astype(float) for k in ("head", "pitch", "p"))
    n = min(map(len, (head, pitch, depth)))
    k = int(5 * fs)
    head, pitch, depth = head[:n:k], pitch[:n:k], depth[:n:k]
    ok = np.isfinite(head) & np.isfinite(pitch) & (depth > 10)
    way = 1.2 * 5 / 1000 * np.cos(pitch[ok]) * np.exp(1j * (np.pi / 2 - head[ok] + np.radians(14.7)))
    return way.sum(), n / fs / 3600


sound, days, trips = [], {}, {}
for f in sorted(Path(sys.argv[2]).glob("sw*prh*.mat")):
    tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
    if tag == "16_133b":
        continue
    if tag in w.THREE:
        trips[tag] = [east(f, b)[0] for b in ("acc", "mag")]
        continue
    way, hours = east(f)
    if hours < 3:
        continue
    sound.append(way.real)
    days.setdefault(tag[:-1], []).append((tag[-1], way))
s, n = np.array(sound), len(sound)
print(f"{n} sound tags on {len(days)} dates: {np.sum(s < 0)} end west of where they began. East {s.mean():+.1f} km on average, spread {s.std(ddof=1):.1f}, from {s.min():+.1f} to {s.max():+.1f}")
f = student(len(days) - 1, s.mean(), s.std(ddof=1) * np.sqrt(1 + 1 / n)).logpdf
for tag, (a, m) in trips.items():
    print(f"{tag}: accelerometer blamed {a.real:+.1f} km east, {a.imag:+.1f} north; magnetometer {m.real:+.1f} east, {m.imag:+.1f} north; accelerometer against magnetometer {np.exp(f(a.real) - f(m.real)):.2g} to 1; "
          + "companion " + ", ".join(f"{k} {v.real:+.1f} east, {v.imag:+.1f} north" for k, v in days.get(tag[:-1], [])))
