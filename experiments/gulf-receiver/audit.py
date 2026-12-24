"""Look for a second recording of the Gulf rhythms. See plan.md."""
import csv
import hashlib
import json
import math
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d

ROOT = Path(sys.argv[1])
HASHES = {
    "shru.flac": "f19efaf98267f3711fc255fc5185707720a1a142930b71ecb105a730ffeeb78c",
    "rh.flac": "6e1c9d1f946ad5907e5346f6558a163eb082a80214280666fad90120f37810c7",
    "g.csv": "de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d",
    "votes.csv": "dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e",
    "s.json": "67a4e178b28abf79e71446e3188af8b660f43ae75699e26719ea66659010c631",
    "r.json": "f760d38b1f0065dfb57be053bfe10e4e88902d13751ea3c473ea8596180b625f",
}
HOUR = "2018-07-09T10:55:00"
SLOPES = np.arange(-20, 21) / 5
ORIGIN = 139  # first extracted SHRU second in S6 time


def position(file):
    d = json.loads((ROOT / file).read_text())["DEPLOYMENT"]
    return tuple(math.radians(float(d["DEPLOY_" + key])) for key in ("LAT", "LON"))


def distance(a, b):
    lat, lon = a
    x, y = b
    return 6371 * math.acos(math.sin(lat) * math.sin(x)
                            + math.cos(lat) * math.cos(x) * math.cos(lon - y))


def inputs():
    for name, digest in HASHES.items():
        with (ROOT / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"wrong input: {name}")
    a, b = position("s.json"), position("r.json")
    for p in (a, a[::-1]):
        d = distance(p, b)
        print("distance km, path scale s", round(d, 3), round(d / 1.45, 3))


def calls():
    def rows(name):
        with (ROOT / name).open() as f:
            return [r for r in csv.DictReader(f) if r["hour"] == HOUR
                    and 265 <= float(r["start"]) < 306]

    votes = {(r["start"], r["clicks"]) for r in rows("votes.csv")
             if r["what"] == "loud" and r["yes"] == "2"}
    data = rows("g.csv")
    chosen = []
    for r in sorted(data, key=lambda x: float(x["start"])):
        if r["kind"] != "coda" or r["clicks"] not in ("4", "5"):
            continue
        if (r["start"], r["clicks"]) in votes:
            t = Decimal(r["start"]) * 1000
            bins = [round(t)]
            for gap in r["gaps_ms"].split():
                t += Decimal(gap)
                bins.append(round(t))
            if len(bins) != int(r["clicks"]):
                raise ValueError("gap count mismatch")
            chosen.append((float(r["start"]), np.array(bins)))
    print("rows, included", len(data), len(chosen))
    return chosen


def read(name, start, duration, nominal, at, next_step):
    with sf.SoundFile(ROOT / name) as f:
        rate = f.samplerate
        print(name, rate, f.channels, f.subtype, len(f),
              "seconds", round(len(f) / rate, 6),
              "step minus duration", round(next_step - len(f) / rate, 6),
              "rounding error s", round(at * (rate / nominal - 1), 6))
        f.seek(start * rate)
        x = f.read(duration * rate, always_2d=True)
        if len(x) != duration * rate:
            raise ValueError("short extraction")
        return x.T, rate, int(f.subtype.split("_")[1])


def clean(x, rate, bits):
    rail = np.count_nonzero((x == -1) | (x == 1 - 2**(1 - bits)))
    empty = np.count_nonzero(~x.reshape(-1, rate).any(axis=1))
    print("rail samples, empty seconds", rail, empty)
    return not (rail or empty)


def screen(x, rate, band=(2000, 4000)):
    sos = signal.butter(4, band, btype="bandpass", fs=rate, output="sos")
    y = abs(signal.sosfiltfilt(sos, x))
    start = (np.arange(len(x) // rate * 1000) * rate + 999) // 1000
    peak = np.maximum.reduceat(y, start)
    med = np.median(peak)
    print("band, median, marked bins", band, f"{med:.6g}", (peak >= 5 * med).sum())
    return maximum_filter1d(peak, 7) >= 5 * med, med


def controls(data, mask, offset_ms):
    for n in (4, 5):
        hits = [(t, int(mask[bins + offset_ms].sum())) for t, bins in data if len(bins) == n]
        print(n, "hits by call", hits, "total", sum(k >= n-1 for t, k in hits))


def plant(data, x, rate, med):
    y = x.copy()
    for _, bins in data:
        for t in bins - ORIGIN * 1000 + 2000:
            i = np.arange((t * rate + 999) // 1000, ((t+2) * rate + 999) // 1000)
            y[i] += 20 * med * np.sin(6 * np.pi * (i * 1000 / rate - t))
    controls(data, screen(y, rate)[0], 2000 - ORIGIN * 1000)


def weak_copy(data, x, rate, med, rh, rh_rate, rh_med):
    copy = signal.resample_poly(rh, rate, rh_rate)
    start = (260 + 2 - ORIGIN) * rate
    for scale in (1, 0.5, 0.25, 0.125):
        y = x.copy()
        y[start:start+len(copy)] += copy * (scale * med / rh_med)
        print("copy", scale)
        controls(data, screen(y, rate)[0], 2000 - ORIGIN * 1000)


def candidates(mask, bins):
    # For every possible shifted start, count the expected clicks supported.
    start = bins[0] - ORIGIN * 1000
    offsets = np.arange(-120600, 120601)
    count = sum(mask[start + offsets + gap].astype(np.int8) for gap in bins - bins[0])
    return offsets[count >= len(bins)-1]


def best(track, width):
    # Sparse votes. At each slope each call contributes at most once to an intercept.
    step = 2 * width + 1
    row, col = np.where(abs(track) <= width)
    if not len(row):
        return 0, step * len(SLOPES), 0, -width
    codes = np.sort(row * step + track[row, col] + width)
    starts = np.flatnonzero(np.r_[True, codes[1:] != codes[:-1]])
    counts = np.diff(np.r_[starts, len(codes)])
    k = counts.argmax()
    s, lag = divmod(int(codes[starts[k]]), step)
    return int(counts[k]), int((counts == counts[k]).sum()), s, lag - width


def search(data, masks, jitter, n):
    ids = [i for i, (_, bins) in enumerate(data) if len(bins) == n]
    print("length", n, "opportunities", len(ids))
    times = np.array([data[i][0] for i in ids])
    shifts = np.rint(SLOPES[:, None] * (times - 285)).astype(int)
    real = {60000: [], 120000: []}
    null = np.zeros(len(jitter), dtype=int)
    for channel, mask in enumerate(masks, 1):
        votes = [candidates(mask, data[i][1]) for i in ids]
        call = np.repeat(np.arange(len(ids)), list(map(len, votes)))
        track = np.concatenate(votes)[None, :] - shifts[:, call]
        for width, out in real.items():
            score, ties, s, lag = best(track, width)
            hits = [int(lag + delta in v) for v, delta in zip(votes, shifts[s])]
            if score != sum(hits):
                raise ValueError("recount mismatch")
            out.append((score, ties, channel, SLOPES[s], lag, hits))
        for j, displacement in enumerate(jitter[:, ids]):
            null[j] = max(null[j], best(track - displacement[call], 60000)[0])
    for width, out in real.items():
        top = max(x[0] for x in out)
        winners = [x for x in out if x[0] == top]
        print("width", width, "maxima", [x[0] for x in out],
              "ties", sum(x[1] for x in winners), "first", winners[0])
        if width == 60000:
            print("null histogram", np.bincount(null), "median", np.median(null),
                  "rank", (1 + sum(null >= top)) / 200)


def main():
    inputs()
    data = calls()
    rh, rate, bits = read("rh.flac", 260, 50, 197000, 285, 3601)
    clean(rh[0], rate, bits)
    shared, rh_med = screen(rh[0], rate)
    rh_rate = rate
    controls(data, shared, -260000)
    controls(data, screen(rh[0], rate, (5000, 30000))[0], -260000)
    shru, rate, bits = read("shru.flac", ORIGIN + 8261, 292, 9800, 8546, 13744)
    masks = []
    for i, x in enumerate(shru):
        clean(x, rate, bits)
        mask, med = screen(x, rate)
        masks.append(mask)
        if i == 0:
            print("plant")
            plant(data, x, rate, med)
            weak_copy(data, x, rate, med, rh[0], rh_rate, rh_med)
    jitter = np.random.default_rng(1765).integers(-500, 501, (199, len(data)))
    for n in (4, 5):
        search(data, masks, jitter, n)


if __name__ == "__main__":
    main()
