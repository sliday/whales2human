"""T-2461. Recompute the five-minute gaps per rest and per run. See return-to-rest-plan.md."""

import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from asleep.rest import load, rests
from vowel_move import Coda, same

TAGS = ["114a", "078a", "078b", "085a", "090a", "090b", "100a", "100b"]
SHIFT = {"078": 1224.22, "090": 1449.72}
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def inputs(table, folder):
    labels = HERE / "behaviour-labels"
    raw = (labels / "deployments.csv").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(raw).hexdigest() != WEAR
        or hashlib.sha256(table.read_bytes()).hexdigest() != S19
    ):
        raise ValueError("S1821W or S19A mismatch")
    times = {
        r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
        for r in csv.DictReader(raw.decode().splitlines())
    }
    files = {}
    for line in (labels / "inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        tag = name[5:9]
        if tag in TAGS:
            path = folder / name
            with path.open("rb") as src:
                if hashlib.file_digest(src, "sha256").hexdigest() != sha:
                    raise ValueError(name)
            files[tag] = path
    assert sorted(files) == sorted(TAGS)
    calls = defaultdict(list)
    with table.open(encoding="utf8") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            if row["Tag"][2:] in TAGS:
                c = Coda(i, row)
                assert c.focal_field in ("1.0", "0.0")
                calls[c.tag].append(c)
    return files, times, calls


def train(c):
    return 3 <= c.n <= 41 and all(v > 0 and math.isfinite(v) for v in c.gaps)


def companion(c, calls, times, stress):
    date = c.tag[:3]
    if date not in SHIFT:
        return "no-clock"
    delta = SHIFT[date] + stress

    def links(x):
        offset = delta if x.tag.endswith("b") else -delta
        other = date + ("a" if offset > 0 else "b")
        return [
            y
            for y in calls[other]
            if abs(x.start + offset - y.start) <= 0.25 and same(x, y)
        ]

    choices = links(c)
    if len(choices) != 1:
        return "multiple" if choices else "none"
    y = choices[0]
    if len(links(y)) != 1:
        return "ambiguous"
    a, b = times[y.tag]
    if not (y.valid and train(y) and a + 30 <= y.start and y.end <= b - 30):
        return "no-wearer"
    return y.row


def recent(steep, begin, now):
    x = steep[max(begin, now - 1799) : now + 1]
    breaks = np.flatnonzero(~np.r_[False, x, False])
    return bool((np.diff(breaks) > 180).any())


def additional(tag, p, q, steep, primary, onsets, calls, times, control_hits):
    start, off = times[tag]
    dives = set()
    for s in onsets:
        up = np.flatnonzero(p[start:s] < 1.5)
        if len(up):
            dives.add(int(up[-1]) + start + 1)
    print("events", tag, len(onsets), len(dives))
    for kind, targets in (("pose", onsets), ("dive", sorted(dives))):
        for s in targets:
            nearest = []
            for rows in (calls[tag], primary):
                previous = max(
                    (c for c in rows if train(c) and c.end <= s),
                    key=lambda c: c.end,
                    default=None,
                )
                nearest.append(
                    (previous.row, round(s - previous.end, 5)) if previous else None
                )
            print(kind, tag, s, *nearest)
    for c in primary:
        for s in sorted(dives):
            if c.end < s <= c.end + 300:
                print(
                    "dive miss",
                    tag,
                    s,
                    c.row,
                    round(s - c.end, 5),
                    [companion(c, calls, times, h) for h in (-0.1, 0, 0.1)],
                )

    unmarked = (p > 2) & (p < 40)
    for c in calls[tag]:
        unmarked[max(0, math.ceil(c.start)) : int(c.start + 60) + 1] = False
    pool = np.flatnonzero(unmarked[start + 150 : off - 329]) + start + 150
    controls = set()
    counts = Counter()
    last = -math.inf

    def pitch(t):
        return np.median(q[t - 29 : t + 1])

    for c in sorted(primary, key=lambda c: (c.end, c.row)):
        if c.end - last < 300:
            continue
        last = c.end
        counts["spaced"] += 1
        t = int(last)
        if t < start + 150 or not 2 < p[t] < 40:
            continue
        counts["eligible"] += 1
        history = recent(steep, start + 30, t)
        distance = abs(pool - t)
        delta = p[pool] - p[t]
        rate = delta - p[pool - 30] + p[t - 30]
        allowed = (
            (distance >= 300)
            & (distance <= 3600)
            & (abs(delta) <= 5)
            & (abs(rate) <= 3)
        )
        options = []
        for i in np.flatnonzero(allowed):
            u = int(pool[i])
            angle = abs(pitch(u) - pitch(t))
            if angle <= 20 and recent(steep, start + 30, u) == history:
                options.append(
                    (abs(delta[i]) / 5 + abs(rate[i]) / 3 + angle / 20, abs(u - t), u)
                )
        if not options:
            continue
        u = min(options)[2]
        controls.add(u)
        counts["matches"] += 1
        counts["cue hits"] += any(last < s <= last + 300 for s in onsets)
        for s in onsets:
            if u < s <= u + 300:
                counts["control hits"] += 1
                control_hits.add((tag, s))
        print("match", tag, c.row, u)
    print("local", tag, dict(counts), "distinct controls", len(controls))


def run(table, folder):
    files, times, calls = inputs(table, folder)
    total = Counter()
    dates = defaultdict(Counter)
    missed = set()
    control_hits = set()
    for tag in TAGS:
        start, off = times[tag]
        p, q = load(files[tag])
        assert len(p) >= off
        shallow = (p > 2) & (p < 40)
        steep = shallow & (abs(q) > 50)
        worn = np.flatnonzero(shallow[start:off]) + start
        series = [c for c in calls[tag] if c.start < off]
        snaps = []
        for c in series:
            k = worn.searchsorted(int(c.start))
            if k < len(worn) and worn[k] - int(c.start) <= 2:
                snaps.append(worn[k])
        total["shallow"] += len(snaps)
        spans = rests(p, q)
        spans = spans[(spans.end - spans.start >= 300) & (spans.end < off)]
        previous = -math.inf
        for s, e in zip(spans.start, spans.end):
            kind = "first" if s - previous >= 1800 else "repeat"
            previous = e
            total[kind] += 1
            total["seconds"] += e - s
            total["in shallow"] += sum(s <= i < e for i in snaps)
            total["in exact"] += sum(s <= c.start < e for c in series)
            total["in floor"] += sum(s <= int(c.start) < e for c in series)
            before = [c for c in series if c.start < s]
            lag = s - max((c.start for c in before), default=-math.inf)
            near = [c for c in before if s - c.start <= 300]
            others = [c for c in near if not c.claimed]
            for key, n in (("any", len(near)), ("other", len(others))):
                total[kind + " " + key] += bool(n)
                total[kind + " rows " + key] += n
            print(
                "onset",
                tag,
                s,
                kind,
                "nearest s",
                round(lag, 3),
                "rounded min",
                round(math.ceil(lag) / 60) if before else "-",
                "any/other",
                len(near),
                len(others),
            )
        d = dates[tag[:3]]
        primary = []
        for c in calls[tag]:
            if c.claimed:
                d["wearer"] += 1
            elif not train(c):
                d["invalid"] += 1
            elif c.start < start + 30 or c.end + 300 > off - 30:
                d["wear/coverage"] += 1
            else:
                d["forecasts"] += 1
                primary.append(c)
                history = recent(steep, start + 30, int(c.end))
                target = next(
                    (s for s in spans.start if c.end < s <= c.end + 300), None
                )
                if target is None:
                    d["false alarms"] += history
                    continue
                missed.add((tag, target))
                d["misses"] += 1
                d["history misses"] += not history
                water = bool(shallow[int(c.start) : int(c.end) + 1].all())
                upright = bool(abs(np.median(q[int(c.end) - 29 : int(c.end) + 1])) > 50)
                lead = target - c.end
                linked = [companion(c, calls, times, dt) for dt in (-0.1, 0, 0.1)]
                d["shallow"] += water
                d["after31"] += lead > 31
                d["strict"] += water and lead > 31 and target - c.start <= 300
                d["upright"] += upright
                d["matched"] += isinstance(linked[1], int)
                print(
                    "exception",
                    tag,
                    target,
                    c.row,
                    round(lead, 4),
                    round(target - c.start, 4),
                    water,
                    history,
                    upright,
                    linked,
                )
        additional(
            tag, p, q, steep, primary, list(spans.start), calls, times, control_hits
        )
    print(
        "control onsets",
        sorted(control_hits),
        "omit dates",
        [sum(t[:3] != day for t, _ in control_hits) for day in dates],
    )
    print("source", dict(total))
    assert total["first"] + total["repeat"] == 31 and total["in shallow"] == 0
    for day, d in dates.items():
        print(day, dict(d), "distinct", sum(t[:3] == day for t, _ in missed))
    print("combined", dict(sum(dates.values(), Counter())))
    print(
        "distinct",
        len(missed),
        "omit dates",
        [sum(t[:3] != day for t, _ in missed) for day in dates],
    )


if __name__ == "__main__":
    assert recent(np.ones(180, dtype=bool), 0, 179) and not recent(
        np.ones(180, dtype=bool), 0, 178
    )
    run(Path(sys.argv[1]), Path(sys.argv[2]))
