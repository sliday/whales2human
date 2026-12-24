"""Does noise hide two whales at once? Check 5 at the end of plan.md. Needs soundfile and scipy.

    python3 noise.py read DATA OUT.csv SITE [SITE ...]     fetches two pieces of 30 s for each end from the public archive
    python3 noise.py score OUT.csv"""
import csv
import io
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import numpy as np

import joint_silence as js

URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/"


class Far(io.RawIOBase):
    """a file on the server, read in pieces of 1 MB"""
    def __init__(self, url, size):
        self.url, self.size, self.at, self.have = url, size, 0, {}

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, k, whence=0):
        self.at = (0, self.at, self.size)[whence] + k
        return self.at

    def readinto(self, b):
        n = min(len(b), self.size - self.at)
        if n <= 0:
            return 0
        q = self.at >> 20
        if q not in self.have:
            for k in range(4):
                try:
                    r = urllib.request.Request(self.url, headers={"Range": f"bytes={q << 20}-{min((q + 1) << 20, self.size) - 1}"})
                    self.have[q] = urllib.request.urlopen(r, timeout=60).read()
                    break
                except OSError:
                    if k == 3:
                        raise
        c = self.have[q][self.at - (q << 20):][:n]
        b[:len(c)] = c
        self.at += len(c)
        return len(c)


def ends(data, sites):
    """file, day, end, whether another kept track in a pair with it ends within 5 minutes"""
    size = {q["file"].rsplit("/", 1)[1][5:-5]: (q["file"], int(q["bytes"])) for q in csv.DictReader(open(f"{data}/inputs.csv"))}
    names = sorted((js.start(k), *v) for k, v in size.items())
    out = []
    for site in sites:
        mine = [n for n in names if f"shru_{site[-4:]}_{'slope' if site[:5] == 'slope' else 'canyon'}" in n[1]]
        F, _ = js.load(data, [site])
        for day, x, y, z in F:
            i, j = np.triu_indices(len(x), 1)
            ok = (abs(z[i] - z[j]) >= js.APART) & (np.minimum(y[i], y[j]) - np.maximum(x[i], x[j]) >= js.SHARED)
            near = ok & (abs(y[i] - y[j]) <= js.NEAR)
            f = [n for n in mine if n[0] <= x[0]][-1]
            for k in sorted(set(i[ok]) | set(j[ok])):
                out.append((f[1], f[2], day, y[k] - f[0], int(k in set(i[near]) | set(j[near]))))
    return out


def level(f, at):
    from scipy.signal import butter, hilbert, sosfiltfilt
    f.seek(int(at * f.samplerate))
    x = f.read(int(30 * f.samplerate), always_2d=True)[:, 1]
    return 20 * np.log10(np.median(abs(hilbert(sosfiltfilt(butter(4, (1800, 4600), "band", fs=f.samplerate, output="sos"), x)))) + 1e-12)


def one(e):
    import soundfile as sf
    try:
        with sf.SoundFile(io.BufferedReader(Far(URL + e[0], e[1]), 1 << 16)) as f:
            return *e, level(f, e[3] - 120), level(f, e[3] + 60)
    except Exception as x:
        print("not read:", e[0].rsplit("/", 1)[1], round(e[3]), repr(x)[:120], file=sys.stderr)


def score(path):
    q = list(csv.DictReader(open(path)))
    day, near, step = np.array([r["day"] for r in q]), np.array([r["near"] == "1" for r in q]), np.array([float(r["after"]) - float(r["before"]) for r in q])
    rise, u = step >= 3, np.unique(day)
    c = np.array([[(m & (day == d)).sum(), (m & rise & (day == d)).sum()] for m in (near, ~near) for d in u]).reshape(2, len(u), 2).astype(float)
    f = lambda w: 100 * ((w @ c[0])[..., 1] / np.maximum((w @ c[0])[..., 0], 1) - (w @ c[1])[..., 1] / np.maximum((w @ c[1])[..., 0], 1))
    w = np.random.default_rng(0).multinomial(len(u), np.ones(len(u)) / len(u), size=4000).astype(float)
    lo, hi = np.percentile(f(w), [2.5, 97.5])
    for name, m in (("with a near end", near), ("without", ~near)):
        print(f"ends {name}: noise {np.median(step[m]):+.1f} dB in the middle (90% from {np.percentile(step[m], 5):+.1f} to {np.percentile(step[m], 95):+.1f}), up by 3 dB or more {rise[m].sum()} of {m.sum()}")
    print(f"difference of the shares {f(np.ones(len(u))):+.1f} in 100 ({lo:+.1f} to {hi:+.1f}), {len(u)} days")


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2])
    else:
        E = ends(sys.argv[2], sys.argv[4:])
        with ThreadPoolExecutor(8) as pool, open(sys.argv[3], "w", newline="") as h:
            g = csv.writer(h, lineterminator="\n")
            g.writerow(["file", "day", "end", "near", "before", "after"])
            for r in pool.map(one, E):
                if r:
                    g.writerow([r[0].rsplit("/", 1)[1], r[2], f"{r[3]:.0f}", r[4], f"{r[5]:.2f}", f"{r[6]:.2f}"])
        print(len(E), "ends")
