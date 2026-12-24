"""T-536 paired Euler versus longitudinal returning roll."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_CEILING
from hashlib import file_digest, sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import pairwise, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation


EXP = Path(__file__).resolve().parents[1]
TAGS = "106a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b".split()
PINS = {
    "frame-qc/files.tsv": "6fbcdbfe1206de33110a96be663a8aa88d1ad541a325c8f7a4bfd9b9216c5a42",
    "behaviour-labels/deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    "behaviour-labels/bouts.csv": "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7",
    "roll_return.py": "601635e47d3da33cbf490808f691f6e5d8627551a4568a815242b7944429160f",
}
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def pin(path, digest):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Wrong input version: {path.name}")
    return path


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def parent_code():
    path = pin(EXP / "roll_return.py", PINS["roll_return.py"])
    spec = spec_from_file_location("roll_return", path)
    module = module_from_spec(spec)
    # Read and execute the pinned source directly, with no .pyc write.
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def calls_by_tag(path, parent):
    result = defaultdict(list)
    for line, row in enumerate(rows(pin(path, RETAG)), 2):
        tag = row["Tag"][2:]
        if tag not in TAGS:
            continue
        count = int(row["nClicks"])
        gaps = tuple(D(row[f"ICI{k}"]) for k in range(1, min(count, 41)))
        pulse = [v for k in range(1, 41)
                 if (v := D(row[f"IPI{k}"] or 0)).is_finite() and 0 < v != 65535]
        result[tag].append(parent.Call(
            line, row["REC"], row["Name"], D(row["Focal"]), row["Whale"],
            D(row["TsTo"]), count, gaps, median(pulse) if len(pulse) >= 3 else None))
    return result


def day(tag):
    return date(2000 + int(tag[2:4]), 1, 1) + timedelta(days=int(tag[5:8]) - 1)


def joint_steps(rotation, roll):
    relative = rotation[:-1].inv() * rotation[1:]
    if np.any(relative.magnitude() >= np.pi - 1e-8):
        return None
    euler = (np.diff(roll) + np.pi) % (2 * np.pi) - np.pi
    axial = relative.as_rotvec()[:, 0]
    return np.rad2deg(np.column_stack((euler, axial)))


def travel(degrees):
    positive = np.maximum(degrees, 0).sum(axis=0)
    negative = np.maximum(-degrees, 0).sum(axis=0)
    return np.log1p(np.minimum(positive, negative)), np.log1p(positive + negative)


def plants():
    start = Rotation.from_euler("y", -60, degrees=True)
    for axis in ["z", "x"]:
        increments = Rotation.from_euler(axis, [5, -5] * 4, degrees=True)
        poses = [start]
        for increment in increments:
            poses.append(poses[-1] * increment)
        rotation = Rotation.concatenate(poses)
        roll = rotation.as_euler("ZYX")[:, 2]
        returned = np.expm1(travel(joint_steps(rotation, roll))[0])
        print("plant", axis, *[f"{v:.9f}" for v in returned])
        if axis == "z":
            assert returned[0] > 1e-9 and abs(returned[1]) < 1e-9
        else:
            np.testing.assert_allclose(returned, 20, atol=1e-9, rtol=0)


def window(trace, q, acoustic):
    if q < 80 or q + 40 >= len(trace):
        return None, "range"
    native = trace[q-80:q+41]
    if not np.isfinite(native).all():
        return None, "nonfinite"
    depth, head, pitch, roll = native[::5].T
    pose = Rotation.from_euler("ZYX", np.column_stack((head, -pitch, roll)))
    steps = joint_steps(pose, roll)
    if steps is None:
        return None, "pi"
    older, _ = travel(steps[:8])
    recent, absolute = travel(steps[8:16])
    target, _ = travel(steps[16:])
    nuisance = [np.sin(roll[16]), np.cos(roll[16]), pitch[16],
                depth[16], depth[16] - depth[8], *acoustic]
    features = np.column_stack((older, recent, absolute,
                                np.broadcast_to(nuisance, (2, len(nuisance)))))
    return (features, target, np.max(np.abs(native[:, 2])) <= np.pi/3), None


def stable_position(bouts, earliest, latest):
    for lo, hi in bouts:
        if lo <= earliest < hi:
            earliest = hi
            if latest < earliest:
                return True
        elif lo > earliest:
            return False
    return False


@dataclass
class Pair:
    tag: str
    day: date
    name: str
    ids: tuple
    q: int
    f: int
    flag: bool
    windows: dict
    ok: bool


def collect(args):
    parent = parent_code()
    manifest = pin(EXP / "frame-qc/files.tsv", PINS["frame-qc/files.tsv"])
    pin_by_tag = {c[0][5:9]: c[:2] for line in manifest.read_text().splitlines()
                  if (c := line.split("\t"))}
    name = "behaviour-labels/deployments.csv"
    bounds = {r["tag"][5:]: r for r in rows(pin(EXP / name, PINS[name]))}
    name = "behaviour-labels/bouts.csv"
    bouts = defaultdict(list)
    for row in rows(pin(EXP / name, PINS[name])):
        if row["tag_position"] == "ok":
            bouts[row["tag"][5:]].append((D(row["start_s"]), D(row["end_s"])))
    annotate = calls_by_tag(args.retag, parent)
    losses = Counter()
    variants = Counter()
    collected = []
    for tag in TAGS:
        filename, digest = pin_by_tag[tag]
        trace_source = loadmat(pin(args.sensors / filename, digest),
                               variable_names=["fs", "p", "head", "pitch", "roll"],
                               squeeze_me=True)
        if trace_source["fs"] != 10:
            raise ValueError(f"Unexpected sample rate: {filename}")
        trace = np.column_stack([trace_source[k] for k in ["p", "head", "pitch", "roll"]])
        start = int(bounds[tag]["on_whale_s"]) + 30
        end = min(int(bounds[tag]["off_whale_s"])-30, D(len(trace)-1)/10,
                  parent.STOP.get(tag, float("inf"))-30)
        calls = sorted(annotate[tag], key=lambda c: (c.start, c.line))
        starts = Counter(c.start for c in calls)
        ok_bouts = sorted(bouts[tag])
        for a, b in pairwise(calls):
            reason = parent.reason(a, b, starts)
            if reason:
                losses[reason] += 1
                continue
            if min(a.ipi, b.ipi) < 2:
                losses["pulse_floor"] += 1
                continue
            if min(*a.gaps, *b.gaps)*120000 < 1:
                losses["tiny_gap"] += 1
                continue
            end_b = b.start + sum(b.gaps)
            if a.start-13 < start or end_b+5 >= end:
                losses["attachment"] += 1
                continue
            if any(parent.possible_copy(c, calls) for c in (a, b)):
                losses["copy"] += 1
                continue
            q = int((10*a.start).to_integral_value(rounding=ROUND_CEILING))-41
            f = int(10*end_b)+1
            context = list(map(float, [*a.gaps[:2], *b.gaps[:2], a.n, b.n,
                                       b.start-a.start, a.role == b.role]))
            assert D(q+40)/10 < a.start <= end_b < D(f)/10
            windows = {}
            for label, tick in (("earlier", q), ("forward", f), ("minus1", q-10), ("minus2", q-20)):
                item, reason = window(trace, tick, context)
                if tick-80 < start*10 or tick+40 >= end*10:
                    item, reason = None, "attachment"
                windows[label] = item
                if reason:
                    variants[label, reason] += 1
            if windows["earlier"] is None or windows["forward"] is None:
                losses["joint_coverage"] += 1
                continue
            collected.append(Pair(tag, day(filename), a.wearer, (a.line, b.line), q, f,
                                  abs(a.ipi-b.ipi) > D(".05"), windows,
                                  stable_position(ok_bouts, D(q-80)/10, D(f+40)/10)))
    print("exclusions", dict(sorted(losses.items())))
    print("unreadable windows", dict(sorted(variants.items())))
    return collected


def membership(pairs):
    dates = sorted({r.day for r in pairs})
    groups = {d: d for d in dates}
    names = defaultdict(set)
    for pair in pairs:
        name = pair.name.strip()
        names[pair.day].add(name if name and name != "UNID" else "UNID")
    for a, b in product(dates, repeat=2):
        if a < b and ((b-a).days <= 3 or names[a] & names[b]):
            retired, retained = sorted((groups[a], groups[b]), reverse=True)
            groups = {d: retained if group == retired else group for d, group in groups.items()}
    print("groups", " ".join(f"{d}:{groups[d]}" for d in dates))
    print("ambiguous tag dates", sum(len(labels) > 1 for labels in names.values()))
    return groups


def ridge(x, y, weight, test):
    weight = weight / weight.sum()
    mean = weight @ x
    spread = np.sqrt(weight @ (x-mean)**2)
    spread[spread < 1e-10] = 1
    norm = (x-mean)/spread
    center = weight @ y
    coefs = np.linalg.solve((norm.T*weight) @ norm + .10 * np.eye(x.shape[1]),
                            norm.T @ (weight*(y-center)))
    return center + ((test-mean)/spread) @ coefs, coefs[-1]


class Study:
    def __init__(self, pairs, groups, which):
        self.dates = np.array([r.day.isoformat() for r in pairs])
        self.groups = np.array([groups[r.day].isoformat() for r in pairs])
        self.flags = np.array([r.flag for r in pairs], float)
        self.x = np.stack([r.windows[which][0] for r in pairs])
        self.y = np.stack([r.windows[which][1] for r in pairs])
        self.date_masks = {d: self.dates == d for d in np.unique(self.dates)}
        self.weights = np.array([1/self.date_masks[d].sum() for d in self.dates])
        self.folds = [self.groups == g for g in np.unique(self.groups)]

    def losses(self, flags):
        pred = np.empty((len(self.y), 2, 3))
        pred[:, :, 0] = self.x[:, :, 1]
        slopes = []
        for test in self.folds:
            train = ~test
            signs = []
            for g in range(2):
                x = self.x[:, g]
                x_flag = np.column_stack((x, flags))
                for j, data in enumerate((x, x_flag), 1):
                    pred[test, g, j], slope = ridge(data[train], self.y[train, g],
                                                   self.weights[train], data[test])
                signs.append(slope)
            slopes.append(signs)
        return (pred-self.y[:, :, None])**2, np.array(slopes)

    def summarize(self, errors):
        means = np.average(errors, axis=0, weights=self.weights)
        if np.min(means[:, 1]) <= 0:
            raise ValueError("Undefined normalization: nonpositive baseline MSE")
        gains = (means[:, 1]-means[:, 2])/means[:, 1]
        return means, gains, gains[0]-gains[1]

    def support(self):
        return (len(self.y), int(self.flags.sum()), len(self.date_masks),
                sum(np.ptp(self.flags[mask]) > 0 for mask in self.date_masks.values()),
                len(self.folds))

    def control(self, gains, gap):
        rng = np.random.default_rng(536)
        euler_high = gap_high = 1
        locations = [np.flatnonzero(m) for m in self.date_masks.values()]
        for _ in range(999):
            flags = self.flags.copy()
            for ix in locations:
                if len(ix) > 1:
                    flags[ix] = np.roll(flags[ix], rng.integers(1, len(ix)))
            _, null_gain, null_gap = self.summarize(self.losses(flags)[0])
            euler_high += null_gain[0] >= gains[0]
            gap_high += null_gap >= gap
        return euler_high/1000, gap_high/1000


def enough(support):
    return support[0] >= 100 and support[3] >= 6 and support[4] >= 5


def report(label, pairs, groups, which):
    pairs = [r for r in pairs if r.windows[which] is not None]
    if len({groups[r.day] for r in pairs}) < 2:
        print(label, "insufficient groups", len(pairs))
        return
    study = Study(pairs, groups, which)
    errors, slopes = study.losses(study.flags)
    means, gains, gap = study.summarize(errors)
    n, flagged, dates, mixed, folds = study.support()
    print(label, "support", n, flagged, dates, mixed, folds,
          "G", *[f"{g:.9f}" for g in gains], "D", f"{gap:.9f}",
          "negative slopes", *(slopes < 0).sum(axis=0),
          "support_floor", enough(study.support()))
    if label == "nominal":
        return study, errors, slopes, means, gains, gap


def private_details(path, pairs, errors, contrasts):
    if path is None:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["date", "row_a", "row_b", "flag", "euler_persist", "euler_base", "euler_flag",
                         "axial_persist", "axial_base", "axial_flag", "paired_saving"])
        for pair, err, value in zip(pairs, errors, contrasts, strict=True):
            writer.writerow([pair.day, *pair.ids, int(pair.flag), *err.ravel(), value])


def disjoint(pairs):
    ends = {}
    used = set()
    for pair in pairs:
        if pair.q-80 > ends.get(pair.tag, -1) and used.isdisjoint(pair.ids):
            ends[pair.tag] = pair.f+40
            used.update(pair.ids)
            yield pair


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensors", required=True, type=Path)
    parser.add_argument("--retag", required=True, type=Path)
    parser.add_argument("--details", type=Path, help="optional private CSV")
    args = parser.parse_args()
    plants()
    pairs = collect(args)
    groups = membership(pairs)
    nominal = report("nominal", pairs, groups, "earlier")
    if nominal is None:
        return
    study, errors, slopes, means, gains, gap = nominal
    ledger = "".join(f"{r.day},{r.ids[0]},{r.ids[1]},{int(r.flag)}\n" for r in pairs)
    print("nominal row SHA-256", sha256(ledger.encode("ascii")).hexdigest())
    raw_savings = errors[:, :, 1] - errors[:, :, 2]
    normalized = raw_savings / means[:, 1]
    contrasts = normalized[:, 0] - normalized[:, 1]
    print("mean MSE euler then axial (persistence baseline flag)", *[f"{x:.9f}" for x in means.flat])
    private_details(args.details, pairs, errors, contrasts)
    by_group = defaultdict(float)
    for d, mask in study.date_masks.items():
        delta = contrasts[mask].mean()
        print("date", d, mask.sum(), int(study.flags[mask].sum()),
              *[f"{v:.9f}" for v in normalized[mask].mean(axis=0)], f"{delta:.9f}")
        by_group[study.groups[mask][0]] += delta
    values = np.array(list(by_group.values()))
    exceed = sum(sign @ values >= values.sum()-1e-12
                 for sign in map(np.array, product((1, -1), repeat=len(values))))
    print("group D sums", " ".join(f"{g}:{v:.9f}" for g, v in by_group.items()))
    print("descriptive sign tail", exceed, "/", 2**len(values))
    print("zero slopes", *(slopes == 0).sum(axis=0))
    omissions = []
    if len(by_group) >= 3:
        for omit in sorted(set(groups.values())):
            subset = Study([r for r in pairs if groups[r.day] != omit], groups, "earlier")
            omissions.append(subset.summarize(subset.losses(subset.flags)[0])[2])
            print("omit", omit, f"{omissions[-1]:.9f}")
        radius = 1.96*np.sqrt((len(omissions)-1)*np.var(omissions))
        print("omission range", f"{min(omissions):.9f}", f"{max(omissions):.9f}",
              "jackknife", f"{gap-radius:.9f}", f"{gap+radius:.9f}")
    else:
        radius = float("inf")
    euler_tail, gap_tail = study.control(gains, gap)
    print("rotation tails Euler D", euler_tail, gap_tail)
    euler_recurs = gains[0] >= .03 and 3*sum(slopes[:, 0] < 0) >= 2*len(slopes) and euler_tail <= .05
    sensitive = gains[1] <= gains[0]/2 and gap >= .02 and gap_tail <= .05 and min(omissions, default=-1) > 0
    retains = gains[1] >= .03 and 3*sum(slopes[:, 1] < 0) >= 2*len(slopes) and gap+radius < .02
    if not enough(study.support()):
        verdict = "insufficient support"
    elif euler_recurs and sensitive:
        verdict = "material coordinate sensitivity"
    elif euler_recurs and retains:
        verdict = "replacement did not explain a material share"
    else:
        verdict = "unresolved sensitivity"
    print("verdict", verdict)
    report("forward", pairs, groups, "forward")
    report("minus1", pairs, groups, "minus1")
    report("minus2", pairs, groups, "minus2")
    report("level", [r for r in pairs if r.windows["earlier"][2] and r.windows["forward"][2]], groups, "earlier")
    report("omit091a", [r for r in pairs if r.tag != "091a"], groups, "earlier")
    report("position_ok", [r for r in pairs if r.ok], groups, "earlier")
    report("disjoint", list(disjoint(pairs)), groups, "earlier")


if __name__ == "__main__":
    main()
