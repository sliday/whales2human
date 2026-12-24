"""Forecast a stable-heading dwell from marked openings on reused tags."""
import argparse
import csv
import hashlib
import math
import runpy
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import numpy as np
import scipy
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
EARLY = ("106a", "114b", "119b", "061b", "078a", "085a", "090b")
LATER = ("097a", "100b", "103a", "115b", "134a")
TAGS = EARLY + LATER
WEARER = {"078a": "078a", "085a": "078a", "090b": "078a",
          "119b": "119b", "097a": "119b"}
RELEASE = dict(zip(EARLY, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
REPAIR = ("114b", "119b")
AXIS_FLAG = (*REPAIR, "134a")
RETAG_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WEAR_HASH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
PRE = Decimal(".10")
GAP = Decimal(".015")
COMPACT = Decimal(".35")


def checked(path, digest):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected file version: {path.name}")
    return path


@dataclass(frozen=True)
class Mark:
    tag: str
    rec: str
    whale: int
    focal: int
    line: int
    t: Decimal
    n: int
    clicks: tuple

    @property
    def span(self):
        return self.clicks[2] - self.t

    @property
    def opening(self):
        return (self.n >= 3 and len(self.clicks) >= 3 and self.span <= 1
                and min(self.clicks[1]-self.t, self.clicks[2]-self.clicks[1]) >= GAP)


def read_marks(root):
    result = defaultdict(list)
    table = checked(root / "retag.csv", RETAG_HASH)
    with table.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"][2:]
            if tag not in TAGS:
                continue
            start = Decimal(row["TsTo"])
            clicks = [start]
            for i in range(1, 41):
                gap = Decimal(row[f"ICI{i}"] or "0")
                if gap <= 0:
                    break
                clicks.append(clicks[-1]+gap)
            result[tag].append(Mark(tag, row["REC"], int(row["Whale"]),
                                    int(Decimal(row["Focal"])), line, start,
                                    int(row["nClicks"]), tuple(clicks)))
    return {tag: sorted(rows, key=lambda mark: (mark.t, mark.line)) for tag, rows in result.items()}


def wear_intervals():
    table = checked(EXP / "behaviour-labels" / "deployments.csv", WEAR_HASH)
    with table.open(encoding="utf-8-sig", newline="") as stream:
        return {r["tag"][-4:]: (max(120, int(r["on_whale_s"])+30),
                               min(int(r["off_whale_s"]), RELEASE.get(r["tag"][-4:], math.inf))-30)
                for r in csv.DictReader(stream)}


def load_sensors(root, tag):
    pin, filename = next(row.split() for row in (EXP / "translator" / "sensors.sha256").read_text().splitlines()
                         if f"_{tag}prh" in row)
    fields = ("p", "head", "pitch", "roll")
    variables = (*fields, "fs", "A", "Aw", "M", "Mw") if tag in REPAIR else (*fields, "fs")
    data = loadmat(checked(root / filename, pin), variable_names=variables, squeeze_me=True)
    if tag in REPAIR:
        runpy.run_path(str(EXP / "compass-repair" / "repair.py"))["repair"](data, "mag")
    fs = float(data["fs"])
    if fs not in (10, 12.5):
        raise ValueError(f"Unsupported sample rate for {tag}: {fs}")
    return fs, np.column_stack([data[k] for k in fields])


def wrapped(degrees):
    return (degrees + 180) % 360 - 180


def any_native(flag, start, end):
    counts = np.r_[0, np.cumsum(flag, dtype=np.int64)]
    return counts[end+1] != counts[start]


class Grid:
    def __init__(self, fs, native, lower, upper):
        self.lower = lower*2
        self.upper = min(upper*2, math.ceil(len(native)*2/fs))
        selected = (np.arange(self.upper)*fs/2).astype(int)
        self.samples = native[selected]
        head = np.rad2deg(native[:, 1])
        self.rate = 2*wrapped(np.diff(head[selected]))
        self.broken = any_native(~np.isfinite(native).all(axis=1), selected[:-1], selected[1:])
        jumps = np.r_[False, abs(wrapped(np.diff(head))) > 15]
        self.broken |= any_native(jumps, selected[:-1]+1, selected[1:])
        outside = (native[:, 0] < 2) | (abs(native[:, 2]) > np.pi/4)
        self.outside = any_native(outside, selected[:-1], selected[1:])
        self.active = np.where((abs(self.rate) >= 2) & ~self.broken & ~self.outside,
                               np.sign(self.rate), 0).astype(int)
        self.active[:self.lower] = 0
        self.quiet = (abs(self.rate) <= 1) & ~self.broken & ~self.outside
        same = self.active[1:] == self.active[:-1]
        reset = np.r_[True, ~same] | (self.active == 0)
        self.starts = np.maximum.accumulate(np.where(reset, np.arange(len(reset)), 0))

    def history(self, before, issue):
        if issue-20 < self.lower or issue >= self.upper:
            return None, "history"
        feature_nodes = (issue, issue-8)
        if not np.isfinite(self.samples[list(feature_nodes)]).all():
            return None, "history"
        sign = self.active[issue-1]
        start = self.starts[issue-1]
        if not sign or before-start < 6:
            return None, "sweep"
        capped = max(start, issue-20)

        def rates(at):
            recent = sign*self.rate[at-2:at].mean()
            earlier = sign*self.rate[at-6:at-2].mean()
            return recent, earlier, recent-earlier

        depth, _, pitch, roll = self.samples[issue]
        features = ((issue-capped)/2, abs(self.rate[capped:issue]).sum()/2, sign,
                    *rates(issue), *rates(before), depth, np.rad2deg(pitch),
                    np.sin(roll), np.cos(roll), depth-self.samples[issue-8, 0])
        return (start, sign, features), ""

    def outcome(self, issue, sign):
        if issue+18 >= self.upper or self.broken[issue:issue+18].any():
            return "unknown", ""
        stop = next((i for i in range(issue, issue+18) if self.outside[i]), issue+18)
        for i in range(issue, min(issue+13, stop)):
            if i+6 <= stop and self.quiet[i:i+6].all():
                return "dwell", (i-issue)/2
            if i+3 <= stop and (self.active[i:i+3] == -sign).all():
                return "reversal", (i-issue)/2
            if (i > issue and i+6 <= stop and (self.active[i:i+6] == sign).all()
                    and not self.active[i-1] and (self.active[issue:i] == 0).any()):
                return "new_sweep", (i-issue)/2
        if stop < issue+18:
            return "exit", (stop-issue)/2
        return "none", ""


@dataclass
class Case:
    mark: Mark
    issue: int
    bout: int
    x: tuple
    outcome: str
    delay: object

    @property
    def group(self):
        return self.mark.tag, self.mark.rec, self.mark.whale


class Context:
    def __init__(self, rows, q=Decimal("Infinity")):
        self.clicks = sorted((t, r.line) for r in rows for t in r.clicks if t <= q)
        self.start = [[], []]
        self.rec = defaultdict(list)
        self.role = defaultdict(list)
        for r in rows:
            if r.t > q:
                break
            self.rec[r.rec].append(r.t)
            if r.whale > 0 and r.focal == int(r.whale == 1):
                self.start[r.focal].append(r.t)
                if r.opening and r.clicks[2] <= q:
                    self.role[r.rec, r.whale].append(r)

    def competition(self, mark, q):
        lo = bisect_left(self.clicks, (mark.t-PRE, 0))
        hi = bisect_right(self.clicks, (q, math.inf))
        return any(line != mark.line for _, line in self.clicks[lo:hi])

    def features(self, mark):
        t = mark.t
        features = []
        for times in reversed(self.start):
            lo, hi = bisect_left(times, t-10), bisect_left(times, t)
            features.extend((hi-lo, float(t-times[hi-1]) if hi > lo else 10.0))
        starts = self.rec[mark.rec]
        features.append(float(min(120, t-starts[0])) if starts[0] < t else 0.0)
        previous = [math.log(float(r.span)) for r in self.role[mark.rec, mark.whale]
                    if t-60 <= r.t < t and r.clicks[2] < t]
        features.extend((len(previous), float(np.mean(previous)) if previous else math.log(.35)))
        return tuple(features)


def extract(rows, grid, shifts, verify):
    ctx = Context(rows)
    result = {}
    for shift in shifts:
        cases, counts = [], Counter()
        seen, ready = set(), -math.inf
        for r in rows:
            counts["rows"] += 1
            if r.focal or r.whale <= 1:
                counts["role"] += 1
                continue
            if not r.opening:
                counts["prefix"] += 1
                continue
            at = math.ceil(2*(r.t+1))
            q = Decimal(at)/2
            if ctx.competition(r, q):
                counts["competition"] += 1
                continue
            issue, before = at+shift, math.floor(2*r.t)+shift
            history, reason = grid.history(before, issue)
            if reason:
                counts[reason] += 1
                continue
            bout, sign, features = history
            if bout in seen:
                counts["bout"] += 1
                continue
            if issue < ready:
                counts["spacing"] += 1
                continue
            seen.add(bout)
            ready = issue+18
            contextual = ctx.features(r)
            if verify and shift == 0:
                truncated = Context(rows, q)
                assert not truncated.competition(r, q)
                assert contextual == truncated.features(r)
                # The precomputed grid slices have the same trailing boundary as this prefix.
                tiny = object.__new__(Grid)
                tiny.lower, tiny.upper = grid.lower, issue+1
                for name in ("samples", "active", "starts", "rate"):
                    setattr(tiny, name, getattr(grid, name)[:issue+int(name == "samples")])
                assert tiny.history(before, issue)[0] == history
            outcome, delay = grid.outcome(issue, sign)
            counts[outcome] += 1
            counts[f"{outcome}_{int(r.span <= COMPACT)}"] += 1
            cases.append(Case(r, issue, bout, features+contextual, outcome, delay))
        result[shift] = cases, counts
    return result


def fit(x, y, test):
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    train = (x-center)/scale
    beta = np.linalg.solve(train.T@train + 10*np.eye(train.shape[1]), train.T@(y-y.mean()))
    return np.clip(y.mean()+((test-center)/scale)@beta, .01, .99), beta


def group_indices(cases):
    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.group].append(i)
    return groups


def compare(cases, spans=None):
    if not cases:
        return {}, {}, float("nan")
    tags = np.array([c.mark.tag for c in cases])
    wearers = np.array([WEARER.get(t, t) for t in tags])
    y = np.array([c.outcome == "dwell" for c in cases], dtype=float)
    x = np.array([c.x for c in cases])
    cue = np.array([math.log(float(c.mark.span)) for c in cases]) if spans is None else spans
    full = np.column_stack((x, cue))
    dev = np.isin(tags, EARLY)
    slope = fit(full[dev], y[dev], full[dev][:0])[1][-1] if dev.any() else float("nan")
    result, decisions = {}, {}
    for tag in TAGS:
        test = tags == tag
        train = dev & (wearers != WEARER.get(tag, tag))
        if not test.any() or not train.any():
            continue
        h, _ = fit(x[train], y[train], x[test])
        s, _ = fit(full[train], y[train], full[test])
        constant = float(np.clip(y[train].mean(), .01, .99))
        result[tag] = np.mean([(y[test]-constant)**2, (y[test]-h)**2, (y[test]-s)**2], axis=1)
        for c, actual, ph, ps in zip(np.array(cases, dtype=object)[test], y[test], h, s):
            delta = (actual-ph)**2-(actual-ps)**2
            decisions[c.mark.line] = ph, ps, constant, delta
    return result, decisions, slope


def means(loss, tags):
    return np.mean([loss[t] for t in tags if t in loss], axis=0) if any(t in loss for t in tags) else np.full(3, np.nan)


def gains(loss, tags):
    p = means(loss, tags)
    return p[1]-p[2]


def panel(label, loss):
    print(label)
    for tags in (EARLY, LATER):
        p = means(loss, tags)
        delta = p[1]-p[2]
        print(f"  {tags[0]} dates={sum(t in loss for t in tags)} const/history/span "
              f"{p[0]:.8f} {p[1]:.8f} {p[2]:.8f}, gain {delta:+.8f} ({delta/p[1]:+.3%})")


def controls(cases, score, extracts):
    groups = group_indices(cases)
    supported = {g for g, ix in groups.items()
                 if len({cases[i].mark.span <= COMPACT for i in ix}) == 2}
    match = [c for c in cases if c.group in supported]
    mixed_loss = compare(match)[0]
    panel("Within-role groups with both cue sides", mixed_loss)
    supported_dates = []
    for tag in TAGS:
        rows = [c for c in cases if c.mark.tag == tag]
        if len(rows) >= 5 and len({c.outcome == "dwell" for c in rows}) == 2 and any(g[0] == tag for g in supported):
            supported_dates.append(tag)
    print("Supported dates", supported_dates, "mixed scope", len(match))
    largest = max(TAGS, key=lambda t: sum(c.mark.tag == t for c in cases))
    for excluded in dict.fromkeys((("061b",), (largest,), AXIS_FLAG)):
        reduced = [c for c in cases if c.mark.tag not in excluded]
        panel(f"Omit {excluded}", compare(reduced)[0])
    for shift in (-1, 1, -24):
        other = [c for c in extracts[shift] if c.outcome != "unknown"]
        panel(f"Shift {shift/2:+g}s, n={len(other)}", compare(other)[0])
        if shift == -24:
            keys = {c.mark.line for c in other} & {c.mark.line for c in cases}
            for label, seq in (("real", cases), ("backward", other)):
                panel(f"{label} common keys n={len(keys)}", compare([c for c in seq if c.mark.line in keys])[0])
    rng = np.random.default_rng(26122301)
    span = np.array([math.log(float(c.mark.span)) for c in cases])
    target = gains(score, EARLY)
    tails = 0
    for _ in range(199):
        shifted = span.copy()
        for _, indices in sorted(groups.items()):
            shifted[indices] = np.roll(span[indices], rng.integers(0, len(indices)))
        tails += gains(compare(cases, shifted)[0], EARLY) >= target-1e-12
    print("Rotation tail", (1+tails)/200 if np.isfinite(target) else "undefined")
    rng = np.random.default_rng(26122302)
    for tags in (EARLY, LATER):
        delta = np.array([score[t][1]-score[t][2] for t in tags if t in score])
        if len(delta):
            draws = delta[rng.integers(0, len(delta), size=(9999, len(delta)))].mean(axis=1)
            print("Date bootstrap", tags[0], *np.percentile(draws, [2.5, 97.5]))
    for wearer in sorted({WEARER.get(t, t) for t in score}):
        dates = [t for t in score if WEARER.get(t, t) == wearer]
        print("Wearer", wearer, "/".join(dates), "gain", gains(score, dates))


def run(root, output):
    marks, wear = read_marks(root), wear_intervals()
    shifts = (0, -1, 1, -24)
    extracts = defaultdict(list)
    print("Python", sys.version.split()[0], "NumPy", np.__version__, "SciPy", scipy.__version__)
    for tag in TAGS:
        fs, native = load_sensors(root, tag)
        grid = Grid(fs, native, *wear[tag])
        del native
        for shift, (cases, counts) in extract(marks[tag], grid, shifts, True).items():
            extracts[shift].extend(cases)
            if shift == 0:
                print(tag, fs, dict(counts))
    cases = [c for c in extracts[0] if c.outcome != "unknown"]
    score, decisions, slope = compare(cases)
    panel(f"Main n={len(cases)} dwell={sum(c.outcome == 'dwell' for c in cases)} slope={slope:+.9f}", score)
    for tag in score:
        print(tag, "date losses", *score[tag])
    controls(cases, score, extracts)
    print("Prospective prefix check passed")
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("tag", "line", "q", "bout_start", "compact", "endpoint", "delay",
                         "history", "sound", "constant", "gain", *[f"x{i}" for i in range(21)], "log_span"))
        for c in extracts[0]:
            p = decisions.get(c.mark.line, ("", "", "", ""))
            writer.writerow((c.mark.tag, c.mark.line, c.issue/2, c.bout/2, int(c.mark.span <= COMPACT),
                             c.outcome, c.delay, *p, *c.x, math.log(float(c.mark.span))))
    forecasts = {r.mark.line: (float(r.outcome == "dwell"), *decisions[r.mark.line][:2])
                 for r in cases if r.mark.line in decisions}
    runpy.run_path(str(EXP / "incoming" / "audit.py"))["paired"](root / "retag.csv", forecasts, {})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    run(args.inputs, args.rows)


if __name__ == "__main__":
    main()
