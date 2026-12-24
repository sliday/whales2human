"""Do neighbouring sperm whale clans copy each other's style? See neighbour-style-plan.md.

  python -I neighbour_style.py figure_4.pdf pacific_coda_data.csv --points | --coverage | --control | --score
figure_4.pdf is figures/figure_4.pdf in the arXiv source of 2307.05304v4 (Leitao et al.).
"""
import csv
import itertools
import math
import re
import sys
import zlib
from collections import defaultdict

import numpy as np
from scipy import stats

SEED = 20261222
CLANS = ["FP", "RI", "PALI", "PO", "REG", "SH", "SI"]
# Leitao et al., Table S5: share of the row clan's repertoires within 1,000 km of one of the column clan's.
# The table prints .520 for REG and SH. Their figure plots 1.000, and so do the coordinates (--coverage).
OVERLAP = np.array([
    [1, .500, .385, .308, .885, .962, .308],
    [.368, 1, .263, .316, .316, .842, .316],
    [.800, .733, 1, .733, .733, .800, .800],
    [1, 1, 1, 1, 1, 1, 1],
    [1, .840, .820, .820, 1, 1, .820],
    [.580, .580, .400, .400, .520, 1, .420],
    [.938, .938, .938, .938, .938, 1, 1]])
COLOURS = {(205, 150, 205): "FP", (205, 173, 0): "RI", (255, 127, 0): "PALI", (67, 110, 238): "PO",
           (154, 205, 50): "REG", (178, 34, 34): "SH", (93, 71, 139): "SI"}
# Identity codas: the archive's rule at the level of the seven clans, completed with the counts of Table S1.
IDENTITY = {"FP": "611 614", "PALI": "102 411 412 711 73 94 95 48 82", "PO": "515 613 68 712 89 79",
            "REG": "51 512 62 71 74 81 92 96 108", "RI": "45 715", "SH": "313", "SI": "39 413 69"}
IDENTITY = {k: set(v.split()) for k, v in IDENTITY.items()}
OFF = ~np.eye(7, dtype=bool)


def points(path):
    """Read the authors' plotted points: {panel: 7 x 7 distances}, rows are the clan drawn first."""
    raw = open(path, "rb").read()
    start = re.search(rb"stream\r?\n", raw).end()
    text = zlib.decompressobj().decompress(raw[start:]).decode("latin-1")
    num = r"(-?[\d.]+)\s+"
    marks = re.split(r"RG /DeviceRGB\s+cs\s+", text)[1:]
    ticks = [(float(a), float(b), float(c)) for a, b, c in
             re.findall(num + num + r"m\s+-?[\d.]+ -?[\d.]+ l\s+B\s+q\s+1 0 -0 1 [^\n]*\s+BT\s+/F1 8.8 Tf\s+0 0 Td\s+\[ \(([\d.]+)\) \]", text)]
    across = sorted((x, v) for x, y, v in ticks if v in (.2, .6, 1.0))
    up = sorted((y, v) for x, y, v in ticks if v in (2, 6, 10))
    height = lambda y: np.interp(y, [up[0][0], up[-1][0]], [up[0][1], up[-1][1]]) if up[0][0] <= y <= up[-1][0] else \
        up[0][1] + (y - up[0][0]) * (up[-1][1] - up[0][1]) / (up[-1][0] - up[0][0])
    panels = [across[:3], across[3:]]
    out = [np.full((7, 7), np.nan), np.full((7, 7), np.nan)]
    worst = 0
    for m in marks:
        here = re.match(num + num + r"m\s+S\b", m)
        halves = []
        for c in re.findall(num + num + num + r"rg", m):
            name = COLOURS.get(tuple(round(255 * float(v)) for v in c))
            if name and (not halves or halves[-1] != name):
                halves.append(name)
        if not here or len(halves) < 2:
            continue
        x, y = float(here[1]), float(here[2])
        p = 0 if x < panels[1][0][0] - 5 else 1
        t = panels[p]
        shown = t[0][1] + (x - t[0][0]) * (t[2][1] - t[0][1]) / (t[2][0] - t[0][0])
        a, b = CLANS.index(halves[0]), CLANS.index(halves[1])
        worst = max(worst, min(abs(shown - OVERLAP[a, b]), 1))
        assert np.isnan(out[p][a, b])
        out[p][a, b] = height(y)
    return {"identity": out[0], "other": out[1]}, worst


def exact(x, y):
    """Pearson r over the 42 directed pairs, and r for all 5,040 ways to relabel the seven clans of y."""
    a = x[OFF] - x[OFF].mean()
    r = []
    for p in itertools.permutations(range(7)):
        b = y[np.ix_(p, p)][OFF]
        b = b - b.mean()
        r.append(a @ b / math.sqrt((a @ a) * (b @ b)))
    return r[0], np.array(r)


ORDER = np.array(list(itertools.permutations(range(7))))
PAIRS = np.argwhere(OFF)


def relabel(x, y):
    """Same as exact(), vectorised."""
    b = y[ORDER[:, PAIRS[:, 0]], ORDER[:, PAIRS[:, 1]]]
    a = x[OFF] - x[OFF].mean()
    b = b - b.mean(1, keepdims=True)
    return (b @ a) / np.sqrt((a @ a) * (b * b).sum(1))


def ranks(r):
    lower = np.mean(r <= r[0] + 1e-12)
    return lower, np.mean(np.abs(r) >= abs(r[0]) - 1e-12)


def ols(r, n=42):
    return 2 * stats.t.sf(np.abs(r) * np.sqrt((n - 2) / (1 - r * r)), n - 2)


def codas(path):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            if r["clan_name"] in CLANS and r["coda_type"].startswith(str(n)):  # drops untyped codas and one 8-click coda typed 59
                out.append((r["clan_name"], r["grpvar"], r["loc"], r["coda_type"], float(r["latitude"]), float(r["longitude"]),
                            1000 * np.array([float(r[f"ICI{i}"]) for i in range(1, n)])))
    return out


def km(a, b):
    p, q = np.radians(a), np.radians(b)
    h = np.sin((p[0] - q[0]) / 2) ** 2 + np.cos(p[0]) * np.cos(q[0]) * np.sin((p[1] - q[1]) / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(h)))


def repertoires(rows):
    """{repertoire: (clan, place, position)} and {(repertoire, type): mean intervals in ms}"""
    where, gaps = defaultdict(list), defaultdict(list)
    for clan, rep, loc, kind, lat, lon, ici in rows:
        where[rep, clan, loc].append((lat, lon))
        gaps[rep, kind].append(ici)
    info = {rep: (clan, loc, np.mean(v, 0)) for (rep, clan, loc), v in where.items()}
    return info, {k: np.mean(v, 0) for k, v in gaps.items()}


def contact(info):
    """near[clan][place]: is a repertoire of each other clan within 1,000 km? Also the same per repertoire."""
    each = {(rep, b): any(info[o][0] == b and km(pos, info[o][2]) <= 1000 for o in info)
            for rep, (a, _, pos) in info.items() for b in CLANS if a != b}
    near = {c: {} for c in CLANS}
    for a, place in {(v[0], v[1]) for v in info.values()}:
        mine = [r for r in info if info[r][:2] == (a, place)]
        near[a][place] = np.array([b != a and np.mean([each[r, b] for r in mine]) >= .5 for b in CLANS])
    return near, each


def places(info, mean):
    """{(clan, type): {place: mean intervals, repertoires weighted equally}}"""
    d = defaultdict(lambda: defaultdict(list))
    for r, k in sorted(mean):
        d[info[r][0], k][info[r][1]].append(mean[r, k])
    return {ck: {p: sum(v) / len(v) for p, v in x.items()} for ck, x in d.items()}


def shift(style, near, rng, draws):
    """How far do places of clan A near B lie from its distant places, towards B? 0 not at all, 1 all the way.

    Places weigh equally. The noise of the distant mean enters both factors, so its variance is subtracted.
    Draw 0 is real. The others deal the neighbourhoods out among the places of the clan.
    Returns {clan: (numerators, denominators, comparisons)}.
    """
    result = {}
    for a, clan in enumerate(CLANS):
        where = sorted(near[clan])
        profile = np.array([near[clan][p] for p in where], float)
        deal = np.array([np.arange(len(where))] + [rng.permutation(len(where)) for _ in range(draws)])
        top, bottom, n = np.zeros(draws + 1), np.zeros(draws + 1), 0
        for (c, k), x in sorted(style.items()):
            if c != clan or k in IDENTITY[clan]:
                continue
            others = [b for b in range(7) if b != a and k not in IDENTITY[CLANS[b]] and len(style.get((CLANS[b], k), ())) >= 2]
            rows = [i for i, p in enumerate(where) if p in x]
            if not others or len(rows) < 3:
                continue
            v = np.array([x[where[i]] for i in rows])
            ref = [np.array(list(style[CLANS[b], k].values())) for b in others]
            o = np.array([r.mean(0) for r in ref])
            o_noise = np.array([r.var(0, ddof=1).sum() / len(r) for r in ref])
            w = profile[deal][:, rows][:, :, others]                     # draw, place, other clan
            close, far = w.sum(1), (1 - w).sum(1)
            ok = (close >= 1) & (far >= 2)
            q, m = np.maximum(far, 2), np.maximum(close, 1)
            c_mean = np.einsum("dpb,pi->dbi", w, v) / m[..., None]
            f_mean = np.einsum("dpb,pi->dbi", 1 - w, v) / q[..., None]
            squares = np.einsum("dpb,p->db", 1 - w, (v * v).sum(1))
            noise = (squares - q * (f_mean ** 2).sum(2)) / (q - 1) / q
            d = v.shape[1]
            top += (ok * (((c_mean - f_mean) * (o - f_mean)).sum(2) - noise)).sum(1) / d
            bottom += (ok * (((o - f_mean) ** 2).sum(2) - noise - o_noise)).sum(1) / d
            n += int(ok[0].sum())
        if n:
            result[clan] = (top, bottom, n)
    return result


def summary(result, rng, draws=4000):
    """Pooled shift, its one-sided p and the middle 95% of the dealt-out worlds."""
    real = sum(v[0][0] for v in result.values()) / sum(v[1][0] for v in result.values())
    pick = {c: rng.integers(1, len(v[0]), draws) for c, v in result.items()}
    null = sum(v[0][pick[c]] for c, v in result.items()) / sum(v[1][pick[c]] for c, v in result.items())
    return real, (1 + np.sum(null >= real)) / (draws + 1), np.quantile(null, (.025, .975))


def main():
    figure, table = sys.argv[1:3]
    distance, worst = points(figure)
    if "--points" in sys.argv:
        for k, v in distance.items():
            print(k, "points read:", int((~np.isnan(v)).sum()), "range %.2f to %.2f" % (np.nanmin(v), np.nanmax(v)))
        print("largest difference between a plotted overlap and Table S5: %.4f" % worst)
    info, mean = repertoires(codas(table))
    near, each = contact(info)
    rng = np.random.default_rng(SEED)
    if "--coverage" in sys.argv:
        mine = np.array([[1 if a == b else np.mean([each[r, b] for r in info if info[r][0] == a]) for b in CLANS] for a in CLANS])
        print("repertoires", len(info), "largest difference from Table S5: %.3f" % np.abs(mine - OVERLAP).max())
        print(np.round(mine, 3))
        print("places near / all:", {c: {b: f"{int(sum(v[j] for v in near[c].values()))}/{len(near[c])}" for j, b in enumerate(CLANS) if b != c} for c in CLANS})
        print("comparisons per clan:", {c: v[2] for c, v in shift(places(info, mean), near, rng, 1).items()})
    if "--control" in sys.argv:
        for b in (0, -1, -2, -4):
            hit = np.zeros(3)
            for _ in range(300):
                place = rng.normal(size=(7, 3))
                d = np.linalg.norm(place[:, None] - place[None], axis=2)
                d = d / d[OFF].std() + rng.normal(size=(7, 1)) * .5 + rng.normal(size=(1, 7)) * .5 + rng.normal(size=(7, 7)) * .5
                r = relabel(OVERLAP, d + b * OVERLAP / OVERLAP[OFF].std() / 4)
                low, two = ranks(r)
                hit += (ols(r[0]) <= .05, low <= .05, two <= .05)
            print("planted %+d: published test %.0f%%, relabelling one-sided %.0f%%, two-sided %.0f%%" % ((b, *(100 * hit / 300))))
        style = places(info, mean)
        goal = {ck: np.mean(list(x.values()), 0) for ck, x in style.items()}
        for move, accent in ((0, 0), (0, 20), (.1, 20), (.25, 20), (.5, 20)):
            got, found = [], 0
            for _ in range(100):
                # Deal the places of a type out within each clan, add a private accent (ms) to every clan at
                # every place, then move each place towards the clans it lives near.
                world = {}
                for (c, k), x in style.items():
                    names, values = list(x), list(x.values())
                    world[c, k] = {}
                    for p, s in zip(names, rng.permutation(len(names))):
                        to = [goal[b, k] for j, b in enumerate(CLANS) if near[c][p][j] and (b, k) in goal]
                        v = values[s]
                        world[c, k][p] = v + (move * (np.mean(to, 0) - v) if to else 0) + rng.normal(size=len(v)) * accent
                real, p, _ = summary(shift(world, near, rng, 200), rng)
                got.append(real)
                found += p <= .05
            print("places near a clan moved %.0f%%, private accents %d ms: measured %+.0f%% (sd %.0f), found in %d of 100"
                  % (100 * move, accent, 100 * np.mean(got), 100 * np.std(got), found), flush=True)
    if "--score" in sys.argv:
        for k in ("other", "identity"):
            r = relabel(OVERLAP, distance[k])
            assert abs(exact(OVERLAP, distance[k])[0] - r[0]) < 1e-12
            low, two = ranks(r)
            print("%s codas: r %.3f, r2 %.3f, published test p %.3f | relabelling clans: one-sided p %.3f, two-sided p %.3f | published test gives p<=.05 in %.0f%% of relabellings"
                  % (k, r[0], r[0] ** 2, ols(r[0]), low, two, 100 * np.mean(ols(r[1:]) <= .05)))
            half, both = (distance[k] + distance[k].T) / 2, (OVERLAP + OVERLAP.T) / 2
            s = relabel(both, half)
            print("   21 averaged pairs: r %.3f, ordinary p %.3f, relabelling one-sided %.3f, two-sided %.3f" % (s[0], ols(s[0], 21), *ranks(s)))
            for i, c in enumerate(CLANS):
                keep = [j for j in range(7) if j != i]
                off = ~np.eye(6, dtype=bool)
                print("   without %-4s r %+.3f, published test p %.3f" % (c, *(lambda q: (q, ols(q, 30)))(np.corrcoef(OVERLAP[np.ix_(keep, keep)][off], distance[k][np.ix_(keep, keep)][off])[0, 1])))
        for title, part in (("all repertoires", mean), ("repertoires with 5+ codas of the type", None)):
            if part is None:
                count = defaultdict(int)
                for row in codas(table):
                    count[row[1], row[3]] += 1
                part = {rk: v for rk, v in mean.items() if count[rk] >= 5}
            result = shift(places(info, part), near, rng, 5000)
            real, p, (low, high) = summary(result, rng, 20000)
            print("direct test, %s: moved %+.1f%% of the way to the neighbour, one-sided p %.3f, dealt-out worlds %+.1f%% to %+.1f%%"
                  % (title, 100 * real, p, 100 * low, 100 * high))
            print("   " + ", ".join("%s %+.0f%% (%d)" % (c, 100 * v[0][0] / v[1][0], v[2]) for c, v in result.items()))


if __name__ == "__main__":
    main()
