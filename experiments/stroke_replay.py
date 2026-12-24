"""T-426 / #1800. Replay a continuing wave and measure vector strength."""

import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, lfilter, lfiltic

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stroke_pause as parent

RELEASE = {
    "061b": 26830,
    "078a": 35600,
    "085a": 34260,
    "090b": 32485,
    "106a": 30655,
    "106b": 32175,
    "114b": 23390,
    "119a": 33470,
    "119b": 31620,
}
STABLE = {"both", "A", "M", "neither"}


def design(i, n):
    angle = 2 * np.pi * i / n
    return np.column_stack((np.ones(len(i)), i, np.cos(angle), np.sin(angle)))


@lru_cache(None)
def matrices(n):
    x = design(np.arange(1 - 2 * n, 1), n)
    block = design(np.arange(1, n + 1), n)
    return x, np.linalg.pinv(x), np.linalg.pinv(x[:, :2]), np.linalg.pinv(block)[2:]


def continuation(s, k, n, length):
    x, fit, line, _ = matrices(n)
    history = s["pitch"][k + 1 - 2 * n : k + 1]
    coef = fit @ history
    baseline = history - x[:, :2] @ (line @ history)
    residual = history - x @ coef
    denom = baseline @ baseline
    quality = 1 - residual @ residual / denom if denom else 0
    future = design(np.arange(1, length + 1), n) @ coef + residual[-1]
    b, a = s["filter"]
    state = lfiltic(b, a, s["y"][k : k - 4 : -1], history[-1:-5:-1])
    y = lfilter(b, a, future, zi=state)[0]
    return int(not parent.crossings(np.r_[s["y"][k], y]).size), quality


def strength(s, k, n, mask=False):
    """Three N-sample blocks. A and M each have three columns."""
    if k - 2 * n + 1 < 0 or k + n >= s["stop"]:
        return "missing", None, None
    data = s["vectors"][k - 2 * n + 1 : k + n + 1].reshape(3, n, 6)
    if not np.isfinite(data).all():
        return "missing", None, None
    if mask:
        data = data.copy()
        bad = s["mask"][k - 2 * n + 1 : k + n + 1].reshape(3, n)
        for block, exclude in zip(data, bad):
            if exclude.any():
                keep = np.flatnonzero(~exclude)
                if len(keep) < 2:
                    return "missing", None, None
                for axis in block.T:
                    axis[exclude] = np.interp(np.flatnonzero(exclude), keep, axis[keep])
    waves = (matrices(n)[3] @ data).reshape(3, 2, 2, 3)
    old, recent, future = np.linalg.norm(waves, axis=(1, 3))
    if min(*old, *recent) <= 0:
        return "unstable", None, None
    before = recent / old
    ratio = future / ((old + recent) / 2)
    if min(before) < 0.5 or max(before) > 2:
        return "unstable", before, ratio
    a, m = ratio < 0.5
    return ("neither", "A", "M", "both")[int(a) + 2 * int(m)], before, ratio


def prepare(root, tag, s, rows, hashes):
    mat = loadmat(
        parent.checked(root, parent.sensor_name(tag, hashes), hashes), variable_names=["A", "M"]
    )
    fs = s["fs"]
    size = len(s["p"])
    stop = min(size, math.ceil((RELEASE[tag] - 30) * fs)) if tag in RELEASE else size
    mask = np.zeros(size, bool)
    for r in rows:
        t = r["start"]
        for dt in [0] + r["gaps"]:
            t += dt
            mask[
                max(0, math.ceil((t - Fraction(1, 10)) * fs)) : max(
                    0, math.floor((t + Fraction(1, 10)) * fs) + 1
                )
            ] = True
    deep = np.isfinite(s["p"]) & (s["p"] >= 10)
    s.update(
        vectors=np.column_stack([mat["A"], mat["M"]]),
        mask=mask,
        stop=stop,
        dive=np.cumsum(deep & ~np.r_[False, deep[:-1]]),
        filter=butter(2, [0.1, 0.35], btype="band", fs=float(fs)),
    )


def measure(c, s, rows, ends):
    k, fs = c["k"], s["fs"]
    n = round(c["Pq"] * fs)
    edge = c["Fq"] + c["Pq"] / 2
    t = ends[c["line"]] if c["cue"] else int(c["t"])
    late, q = continuation(s, k, n, math.floor(edge * fs) - k)
    status, pre, post = strength(s, k, n)
    c.update(
        dive=int(s["dive"][k]),
        replay=late,
        quality=q,
        status=status,
        masked=strength(s, k, n, True)[0],
        start=bool(rows.between(t, max(edge, Fraction(k + n) / fs))),
        direction=int(c["depth_rate"] > 0.3) - int(c["depth_rate"] < -0.3),
    )
    if post is not None:
        c.update(A=post[0], M=post[1], priorA=pre[0], priorM=pre[1])
    if c["cue"] and c["Y"]:
        # Post hoc: apply the same three blocks ending strictly before the first mark.
        onset = next(r["start"] for r in rows if r["line"] == c["line"])
        c["before"] = strength(s, math.ceil(onset * fs) - 1 - n, n)[0]
        c.update(early=strength(s, k - round(fs), n)[0], later=strength(s, k + round(fs), n)[0])


def cohort(root):
    hashes = parent.manifest()
    for name in hashes:
        parent.checked(root, name, hashes)
    rows, dates = parent.load_codas(root, hashes)
    flags = parent.flag_duplicates(rows)
    cases, _, cc, gc, sensors = parent.build(root, hashes, rows, dates, flags)
    print("duplicate rows", len(flags))
    for counts in (cc, gc):
        print(sum(counts.values(), Counter()))
    for tag, sensor in sensors.items():
        local = parent.TagRows(r for r in rows if r["tag"] == tag)
        ends = {r["line"]: r["end"] for r in local}
        prepare(root, tag, sensor, local, hashes)
        for c in cases:
            if c["tag"] == tag:
                measure(c, sensor, local, ends)
        del sensor["vectors"]
    return cases


def matches(cases, same_dive=False):
    scales = {
        "depth": 25,
        "depth_rate": 0.3,
        "pitch_deg": 10,
        "P": 1,
        "cv": 0.1,
        "amp_deg": 1,
        "phase": 0.2,
        "n_codas30": 2,
        "t": 600,
        "priorA": 0.5,
        "priorM": 0.5,
        "replay": 1,
    }
    pool = defaultdict(list)
    cues = []
    for c in cases:
        if c["status"] in STABLE and c["phase"] < 1:
            if c["cue"]:
                cues.append(c)
            else:
                pool[c["tag"], c["direction"]].append(c)
    pairs = []
    for c in cues:
        options = pool[c["tag"], c["direction"]]
        costs = [
            (sum(((c[f] - g[f]) / u) ** 2 for f, u in scales.items()), g["t"], i)
            for i, g in enumerate(options)
            if abs(c["t"] - g["t"]) >= 30 and (not same_dive or c["dive"] == g["dive"])
        ]
        if costs:
            pairs.append((c, options.pop(min(costs)[2])))
    return pairs


def compare(name, pairs, masked=False):
    field = "masked" if masked else "status"
    if masked:
        pairs = [(a, b) for a, b in pairs if a[field] in STABLE and b[field] in STABLE]
    grouped = defaultdict(list)
    for a, b in pairs:
        x, y = [int(c["Y"] and c[field] == "both") for c in (a, b)]
        gain = math.log(4 / 3) if x > y else math.log(2 / 3) if x < y else 0
        grouped[a["date"]].append([a["Y"], b["Y"], x, y, x > y, x < y, gain])
    if not grouped:
        print(name, "no pairs")
        return
    scores = []
    for date, data in sorted(grouped.items()):
        scores.append(np.mean(data, axis=0)[-1])
        if name == "main":
            print(date, len(data), np.sum(data, axis=0)[:6].astype(int), round(scores[-1], 6))
    loo = (
        [np.mean(scores[:i] + scores[i + 1 :]) for i in range(len(scores))]
        if len(scores) > 1
        else [math.nan]
    )
    totals = np.sum([row for data in grouped.values() for row in data], axis=0)
    print(
        name,
        len(pairs),
        totals[:6].astype(int),
        "gain, loo",
        np.round([np.mean(scores), min(loo), max(loo)], 6),
    )
    if name == "main":
        print(
            "median absolute offsets",
            {
                key: round(float(np.median([abs(a[key] - b[key]) for a, b in pairs])), 3)
                for key in ["depth", "t", "phase", "n_codas30"]
            },
        )


def summarize(cases):
    for kind in (1, 0):
        group = [c for c in cases if c["cue"] == kind]
        late = [c for c in group if c["Y"]]
        print(
            "cue" if kind else "grid",
            len(group),
            "late",
            len(late),
            "dives (all,late)",
            [len({(c["tag"], c["dive"]) for c in part}) for part in (group, late)],
        )
        for part in (group, late):
            print(
                "replay misses, good misses",
                sum(c["replay"] for c in part),
                sum(c["replay"] and c["quality"] >= 0.5 for c in part),
                Counter(c["status"] for c in part),
                "overdue stable",
                sum(c["status"] in STABLE and c["phase"] >= 1 for c in part),
            )
        if not kind:
            for c in late:
                if c["replay"] and c["quality"] >= 0.5:
                    print(
                        "grid counterexample",
                        c["tag"],
                        c["t"],
                        c["P"],
                        c["F"],
                        c["quality"],
                        c["status"],
                    )
        else:
            print("line tag dive phase replay quality A M status masked early later before")
            for c in late:
                print(
                    c["line"],
                    c["tag"],
                    c["dive"],
                    round(c["phase"], 2),
                    c["replay"],
                    round(c["quality"], 3),
                    round(c.get("A", -1), 3),
                    round(c.get("M", -1), 3),
                    c["status"],
                    c["masked"],
                    c["early"],
                    c["later"],
                    c["before"],
                )
    pairs = matches(cases)
    compare("main", pairs)
    compare("without 061b", [(a, b) for a, b in pairs if a["tag"] != "061b"])
    within = matches(cases, True)
    compare("same dive", within)
    compare(
        "post hoc: within dive, no new start",
        [(a, b) for a, b in within if not a["start"] and not b["start"]],
    )
    compare("no new start", [(a, b) for a, b in pairs if not a["start"] and not b["start"]])
    compare("masked", pairs, True)
    return pairs


def test():
    n = 50
    i = np.arange(1200)
    pitch = np.sin(i * 2 * np.pi / n + 0.3)
    s = {
        "pitch": pitch,
        "y": parent.stroke_signal(pitch, 10),
        "filter": butter(2, [0.1, 0.35], btype="band", fs=10),
        "stop": len(i),
    }
    k = 999
    for length in (32, 60):
        late, q = continuation(s, k, n, length)
        assert late == (not parent.crossings(s["y"][k : k + length + 1]).size) and q > 0.99999
    s["vectors"] = np.tile(pitch[:, None], (1, 6))
    s["vectors"][k + 1 :] *= -1
    assert strength(s, k, n)[0] == "neither"
    s["vectors"][k + 1 :] = 0
    assert strength(s, k, n)[0] == "both"
    pitch[k + 1 :] = 0
    s["y"] = parent.stroke_signal(pitch, 10)
    assert continuation(s, k, n, length) == (late, q)
    print("synthetic checks passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--cases", type=Path)
    args = p.parse_args()
    test()
    cases = cohort(args.root)
    print("Pairs: n, [late cue/grid, joint cue/grid, joint cue/grid only], log gain")
    for dev in [True, False]:
        print("development" if dev else "later")
        subset = [c for c in cases if (c["date"] in parent.DEV_DATES) == dev]
        for a, b in summarize(subset):
            a["grid"] = b["t"]
    if args.cases:
        fields = [
            "tag",
            "date",
            "line",
            "t",
            "Y",
            "P",
            "F",
            "phase",
            "dive",
            "replay",
            "quality",
            "status",
            "priorA",
            "priorM",
            "A",
            "M",
            "masked",
            "early",
            "later",
            "before",
            "start",
            "grid",
        ]
        with args.cases.open("x", newline="") as out:
            writer = csv.DictWriter(out, fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(cases)
