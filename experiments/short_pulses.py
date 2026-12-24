"""T-353. Decision and controls are in short-pulses-plan.md. Seconds use 10^-7 s ticks."""
import argparse
import csv
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from copy import copy
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pulse_inputs import DEV, REPLAY, verified

SEC, MS, STEP = 10_000_000, 10_000, 1_000_000
# Earlier of S-T18 deployment duration and T-49 release, before 30 s guard.
END = dict(zip(DEV + REPLAY, [23390, 30600, 26820, 35580, 34200, 32460, 22020]))


def ticks(value):
    return round(Decimal(value) * SEC)


@dataclass(frozen=True)
class Call:
    line: int
    t: int
    gaps: tuple
    wearer: bool
    incoming: bool
    ipi: tuple

    @property
    def key(self):
        return self.t, self.gaps[:2]

    @property
    def short(self):
        p = self.ipi[:3]
        if len(p) < 3 or min(p) < 1 or max(p) > 5 or max(p) - min(p) > Decimal("0.20"):
            return None
        return max(p) < 2


def read(path, tags):
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for num, row in enumerate(csv.DictReader(f), 2):
            tag = row["REC"][2:6]
            if tag not in tags:
                continue
            is_role = "Focal" in row
            n = int(row["nClicks"])
            gaps = tuple(ticks(row[f"ICI{i}"]) for i in range(1, min(n, 41)))
            pulse = tuple(Decimal(row[f"IPI{i}"] or "0") for i in range(1, min(n, 40)+1)) if is_role else ()
            wearer = row["Whale"] == "1"
            incoming = not wearer and (not is_role or (row["Focal"] == "0.0" and row["IDN"] == "0"))
            groups[tag].append(Call(num, ticks(row["TsTo"]), gaps, wearer, incoming, pulse))
    return groups


def history_time(series, t):
    return bisect_right(series, t) - bisect_right(series, t - 10 * SEC)


class Track:
    def __init__(self, tag, path, annotations, shift):
        m = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
        if m["fs"] != 10:
            raise ValueError("Expected 10 Hz")
        self.end = min(len(m["p"]), (END[tag]-30)*10)
        self.starts = [sorted(c.t for c in annotations if c.wearer == label) for label in [True, False]]
        self.depth, self.pitch = m["p"], np.degrees(m["pitch"])
        if shift:  # Sensitivity only. Keep sound times and decisions fixed.
            for field in (self.depth, self.pitch):
                if shift == 1:
                    field[:-1], field[-1] = field[1:].copy(), np.nan
                else:
                    field[1:], field[0] = field[:-1].copy(), np.nan

    def depths(self, indices):
        return np.maximum(0, np.median(self.depth[indices[..., None] - np.arange(10)], axis=-1))

    def departure(self, k, direction=1):
        d = self.depths(k[..., None] + direction * np.arange(0, 51, 10))
        return np.max(abs(d[..., 1:] - d[..., :1]), axis=-1)

    def predict(self, tick):
        # Only current and past features. References end at least 5 seconds ago.
        k = np.r_[tick, tick - np.arange(100, 3001, 50)]
        k = k[(k >= 110) & (k < self.end)]
        if len(k) < 6 or k[0] != tick:
            return
        d, last, prev = self.depths(k), self.depths(k-50), self.depths(k-100)
        pitch = np.median(self.pitch[k[:, None] - np.arange(10)], axis=1)
        counts = [np.array([history_time(s, int(i)*STEP) for i in k]) for s in self.starts]
        features = np.column_stack([d/5, (d-last)/1.5, (last-prev)/1.5, pitch/10,
                                    counts[0]/3, counts[1]/3])
        dist = np.sum((features[1:] - features[0])**2, axis=1)
        y = self.departure(k[1:])
        valid = np.flatnonzero(np.isfinite(dist) & np.isfinite(y))
        repeat = self.departure(k[:1], -1)[0]
        if len(valid) >= 5 and np.isfinite(repeat):
            best = valid[np.argsort(dist[valid], kind="stable")[:5]]
            return float(np.median(y[best])), float(repeat), float(d[0]-last[0])

    def prefix(self, tick):
        past = copy(self)
        past.depth, past.pitch = self.depth[:tick+1], self.pitch[:tick+1]
        past.starts = [s[:bisect_right(s, tick*STEP)] for s in self.starts]
        past.end = tick+1
        return past


@dataclass(frozen=True)
class Case:
    tag: str
    line: int
    tick: int
    short: bool
    overlap: bool
    history: float
    repeat: float
    recent: float
    actual: float
    early: float

    def gain(self, reduction=.25):
        return abs(self.history-self.actual) - abs((1-reduction)*self.history-self.actual)


def score(tag, path, roles, annotations, strict, shift):
    track = Track(tag, path, annotations, shift)
    links, marks = defaultdict(list), []
    for c in annotations:
        links[c.key].append(c)
        marks.extend((t, c.line) for t in accumulate(c.gaps, initial=c.t))
    degree = Counter(c.key for c in roles)
    losses, cases = Counter(), []
    pending = []
    for c in roles:
        if not c.incoming:
            losses["source"] += 1
        elif len(c.gaps) < 2 or min(c.gaps[:2]) < 15*MS or sum(c.gaps[:2]) > 2*SEC:
            losses["timing"] += 1
        elif degree[c.key] != 1 or len(links[c.key]) != 1 or not links[c.key][0].incoming:
            losses["credit"] += 1
        elif c.short is None:
            losses["pulse"] += 1
        else:
            clicks = list(accumulate(c.gaps[:2], initial=c.t))
            tick = (clicks[-1]+20*MS+STEP-1)//STEP
            pending.append((tick, c.line, c, clicks))
    for tick, _, c, clicks in sorted(pending):
        window = [(t, line) for t, line in marks if c.t-2*MS <= t <= tick*STEP]
        other = [t for t, line in window if line != links[c.key][0].line]
        if strict and any(sum(abs(t-a) <= 2*MS for t, _ in window) > 1 for a in clicks):
            reason = "collision"
        elif any(abs(t-a) <= 2*MS for t in other for a in clicks):
            reason = "collision"
        elif cases and tick - cases[-1].tick < 50:
            reason = "spacing"
        elif (h := track.predict(tick)) is None:
            reason = "history"
        elif tick+50 >= track.end or not np.isfinite(y := track.departure(np.array(tick))):
            reason = "followup"
        else:
            if track.prefix(tick).predict(tick) != h:
                raise ValueError(f"Forecast changed after truncation at {tag} row {c.line}")
            early = track.predict(tick-100)
            placebo = float("nan")
            if early:
                prior = track.departure(np.array(tick-100))
                placebo = float(abs(early[0]-prior) - abs(.75*early[0]-prior))
            cases.append(Case(tag, c.line, tick, c.short, bool(other), *h, float(y), placebo))
            reason = "scored"
        losses[reason + ("+" if c.short else "-")] += 1
    print(tag, "series", len(roles), "annotation rows/clicks", len(annotations), len(marks),
          "early exclusions then +/- short/control", dict(losses))
    return cases


def by_date(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.tag].append(r)
    return groups


def avg(rows, metric=Case.gain):
    return mean(mean(metric(x) for x in day) for day in by_date(rows).values()) if rows else float("nan")


def summary(label, rows):
    if not rows:
        print(label, "no cases")
        return
    h = avg(rows, lambda x: abs(x.history-x.actual))
    gain = avg(rows)
    wins = sum(x.gain() > 0 for x in rows)
    ties = sum(x.gain() == 0 for x in rows)
    # MAE is linear between the points at which a prediction crosses the observation.
    knots = {0., 1.} | {1-x.actual/x.history for x in rows if 0 < x.actual < x.history}
    bound, amount = max((avg(rows, lambda x, r=r: x.gain(r)), r) for r in knots)
    prior = [x for x in rows if np.isfinite(x.early)]
    print(f"{label} n={len(rows)} W/T={wins}/{ties} history={h:.7f} cue={h-gain:.7f} gain={gain:.7f}",
          f"repeat={avg(rows, lambda x: abs(x.repeat-x.actual)):.7f}",
          f"early={avg(prior, lambda x: x.early):.7f} ({len(prior)})" if prior else "",
          f"best={bound:.7f} at {amount:.5f}")


def challenge(rows):
    alerts = [x for x in rows if x.short]
    for name, group in by_date(alerts).items():
        summary(name, group)
    summary("equal dates", alerts)
    summary("no overlapping mark", [x for x in alerts if not x.overlap])
    summary("prior displacement <0.5 m", [x for x in alerts if abs(x.recent) < .5])
    print("Additional checks. Controls get the same hypothetical reduction.")
    if any(x.line == 3648 for x in alerts):
        summary("omit 3648", [x for x in alerts if x.line != 3648])
    summary("controls", [x for x in rows if not x.short])
    summary("reduce Repeat", [replace(x, history=x.repeat, early=float("nan")) for x in alerts])
    for sign, name in [(1, "already descending"), (-1, "already rising")]:
        group = [x for x in alerts if sign*x.recent > 0]
        print(name, len(group), "wins", sum(x.gain() > 0 for x in group), "gain", avg(group))
    for label, key in [("date", lambda x: x.tag), ("block", lambda x: (x.tag, x.tick//3000))]:
        groups = {key(x) for x in alerts}
        if len(groups) > 1:
            scores = [(avg([x for x in alerts if key(x) != k]), k) for k in groups]
            print("omit", label, len(groups), min(scores), max(scores))
    rng = np.random.default_rng(353)
    shifts = []
    for group in by_date(rows).values():
        mask = np.array([x.short for x in group])
        if mask.any():
            gains = np.array([x.gain() for x in group])
            shifts.append(np.array([np.mean(gains[np.roll(mask, i)]) for i in range(len(mask))]))
    if not shifts:
        return
    if len(shifts) == 1:
        null = shifts[0]
    else:
        null = np.r_[avg(alerts), np.mean([rng.choice(s, 19999) for s in shifts], axis=0)]
    print("rotations >= real", np.sum(null >= avg(alerts)-1e-12), "/", len(null), "mean", np.mean(null))


def main(root, replay, strict, shift):
    tags = REPLAY if replay else DEV
    role_path, dialogue_path, *sensors = verified(root, ("S19A", "S01", *tags))
    calls = read(role_path, tags)
    marks = calls if replay else read(dialogue_path, tags)
    rows = []
    for tag, path in zip(tags, sensors, strict=True):
        rows.extend(score(tag, path, calls[tag], marks[tag], strict, shift))
    challenge(rows)
    print("case tag S19A-line tenth short overlap history repeat recent observed saving earlier-saving")
    for x in rows:
        print("case", x.tag, x.line, x.tick, int(x.short), int(x.overlap),
              *(f"{v:.9f}" for v in (x.history, x.repeat, x.recent, x.actual, x.gain(), x.early)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--strict", action="store_true", help="count within-row collisions too")
    parser.add_argument("--shift", type=int, choices=(-1, 0, 1), default=0, help="sensor shift in ticks")
    args = parser.parse_args()
    main(args.root, args.replay, args.strict, args.shift)
