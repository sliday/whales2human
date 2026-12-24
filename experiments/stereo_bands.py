"""Frequency sensitivity of M1 lag separation. See stereo-bands-plan.md.

Read only the pinned local release. Times in this script use 1/32-sample
ticks for clicks and doubled ticks for medians (7.68 units per microsecond).
"""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np


def helper(name, pin):
    path = Path(__file__).with_name(name)
    if (not __debug__ or path.is_symlink() or path.stat().st_size > 100_000
            or sha256(path.read_bytes()).hexdigest() != pin):
        raise ValueError(f"Check assertions and {name}")
    return SimpleNamespace(**runpy.run_path(str(path)))


audio = helper("stereo_band_input.py",
               "1a59999b0d04e1607e941ff4ef28db00778b362d15513341893346b861afbe1c")
clock = helper("stereo_band_rotation.py",
               "3999b6474c050fe711ca9bdce900489850a5f9eb4bebe164574da2aa6a8aa6ae")
proof = helper("stereo_band_certificate.py",
               "00a54e9e1bc1b00f9ae5162d5fd53fec22a778e1e9f6ade831b98c82c9c48579")
quality = helper("stereo_quality.py",
                 "f18c9586735f06b81774b30c84819665e50aaa1995b5f47808d41639bf663427")
TABLE_PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TOL = 1e-11
LAGS = np.arange(-153, 154)
INDEX = np.arange(121)
BAND = np.searchsorted([5, 10, 15, 20, 30], INDEX / 2, side="right")
GROUP = np.equal.outer(np.arange(6), BAND)
# Positive frequencies except the original Nyquist occur twice in energy.
# M1 also doubles the old Nyquist in its interpolated correlation.
ENERGY = np.where((INDEX == 0) | (INDEX == 120), 1., 2.) / 240
BASIS = np.exp(2j*np.pi*np.outer(INDEX, LAGS)/7680)
BASIS *= np.where(INDEX == 0, 1., 2.)[:, None] / 240
BUDGETS = {"unity": 1., "1": 10**.1, "3": 2., "6": 4.}
SWITCHES = ((13, 14), (142, 143), (66, 67))


class Click(NamedTuple):
    raw: np.ndarray
    norm: float
    scores: np.ndarray
    energy: np.ndarray
    peak: int


def spectrum(raw):
    """Normalize scores and both energies by the original norm product."""
    energy = (abs(raw)**2 * ENERGY) @ GROUP.T
    norm = float(np.sqrt(energy.sum(axis=1).prod()))
    assert norm > 0
    cross = raw[0].conj() * raw[1]
    scores = ((GROUP * cross) @ BASIS).real / norm
    base = np.fft.irfft(cross, 7680)[LAGS] * 32 / norm
    assert np.max(abs(base - scores.sum(axis=0))) < TOL / 100
    return Click(raw, norm, scores, energy / norm, int(base.argmax()))


def click(window):
    f = spectrum(np.fft.rfft(window.T * np.hanning(120), 240))
    delay, ncc = audio.m1(window)
    assert delay == LAGS[f.peak] and abs(f.scores[:, f.peak].sum() - ncc) < TOL/100
    return f


def bounds(f, lower, upper):
    """Keep a lag if it can beat each competitor, possibly with different gains."""
    low = np.broadcast_to(lower, (6,))[:, None, None]
    high = np.broadcast_to(upper, (6,))[:, None, None]

    def survivors(rows, rivals):
        d = f.scores[:, rows, None] - f.scores[:, None, rivals]
        best = np.where(d < 0, low, high) * d
        return rows[np.all(best.sum(axis=0) >= -TOL, axis=1)]

    all_rows = np.arange(len(LAGS))
    live = survivors(all_rows, [f.peak])
    live = survivors(live, all_rows)
    assert len(live)
    box = (-153, 153) if live[0] == 0 or live[-1] == 306 else tuple(LAGS[live[[0, -1]]])
    return box, live


def weights(g):
    return np.array(list(product([1.] if g == 1 else [1/g, 1., g], repeat=6)))


class Scan(NamedTuple):
    box: tuple
    lags: np.ndarray
    good: np.ndarray


def scan(f, gains, limit):
    box, allowed = bounds(f, 1/limit, limit)
    curves = gains @ f.scores
    winners = curves.argmax(axis=1)
    assert np.isin(winners, allowed).all()
    top = curves[np.arange(len(gains)), winners]
    second = np.partition(curves, -2, axis=1)[:, -2]
    ncc = top / np.sqrt((gains @ f.energy.T).prod(axis=1))
    delays = LAGS[winners]
    valid = (top-second > TOL) & (abs(delays) < 153) & (ncc >= .7)
    return Scan(box, delays, valid)


def replay(f, gain):
    """Verify a witness by a second inverse transform and time-domain norms."""
    z = f.raw * np.sqrt(gain[BAND])
    y = np.fft.irfft(z, 240)
    curve = np.fft.irfft(z[0].conj()*z[1], 7680)[LAGS] * 32
    j = curve.argmax()
    ncc = float(curve[j] / np.linalg.norm(y, axis=1).prod())
    unique = curve[j] - np.partition(curve, -2)[-2] > TOL * f.norm
    return int(LAGS[j]), ncc, bool(unique and abs(LAGS[j]) < 153 and ncc >= .7)


def synthetic():
    pair = np.zeros((120, 2))
    pair[46, 0] = pair[48, 1] = 1
    pulse = click(pair)
    # Opposite time shifts confined to two disjoint bands.
    left = ((BAND == 1) | (BAND == 2)).astype(float)
    delay = np.where(BAND == 1, -2, 1.5)
    mixed = spectrum(np.array([left, left * np.exp(-2j*np.pi*INDEX*delay/240)]))
    left = np.r_[np.ones(120), 0.]
    right = left * np.exp(-2j*np.pi*INDEX*(21.5 + 1e-11)/7680)
    tie = spectrum(np.array([left, right]))
    for g in BUDGETS.values():
        gains = weights(g)
        u = scan(pulse, gains, g)
        assert np.all(u.lags == 64) and u.good.all()
        v = scan(tie, gains, g)
        assert v.box[0] <= 21 < 22 <= v.box[1] and not v.good.any()
        w = scan(mixed, gains, g)
        for i in np.flatnonzero(w.good):
            d, _, ok = replay(mixed, gains[i])
            assert ok and d == w.lags[i]
        if g == 2:
            assert np.ptp(w.lags[w.good]) >= 16
    pair[48, 1], pair[51, 1] = 0, 1
    assert bounds(click(pair), 1, 1)[0] == (-153, 153)
    clock.synthetic()
    print("Delay, competition, near tie, boundary, sweep and interval checks passed")


def twice(marks):
    return np.rint(2*np.median(marks, axis=0)).astype(int)


def summary(screen, budget, line, scans):
    """Interval endpoints in doubled ticks. Missing requires an explicit blank."""
    data = dict(screen=screen, budget=budget, line=line, accepted=len(scans))
    boxes = np.array([s.box for _, s in sorted(scans.items())])
    opened = 1 in scans and len(boxes) >= 4
    for name, result in (
        ("", twice(boxes) if len(boxes) >= 3 else None),
        ("first_", 2*boxes[0] if opened else None),
        ("rest_", twice(boxes[1:]) if opened else None),
    ):
        data[name+"lo"], data[name+"hi"] = map(int, result) if result is not None else (None, None)
    return data


def roster(table):
    text = table.read_bytes()
    assert sha256(text).hexdigest() == TABLE_PIN
    _, events, second = clock.roster(text.decode())
    hits = {}
    for effect in (737, 548):
        pairs = clock.pairs(events, effect == 737, second)
        hits[effect] = [(cue, target) for target, cue in pairs]
        assert len(pairs) == len(set(t for t, _ in pairs)) == (37 if effect == 737 else 18)
    return hits


def baseline(tracks, hits, screen):
    medians = {i: int(twice([LAGS[f.peak] for f in line.values()]))
               for i, line in tracks.items() if len(line) >= 3}
    print(screen, "ms measured", len(medians))
    assert len(medians) == (214 if screen == 3 else 210)
    separated = {}
    for effect, pairs in hits.items():
        labels = Counter()
        separated[effect] = []
        for i, j in pairs:
            if i not in medians or j not in medians:
                labels["missing"] += 1
                continue
            d = abs(medians[i] - medians[j])
            if d >= 31:
                separated[effect].append((i, j))
            labels["separated" if d >= 31 else "near" if d <= 15 else "between"] += 1
        counts = [labels[k] for k in ("separated", "near", "between", "missing")]
        print(screen, effect, "separated, near, intermediate, missing", counts)
        if screen == 3:
            assert counts == ([31, 3, 2, 1] if effect == 737 else [14, 2, 2, 0])
    return separated


def choice(line):
    lag = twice([s.lags for s in line.values()])
    good = np.logical_and.reduce([s.good for s in line.values()])
    return lag, good


def witness(pair, tracks, results, gains):
    """Exhaust all coda-level choices and verify each reported minimum."""
    i, j = pair
    x, valid = choice(results[i])
    y, other = choice(results[j])
    diffs = np.where(valid[:, None] & other[None, :], abs(x[:, None] - y), 10000)
    out = {}
    a, b = np.unravel_index(diffs.argmin(), diffs.shape)
    c = diffs.diagonal().argmin()
    for kind, u, v in (("separate", a, b), ("shared", c, c)):
        if diffs[u, v] > 30:
            continue
        quality = []
        for line, k in ((i, u), (j, v)):
            for rank, f in tracks[line].items():
                delay, ncc, ok = replay(f, gains[k])
                assert ok and delay == results[line][rank].lags[k]
                quality.append(ncc)
        out[kind] = (int(u), int(v), int(diffs[u, v]), round(min(quality), 8))
    return out, diffs.diagonal() <= 30


def assess(screen, budget, tracks, results, hits, separated, gains, rows):
    records = [summary(screen, budget, i, r) for i, r in results.items()]
    lags = clock.summaries(records)[screen, budget]
    switches = []
    for effect, events in hits.items():
        counts = Counter()
        for pair in events:
            i, j = pair
            _, full, opening, available, _ = clock.flags(lags[i], lags[j])
            counts["full"] += int(full)
            counts["opening"] += int(opening)
            counts["missing opening"] += int(not available)
            if screen == 3 and budget == "3" and (rows[i]["end"] is None
                                                   or rows[j]["end"] is None):
                print("Incomplete pair, full, opening", pair, full, opening)
            if budget == "3" and pair in ((42, 43), (140, 141)):
                print(screen, "previous case", pair, lags[i], lags[j],
                      "first accepted", [(k, np.multiply(results[k][1].box, 2)) for k in pair if 1 in results[k]])
            if pair not in separated[effect]:
                assert not full
                continue
            examples, common = witness(pair, tracks, results, gains)
            if examples:
                assert not full
                counts.update(examples.keys())
                print("switch", screen, budget, pair, examples)
            if screen == 3 and budget == "3" and pair in SWITCHES:
                switches.append((pair, common))
        print("totals", screen, budget, effect, dict(counts))
    if switches:
        assert set(pair for pair, _ in switches) == set(SWITCHES)
        indicators = np.array([dict(switches)[p] for p in SWITCHES], int)
        print("common grid switch patterns", Counter(map(tuple, indicators.T.tolist())))
    return records


def shared(tracks, hits, rejected):
    """Retrospective comparisons. Keep measured masks fixed when scoring."""
    event_lines = {i for pairs in hits.values() for p in pairs for i in p}
    pools = {effect: {i for p in pairs for i in p} for effect, pairs in hits.items()}
    assert len(event_lines) == 110 and 106 not in event_lines and 191 in pools[737]
    assert all(len(tracks[i]) == n for i, n in zip((13, 14, 142, 143, 66, 67), (4, 5, 3, 5, 5, 3)))
    for values in ([.5, 1.5, .8, 1.9, 1.9, .5], [.5, 1, 1, .5, 2, 1],
                   [.5, .5, 2, 2, 2, 2],
                   [.5, 1.5806126311, .8391308656, 1.7377406930, 2, .5]):
        gain = np.array(values)
        passed = {}
        medians = {}
        for i, line in tracks.items():
            results = []
            for rank, f in line.items():
                tick, ncc, good = replay(f, gain)
                results.append(tick)
                passed[i, rank] = ncc, good
            if len(results) >= 3:
                medians[i] = int(twice(results))
        lost = [key for key, (_, ok) in passed.items() if not ok]
        prior = {key: replay(f, gain) for key, f in rejected.items()}
        new = [key for key, (_, _, good) in prior.items() if good]
        print("Original quality rejects", len(prior), "highest", max(r[1] for r in prior.values()))
        print("Two lowest accepted correlations", sorted((q, k) for k, (q, _) in passed.items())[:2])
        for effect, pool in pools.items():
            qs = [q for (i, _), (q, _) in passed.items() if i in pool]
            print("  pool", effect, len(qs), "min", min(qs))
        if values[1] == 1.5806126311:
            assert lost == [(106, 1)] and passed[106, 1][0] >= .691636
            assert not replay(tracks[106][1], gain)[2]
            # Confirm uniqueness and interior location even below the usual floor.
            f = tracks[106][1]
            scores = gain @ f.scores
            assert abs(LAGS[scores.argmax()]) < 153
            assert scores.max() - np.partition(scores, -2)[-2] > TOL
            assert [medians[i] for i in (13, 14, 142, 143)] == [-84, -114, -18, 12]
        print("common vector", values, "quality losses", lost, "admissions", new,
              "losses on event rows", [key for key in lost if key[0] in event_lines])
        for pair in SWITCHES:
            print("  pair", pair, "medians", [medians[i] for i in pair],
                  "worst", min(q for (i, _), (q, _) in passed.items() if i in pair))
        for effect, pairs in hits.items():
            count = sum(abs(medians[i] - medians[j]) >= 31 for i, j in pairs
                        if i in medians and j in medians)
            print("  fixed mask", effect, count)


def divide(tracks):
    """For every common vector, one of these two pairs must stay separated."""
    for lo, hi, pair in ((.5, 2/3, (142, 143)), (2/3, 2., (66, 67))):
        lower, upper = np.full(6, .5), np.full(6, 2.)
        lower[1], upper[1] = lo, hi
        a, b = [twice([bounds(f, lower, upper)[0] for f in tracks[i].values()])
                for i in pair]
        gap = max(a[0]-b[1], b[0]-a[1])
        print("5 to 10 kHz split", lo, hi, pair, a, b, "gap", gap)
        assert gap >= 31


def main(root):
    synthetic()
    rows, clips = audio.load(root)
    table = root / audio.TABLE
    if not table.exists():
        table = root / "S19A" / "retagged.csv"
    hits = roster(table)
    rejected = {}
    accepted, reasons = audio.measure(rows, clips, rejected=rejected)
    lookup = {(i, j): click(w) for i, line in accepted[3].items() for j, w in line.items()}
    for i, line in accepted[10].items():
        assert all(np.array_equal(w, accepted[3][i][j]) for j, w in line.items())
    tracks, separated = {}, {}
    for screen, marked in accepted.items():
        print("screen", screen, dict(reasons[screen]))
        tracks[screen] = {i: {j: lookup[i, j] for j in line} for i, line in marked.items()}
        separated[screen] = baseline(tracks[screen], hits, screen)
    records = []
    for label, limit in BUDGETS.items():
        grid = weights(limit)
        scans = {key: scan(f, grid, limit) for key, f in lookup.items()}
        print(label, "wide boxes", sum(s.box == (-153, 153) for s in scans.values()))
        for screen, lines in tracks.items():
            results = {i: {j: scans[i, j] for j in r} for i, r in lines.items()}
            records.extend(assess(screen, label, lines, results, hits, separated[screen], grid, rows))
    shared(tracks[3], hits, {key: click(w) for key, w in rejected.items()})
    divide(tracks[3])
    inputs = {i: {j: (f.scores, f.energy) for j, f in line.items()} for i, line in tracks[3].items()}
    print("Quality checks, boxes", proof.common_exclusion(inputs))
    quality.upper_bound(inputs)
    clock.report(table, TABLE_PIN, records)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
