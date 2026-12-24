"""Frozen exploratory T01 forecast. Source rows are written only with --details."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
import hashlib
from itertools import accumulate, pairwise
import json
import math
import os
from pathlib import Path
import random

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat

D = Decimal
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = {
    "sw106a": ("2014-04-16", None, 30655),
    "sw114b": ("2014-04-24", None, 23390),
    "sw119b": ("2014-04-29", "TBB", 31620),
    "sw061b": ("2015-03-02", None, 26830),
    "sw078a": ("2015-03-19", "FORK", 35600),
    "sw085a": ("2015-03-26", "FORK", 34260),
    "sw090b": ("2015-03-31", "FORK", 32485),
    "sw091a": ("2015-04-01", "TBB", None),
    "sw097a": ("2015-04-07", "TBB", None),
    "sw100b": ("2015-04-10", None, None),
    "sw103a": ("2016-04-12", None, None),
    "sw115b": ("2016-04-24", None, None),
    "sw134a": ("2016-05-13", None, None),
}
PAIRS = {
    "sw119b": ("sw119a", D("1870.161")),
    "sw078a": ("sw078c", D("-2466.838")),
    "sw090b": ("sw090a", D("1449.715")),
}
TOL = D(".002")


def check_hash(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Input failed checksum: {path.name}")


def sensor_paths(root):
    manifest = Path(__file__).resolve().parents[1] / "translator/sensors.sha256"
    pins = {}
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        tag = "sw" + name[5:9]
        if tag in TAGS:
            pins[tag] = root / name
            check_hash(pins[tag], digest)
    if pins.keys() != TAGS.keys():
        raise ValueError("Missing pinned sensor file name")
    return pins


def decimal(text):
    try:
        number = D(text)
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


@dataclass(frozen=True)
class Row:
    key: int
    t: D
    rec: str
    role: int
    marks: tuple


def read_rows(file):
    rows = defaultdict(list)
    with file.open(encoding="utf-8-sig", newline="") as stream:
        for key, r in enumerate(csv.DictReader(stream), 2):
            tag, t = r["Tag"], decimal(r["TsTo"])
            if t is None or tag not in TAGS and tag not in {a for a, _ in PAIRS.values()}:
                continue
            role = int(r["Whale"]) if r["Whale"].isdigit() else 0
            if decimal(r["Focal"]) != (1 if role == 1 else 0):
                role = 0
            gaps = []
            n = int(r["nClicks"]) if r["nClicks"].isdigit() else 1
            for k in range(1, min(n, 41)):
                gap = decimal(r[f"ICI{k}"])
                if gap is None or gap <= 0:
                    break
                gaps.append(gap)
            rows[tag].append(Row(key, t, r["REC"], role, tuple(accumulate(gaps, initial=t))))
    return {tag: sorted(rr, key=lambda r: (r.t, r.key)) for tag, rr in rows.items()}


class Timeline:
    def __init__(self, rows, excluded=()):
        self.starts = Counter(r.t for r in rows)
        self.marks = sorted((mark, r.key) for r in rows for mark in r.marks)
        self.times = [mark for mark, _ in self.marks]
        self.scope = defaultdict(list)
        for row in rows:
            self.scope["rec", row.rec].append(row.t)
            if row.key in excluded:
                continue
            if row.role == 1:
                self.scope["own"].append(row.t)
            elif row.role > 1:
                self.scope["remote"].append(row.t)
                self.scope[row.rec, row.role].append(row.t)

    def competing(self, start, stop, key):
        first = bisect_left(self.times, start)
        last = bisect_right(self.times, stop)
        return any(other != key for _, other in self.marks[first:last])

    def prefix(self, row):
        q = row.t + 3
        marks = row.marks[:bisect_right(row.marks, q)]
        gaps = tuple(b-a for a, b in pairwise(marks))
        if len(gaps) < 2 or min(gaps) < D(".015") or marks[-1] > q - D(".50"):
            return None
        if self.starts[row.t] > 1 or any(
            self.competing(mark-TOL, min(mark+TOL, q), row.key) for mark in marks
        ):
            return None
        return gaps, marks[-1]

    def activity(self, row):
        t = row.t
        values = []
        for scope in ("own", "remote", (row.rec, row.role)):
            times = self.scope[scope]
            end, begin = bisect_left(times, t), bisect_left(times, t-20)
            values.extend((end-bisect_left(times, t-5), end-begin,
                           float(t-times[end-1]) if end > begin else 20.0))
        for scope in ("own", "remote"):
            times = self.scope[scope]
            values.append(bisect_right(times, t+3)-bisect_left(times, t)-(scope == "remote"))
        excerpt = self.scope["rec", row.rec]
        count = bisect_left(excerpt, t)
        values.extend((math.log1p(count), math.log1p(float(t-excerpt[0])) if count else 0.0))
        return values


@dataclass(frozen=True)
class Cue:
    row: Row
    previous: int
    gaps: tuple
    x: float
    history: tuple


def acoustic_candidates(rows, counts, timeline=None):
    timeline = Timeline(rows) if timeline is None else timeline
    earlier = defaultdict(list)
    cues = []
    for row in rows:
        if row.role <= 1 or not row.rec:
            counts["other_rows"] += 1
            continue
        counts["remote_rows"] += 1
        result = timeline.prefix(row)
        if result is None:
            counts["bad_prefix"] += 1
            continue
        gaps, last = result
        history = earlier[row.rec, row.role, len(gaps)]
        for candidate, past, end in reversed(history):
            if candidate.t < row.t - D("32.5"):
                break
            if candidate.t+3 <= row.t and D(".25") <= row.t-end <= 30:
                span, old_span = sum(gaps), sum(past)
                ratio = sum(abs(a/span-b/old_span) for a, b in zip(gaps, past))/2
                pace = (len(gaps)+1, math.log(float(span)), math.log(float(old_span)),
                        math.log1p(float(row.t-end)))
                cues.append(Cue(row, candidate.key, gaps, float(ratio),
                                (*timeline.activity(row), *pace)))
                break
        if not cues or cues[-1].row != row:
            counts["no_history"] += 1
        history.append((row, gaps, last))
    return cues


class Sensor:
    def __init__(self, pin, release, threshold):
        mat = loadmat(pin, variable_names=("p", "pitch", "fs"), squeeze_me=True)
        self.fs = D(str(mat["fs"]))
        self.depth, self.pitch = mat["p"], mat["pitch"]
        if self.fs not in (10, D("12.5")) or self.depth.shape != self.pitch.shape:
            raise ValueError(f"Unexpected sensor layout: {pin.name}")
        supported = np.flatnonzero(np.isfinite(self.depth) & (self.depth > threshold))
        if release is not None:
            supported = supported[supported < math.ceil((release-30)*self.fs)]
        self.lo, self.hi = (int(supported[0]), int(supported[-1])) if len(supported) else (0, -1)

    def i(self, t):
        return math.floor(t*self.fs)

    def valid(self, start, end, pitch=False):
        a, b = self.i(start), self.i(end)
        if not self.lo <= a <= b <= self.hi or not np.isfinite(self.depth[a:b+1]).all():
            return False
        return not pitch or np.isfinite(self.pitch[a:b+1]).all()

    def slope(self, start, end):
        values = self.depth[self.i(start):self.i(end)+1]
        axis = np.arange(len(values)) - (len(values)-1)/2
        return float(self.fs) * float(axis @ values / (axis @ axis))

    def history(self, t):
        q = t+3
        if not self.valid(t-20, q, pitch=True) or min(self.depth[self.i(t)], self.depth[self.i(q)]) < 2:
            return None
        a, b = self.i(t-D(".25")), self.i(q)
        da, pa, db, pb = self.depth[a], self.pitch[a], self.depth[b], self.pitch[b]
        slopes = [self.slope(e-4, e) for e in (t-D(".25"), t-D("4.25"),
                                                t-D("8.25"), t-D("12.25"), q)]
        slopes.extend((self.slope(q-2, q), self.slope(q-4, q-2)))
        s0, s1, _, _, sq, now, prev = slopes
        return ((da, pa, db, pb, db-da, pb-pa, pa-self.pitch[self.i(t-D("4.25"))],
                 *slopes, abs(s0-s1), abs(sq-s0), abs(now-prev)), s0, abs(s0-s1), abs(sq-s0))

    def target(self, t, v0):
        q = t+3
        if not self.valid(q, q+D("4.5")):
            return None
        return self.slope(q+D(".5"), q+D("4.5"))-v0


@dataclass(frozen=True)
class Case:
    tag: str
    cue: Cue
    features: tuple
    v0: float
    dx: float
    recent: float
    prechange: float
    backward: object
    future_competition: bool


def cases_for(tag, rows, sensor, counts, shift=D(0), excluded=(), prefix_check=False):
    timeline = Timeline(rows, excluded)
    cues = acoustic_candidates(rows, counts, timeline)
    next_t = D("-Infinity")
    cases = []
    for cue in cues:
        t = cue.row.t
        h = sensor.history(t+shift)
        if h is None:
            counts["bad_sensor_history"] += 1
            continue
        if t < next_t:
            counts["spacing"] += 1
            continue
        next_t = t+8
        counts["issued"] += 1
        features, v0, recent, prechange = h
        dx = sensor.target(t+shift, v0)
        if dx is None:
            counts["censored"] += 1
            continue
        counts["complete"] += 1
        back_t = t-11
        backward = None
        if (back_h := sensor.history(back_t)) is not None:
            bf, bv, br, bp = back_h
            bd = sensor.target(back_t, bv)
            if bd is not None:
                backward = (bf+cue.history, bd, bv, br, bp)
        after = bisect_right(timeline.times, t+3)
        later = timeline.competing(timeline.times[after], t+D("7.5"), cue.row.key) if after < len(timeline.times) else False
        cases.append(Case(tag, cue, features+cue.history, v0, dx, recent, prechange, backward, later))
        if prefix_check:
            q = t+3
            truncated = [replace(r, marks=r.marks[:bisect_right(r.marks, q)]) for r in rows if r.t <= q]
            replay = acoustic_candidates(truncated, Counter())
            assert next(item for item in replay if item.row.key == cue.row.key) == cue, (
                f"Future mark changed cue {cue.row.key}"
            )
    return cases


def fold_masks(tags):
    masks = []
    for tag in sorted(set(tags)):
        wearer = TAGS[tag][1]
        test = tags == tag
        train = ~test if wearer is None else np.asarray([TAGS[k][1] != wearer for k in tags])
        if len(set(tags[train])) < 3:
            return None
        masks.append((train, test))
    return masks


def ridge(x, y, w, z):
    mean = np.average(x, axis=0, weights=w)
    centered = x - mean
    variance = np.average(centered**2, axis=0, weights=w)
    std = np.sqrt(np.where(np.ptp(x, axis=0) == 0, 0, variance))
    valid = std > 0
    scaled = np.divide(centered, std, out=np.zeros_like(centered), where=valid)
    ybar = np.average(y, weights=w)
    normal = scaled.T @ (w[:, None]*scaled) + 10*np.eye(x.shape[1])
    coefficients = np.linalg.solve(normal, scaled.T @ (w*(y-ybar)))
    test = np.divide(z-mean, std, out=np.zeros_like(z), where=valid)
    return np.maximum(ybar + test @ coefficients, 0), coefficients[-1]


def mean_dates(values, tags):
    return float(np.mean([np.mean(values[tags == tag]) for tag in sorted(set(tags))]))


class Panel:
    def __init__(self, cases):
        self.cases = cases
        self.tags = np.asarray([c.tag for c in cases])
        self.x = np.asarray([c.features for c in cases])
        self.y = np.abs([c.dx for c in cases])
        self.cue = np.asarray([c.cue.x for c in cases])
        self.folds = fold_masks(self.tags)
        self.weights = []
        for train, _ in self.folds or ():
            count = Counter(self.tags[train])
            self.weights.append(np.asarray([sum(train)/(len(count)*count[t]) for t in self.tags[train]]))

    def predict(self, cue=None, add=True):
        x = np.column_stack((self.x, self.cue if cue is None else cue)) if add else self.x
        predicted = np.empty(len(self.cases))
        slopes = {}
        for (train, test), weights in zip(self.folds, self.weights):
            predicted[test], coeff = ridge(x[train], self.y[train], weights, x[test])
            slopes[str(self.tags[test][0])] = float(coeff)
        return predicted, slopes

    def loss(self, pred):
        return mean_dates((self.y-pred)**2, self.tags)

    def summary(self):
        rival, _ = self.predict(add=False)
        rhythm, coeff = self.predict()
        losses = (self.y-rival)**2-(self.y-rhythm)**2
        return rival, rhythm, {
            "rival": self.loss(rival), "rhythm": self.loss(rhythm),
            "persistence": self.loss(0), "recent": self.loss([c.recent for c in self.cases]),
            "gain": mean_dates(losses, self.tags), "coefficients": coeff,
            "dates": {tag: float(np.mean(losses[self.tags == tag])) for tag in coeff},
            "worse": int(np.sum(losses < 0)), "ties": int(np.sum(losses == 0)),
        }


def eligible(cases):
    counts = Counter(c.tag for c in cases)
    high = Counter(c.tag for c in cases if c.cue.x >= .03)
    return {k for k, n in counts.items() if n >= 10 and 2 <= high[k] <= n-2}


def loss_subset(panel, rival, rhythm, mask):
    if not np.any(mask):
        return {"n": 0, "dates": 0}
    y, tags = panel.y[mask], panel.tags[mask]
    a, b = (mean_dates((y-p[mask])**2, tags) for p in (rival, rhythm))
    return {"n": len(y), "dates": len(set(tags)), "rival": a, "rhythm": b,
            "percent": 100*(a-b)/a if a else None}


def strata(panel, rival, rhythm, classification=None):
    v0 = np.asarray([c.v0 for c in panel.cases]) if classification is None else classification
    return {group: {**loss_subset(panel, rival, rhythm, condition),
                    "signed_change": mean_dates(np.asarray([c.dx for c in panel.cases])[condition],
                                                panel.tags[condition]) if np.any(condition) else None}
            for group, condition in {"rise": v0 <= -.10, "descent": v0 >= .10, "slow": abs(v0) < .10}.items()}


def backward_control(cases):
    available = Counter(c.tag for c in cases if c.backward is not None)
    common = [c for c in cases if c.backward is not None and available[c.tag] >= 5]
    if len({c.tag for c in common}) < 5 or fold_masks(np.asarray([c.tag for c in common])) is None:
        return {"available": dict(available), "resolved": False}
    back = [replace(c, features=c.backward[0], dx=c.backward[1], v0=c.backward[2],
                    recent=c.backward[3], prechange=c.backward[4]) for c in common]
    values = []
    for group in (common, back):
        panel = Panel(group)
        rival, rhythm, summary = panel.summary()
        values.append({"n": len(group), "dates": len(set(panel.tags)),
                       "percent": 100*summary["gain"]/summary["rival"],
                       "strata": strata(panel, rival, rhythm, np.asarray([c.v0 for c in common]))})
    return {"available": dict(available), "resolved": True, "forward": values[0], "backward": values[1]}


def rotation(panel, rival, observed):
    groups = defaultdict(list)
    for i, c in enumerate(panel.cases):
        groups[c.tag, c.cue.row.rec, c.cue.row.role, len(c.cue.gaps)+1].append(i)
    blocks = [indices for _, indices in sorted(groups.items())]
    movable = [i for idx in blocks if len(set(panel.cue[idx])) >= 2 for i in idx]
    dates = len(set(panel.tags[movable]))
    rng = random.Random(211223)
    count = 0
    for _ in range(499):
        cue = panel.cue.copy()
        for idx in blocks:
            shift = rng.randrange(len(idx))
            cue[idx] = np.roll(panel.cue[idx], shift)
        trial, _ = panel.predict(cue)
        count += mean_dates((panel.y-rival)**2-(panel.y-trial)**2, panel.tags) >= observed
    return {"movable": len(movable), "dates": dates, "tail": (1+count)/500,
            "resolved": len(movable) >= 30 and dates >= 4}


def pair_links(left, right, offset):
    right_times = [r.t for r, _ in right]
    edges = []
    for r, gaps in left:
        start = bisect_left(right_times, r.t+offset-D(".1"))
        stop = bisect_right(right_times, r.t+offset+D(".1"))
        for peer, g in right[start:stop]:
            if len(gaps) == len(g) and all(abs(a-b) <= TOL for a, b in zip(gaps, g)):
                edges.append((r, peer))
    degree = Counter(row.key for edge in edges for row in edge)
    return ({a.key: b for a, b in edges if degree[a.key] == degree[b.key] == 1},
            {a.key for a, _ in edges})


def acoustic_audit(rows, panel, rival, rhythm):
    totals, confirmed, affected, updated = {}, set(), set(), list(panel.cases)
    for tag, (peer, offset) in PAIRS.items():
        left, right = rows[tag], rows[peer]
        def valid(entries):
            timeline = Timeline(entries)
            return [(r, result[0]) for r in entries if (result := timeline.prefix(r)) is not None]

        left_valid, right_valid = valid(left), valid(right)
        links, ambiguous = pair_links(left_valid, right_valid, offset)
        double = {r.key for r in left if r.role == 1 and r.key in links and links[r.key].role == 1}
        counts = Counter()
        history = Timeline(left, double)
        for i, c in enumerate(panel.cases):
            if c.tag != tag:
                continue
            key = c.cue.row.key
            if key in links:
                role = links[key].role
                counts["wearer" if role == 1 else "remote" if role > 1 else "unknown_credit"] += 1
                if role == 1:
                    confirmed.add(key)
            else:
                counts["ambiguous" if key in ambiguous else "unlinked"] += 1
            if double:
                revised = tuple(history.activity(c.cue.row))
                revised = c.features[:17] + revised + c.features[-4:]
                if revised != c.features:
                    affected.add(key)
                    updated[i] = replace(c, features=revised)
        keys = {c.cue.row.key for c in panel.cases if c.tag == tag}
        totals[tag] = {"marks": dict(counts), "double_own": len(double),
                       "largest_decoy_count": max(len(pair_links(left_valid, right_valid, offset+s)[0].keys() & keys)
                                                 for s in range(-10, 11) if s)}
    subset = loss_subset(panel, rival, rhythm, np.asarray([c.cue.row.key in confirmed for c in panel.cases]))
    conflict = Panel(updated).summary()[2]["gain"] if affected else None
    return {"pairs": totals, "linked_score": subset, "changed_histories": len(affected), "conflict_gain": conflict}


def run(retag, sensor_root, details=None):
    check_hash(retag, RETAG)
    files = sensor_paths(sensor_root)
    rows = read_rows(retag)
    counts, cases, input_sensors = {}, [], {}
    for tag, (_, _, release) in TAGS.items():
        counts[tag] = Counter()
        sensor = Sensor(files[tag], release, 5)
        input_sensors[tag] = sensor
        cases.extend(cases_for(tag, rows[tag], sensor, counts[tag], prefix_check=True))
    selected = eligible(cases)
    primary = [c for c in cases if c.tag in selected]
    result = {"funnel": counts, "eligible_dates": sorted(selected), "primary_rows": len(primary),
              "complete_rows": len(cases), "verdict": "inconclusive"}
    panel = Panel(primary)
    if len(selected) < 6 or len(primary) < 80 or panel.folds is None:
        return result
    rival, rhythm, summary = panel.summary()
    result.update(summary)
    gain, baseline = summary["gain"], summary["rival"]
    result["percent"] = 100*gain/baseline
    result["strata"] = strata(panel, rival, rhythm)
    result["already_changing"] = sum(c.prechange >= .1 for c in primary)
    result["remaining"] = loss_subset(panel, rival, rhythm, np.asarray([c.prechange < .1 for c in primary]))
    result["future_competition"] = sum(c.future_competition for c in primary)
    omissions = {}
    for skip in sorted(selected):
        remaining = Panel([c for c in primary if c.tag != skip])
        omissions[skip] = remaining.summary()[2]["gain"] if remaining.folds is not None else None
    values = np.asarray([g for g in omissions.values() if g is not None])
    se = float(np.sqrt((len(values)-1)/len(values)*np.sum((values-values.mean())**2))) if len(values) > 1 else None
    result.update({"omissions": omissions, "jackknife_se": se,
                   "interval": [gain-1.96*se, gain+1.96*se] if se is not None else None,
                   "largest_date": min(selected, key=lambda tag: (-sum(c.tag == tag for c in primary), TAGS[tag][0]))})
    result["backward"] = backward_control(primary)
    result["rotation"] = rotation(panel, rival, gain)
    result["acoustic"] = acoustic_audit(rows, panel, rival, rhythm)
    result["sensor_sensitivity"] = {}
    for name, offset, threshold in (("minus_0.1", D("-.1"), 5), ("plus_0.1", D(".1"), 5), ("20m", D(0), 20)):
        alternate = []
        for tag in sorted(selected):
            sensor = input_sensors[tag] if threshold == 5 else Sensor(files[tag], TAGS[tag][2], threshold)
            alternate.extend(cases_for(tag, rows[tag], sensor, Counter(), offset))
        check = Panel(alternate)
        result["sensor_sensitivity"][name] = {"n": len(alternate), "dates": len(set(check.tags)),
                                               "gain": check.summary()[2]["gain"] if check.folds else None}
    gates = {
        "relative_gain": result["percent"] >= 1,
        "date_majority": sum(v > 0 for v in summary["dates"].values()) > len(selected)/2,
        "slope_majority": sum(v > 0 for v in summary["coefficients"].values()) > len(selected)/2,
        "simple": summary["rhythm"] < min(summary["persistence"], summary["recent"]),
        "omissions": all(v > 0 for v in values),
        "rotation": result["rotation"]["tail"] <= .05,
        "backward": result["backward"]["resolved"] and result["backward"]["forward"]["percent"] >
                     max(0, result["backward"]["backward"]["percent"]),
    }
    if result["rotation"]["resolved"] and result["backward"]["resolved"] and len(omissions) == len(values):
        result["verdict"] = "candidate" if all(gates.values()) else "retire"
    result["gates"] = gates
    if details is not None:
        with details.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("tag", "current_row", "previous_row", "rhythm_difference", "observed",
                             "history", "rhythm", "gain", "rhythm_worse"))
            for c, y, a, b in zip(primary, panel.y, rival, rhythm):
                loss = (y-a)**2-(y-b)**2
                writer.writerow((c.tag, c.cue.row.key, c.cue.previous, c.cue.x, y, a, b, loss, loss < 0))
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("retag", type=Path)
    cli.add_argument("sensor_dir", type=Path)
    cli.add_argument("--details", type=Path)
    args = cli.parse_args()
    print(json.dumps(run(args.retag, args.sensor_dir, args.details), indent=2))
