"""Clock offsets used in partner_silence.py. Compares no outcome.

  partner_silence_clocks.py clall.txt Supplementary_data.Rdata Manuscript_mtab_etab.Rd
Part 1 votes for the offset at which two tags repeat the same five click gaps (within 2.1 ms).
Part 2 matches depths listed at clicks to minute tables and prints each tag's start in UTC seconds.
"""
import itertools
import sys
import warnings

import numpy as np
import rdata

from collections import defaultdict

warnings.filterwarnings("ignore")
GAPS = "sw03_253abc sw14_119ab sw15_061bc sw15_078cd sw15_090ab sw15_091ab sw18_140ab sw19_241ab sw21_215ab"
S160W = "sw19_241a sw19_241b sw19_259a sw19_259b"
S148M = "sw05_199a sw05_199b sw05_199c sw17_182a sw17_182b sw17_186a sw17_186b"
RUN = 5


def read(path):
    want = {g[:8] + s for g in GAPS.split() for s in g[8:]} | set((S160W + " " + S148M).split())
    out = defaultdict(list)
    with open(path) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag.strip('"') in want:
                out[tag.strip('"')].append((float(t), np.nan if z == "NA" else abs(float(z))))
    return {k: np.array(v) for k, v in out.items()}


def votes(x, y):
    gx, gy, found = np.diff(x), np.diff(y), set()

    def keys(g, shift):
        q, h = np.floor((g + shift) / .006).astype(np.int64), np.zeros(len(g) - RUN + 1, np.uint64)
        for r in range(RUN):
            h = h * np.uint64(1000003) + q[r:r + len(h)].astype(np.uint64)
        return h
    for shift in (0, .002, .004):
        hx, hy = keys(gx, shift), keys(gy, shift)
        order = np.argsort(hy, kind="stable")
        left, right = np.searchsorted(hy[order], hx), np.searchsorted(hy[order], hx, "right")
        for i in np.nonzero((right > left) & (right - left < 20))[0]:
            found |= {(i, j) for j in order[left[i]:right[i]]}
    i, j = np.array(sorted(found)).T
    ok = np.array([gx[k:k + RUN].std() > .01 for k in i])
    for r in range(RUN):
        ok &= np.abs(gx[i + r] - gy[j + r]) < .0021
    off = np.sort(x[i[ok]] - y[j[ok]])
    n = np.searchsorted(off, off + .6, "right") - np.arange(len(off))
    best = n.argmax()
    c = np.median(off[best:best + n[best]])
    rest = off[np.abs(off - c) > 3]
    return c, n[best], (np.searchsorted(rest, rest + .6, "right") - np.arange(len(rest))).max() if len(rest) else 0


def origin(click, utc, depth):
    click = click[np.isfinite(click[:, 1])]
    t, z = click.T
    depth = np.abs(depth)
    ok = np.isfinite(utc) & np.isfinite(depth)
    utc, depth = utc[ok], depth[ok]

    def miss(o):
        i = np.clip(np.searchsorted(t, utc - o), 1, len(t) - 1)
        near = np.abs(t[i] - utc + o) < 3
        return np.median(np.abs(z[i] - depth)[near]) if near.sum() > 60 else 1e9
    grid = np.arange(utc.min() - 40000, utc.min() + 7200, 10.)
    e = np.array([miss(o) for o in grid])
    fine = np.arange(grid[e.argmin()] - 15, grid[e.argmin()] + 15, .5)
    f = [miss(o) for o in fine]
    return fine[int(np.argmin(f))], min(f), e[np.abs(grid - fine[int(np.argmin(f))]) > 120].min()


def main():
    clicks = read(sys.argv[1])
    for g in GAPS.split():
        for a, b in itertools.combinations(g[8:], 2):
            c, n, m = votes(np.unique(clicks[g[:8] + a][:, 0]), np.unique(clicks[g[:8] + b][:, 0]))
            print(f"{g[:8]} {a} {b} offset {c:.2f} s, {n} runs, next best {m}")
    a, b = (rdata.read_rda(p)["mtab"] for p in sys.argv[2:4])
    for names, m, tag, utc in ((S160W, a, "ind", "datetime"), (S148M, b, "Tag_ID", "Start_UTC")):
        for name in names.split():
            f = m[m[tag] == name].sort_values(utc)
            o, e, other = origin(clicks[name], f[utc].to_numpy(float), f.depth_first.to_numpy(float))
            print(f"{name} starts {o:.1f}, median depth miss {e:.2f} m, at other offsets {other:.1f} m or more")


if __name__ == "__main__":
    main()
