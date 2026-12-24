"""Which tags of S429C do its authors mark as exposed to sonar? Reads their R table as plain data and runs none of their code.

Usage: python3 -I sonar.py data_4_article_clickrates_deep_dive.rda clall.txt ListOfTagsUsed.txt      (pandas)
"""
import bz2
import collections
import gzip
import lzma
import re
import struct
import sys

import pandas as pd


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
            v = list(struct.unpack(f">{k}i", self.raw(4 * k)))
        elif kind == 14:
            v = list(struct.unpack(f">{k}d", self.raw(8 * k)))
        elif kind in (16, 19, 20):
            v = [self.item() for _ in range(k)]
        else:
            raise ValueError(f"kind {kind} at {self.i}")
        a = self.pairs(self.n()) if f & 512 else {}
        if "levels" in a:
            v = [a["levels"][x - 1] if x > 0 else None for x in v]
        return dict(zip(a["names"], v)) if kind == 19 and "names" in a else v


b = open(sys.argv[1], "rb").read()
b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else bz2.decompress(b) if b[:3] == b"BZh" else lzma.decompress(b)
r = R(b[7:])
r.i = 12
if b[:5] == b"RDX3\n":
    r.raw(r.n())
d = r.item()["ddata1"]
mark = collections.defaultdict(set)
for t, s in zip(d["tag"], d["sonar"]):
    mark[t].add(s)
clicks = pd.read_csv(sys.argv[2], sep=" ", usecols=["tag"]).tag.value_counts()
listed = set(pd.read_csv(sys.argv[3], sep=None, engine="python").tag)
print("marks in the authors' table: " + ", ".join(f"{k}: {v} tags" for k, v in collections.Counter("/".join(sorted(map(str, s))) for s in mark.values()).items()))
for word, tags in (("in the list", [t for t in sorted(clicks.index) if t in listed]), ("not in the list", [t for t in sorted(clicks.index) if t not in listed])):
    c = collections.defaultdict(list)
    for t in tags:
        c["/".join(sorted(map(str, mark[t]))) if t in mark else "not in the table"].append(t)
    for k, v in c.items():
        print(f"{word}, marked {k}: {len(v)} tags" + (": " + ", ".join(v) if word != "in the list" else ""))
