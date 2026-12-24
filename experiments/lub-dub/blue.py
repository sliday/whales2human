"""How long does the push of a proven whale heart last, and does it grow with the gap between beats? Blue whale of Czapanskiy and colleagues (2022).

Usage: python3 -I experiments/lub-dub/blue.py bw180905_53_400hz.rda bw180905_53_elg.rda      (NumPy, SciPy)
Files from github.com/FlukeAndFeather/cetaceanbcg, data CC0. Their R tables are read as plain data, none of their code is run.
The stretches without movement are those that the authors marked by eye.
"""
import bz2
import struct
import sys

import numpy as np
import scipy.signal as sg


class R:
    """The few kinds of R object (serialized, XDR) that a data frame needs."""

    def __init__(self, b):
        self.b, self.i, self.refs = b, 0, []

    def n(self):
        self.i += 4
        return struct.unpack(">i", self.b[self.i - 4:self.i])[0]

    def raw(self, k):
        self.i += k
        return self.b[self.i - k:self.i]

    def pairs(self, flags):
        out = {}
        while flags & 255 == 2:
            if flags & 512:
                self.item()
            key = self.item() if flags & 1024 else None
            out[key] = self.item()
            flags = self.n()
        return out

    def item(self):
        f = self.n()
        kind = f & 255
        if kind in (254, 242, 253, 251, 241):
            return None
        if kind == 255:
            return self.refs[(f >> 8 or self.n()) - 1]
        if kind == 1:
            self.refs.append(self.item())
            return self.refs[-1]
        if kind == 2:
            return self.pairs(f)
        if kind == 9:
            k = self.n()
            return None if k == -1 else self.raw(k).decode("utf8", "replace")
        if kind == 238:
            self.item(), (state := self.item()), self.item()
            return state
        k = self.n()
        if kind in (10, 13):
            v = np.frombuffer(self.raw(4 * k), ">i4").tolist()
        elif kind == 14:
            v = np.frombuffer(self.raw(8 * k), ">f8").astype(float)
        elif kind in (16, 19, 20):
            v = [self.item() for _ in range(k)]
        else:
            raise ValueError(f"kind {kind} at {self.i}")
        a = self.pairs(self.n()) if f & 512 else {}
        if "levels" in a:
            v = [a["levels"][x - 1] if x > 0 else None for x in v]
        return dict(zip(a["names"], v)) if kind == 19 and "names" in a else v


def read(path):
    b = bz2.decompress(open(path, "rb").read())
    r = R(b[7:])
    r.i = 12
    if b[:5] == b"RDX3\n":
        r.raw(r.n())
    return next(iter(r.item().values()))


FS = 50
a, calm = read(sys.argv[1]), read(sys.argv[2])
n = len(a["dt"]) // 8 * 8
t0 = a["dt"][:8].mean()
X = np.c_[a["surge"], a["sway"], a["heave"]][:n].reshape(-1, 8, 3).mean(1) * 1000  # 50 Hz, thousandths of g


def band(lo, hi):
    return sg.sosfiltfilt(sg.butter(3, [lo, hi], "band", fs=FS, output="sos"), X, axis=0)


Y = band(1, 10)
env = sg.sosfiltfilt(sg.butter(2, .6, fs=FS, output="sos"), np.log(np.sqrt((Y ** 2).sum(1)) + 1e-3))
at = []
for start, stop in zip(calm["start"], calm["stop"]):
    i, j = int((start - t0) * FS) + 100, int((stop - t0) * FS) - 100
    if j - i < 40 * FS:
        continue
    v = (env[i:j] - env[i:j].mean()) / env[i:j].std()
    c = np.fft.irfft(np.abs(np.fft.rfft(v, 2 * len(v))) ** 2)[:20 * FS] / np.arange(len(v), len(v) - 20 * FS, -1)
    c /= c[0]
    k = np.arange(3 * FS, 20 * FS - 1)
    k = k[(c[k] >= c[k - 1]) & (c[k] >= c[k + 1])]
    top = k[c[k] >= .7 * c[k].max()][0]
    if c[top] > .25:
        at += list(sg.find_peaks(v, distance=int(.6 * top), prominence=.7)[0] + i)
at = np.array([i for i in at if 10 * FS < i < len(Y) - 15 * FS])
for _ in range(12):  # each beat on the mean of the others, 2 s on each side
    cut = np.array([Y[i - 2 * FS:i + 2 * FS] for i in at])
    cut /= np.sqrt((cut ** 2).sum((1, 2)))[:, None, None]
    total = cut.sum(0)
    new = np.array([i + max(range(-FS, FS + 1), key=lambda h: (Y[i + h - 2 * FS:i + h + 2 * FS] * (total - c)).sum()) for i, c in zip(at, cut)])
    if (new == at).all():
        break
    at = new
at = np.unique(at)
P = (band(1, 4.6) ** 2).sum(1)
box = np.ones(15) / 15


def length(rows):
    m = np.convolve(np.median(rows, 0), box, "same")
    floor = np.median(m[15:int(2.8 * FS)])
    a = 15 + int(np.argmax(m[15:-15]))
    line = floor + .15 * (m[a] - floor)
    i = j = a
    while i > 15 and m[i] > line:
        i -= 1
    while j < len(m) - 26 and not (m[j:j + 25] < line).all():
        j += 1
    return (j - i) / FS


gap = np.diff(at) / FS
rng = np.random.default_rng(1)
good = (gap > 5.5) & (gap < 18)
print(f"{len(at)} beats, {good.sum()} gaps of 5.5 to 18 s")
edges = np.quantile(gap[good], [0, 1 / 3, 2 / 3, 1])
for lo, hi in zip(edges, edges[1:]):
    W = np.array([P[i - 4 * FS:i + 7 * FS] for i in at[:-1][good & (gap >= lo) & (gap <= hi)]])
    b = [length(W[rng.integers(len(W), size=len(W))]) for _ in range(300)]
    m = np.convolve(np.median(W, 0), box, "same")
    c = 15 + int(np.argmax(m[15:-15]))
    print(f"gaps of {lo:.1f} to {hi:.1f} s: {len(W)} beats, the push lasts {length(W):.2f} s (95% {np.quantile(b, .025):.2f} to {np.quantile(b, .975):.2f})")
