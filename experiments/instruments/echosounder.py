"""What the upward echosounder of an ADEON lander saw, hour by hour.    python3 echosounder.py OUT.csv hat17 vac17 [--jobs 16]

38 and 125 kHz, 12 minutes of every hour, 240 pings, files of 3 MB streamed from the NOAA archive and never stored. Volume backscatter after the formula of the
maker (ASL AZFP) with the coefficients of the XML files in the archive. The level beyond the surface is taken off as noise (De Robertis and Higginbottom 2007).
Per hour: strength in dB of the lowest 100 m above the recorder, of the next 90 m and of the rest up to 15 m below the surface, the mean depth of the echo in m,
and the temperature at the bottom in degrees Celsius from the thermometer in the instrument."""
import csv
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np

BASE, ROOT = "https://noaa-wcsd-pds.s3.amazonaws.com/", "data/raw/Stationary_Recorder/ADEON/"
SEASONS = dict(hat18=("ar040-hat-55145",), vac18=("ar040-vac-55144",), hat17=("en615-hat-55145", "en626-hat-55145"), vac17=("en615-vac-55144", "en626-vac-55144"),
               hat19=("ar049-hat-5145",), vac19=("ar049-vac-5144",))
BOTTOM = dict(hat=291.0, vac=212.0)
SOUND, ALPHA, STEP, CELLS, LEAN = 1490.0, (0.0098, 0.040), 5.0, 80, np.cos(np.radians(15))   # m/s, dB/m at 38 and 125 kHz, m, number, tilt of the transducer
FIELDS = "season hour deep38 mid38 top38 depth38 deep125 mid125 top125 depth125 celsius".split()
HEAD = np.dtype([("flag", ">u2"), ("n", ">u2"), ("serial", ">u2"), ("status", ">u2"), ("burst", ">u4"), ("t", ">u2", 7), ("rate", ">u2", 4), ("lock", ">u2", 4), ("bins", ">u2", 4),
                 ("per", ">u2", 4), ("ppp", ">u2"), ("avg", ">u2"), ("acq", ">u2"), ("period", ">u2"), ("first", ">u2"), ("last", ">u2"), ("type", "u1", 4), ("err", ">u2"),
                 ("phase", "u1"), ("over", "u1"), ("nchan", "u1"), ("gain", "u1", 4), ("spare", "u1"), ("pulse", ">u2", 4), ("board", ">u2", 4), ("freq", ">u2", 4),
                 ("sensor", ">u2"), ("anc", ">u2", 5), ("ad", ">u2", 2)])


def fetch(key, tries=5):
    for k in range(tries):
        try:
            return urllib.request.urlopen(BASE + urllib.parse.quote(key), timeout=120).read()
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(2**k)


def listing(prefix):
    out, token = [], None
    while True:
        q = {"list-type": "2", "prefix": prefix}
        if token:
            q["continuation-token"] = token
        x = urllib.request.urlopen(BASE + "?" + urllib.parse.urlencode(q), timeout=60).read().decode()
        out += [(k, int(s)) for k, s in re.findall(r"<Key>([^<]*)</Key>.*?<Size>(\d+)</Size>", x)]
        m = re.search(r"<NextContinuationToken>([^<]*)", x)
        if not m:
            return out
        token = m.group(1)


def coefficients(serial):
    for k, _ in listing(ROOT + "ancillary/CONFIG/"):
        if k.endswith(".XML"):
            x = fetch(k).decode()
            if re.search(r"<SerialNumber>(\d+)", x).group(1) == str(serial):
                return {t: [float(v) for v in re.findall(f"<{t}>([^<]*)</{t}>", x)][:2] for t in ("TVR", "VTX0", "BP", "EL", "DS")}


def pings(b):
    """heads, and for 38 and 125 kHz the mean detector count of every cell"""
    i, heads, counts = 0, [], []
    while i + 124 <= len(b):
        h = np.frombuffer(b, HEAD, 1, i)[0]
        if h["flag"] != 0xFD02:
            i = b.find(b"\xfd\x02", i + 1)
            if i < 0:
                break
            continue
        j, row = i + 124, []
        for c in range(4):
            n, wide = int(h["bins"][c]), h["type"][c]
            if j + (5 if wide else 2) * n > len(b):
                return heads, counts
            if wide:
                a = np.frombuffer(b[j:j + 4 * n], ">u4") + np.frombuffer(b[j + 4 * n:j + 5 * n], "u1") * 2.0**32
                a = a / (h["acq"] if h["avg"] else 1) / max(int(h["per"][c]), 1)
            else:
                a = np.frombuffer(b[j:j + 2 * n], ">u2").astype(float)
            j += (5 if wide else 2) * n
            if c < 2:
                row.append(a)
        heads.append(h)
        counts.append(row)
        i = j
    return heads, counts


def celsius(n):
    v = 2.5 * n / 65535
    r = np.log((525 + 3000 * v) / (1.874 - v))
    return 1 / (1.466e-3 + 2.38809e-4 * r + 1.00335e-7 * r**3) - 273.15


def one(a):
    key, season, co = a
    try:
        heads, counts = pings(fetch(key))
    except Exception as e:                                                    # counted and printed, never skipped silently
        return key, repr(e)
    if len(heads) < 20:
        return key, "short"
    h, bottom = heads[0], BOTTOM[season[:3]]
    row = [season, int(datetime(*map(int, h["t"][:6]), tzinfo=timezone.utc).timestamp() // 3600)]
    for q in range(2):
        n = min(len(c[q]) for c in counts)
        v = np.stack([c[q][:n] for c in counts])
        r = (np.arange(n) + 0.5) * int(h["per"][q]) / int(h["rate"][q]) * SOUND / 2
        with np.errstate(divide="ignore"):
            volts = np.clip((np.log10(v) - 2.5) * 8 * 65535 * co["DS"][q], 0, 65535) / 26214
        level = 10 ** ((co["EL"][q] - 2.5 / co["DS"][q] + volts / co["DS"][q] - co["TVR"][q] - 20 * np.log10(co["VTX0"][q])) / 10)
        noise = np.median(level[:, r > min(345, r.max() - 30)].mean(1))
        gain = 20 * np.log10(r) + 2 * ALPHA[q] * r - 10 * np.log10(0.5 * SOUND * h["pulse"][q] * 1e-6 * co["BP"][q])
        s = (np.maximum(level - noise, 0) * 10 ** (gain / 10)).mean(0)
        cell = np.array([s[(r // STEP) == k].mean() if ((r // STEP) == k).any() else np.nan for k in range(CELLS)])
        up = (np.arange(CELLS) + 0.5) * STEP
        d = bottom - up * LEAN
        use = (up > 7.5) & (d > 15)
        for m in (d > bottom - 100, (d <= bottom - 100) & (d > bottom - 190), d <= bottom - 190):
            row.append(f"{10 * np.log10(np.nanmean(cell[use & m]) + 1e-13):.2f}")
        w = np.nan_to_num(cell[use])
        row.append(f"{(w * d[use]).sum() / (w.sum() + 1e-30):.1f}")
    row.append(f"{celsius(float(np.median([x['anc'][4] for x in heads]))):.3f}")
    return key, row


if __name__ == "__main__":
    a = sys.argv[1:]
    jobs = int(a.pop(a.index("--jobs") + 1)) if "--jobs" in a else 16
    a = [x for x in a if x != "--jobs"]
    with open(a[0], "w", newline="") as f, Pool(jobs) as pool:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(FIELDS)
        for season in a[1:]:
            for deployment in SEASONS[season]:
                keys = [k for k, s in listing(f"{ROOT}{deployment}/AZFP/") if s > 2.0e6]             # whole hours only
                co = coefficients(pings(fetch(keys[0]))[0][0]["serial"])
                rows = pool.map(one, [(k, season, co) for k in keys], chunksize=4)
                out.writerows(r for _, r in rows if not isinstance(r, str))
                print(season, deployment, len(rows), "hours,", [x for x in rows if isinstance(x[1], str)][:3], "failed", sum(isinstance(r, str) for _, r in rows), flush=True)
