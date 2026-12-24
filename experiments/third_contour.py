"""Three incoming openings. Acoustic support only, no sensor-file access."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, product
from math import log
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np


EARLY = "106a 114b 119a 061b 078a 085a 090a".split()
LATE = "091a 097a 100b 103a 115b 134a".split()
TAGS = EARLY + LATE
# Scheduled-copy duration floor in tenths, including release flags.
TICKS = dict(zip(TAGS, (306250, 233600, 334400, 268000, 355700, 342300, 397958,
                        403041, 265737, 382230, 446952, 94948, 261749), strict=True))
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CUT = D(".8")
RC = 1e-9


class Call(NamedTuple):
    tag: str
    rec: str
    role: int
    line: int
    onset: D
    g1: D
    g2: D


class Row(NamedTuple):
    tag: str
    rec: str
    lines: tuple
    issue: D
    u: tuple
    v: tuple


def csv_rows(path, pin):
    if (not __debug__ or path.is_symlink() or not path.is_file()
            or path.stat().st_size > 32_000_000):
        raise ValueError("Check input and interpreter options")
    blob = path.read_bytes()
    if sha256(blob).hexdigest() != pin:
        raise ValueError("Check table revision")
    return DictReader(blob.decode().splitlines())


def read(root):
    """Retain all starts on named tags. The first two ICI slots are sufficient."""
    excerpts, wearers = defaultdict(set), defaultdict(set)
    for r in csv_rows(root/"S01/sperm-whale-dialogues.csv", S01):
        excerpts[r["REC"][2:6], D(r["TsTo"])].add(r["REC"])
    calls = []
    restored = Counter()
    for line, r in enumerate(csv_rows(root/"S19A/retagged.csv", S19A), 2):
        tag = r["Tag"][2:]
        if r["Focal"] == "1.0" and r["IDN"] != "9999":
            wearers[tag[:3]].add(r["IDN"])
        if tag not in TAGS:
            continue
        t, rec, number = D(r["TsTo"]), r["REC"], int(r["Whale"])
        assert (r["Focal"], number == 1) in (("1.0", True), ("0.0", False))
        if rec == "sw061b00":
            rec, = excerpts[tag, t]
            restored[rec] += 1
        calls.append(Call(tag, rec, number, line, t, D(r["ICI1"] or 0), D(r["ICI2"] or 0)))
    assert sorted(restored.values()) == [40, 74, 724]
    return calls, wearers


def roster(calls, *, spaced=True, strict=False):
    """Never bridge over an ineligible call. Only within-number ties matter."""
    groups = defaultdict(list)
    for c in calls:
        if c.role > 1:
            groups[c.tag, c.rec, c.role].append(c)
    counts, eligible = Counter(), []
    for (tag, rec, _), group in groups.items():
        group.sort(key=lambda c: (c.onset, c.line))
        counts["outside"] += len(group)
        multiplicity = Counter(c.onset for c in group)
        for a, b, c in zip(group, group[1:], group[2:]):
            triple = a, b, c
            counts["triple"] += 1
            if any(multiplicity[x.onset] != 1 for x in triple):
                continue
            counts["untied"] += 1
            if not (1 <= b.onset-a.onset <= 10 and 1 <= c.onset-b.onset <= 10):
                continue
            counts["spacing"] += 1
            if any(min(x.g1, x.g2) < D(".01") or x.g1+x.g2 > CUT or
                   (strict and x.g1+x.g2 == CUT) for x in triple):
                continue
            counts["prefix"] += 1
            t = c.onset + CUT
            if t < 14 or 10*(t+D("2.5")) >= TICKS[tag]:
                continue
            counts["clock"] += 1
            eligible.append(Row(tag, rec, tuple(x.line for x in triple), t,
                                tuple(log(x.g2/x.g1) for x in triple),
                                tuple(log(x.g1+x.g2) for x in triple)))
    rows, last = [], {}
    for r in sorted(eligible, key=lambda x: (TAGS.index(x.tag), x.issue, x.lines[2])):
        if spaced and r.tag in last and r.issue-last[r.tag] < 2:
            continue
        rows.append(r)
        last[r.tag] = r.issue
    counts["kept"] = len(rows)
    return rows, counts


def columns(u, v):
    x = [1.]
    for vals in (u, v):
        x.extend(vals)
        x.extend(t*t for t in vals)
        similarities = []
        for i, j in combinations(range(3), 2):
            d = vals[j]-vals[i]
            k = 2**(-abs(d)/log(1.25))
            x.extend((d, abs(d), k, k*k))
            similarities.append(k)
        if len(x) == 19:
            ab, ac, bc = similarities
    x.extend((bc*(1-ab)*(1-ac), ac*(1-ab)*(1-bc)))
    assert len(x) == 39
    return x, ab*(1-ac)*(1-bc)


def weights(tags):
    counts = Counter(tags)
    return np.array([1/(len(counts)*counts[t]) for t in tags])


def solve(x, y, w):
    root = np.sqrt(w)
    a = root[:, None]*x
    beta, _, rank, s = np.linalg.lstsq(a, root*y, rcond=RC)
    s1 = np.linalg.svd(np.column_stack((a, root*y)), compute_uv=False)
    ranks = tuple((int(sum(s > r*s[0])), int(sum(s1 > r*s1[0]))) for r in (1e-8, RC, 1e-10))
    assert rank == ranks[1][0]
    return beta, (ranks, float(s[0]), float(s[rank-1]))


def design(rows):
    """Accept (tag, rec, lines, issue, u, v) tuples or Row objects."""
    tags, rec, _, _, u, v = zip(*rows)
    x, y = zip(*(columns(s, t) for s, t in zip(u, v)))
    return np.array(tags), list(zip(tags, rec)), np.array(x), np.array(y)


def project(rows, rec_intercepts=False):
    tags, rec, x, y = design(rows)
    w = weights(tags)
    if rec_intercepts:
        codes = {g: j for j, g in enumerate(sorted(set(rec)))}
        dummy = np.eye(len(codes))[[codes[g] for g in rec]]
        x = np.column_stack((x, dummy[:, 1:]))
    beta, info = solve(x, y, w)
    return y-x@beta, info


def summarize(tags, y, z):
    w = weights(tags)
    variance = w@((y-w@y)**2)
    second = w@(z*z)
    shares, spread = {}, {}
    for t in dict.fromkeys(tags):
        v = z[tags == t]
        shares[t] = float(np.mean(v*v))
        spread[t] = float(np.std(v))
    denominator = sum(shares.values())
    top = max(shares, key=shares.get)
    peak = shares[top]/denominator if denominator else 1.
    eligible = sum(np.count_nonzero(tags == t) >= 10 and spread[t] >= .01 for t in spread)
    return (float(second/variance) if variance > 0 else 0., eligible, top, peak)


def folds(rows, wearers, verbose=True):
    tags, _, x, y = design(rows)
    z = np.empty_like(y)
    rms = {}
    for t in dict.fromkeys(tags):
        train = [j for j in EARLY if j != t and j in tags and
                 wearers.get(j[:3], set()).isdisjoint(wearers.get(t[:3], set()))]
        if not train:
            raise ValueError("No training support")
        idx = np.isin(tags, train)
        w = weights(tags[idx])
        beta, rank = solve(x[idx], y[idx], w)
        e = y[idx]-x[idx]@beta
        rms[t] = float(np.sqrt(w@(e*e)))
        z[tags == t] = y[tags == t]-x[tags == t]@beta
        if verbose:
            print("Training", t, *train, "rms", rms[t], "rank", rank)
    return z, rms


def audit(rows, wearers, *, detail=True):
    z, rms = folds(rows, wearers, detail)
    passed = min(rms.values()) >= .01
    print("Minimum fold RMS", min(rms.values()), "pass", passed)
    for label, panel in (("earlier", EARLY), ("later", LATE)):
        subset = [r for r in rows if r.tag in panel]
        if not subset:
            print(label, "no support")
            return False
        held = z[[r.tag in panel for r in rows]]
        tags, rec, _, y = design(subset)
        raw, rank = project(subset)
        adjusted, rank_rec = project(subset, True)
        fit = summarize(tags, y, raw)
        test = summarize(tags, y, held)
        within = summarize(tags, y, adjusted)
        ok = fit[0] >= .01 and test[1] >= 3 and test[3] <= .5
        print(label, len(subset), "rank pairs at 1e-8/9/10, max/min kept singular", rank)
        print(label, "REC rank", rank_rec)
        print("fraction, qualifying dates, largest date, share")
        print("panel", fit, "held", test, "REC", within, "pass", ok)
        print("date n, centered RMS held/panel/REC, mean squares held/panel/REC")
        for t in panel:
            mask = tags == t
            if np.any(mask):
                values = [v[mask] for v in (held, raw, adjusted)]
                print(t, sum(mask), *map(np.std, values), *(np.mean(v*v) for v in values))
            else:
                print(t, 0)
        if detail:
            for g in sorted(set(rec)):
                mask = [k == g for k in rec]
                values = [v[mask] for v in (held, raw, adjusted)]
                print("rec", *g, sum(mask), *map(np.std, values), *(np.mean(v*v) for v in values))
        passed &= ok
    print("Support", bool(passed))
    return bool(passed)


def synthetic():
    def launches(times, role=2, base=0):
        return [Call("106a", "m", role, base+i, D(t), D(".01"), D(".79"))
                for i, t in enumerate(times)]
    example = launches(["2.2", "3.2", "13.2"])
    assert roster(example)[0][0].issue == 14
    assert not roster(example, strict=True)[0]
    assert not roster(launches([2, 3, 13]))[0]
    assert not roster(launches([20, 21, "31.0000000001"]))[0]
    assert not roster(launches([20, 20, 21, 22]))[0]
    assert not roster(launches([30618, 30619, "30621.7"]))[0]
    assert roster(launches([30618, 30619, "30621.699999"]))[0]
    assert len(roster(launches([20, 21, 22, 23, 24]))[0]) == 2
    assert len(roster(launches([20, 21, 22, 23, 24]), spaced=False)[0]) == 3
    alternative = launches(["2.2", "3.2", "13.2"], 3, 100)
    assert roster(alternative+example)[0][0].lines == (0, 1, 2)
    assert len(roster(alternative+example, spaced=False)[0]) == 2
    bad = launches([20, 21, 22, 23])
    bad[1] = bad[1]._replace(g1=D(0))
    assert not roster(bad)[0]

    def array(levels):
        return [("106a", "m", (), D(14), tuple(a*log(1.25) for a in index), (0.,)*3)
                for index in product(range(levels), repeat=3)]
    two = array(2)
    assert max(abs(project(two)[0])) < 1e-12
    three = array(3)
    tags, _, x, y = design(three)
    assert np.isclose(y.var(), 67/2592)
    z, rank = project(three)
    assert rank[0][1][1] == rank[0][1][0]+1
    # Remove *every* pair function by centering along each remaining axis.
    cube = np.column_stack((x[:, -2:], y)).reshape(3, 3, 3, 3)
    for j in range(3):
        cube = cube-cube.mean(axis=j, keepdims=True)
    full = cube.reshape(27, 3)
    cov = full.T@full/27
    assert np.allclose(cov, (9*np.eye(3)-2)/10368)
    b = np.linalg.lstsq(full[:, :2], full[:, 2], rcond=RC)[0]
    assert abs(np.mean((full[:, 2]-full[:, :2]@b)**2)-1/1920) < 1e-15
    assert np.mean(z*z) >= 1/1920-1e-14
    groups = [Row(t, "r", (), D(14), r[4], r[5]) for t in TAGS for r in three]
    wearer = {"106": {"a"}, "091": {"a"}}
    held, scales = folds(groups, wearer, False)
    assert np.allclose(held, np.tile(z, len(TAGS))) and min(scales.values()) >= .01
    assert np.allclose(project(groups, True)[0], held)
    assert np.allclose(weights(np.array(["a", "a", "b"])), [.25, .25, .5])
    # Deliberately contaminate an excluded earlier date, other folds may change.
    changed = groups[:]
    changed[:27] = [Row(*r) for r in two]
    held2 = folds(changed, wearer, False)[0]
    assert np.allclose(held[-162:-135], held2[-162:-135])
    print("Synthetic boundaries, ties, prefixes, timing, binary collapse, full-pair variance, folds passed")
    print("Balanced 27 triples finite basis rank, spread, fraction", rank, np.std(z), np.mean(z*z)/y.var())


def main(root):
    calls, wearers = read(root)
    primary = None
    for label, kwargs in (("reserved", {}), ("all opportunities", {"spaced": False}),
                          ("strict 800 ms", {"strict": True})):
        rows, counts = roster(calls, **kwargs)
        print(label, counts)
        print("Row order digest", sha256(repr([r.lines for r in rows]).encode()).hexdigest())
        if rows == primary:
            print("Identical to primary roster")
            continue
        if not rows:
            print("No support")
            continue
        audit(rows, wearers, detail=primary is None)
        if label == "reserved":
            primary = rows


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    synthetic()
    if len(sys.argv) == 2:
        main(Path(sys.argv[1]))
