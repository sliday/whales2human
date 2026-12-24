"""Does a whale going down switch on its sonar later when another whale has just called?

sonar_wait.py DATA --plan   counts and power, with calls dealt out at random between the dives of a tag
sonar_wait.py DATA          the planned score
DATA holds S06/, retag.csv and clall.txt. Rules: plan.md
"""
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np

SURFACE, DEEP = 10.0, 200.0
L = 60                      # the forecast is made this many seconds after the whale passes 10 m
CAP = 600                   # a later start counts as this
RUN = 5, 10.0               # sonar is on at the first of 5 clicks within 10 s
END = {"sw078c": 16346}     # the tag came off
DRAWS = 9999


def load(root):
    from scipy.io import loadmat
    root, depth, codas, clicks = Path(root), {}, {}, {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        known, name = line.split()
        with open(root / name, "rb") as h:
            assert hashlib.file_digest(h, "sha256").hexdigest() == known, name
        if name.startswith("S06/"):
            m = loadmat(root / name, variable_names=["p", "fs"])
            fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
            tag = "sw" + name[9:13]
            depth[tag] = np.nan_to_num(p[np.round(np.arange(int((len(p) - 1) / fs)) * fs).astype(int)])[:END.get(tag)]
    with open(root / "retag.csv", newline="", encoding="utf-8-sig") as h:
        for r in csv.DictReader(h):
            codas.setdefault(r["Tag"], []).append((float(r["TsTo"]), float(r["Focal"] or -1)))
    with open(root / "clall.txt") as h:
        next(h)
        for line in h:
            if line.find('"sw1', 8) > 0:
                _, s, tag, z = line.split()
                tag = "sw" + tag[6:10]
                if tag in depth and z != "NA":
                    clicks.setdefault(tag, []).append((float(s), float(z)))
    return {t: (z, np.array(sorted(codas.get(t, []))).reshape(-1, 2), np.array(sorted(clicks.get(t, []))).reshape(-1, 2)) for t, z in depth.items()}


def dives(D, wait=L, log=None):
    """one row a dive: tag, start of sonar after 10 m in s, another whale called, the wearer called, depth at the forecast"""
    out = []
    for tag, (z, c, k) in sorted(D.items()):
        if not len(k) or not len(c):
            log and print(f"   {tag}: left out, no clicks or no codas listed")
            continue
        off = np.median(np.abs(np.interp(k[:, 0], np.arange(len(z)), z) - k[:, 1]))
        if off > 2:
            log and print(f"   {tag}: left out, clicks and depth disagree by {off:.1f} m")
            continue
        s = k[:, 0].copy()
        if tag == "sw091a":
            s[s > 6432] -= 11.23                       # T-429: the click list counts seconds that depth and codas skip
        on = s[:-RUN[0] + 1][s[RUN[0] - 1:] - s[:-RUN[0] + 1] <= RUN[1]]
        e = np.flatnonzero(np.diff(np.r_[0, (z >= SURFACE).astype(int), 0]))
        used = early = 0
        for a, b in zip(e[::2], e[1::2]):
            if a == 0 or b >= len(z) or z[a:b].max() < DEEP:
                continue
            first = on[(on >= a) & (on < b)]
            if len(first) and first[0] - a <= wait:
                early += 1
                continue
            called = [bool(((c[:, 1] == who) & (c[:, 0] >= a) & (c[:, 0] < a + wait)).any()) for who in (0, 1)]
            out.append((tag, min(first[0] - a, CAP) if len(first) else CAP, *called, z[a + wait]))
            used += 1
        log and print(f"   {tag}: {used} dives, {early} with sonar on before the forecast")
    return out


class Test:
    """mean delay after a call, against dives of the same tag; chance deals the calls out again inside each stratum"""

    def __init__(self, rows, cue, strata, adjust=True):
        self.y, self.x = np.array([r[1] for r in rows], float), np.array([r[cue] for r in rows], float)
        key = [tuple(r[i] for i in strata) for r in rows]
        self.g = [np.array([i for i, k in enumerate(key) if k == g]) for g in sorted(set(key))]
        self.g = [i for i in self.g if 0 < self.x[i].sum() < len(i)]
        self.z = np.array([r[4] for r in rows]) if adjust else None

    def center(self, v):
        out = np.zeros_like(v)
        for i in self.g:
            out[..., i] = v[..., i] - v[..., i].mean(-1, keepdims=True)
        return out

    def delay(self, y, X):
        """seconds of delay by least squares, one level a stratum, depth at the forecast as a covariate"""
        y, X = self.center(y), self.center(X)
        if self.z is not None:
            z = self.center(self.z)
            y, X = y - z * (y @ z) / (z @ z), X - (X @ z)[..., None] * z / (z @ z)
        return X @ y / np.maximum((X * X).sum(-1), 1e-12)

    def deal(self, rng, n):
        X = np.zeros((n, len(self.x)))
        for i in self.g:
            X[:, i] = rng.permuted(np.tile(self.x[i], (n, 1)), axis=1)
        return X

    def run(self, rng, n=DRAWS):
        real, null = self.delay(self.y, self.x), self.delay(self.y, self.deal(rng, n))
        return real, null, (1 + (null >= real - 1e-9).sum()) / (n + 1)

    def bounds(self, rng, n=1999):
        """delays that the same test does not reject at 5% on either side"""
        X = self.deal(rng, n)
        keep = [d for d in range(-200, 201, 2) if self.kept(self.y - d * self.x, X)]
        return min(keep), max(keep)

    def kept(self, y, X):
        real, null = self.delay(y, self.x), self.delay(y, X)
        return min((null >= real - 1e-9).sum(), (null <= real + 1e-9).sum()) + 1 > .05 * (len(X) + 1)

    def power(self, rng, add, worlds=400):
        hit = 0
        for x in self.deal(rng, worlds):
            y = self.y + add * x
            hit += (1 + (self.delay(y, self.deal(rng, 199)) >= self.delay(y, x) - 1e-9).sum()) / 200 <= .05
        return hit / worlds

    def size(self):
        i = np.concatenate(self.g) if self.g else np.array([], int)
        return f"{len(i)} dives in {len(self.g)} strata, {int(self.x[i].sum())} after a call"


FIRST = "1. another whale called in the first 60 s", 2, (0,)
SECOND = "2. the same, against dives in which the wearer itself called as often", 2, (0, 3)


def main():
    rng, rows = np.random.default_rng(4), None
    D = load(sys.argv[1])
    if "--plan" in sys.argv:
        for wait in (60, 90, 120):
            rows = dives(D, wait, log=wait == L)
            t = [Test(rows, cue, strata) for _, cue, strata in (FIRST, SECOND)]
            print(f"forecast at {wait} s: {len(rows)} dives; another whale and the wearer called {sum(r[2] and r[3] for r in rows)}, only another {sum(r[2] and not r[3] for r in rows)}, only the wearer {sum(r[3] and not r[2] for r in rows)}")
            for name, q in zip("12", t):
                print(f"   test {name}: {q.size()};", "found if the delay is", ", ".join(f"{d} s {q.power(rng, d):.0%}" for d in (0, 20, 40, 60, 90)) if q.g else "none")
        return
    rows = dives(D)
    for name, cue, strata in (FIRST, SECOND):
        t = Test(rows, cue, strata)
        real, null, p = t.run(rng)
        print(f"{name}: {t.size()}\n   sonar starts {real:+.0f} s later, by chance {np.percentile(null, 2.5):+.0f} to {np.percentile(null, 97.5):+.0f}, one-sided p {p:.4f} -> {'later' if p <= .05 else 'not shown'}")
        print("   delays that fit, 5% cut on each side: {:+d} to {:+d} s".format(*t.bounds(rng)))


if __name__ == "__main__":
    main()
