"""Hunting buzzes that end in silence: Dominica (S744C), Norway (S243C with S101B), Azores (S744A). Each yields (whale, click times). NumPy."""
import csv
import io
import struct
import zipfile
import zlib
from collections import defaultdict

import numpy as np

SPLIT, SHORTEST, SILENCE = .2785, 60, 1.0
KINDS = {1: "i1", 2: "u1", 3: "i2", 4: "u2", 5: "i4", 6: "u4", 7: "f4", 9: "f8", 12: "i8", 13: "u8"}


def dominica(folder):
    ev = {r["event_id"]: r for r in csv.DictReader(open(folder / "buzz_events.csv"))}
    clicks = defaultdict(list)
    for r in csv.DictReader(open(folder / "buzz_clicks.csv")):
        clicks[r["event_id"]].append(float(r["click_time_from_buzz_start_s"]))
    for e, t in clicks.items():
        p = ev[e]["post_buzz_pause_s"]
        if p and float(p) >= SILENCE and len(t) >= SHORTEST:
            yield ev[e]["individual_id"], np.sort(np.array(t))


def element(b, o):
    """One element of a MATLAB 5 file: kind, bytes, next offset."""
    kind, n = struct.unpack_from("<II", b, o)
    if kind >> 16:
        return kind & 0xffff, b[o + 4:o + 4 + (kind >> 16)], o + 8
    return kind, b[o + 8:o + 8 + n], o + 8 + n + (-n % 8 if kind != 15 else 0)


def matrix(b):
    _, flags, o = element(b, 0)
    _, dims, o = element(b, o)
    _, name, o = element(b, o)
    dims, name = np.frombuffer(dims, "<i4"), name.decode("latin1")
    if flags[0] == 2:  # struct array
        _, width, o = element(b, o)
        _, names, o = element(b, o)
        w = struct.unpack("<i", width[:4])[0]
        names = [names[i:i + w].split(b"\0")[0].decode() for i in range(0, len(names), w)]
        out = [{} for _ in range(int(np.prod(dims)))]
        for rec in out:
            for f in names:
                _, d, o = element(b, o)
                rec[f] = matrix(d)[1] if len(d) else None
        return name, out
    if flags[0] >= 6:
        kind, d, o = element(b, o)
        return name, np.frombuffer(d, "<" + KINDS[kind]).reshape(dims, order="F")
    return name, None  # text and cells are not needed


def load(raw):
    o, out = 128, {}
    while o < len(raw):
        kind, d, o = element(raw, o)
        if kind == 15:
            kind, d, _ = element(zlib.decompress(d), 0)
        if kind == 14:
            name, value = matrix(d)
            out[name] = value
    return out


def series(t):
    """Runs of clicks less than SPLIT apart, as first and last index."""
    cut = np.flatnonzero(np.diff(t) >= SPLIT)
    return zip(np.r_[0, cut + 1], np.r_[cut, len(t) - 1])


def norway(sheet1, sheets):
    marks = defaultdict(list)
    for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(sheet1).open("IsojunnoMiller_2018_btab.csv"))):
        if r["ind"] not in ("NA", "") and r["pausedurl"] not in ("NA", ""):
            s = float(r["sfromtot"])
            marks[r["ind"]].append((s, s + float(r["duration"]), float(r["pausedurl"])))
    for sheet in sheets:
        z = zipfile.ZipFile(sheet)
        for n in sorted(z.namelist()):
            tag, t = n[8:-4], np.unique(load(z.read(n))["sfromtot"].ravel())
            for a, b in series(t):
                if b - a + 1 < SHORTEST:
                    continue
                last, middle = t[b], (t[a] + t[b]) / 2
                own = [m for m in marks[tag] if m[0] - .05 <= middle <= m[1] + .05]
                if len(own) != 1 or abs(own[0][1] - last) > .3:
                    continue
                if b + 1 < len(t) and t[b + 1] - last < SILENCE or own[0][1] + own[0][2] - last < SILENCE:
                    continue
                yield tag, t[a:b + 1]


def azores(path):
    for dive in load(open(path, "rb").read())["whale"]:
        t = np.unique(dive["CLclean"].ravel())
        for a, b in series(t):
            if b - a + 1 >= SHORTEST and b + 1 < len(t) and t[b + 1] - t[b] >= SILENCE:
                yield "sw17_196a", t[a:b + 1]
