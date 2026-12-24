"""Recount T-2571 from T-49 line pairs on stdin. No input scores or role flags."""
import csv
import math
import re
import sys
from collections import defaultdict
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from statistics import fmean, median

from scipy.io import loadmat


T = 10_000_000
DATES = {"119": "2014-04-29", "078": "2015-03-19", "090": "2015-03-31"}
STOP = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def key(r):
    tag = r.get("Tag", r["REC"][:6])[2:]
    return (tag, *(round(Decimal(r[k]) * T)
                   for k in ("TsTo", "ICI1", "ICI2", "ICI3", "ICI4")))


def recount(data, pairs, checksums):
    check = {name: digest for digest, name in
             (line.split(maxsplit=1) for line in checksums.read_text().splitlines() if line)}
    check["Assayag/roles.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

    def verified(name):
        path = data / name
        assert sha256(path.read_bytes()).hexdigest() == check[name], name
        return path

    starts, roles = defaultdict(list), defaultdict(list)
    rows = {}
    for n, r in enumerate(records(verified("S01/sperm-whale-dialogues.csv")), 2):
        if r["REC"][2:5] in DATES:
            tag, start, *gaps = key(r)
            starts[tag].append(start)
            if int(r["nClicks"]) >= 5:
                rows[n] = (tag, start, gaps, int(r["Whale"]))
    for r in records(verified("Assayag/roles.csv")):
        if r["Tag"][2:5] in DATES and int(r["nClicks"]) >= 5:
            roles[key(r)].append(float(r["Focal"]))

    @lru_cache(None)
    def samples(tag):
        year = DATES[tag[:3]][2:4]
        path = verified(f"S06/sw{year}_{tag}prh10.mat")
        mat = loadmat(path, squeeze_me=True, variable_names=("fs", "pitch", "p"))
        assert mat["fs"] == 10
        z, pitch = mat["p"], mat["pitch"]
        z[0] = z[1]
        stop = (STOP[tag] - 30) * 10 if tag in STOP else len(z)
        return z[:stop], pitch[:stop]

    def view(n):
        tag, start, gaps, role = rows[n]
        assert role >= 1 and min(gaps) >= 150_000 and sum(gaps) <= 2 * T
        z, pitch = samples(tag)
        index = 20 + (start * 10) // T
        for trace in (z, pitch):
            assert 2011 <= index and index + 60 < len(trace)
            assert all(map(math.isfinite, trace[index - 2011:index + 61]))

        @lru_cache(None)
        def depth(lag):
            i = index - lag * 10
            return max(0., float(median(z[i - 9:i + 1])))

        def state(lag):
            end, i = start - lag * T, index - 10 * lag
            count = sum(end - 10 * T <= s < end for s in starts[tag])
            angle = math.degrees(median(pitch[i - 9:i + 1]))
            now, last, before = map(depth, [lag, lag + 5, lag + 10])
            return (now / 5, (now - last) / 1.5, (last - before) / 1.5,
                    angle / 10, count / 3)

        return depth, state

    report, full = defaultdict(list), defaultdict(list)
    for pair in pairs:
        a, b = sorted(pair, key=lambda n: rows[n][3])
        ta, _, ga, ra = rows[a]
        tb, _, gb, rb = rows[b]
        assert ta != tb and ta[:3] == tb[:3]
        directed = ra == 1 < rb and all(
            roles[(tag, start, *gaps)] == [float(role == 1)]
            for tag, start, gaps, role in (rows[a], rows[b]))
        assert all(abs(x - y) <= 10_000 for x, y in zip(ga, gb))
        fast = sum(ga) < T // 2
        assert fast == (sum(gb) < T // 2)
        za, sa = view(a)
        zb, sb = view(b)

        def gap(lag):
            return abs(za(lag) - zb(lag))

        def features(lag):
            return sa(lag) + sb(lag) + (gap(lag) / 2,)

        target = features(0)

        def distance(lag):
            return math.fsum(abs(x - y) for x, y in zip(features(lag), target))

        nearest = sorted(range(10, 181, 5), key=distance)[:5]
        h = min(gap(0), median(gap(j) - gap(j - 5) for j in nearest))
        # Work in absolute future gap, reversing the direction of the cue.
        base = gap(0) - h
        cue = max(0., base - .5) if fast else base

        def gain(x, y):
            # Equal to the reduction in absolute error, clipped outside
            # the two predicted gaps.
            saving = (base + cue) - 2 * max(cue, min(base, abs(x - y)))
            delta = base - cue
            check = 2 * min(delta, max(0., gap(0) - abs(x-y) - h)) - delta
            assert abs(saving - check) < 1e-11
            return saving

        x, y = za(-5), zb(-5)
        ax, by = max(0., 2 * za(0) - za(5)), max(0., 2 * zb(0) - zb(5))
        lo, hi = sorted([zb(0), by])
        envelope = [gain(x, lo), gain(x, hi)]
        if lo < x < hi:
            envelope.append(gain(x, x))
        scores = dict(observed=gain(x, y), continue_B=gain(x, by),
                      hold_B=gain(x, zb(0)), continue_A=gain(ax, y),
                      hold_A=gain(za(0), y), continue_both=gain(ax, by),
                      hold_both=gain(za(0), zb(0)), lower=min(envelope),
                      upper=max(envelope), history_mae=abs(base - abs(x-y)),
                      cue_mae=abs(cue - abs(x-y)))
        for action in ("continue", "hold"):
            diff = scores["observed"] - scores[action + "_both"]
            for who in ("A", "B"):
                loss = scores["observed"] - scores[action + "_" + who]
                scores[action + "_loss_" + who] = loss
                diff -= loss
            scores[action + "_interaction"] = -diff
        assert abs(scores["history_mae"] - scores["cue_mae"] - scores["observed"]) < 1e-11
        day = DATES[ta[:3]]
        if directed:
            report[day].append((fast, scores))
        options = [gain(x, by)] if directed else [gain(x, by), gain(ax, y)]
        full[day].append(dict(observed=gain(x, y), low=min(options), high=max(options)))
        if (a, b) == (1350, 1501):
            print("1350/1501 depth A B, now, +5, continued",
                  *(f"{v:.9f}" for v in (za(0), zb(0), x, y, ax, by)))
            print("1350/1501 closure observed, continue B, hold B",
                  *(f"{gap(0)-abs(x-v):.9f}" for v in (y, by, zb(0))))
    assert sum(map(len, report.values())) == 53
    for day, group in sorted(report.items()):
        print(day, len(group), "fast", sum(fast for fast, _ in group))
    return {d: [r for _, r in group] for d, group in report.items()}, full


def show(groups):
    assert sorted(groups) == list(DATES.values())
    print("metric", *sorted(groups), "equal-date")
    for key in next(iter(groups.values()))[0]:
        daily = [fmean(row[key] for row in groups[d]) for d in sorted(groups)]
        print(key, *(f"{x:+.9f}" for x in (*daily, fmean(daily))))


if __name__ == "__main__":
    pairs = [tuple(map(int, match.groups())) for line in sys.stdin
             if (match := re.match(r"^20[0-9-]{8} (\d+)/(\d+) ", line))]
    if len(pairs) != 127 or len({n for pair in pairs for n in pair}) != 254:
        raise ValueError("Expected 127 unique S01 pairs from convergence.py --details")
    manifest = Path(__file__).resolve().parents[1] / "inputs.sha256"
    for subset in recount(Path(sys.argv[1]), pairs, manifest):
        show(subset)
