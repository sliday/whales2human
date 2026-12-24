"""Short pieces of the PIPAN 10 kHz recordings, read by byte range and not kept, and the pace of the whale that stands out.

    python3 -I sound.py list  files.json          names and sizes of all files (one minute)
    python3 -I sound.py take  files.json out/     the sample of plan.md, until the byte limit (about an hour)

Needs numpy, scipy and ffmpeg. See plan.md for every rule."""
import bisect
import csv
import datetime as dt
import json
import random
import re
import struct
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfiltfilt

HOST = "https://storage.googleapis.com/"
BUCKET = "noaa-passive-bioacoustic"
SR = 10000
SEEDED = 20261224
LIMIT = 3.1e9                                   # bytes read before the sample stops
SHAPED = {"pipan_laddsm_s_01", "pipan_saipan_02", "pipan_wake_01"}      # used to shape the program
SITES = ("wake", "saipan", "phr", "kauai")                               # phr is Pearl and Hermes Reef
PEEKS = ((6, 9), (9, 12), (12, 15), (18, 20), (20, 22), (22, 24))        # solar hours
EAST = dict(kauai=-159.5, phr=-175.6, wake=166.6, saipan=145.3)           # the sign or place in some file heads is wrong
AROUND = (0, -15, 15)                          # minutes, once a peek has a row
SOS = butter(4, [2000, 4700], "bandpass", fs=SR, output="sos")
used, mine, lock, decoders = [0], threading.local(), threading.Lock(), threading.Semaphore(2)


# ---------------------------------------------------------------- reading

def get(name, a, b):
    """bytes a to b of a file"""
    for k in range(6):
        try:
            q = urllib.request.Request(f"{HOST}{BUCKET}/{urllib.parse.quote(name)}", headers={"Range": f"bytes={a}-{b - 1}"})
            d = urllib.request.urlopen(q, timeout=60).read()
            with lock:
                used[0] += len(d)
            mine.n = getattr(mine, "n", 0) + len(d)
            return d
        except Exception as e:                  # noqa: BLE001  the network
            err = e
            time.sleep(1 + 2 * k)
    raise err


def head(name):
    """where the sound begins, the seek table's place, and the time of every 75 s block"""
    d, p, h = get(name, 0, 24000), 4, dict(name=name)
    assert d[:4] == b"fLaC"
    base = 0                                    # d holds the file from byte base on
    while True:
        if p + 4 > base + len(d):
            d, base = get(name, p, p + 40000), p
        last, kind, n = d[p - base] >> 7, d[p - base] & 127, int.from_bytes(d[p - base + 1:p - base + 4], "big")
        q = p + 4
        if kind in (0, 2) and q + n > base + len(d):
            d, base = get(name, q, q + n + 300), q
        b = d[q - base:q - base + n]
        if kind == 0:
            v = int.from_bytes(b[10:18], "big")
            h.update(info=b, sr=v >> 44, n=v & ((1 << 36) - 1))
        elif kind == 3:
            h.update(seek=q, points=n // 18)
        elif kind == 2 and b[:8] == b"riffharp":
            c = b[12:]
            h["lon"], h["lat"] = (v / 1e5 for v in struct.unpack("<2i", c[38:46]))
            t, pos = [], 0
            for i in range(56, len(c) - 31, 32):
                y, mo, da, hh, mi, ss, ms = struct.unpack("<6BH", c[i:i + 8])
                m = struct.unpack("<4I", c[i + 8:i + 24])[1] // 2
                try:
                    t.append((pos, dt.datetime(2000 + y, mo, da, hh, mi, ss) + dt.timedelta(milliseconds=ms), m))
                except ValueError:
                    pass
                pos += m
            h["blocks"] = t
        p = q + n
        if last:
            h["start"] = p
            return h


def step(i):
    """the seek table has a point every 10 s, moved down to the start of a frame of 4,096 samples"""
    return i * 10 * SR // 4096 * 4096


def decode(h, d):
    with decoders:
        r = subprocess.run(["ffmpeg", "-v", "quiet", "-threads", "1", "-f", "flac", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "pipe:1"],
                           input=b"fLaC\x80" + (34).to_bytes(3, "big") + h["info"] + d, stdout=subprocess.PIPE)
    return np.frombuffer(r.stdout, "<i2").astype(float)


class Recorder:
    """all files of one deployment, in order of time"""

    def __init__(self, rows):
        self.files, self.heads, self.lock = sorted(rows), {}, threading.Lock()

    def head(self, k):
        with self.lock:
            if k not in self.heads:
                self.heads[k] = head(self.files[k][1])
            return self.heads[k]

    def place(self, t, late=20):
        """first place at or up to `late` minutes after t where two seek steps (20 s) fit in one block"""
        k = bisect.bisect_right([f[0] for f in self.files], t) - 1
        for j in (k, k + 1):
            if not 0 <= j < len(self.files):
                continue
            h = self.head(j)
            if h["sr"] != SR or "blocks" not in h or "seek" not in h:
                continue
            for pos, s, n in h["blocks"]:
                if s + dt.timedelta(seconds=n / SR) <= t:
                    continue
                if s > t + dt.timedelta(minutes=late):
                    break
                a = pos + max(0, int((t - s).total_seconds() * SR)) + int(.3 * SR)     # the disk is heard at the start of a block
                i = -(-a // (10 * SR))
                while step(i) < a:
                    i += 1
                if step(i + 2) <= pos + n and i + 2 < h["points"]:
                    q = get(h["name"], h["seek"] + 18 * i, h["seek"] + 18 * (i + 3))
                    p = [struct.unpack(">QQH", q[18 * m:18 * m + 18])[:2] for m in range(3)]
                    if [v[0] for v in p] != [step(i + m) for m in range(3)]:
                        continue
                    return h, s + dt.timedelta(seconds=(p[0][0] - pos) / SR), [v[1] + h["start"] for v in p]
        return None


# ---------------------------------------------------------------- clicks and pace

def events(x, limit=9.0, merge=.12):
    """times and levels (dB over the usual noise, 2 to 4.7 kHz) of short sounds; what follows a louder one within 0.12 s counts as its reflections"""
    e = sosfiltfilt(SOS, x) ** 2
    n = len(e) // 10
    s = np.convolve(e[:n * 10].reshape(n, 10).mean(1), np.ones(3) / 3, "same")             # steps of 1 ms
    m = max(1, n // 2000)
    med = np.array([np.median(s[i * n // m:(i + 1) * n // m]) for i in range(m)])
    db = 10 * np.log10(s / (np.interp(np.arange(n), (np.arange(m) + .5) * n / m, med) + 1e-12) + 1e-12)
    i = np.flatnonzero((db == maximum_filter1d(db, 61)) & (db > limit))
    i = i[[(db[max(0, j - 30):j + 31] > db[j] - 6).sum() <= 25 for j in i]] if len(i) else i     # short: at most 25 ms within 6 dB
    t, a, free, keep = i / 1000, db[i], np.ones(len(i), bool), []
    for j in np.argsort(-a, kind="stable"):
        if free[j]:
            keep.append(j)
            free[abs(t - t[j]) < merge] = False
    keep = np.sort(np.array(keep, int))
    return t[keep], a[keep], float(10 * np.log10(med.mean() + 1e-12))


def row(t, lo=.35, hi=1.6, tol=.15):
    """longest steady row: each gap within 15% of the one before; single gaps may be double (a click not heard), never two running"""
    n = len(t)
    prev, back, top = [[] for _ in range(n)], {}, (0, None)
    for j in range(n):
        for i in range(j - 1, -1, -1):
            g = t[j] - t[i]
            if g > 2 * hi:
                break
            for m in (1, 2):
                p = g / m
                if not lo <= p <= hi:
                    continue
                add = 1. if m == 1 else .2
                v, b = add, None
                for h, mh, ph, vh in prev[i]:
                    r = abs(np.log(p / ph))
                    if r <= tol and not (m == 2 and mh == 2) and vh + add - r > v:
                        v, b = vh + add - r, (i, h, mh)
                prev[j].append((i, m, p, v))
                back[j, i, m] = b
                if v > top[0]:
                    top = v, (j, i, m)
        prev[j] = sorted(prev[j], key=lambda z: -z[3])[:24]
    s, idx, gaps = top[1], [], []
    if s is None:
        return [], []
    while s:
        idx.append(s[0])
        gaps.append((t[s[0]] - t[s[1]]) / s[2])
        first = s[1]
        s = back[s]
    return (idx + [first])[::-1], gaps[::-1]


def pace(x):
    """(interval, clicks, unevenness, level) of the whale that stands out, or None; number of short sounds; noise in dB"""
    t, a, noise = events(x)
    best = None
    for level in np.unique(np.round(a))[::-1] if len(t) >= 8 else ():
        k = np.flatnonzero(a >= level - .5)
        if len(k) < 8:
            continue
        if len(k) > 6 * len(x) / SR:
            break
        r, g = row(t[k])
        if len(r) < 8 or len(r) < .8 * len(k) or t[k][r[-1]] - t[k][r[0]] < 5:
            continue
        cv = float(np.std(np.log(g)))
        if .012 <= cv <= .12 and (best is None or len(r) > best[1]):
            best = float(np.median(g)), len(r), cv, float(np.median(a[k][r])), t[k][r]
    return best, len(t), noise


def starts(x):
    """does the first part of a piece hold a row of five or more, seven in ten of the sounds as loud?"""
    t, a, _ = events(x)
    for level in np.unique(np.round(a))[::-1] if len(t) >= 5 else ():
        k = np.flatnonzero(a >= level - .5)
        if len(k) >= 5:
            r, g = row(t[k])
            if len(r) >= 5 and len(r) >= .7 * len(k) and np.std(np.log(g)) <= .15:
                return True
    return False


# ---------------------------------------------------------------- the sample

def index(path):
    out, token = [], None
    while True:
        q = dict(prefix="pifsc/audio/pipan_10/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000)
        if token:
            q["pageToken"] = token
        d = json.load(urllib.request.urlopen(f"{HOST}storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}", timeout=60))
        out += [i for i in d["items"] if i["name"].endswith(".flac")]
        token = d.get("nextPageToken")
        if not token:
            break
    json.dump(out, open(path, "w"))
    print(len(out), "files")


def recorders(path):
    r = {}
    for i in json.load(open(path)):
        dep, name = i["name"].split("/")[4], i["name"].split("/")[-1]
        m = re.search(r"_(\d{6})_(\d{6})", name)
        r.setdefault(dep, []).append((dt.datetime.strptime("".join(m.groups()), "%y%m%d%H%M%S"), i["name"]))
    return {k: Recorder(v) for k, v in r.items() if k not in SHAPED and k.split("_")[1] in SITES}


def solar(t, lon):
    return t + dt.timedelta(hours=lon / 15)


def take(path, folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    R = recorders(path)
    days = [(dep, r.files[0][0].date() + dt.timedelta(days=k)) for dep, r in sorted(R.items())
            for k in range(2, (r.files[-1][0] - r.files[0][0]).days)]
    random.Random(SEEDED).shuffle(days)
    done = {(a["deployment"], a["day"]) for a in csv.DictReader(open(folder / "days.csv"))} if (folder / "days.csv").exists() else set()
    if done:
        used[0] = sum(int(a["bytes"]) for a in csv.DictReader(open(folder / "days.csv")))
    outs = {}
    for name, cols in (("days", "deployment day pieces rows bytes"), ("peeks", "deployment day solar_hour utc row_in_6s sounds noise"),
                       ("pieces", "deployment day solar_hour utc after_peek sounds noise pace clicks unevenness level file second")):
        new = not (folder / f"{name}.csv").exists()
        f = open(folder / f"{name}.csv", "a", newline="")
        outs[name] = f, csv.writer(f)
        if new:
            outs[name][1].writerow(cols.split())
    write = threading.Lock()

    def one(job):
        dep, day = job
        if used[0] > LIMIT or (dep, str(day)) in done:
            return
        r = R[dep]
        mine.n = 0
        rng = random.Random(f"{SEEDED} {dep} {day}")
        peeks, pieces, seen = [], [], []
        lon = EAST[dep.split("_")[1]]
        midnight = dt.datetime.combine(day, dt.time()) - dt.timedelta(hours=lon / 15)       # in UTC
        mark = lambda t: (solar(t, lon) - dt.datetime.combine(day, dt.time())).total_seconds() / 3600
        for lo, hi in PEEKS:
            t = midnight + dt.timedelta(hours=lo + rng.random() * (hi - lo))
            side = (6, 15) if lo < 15 else (18, 24)
            try:
                p = r.place(t)
                if p is None or not side[0] <= mark(p[1]) < side[1]:
                    continue
                h, at, (b0, b1, b2) = p
                cut = b0 + int((b1 - b0) * .65)
                d0 = get(h["name"], b0, cut)
                x = decode(h, d0)[:6 * SR]
                if len(x) < 5 * SR:
                    continue
                go = starts(x)
                ev = events(x)
                peeks.append((dep, day, f"{mark(at):.3f}", at.isoformat(timespec="seconds"), int(go), len(ev[0]), f"{ev[2]:.1f}"))
                if not go:
                    continue
                for m in AROUND:
                    if m:
                        p = r.place(t + dt.timedelta(minutes=m), late=8)
                        if p is None or not side[0] <= mark(p[1]) < side[1] or any(abs((p[1] - s).total_seconds()) < 60 for s in seen):
                            continue
                        h, at, (b0, b1, b2) = p
                        d = get(h["name"], b0, b2)
                    else:
                        d = d0 + get(h["name"], cut, b2)
                    seen.append(at)
                    x = decode(h, d)[:20 * SR]
                    if len(x) < 15 * SR:
                        continue
                    q, n, noise = pace(x)
                    pieces.append((dep, day, f"{mark(at):.3f}", at.isoformat(timespec="seconds"), m, n, f"{noise:.1f}",
                                   *((f"{q[0]:.4f}", q[1], f"{q[2]:.3f}", f"{q[3]:.1f}") if q else ("",) * 4), h["name"].split("/")[-1],
                                   f"{(at - h['blocks'][0][1]).total_seconds():.1f}"))
            except Exception as e:              # noqa: BLE001  a file that cannot be read is told and skipped
                print("skipped", dep, day, lo, repr(e)[:100], flush=True)
        with write:
            for name, rows in (("peeks", peeks), ("pieces", pieces), ("days", [(dep, day, len(peeks), sum(p[7] != "" for p in pieces), mine.n)])):
                outs[name][1].writerows(rows)
                outs[name][0].flush()

    t0 = time.time()
    with ThreadPoolExecutor(16) as ex:
        for k, _ in enumerate(ex.map(one, days)):
            if k % 200 == 0:
                print(k, "of", len(days), f"{used[0] / 1e9:.2f} GB, {time.time() - t0:.0f} s", flush=True)
    print("read", f"{used[0] / 1e9:.2f} GB")


if __name__ == "__main__":
    {"list": index, "take": take}[sys.argv[1]](*sys.argv[2:])
