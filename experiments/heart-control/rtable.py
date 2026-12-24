"""Reads a data frame from an R file (.rda, bzip2) as plain data. No R code is run."""
import bz2
import struct

import numpy as np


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
