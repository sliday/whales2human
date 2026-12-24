"""The tide in a second model, NOAA and UMass Dartmouth's NECOFS, at the place of each recorder. Added after the score.

    python3 second_model.py read necofs.npz tides.json          118 files of 472 MB, only a few numbers of each are read
    python3 second_model.py fit necofs.npz tides.json           table of depths, and tides-necofs*.json for carried.py

Every three hours from 8 to 27 August 2025. Twenty days cannot tell N2 from M2, so N2 is tied to M2 as in the first model."""
import io
import json
import re
import struct
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from water import HOURS

BASE = "https://noaa-nos-ofs-pds.s3.amazonaws.com/"
PLACES = {"Northeast Channel": (42.304, -65.988), "85 km inside it": (42.841, -66.731), "Georges Basin": (42.621, -68.143), "Jordan Basin": (43.806, -67.680), "Wilkinson Basin": (42.866, -70.064)}
DEEP = (.05, .45, .6, .75, .85, .95, .99)               # share of the depth
SIZE, KIND = {1: 1, 2: 1, 3: 2, 4: 4, 5: 4, 6: 8}, {1: "i1", 2: "S1", 3: ">i2", 4: ">i4", 5: ">f4", 6: ">f8"}
START = (np.datetime64("2025-01-01") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")


class Part(io.RawIOBase):
    """A file on the web, read in blocks."""

    def __init__(self, url, block):
        self.url, self.block, self.at, self.have = url, block, 0, {}

    def take(self, n):
        out = b""
        while len(out) < n:
            k, o = divmod(self.at, self.block)
            if k not in self.have:
                q = urllib.request.Request(self.url, headers={"Range": f"bytes={k * self.block}-{(k + 1) * self.block - 1}"})
                self.have[k] = urllib.request.urlopen(q, timeout=120).read()
            d = self.have[k][o:o + n - len(out)]
            out += d
            self.at += len(d)
        return out


class Classic:
    """Header of a netCDF file with 64-bit offsets, and single numbers of a variable."""

    def __init__(self, url, block):
        r = self.r = Part(url, block)
        i4 = lambda: struct.unpack(">i", r.take(4))[0]

        def name():
            n = i4()
            x = r.take(n).decode()
            r.take(-n % 4)
            return x

        def notes():
            i4()
            for _ in range(i4()):
                name()
                size = SIZE[i4()] * i4()
                r.take(size + -size % 4)

        assert r.take(4) == b"CDF\x02"
        i4(), i4()
        dims = [(name(), i4()) for _ in range(i4())]
        notes()
        i4()
        self.var = {}
        for _ in range(i4()):
            k, d = name(), [i4() for _ in range(i4())]
            notes()
            kind = i4()
            i4()
            self.var[k] = ([dims[x][1] for x in d], kind, struct.unpack(">q", r.take(8))[0])

    def get(self, k, first=0, n=1):
        _, kind, at = self.var[k]
        self.r.at = at + first * SIZE[kind]
        return np.frombuffer(self.r.take(n * SIZE[kind]), KIND[kind]).astype(float)


def read(out):
    keys, more = [], ""
    while True:
        x = urllib.request.urlopen(BASE + "?list-type=2&prefix=necofs/netcdf/2025/08/&max-keys=1000" + more, timeout=60).read().decode()
        keys += re.findall(r"<Key>([^<]*)</Key>", x)
        m = re.search(r"<NextContinuationToken>([^<]*)<", x)
        if not m:
            break
        more = "&continuation-token=" + urllib.parse.quote(m.group(1), safe="")
    keys = [k for k in keys if re.search(r"fields\.n00[36]\.nc$", k)]
    c = Classic(BASE + keys[0], 1 << 20)
    cells, nodes = c.var["lonc"][0][0], c.var["h"][0][0]
    lon, lat, h = (c.get("lonc", 0, cells) + 180) % 360 - 180, c.get("latc", 0, cells), c.get("h", 0, nodes)
    corner, layer = [c.get("nv", i * cells, cells) for i in range(3)], c.get("siglay", 0, 45 * nodes).reshape(45, -1)
    at = []
    for name, (a, b) in PLACES.items():
        d = np.hypot((lat - a) * 111.2, (lon - b) * 111.2 * np.cos(np.radians(a)))
        k = int(d.argmin())
        n = [int(v[k]) - 1 for v in corner]
        z = -(layer[:, n] * h[n]).mean(1)
        at.append((k, h[n].mean(), [int(abs(z - f * h[n].mean()).argmin()) for f in DEEP]))
        print(f"{name}: middle of the cell {d[k]:.1f} km away, {h[n].mean():.0f} m deep")

    def one(key):
        for t in range(4):
            try:
                c = Classic(BASE + key, 1 << 14)
                return c.get("time")[0], [[[c.get(w, i * cells + k)[0] for i in L] for w in "uv"] for k, _, L in at]
            except OSError:
                if t == 3:
                    raise
                time.sleep(3)

    with ThreadPoolExecutor(12) as p:
        r = list(p.map(one, keys))
    np.savez(out, t=[x[0] for x in r], uv=[x[1] for x in r], depth=[a[1] for a in at])


def fit(path, first):
    d, g = np.load(path), json.load(open(first))
    t, i = np.unique(d["t"], return_index=True)
    t, uv = t / 3600 + START, d["uv"][i]
    size = lambda a: complex(a[0], -a[1])
    tie = {w: size(g[w]["N2"]) / size(g[w]["M2"]) for w in "uv"}
    turn = {k: np.exp(2j * np.pi * t / p) for k, p in HOURS.items()}

    def tides(place, layers):
        out = {}
        for n, w in enumerate("uv"):
            e = turn["M2"] + tie[w] * turn["N2"]
            X = np.column_stack([np.ones(len(t)), e.real, -e.imag] + [f(turn[k]) for k in ("S2", "K1", "O1") for f in (np.real, np.imag)])
            b = np.linalg.lstsq(X, uv[:, place, n][:, layers].mean(1), rcond=None)[0]
            m2 = complex(b[1], b[2])
            n2 = m2 * tie[w]
            out[w] = dict(steady=b[0], M2=[m2.real, -m2.imag], N2=[n2.real, -n2.imag], S2=[b[3], b[4]], K1=[b[5], b[6]], O1=[b[7], b[8]])
        return out

    print(len(t), "moments")
    for place, name in enumerate(PLACES):
        for n, f in enumerate(DEEP):
            q = tides(place, [n])
            x, y = size(q["u"]["M2"]), size(q["v"]["M2"])
            a, c = (x + 1j * y) / 2, (x.conjugate() + 1j * y.conjugate()) / 2
            print(f"{name:18s} {f * d['depth'][place]:4.0f} of {d['depth'][place]:3.0f} m  long axis {abs(a) + abs(c):.2f} m/s, short over long {(abs(a) - abs(c)) / (abs(a) + abs(c)):+.2f}, "
                  f"strongest at {(np.angle(c) - np.angle(a)) / 2 % np.pi / 2 / np.pi * HOURS['M2']:.2f} h")
    json.dump(tides(0, [1, 2, 3]), open("tides-necofs.json", "w"), indent=1)
    json.dump(tides(0, [5]), open("tides-necofs-bottom.json", "w"), indent=1)


if __name__ == "__main__":
    read(sys.argv[2]) if sys.argv[1] == "read" else fit(sys.argv[2], sys.argv[3])
