"""Stereo prefix measurement. No other tag is treated as a verified source."""
from dataclasses import dataclass
import csv
import wave
from functools import lru_cache
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample

FS = 120000
BAND = butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos")
DELAY_ZERO, BASE = -0.99, 18.50
GRID = np.arange(-160, 161)
TAPER = np.hanning(121)[:, None]


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    wearer: bool
    time: float
    role: int
    duration: float
    times: tuple

    @property
    def tick(self):
        return int(np.floor(10 * self.time))


def marks(root, tags):
    out = {}
    path = root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"]
            if tag not in tags or (tag == "sw061b" and n > 219):
                continue
            if row["Focal"] not in ("1.0", "0.0", "1", "0"):
                continue
            t = float(row["TsTo"])
            times = [t]
            if tag == "sw061b":
                for j in range(1, int(row["nClicks"])):
                    gap = float(row["ICI" + str(j)] or "nan")
                    if not (np.isfinite(gap) and gap > 0):
                        break
                    times.append(times[-1] + gap)
            out.setdefault(tag, []).append(Mark(
                n, tag, row["REC"], bool(float(row["Focal"])), t,
                int(row["Whale"]) if tag == "sw061b" else 0,
                float(row["Duration"]) if tag == "sw061b" else 0, tuple(times)))
    return out


def join(root, rows):
    order = list(dict.fromkeys(a.rec for a in rows))
    assert len(rows) == 218 and len(order) == 10
    rows = sorted(rows, key=lambda a: (order.index(a.rec), a.role, a.line))
    names = [i for i in range(1204, 1423) if i != 1390]
    index = {}
    for a, n in zip(rows, names, strict=True):
        path = root / "S07" / f"{n}.wav"
        with wave.open(str(path)) as f:
            assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 2, 2)
            assert abs(f.getnframes() - FS * (1 + a.duration)) <= 2.00001
        index[a.line] = path
    return index


def echo(t, u):
    """Match distinct ordered triples. A repeated annotation is not independent."""
    if min(len(t), len(u)) < 3:
        return False
    d = np.subtract.outer(t, u)
    for i, j in zip(*np.where(abs(d) <= .05)):
        delta = d[i, j]
        loc = np.argwhere((d >= delta) & (d <= min(.05, delta + .0015)))
        best = []
        for a, b in loc:
            v = 1 + max((c for x, y, c in best if a > x and b > y), default=0)
            if v >= 3:
                return True
            best.append((a, b, v))
    return False


def delay(cut):
    z = np.zeros((256, 2))
    z[:121] = cut * TAPER
    # ch2 arriving later gives a positive peak at a positive shift.
    x, y = resample(z, 256 * 32, axis=0).T
    den = np.linalg.norm(x) * np.linalg.norm(y)
    if not den:
        return None
    c = np.fft.irfft(np.fft.rfft(y) * np.fft.rfft(x).conj())[GRID] / den
    j = int(c.argmax())
    if j in (0, len(c)-1) or c[j] < .7:
        return None
    return float(GRID[j] * 1e6 / (FS * 32))


def measure(raw, seconds, collision):
    x = sosfiltfilt(BAND, raw, axis=0)
    floor = np.median(abs(x), axis=0) * 10
    lags = []
    for t, bad in zip(seconds, collision, strict=True):
        if bad:
            continue
        k = round((.5 + t) * FS)
        if k-300 < 0 or k+300 >= len(raw):
            continue
        i = k - 240 + int(abs(x[k-240:k+241]).sum(axis=1).argmax())
        cut = x[i-60:i+61]
        if abs(raw[i-60:i+61]).max() >= .999 or np.any(abs(cut).max(axis=0) < floor):
            continue
        v = delay(cut)
        if v is not None:
            lags.append(v)
    if len(lags) < 3:
        return "few_clean", None
    d = np.median(lags)
    if np.median(abs(lags - d)) > 2:
        return "unstable", None
    return "ok", float(d)


def prefix_reader(root, rows):
    files = join(root, rows)

    @lru_cache(maxsize=None)
    def read(a, issue):
        limit = issue / 10
        t = [x for x in a.times if x <= limit]
        if len(t) < 3:
            return "few_marks", None, len(t)
        clean = [x for x in t if x <= limit - .01]
        other = []
        for b in rows:
            if a == b or b.time > limit:
                continue
            u = [x for x in b.times if x <= limit]
            if echo(t, u):
                return "echo", None, len(t)
            other.extend(u)
        collision = [any(abs(x-y) <= .003 for y in other) for x in clean]
        count = int(np.floor((.5 + limit - a.time) * FS))
        with wave.open(str(files[a.line])) as f:
            raw = np.frombuffer(f.readframes(count), "<i2").reshape(-1, 2) / 32768.
        status, d = measure(raw, [x-a.time for x in clean], collision)
        return status, d, len(t)
    return read


def unit(x):
    n = np.linalg.norm(x)
    if not np.isfinite(n) or n < 1e-9:
        raise ValueError("undefined orientation")
    return x/n


def triad(g, m):
    z = unit(g)
    x = unit(m-z*(m @ z))
    return np.stack([x, np.cross(z, x), z], axis=1)


def orientation(data, i):
    a, m, g, w = [data[k][i] for k in ("A", "M", "Aw", "Mw")]
    h = (triad(g, w) @ triad(a, m).T)[:, 1]
    right = unit(np.cross(g, [1., 0., 0.]))
    return h, float(h @ right)


def classify(d, h, k, guard=1.5):
    q = d - DELAY_ZERO
    if abs(q) > BASE + 1.5:
        return "physical", 0
    if abs(q) <= BASE * np.sqrt(max(0., 1-k*k)) + guard or not k:
        return "cone", 0
    if abs(q - BASE * h[0]) <= 4:
        return "near_wearer", 0
    return "ok", int(np.sign(q*k))
