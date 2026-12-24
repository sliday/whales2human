"""Recount T-536's nominal cases and fit both models with a second implementation."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING
from hashlib import file_digest, sha256
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat


EXP = Path(__file__).resolve().parents[1]
FILES = [
    "sw14_106aprh10.mat", "sw14_119aprh10.mat", "sw15_061bprh10.mat",
    "sw15_078aprh10.mat", "sw15_085aprh10.mat", "sw15_090aprh10.mat",
    "sw15_091aprh10.mat", "sw15_097aprh10.mat", "sw15_100aprh10.mat",
    "sw16_103aprh10.mat", "sw16_115bprh10.mat",
]
OLD_LIMITS = {"106a": 30625, "119a": 33440, "061b": 26800, "078a": 35570, "085a": 34230}


def checked(path, digest):
    with path.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == digest, path.name
    return path


def candidates(csv_path):
    calls = defaultdict(list)
    with checked(csv_path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            if tag not in {p[5:9] for p in FILES}:
                continue
            count = int(r["nClicks"])
            gaps = [Decimal(r[f"ICI{i}"]) for i in range(1, min(count, 41))]
            ipi = [Decimal(r[f"IPI{i}"] or 0) for i in range(1, 41)]
            ipi = [v for v in ipi if v.is_finite() and v > 0 and v != 65535]
            calls[tag].append((Decimal(r["TsTo"]), line, r["REC"], Decimal(r["Focal"]),
                               count, gaps, median(ipi) if len(ipi) >= 3 else None,
                               r["Whale"], r["Name"]))
    return calls


def interval(call):
    t, _, _, _, _, gaps, *_ = call
    return t + sum(gaps)


def copy_of_focal(c, all_calls):
    return any(f[3] == 1 and abs(f[0]-c[0]) <= Decimal(".1") and f[4] == c[4]
               and all(abs(g-h) <= Decimal(".002") for g, h in zip(c[5], f[5], strict=True))
               for f in all_calls)


def acoustic_pair(a, b, counts, all_calls):
    ta, _, ra, fa, na, ga, ia, *_ = a
    tb, _, rb, fb, nb, gb, ib, *_ = b
    return (counts[ta] == counts[tb] == 1
            and ra == rb and fa == fb == 0 and 3 <= na <= 41 and 3 <= nb <= 41
            and all(gap*120000 >= 1 for gap in ga+gb)
            and tb-ta <= 8 and interval(a) < tb
            and ia is not None and ia >= 2 and ib is not None and ib >= 2
            and max(abs(ga[0]-gb[0]), abs(ga[1]-gb[1])) <= Decimal(".020")
            and not copy_of_focal(a, all_calls) and not copy_of_focal(b, all_calls))


def frame(h, p, r):
    ch, cp, cr = np.cos((h, -p, r))
    sh, sp, sr = np.sin((h, -p, r))
    return np.array([[ch*cp, ch*sp*sr-sh*cr, ch*sp*cr+sh*sr],
                     [sh*cp, sh*sp*sr+ch*cr, sh*sp*cr-ch*sr],
                     [-sp, cp*sr, cp*cr]])


def measure(trace, q, lower, upper, acoustic):
    if q-80 < lower*10 or q+40 >= upper*10 or q+40 >= len(trace):
        return None
    if not np.all(np.isfinite(trace[q-80:q+41])):
        return None
    native = trace[q-80:q+41:5]
    posture = [frame(*fields[1:]) for fields in native]
    axes = []
    for first, last in zip(posture[:-1], posture[1:], strict=True):
        step = first.T @ last
        skew = np.array([step[2, 1]-step[1, 2], step[0, 2]-step[2, 0],
                         step[1, 0]-step[0, 1]])/2
        sin_angle = float(np.linalg.norm(skew))
        angle = np.arctan2(sin_angle, (np.trace(step)-1)/2)
        if angle >= np.pi-1e-8:
            return None
        axes.append(0 if sin_angle == 0 else angle*skew[0]/sin_angle)
    diff = np.diff(native[:, 3])
    euler = (diff+np.pi) % (2*np.pi)-np.pi
    result = []
    for increments in [euler, axes]:
        segments = np.rad2deg(increments).reshape(3, 8)
        positive = np.sum(np.clip(segments, 0, None), axis=1)
        negative = np.sum(np.clip(-segments, 0, None), axis=1)
        returned = np.log1p(np.minimum(positive, negative))
        _, _, pitch, roll = native[16]
        features = [*returned[:2], np.log1p(positive[1]+negative[1]),
                    np.sin(roll), np.cos(roll), pitch, native[16, 0],
                    native[16, 0]-native[8, 0], *acoustic]
        result.append((features, returned[-1]))
    return result


def read_inputs(sensors, table):
    manifest = checked(EXP / "frame-qc/files.tsv",
                       "6fbcdbfe1206de33110a96be663a8aa88d1ad541a325c8f7a4bfd9b9216c5a42")
    digests = dict(line.split("\t")[:2] for line in manifest.read_text().splitlines())
    with checked(EXP / "behaviour-labels/deployments.csv",
                 "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee").open(
        encoding="utf-8", newline=""
    ) as f:
        attached = {r["tag"][5:]: (int(r["on_whale_s"])+30, int(r["off_whale_s"])-30)
                    for r in csv.DictReader(f)}
    csv_calls = candidates(table)
    samples = []
    for filename in FILES:
        tag = filename[5:9]
        d = datetime.strptime(filename[2:8], "%y_%j").date()
        mat = loadmat(checked(sensors / filename, digests[filename]),
                      variable_names=("fs", "p", "head", "pitch", "roll"))
        assert mat["fs"].item() == 10
        trace = np.hstack([mat[k] for k in ("p", "head", "pitch", "roll")])
        lower, end = attached[tag]
        upper = min(end, OLD_LIMITS.get(tag, end), Decimal(len(trace)-1)/10)
        sequence = sorted(csv_calls[tag])
        counts = Counter(v[0] for v in sequence)
        for a, b in zip(sequence[:-1], sequence[1:], strict=True):
            if not acoustic_pair(a, b, counts, sequence):
                continue
            end_b = interval(b)
            if a[0]-13 < lower or end_b+5 >= upper:
                continue
            before = int((a[0]*10).to_integral_value(rounding=ROUND_CEILING)) - 41
            after = int((end_b*10).to_integral_value(rounding=ROUND_FLOOR)) + 1
            vars_ = [float(v) for v in (*a[5][:2], *b[5][:2], a[4], b[4], b[0]-a[0], a[7] == b[7])]
            response = measure(trace, before, lower, upper, vars_)
            if response is None or measure(trace, after, lower, upper, vars_) is None:
                continue
            cue = abs(a[6]-b[6]) > Decimal(".05")
            samples.append((d, a[1], b[1], cue, a[8].strip() or "UNID", response))
    return samples


def components(samples):
    day_names = defaultdict(set)
    for day, _, _, _, name, _ in samples:
        day_names[day].add(name)
    remaining = set(day_names)
    components = []
    while remaining:
        component = {min(remaining)}
        remaining -= component
        while True:
            neighbors = {other for other in remaining
                         if any(abs((other-d).days) <= 3 or day_names[other] & day_names[d]
                                for d in component)}
            if not neighbors:
                break
            component |= neighbors
            remaining -= neighbors
        components.append(component)
    return components


def least_squares(train, target, test, weights):
    weights = weights/weights.sum()
    mean = np.sum(train*weights[:, None], axis=0)
    delta = train-mean
    scale = np.sqrt(np.sum(delta**2*weights[:, None], axis=0))
    scale[scale < 1e-10] = 1
    x = np.column_stack((np.ones(len(train)), delta/scale))
    adjustment = np.diag([0]+[np.sqrt(.10)]*train.shape[1])
    root = np.sqrt(weights)
    coef = np.linalg.lstsq(np.vstack((x*root[:, None], adjustment)),
                           np.r_[target*root, np.zeros(adjustment.shape[0])], rcond=None)[0]
    return coef[0] + (test-mean)/scale @ coef[1:]


def losses(samples, g, folds):
    x = np.asarray([v[-1][g][0] for v in samples])
    y = np.asarray([v[-1][g][1] for v in samples])
    all_dates = [v[0] for v in samples]
    counts = Counter(all_dates)
    weights = np.asarray([1/counts[d] for d in all_dates])
    cue = np.asarray([v[3] for v in samples], dtype=float)
    augmented = np.column_stack((x, cue))
    pred = np.empty((len(samples), 3))
    pred[:, 0] = x[:, 1]
    for group in folds:
        test = np.asarray([d in group for d in all_dates])
        train = ~test
        pred[test, 1] = least_squares(x[train], y[train], x[test], weights[train])
        pred[test, 2] = least_squares(augmented[train], y[train], augmented[test], weights[train])
    return np.sum((pred-y[:, None])**2*weights[:, None], axis=0)/len(counts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sensors", required=True, type=Path)
    ap.add_argument("--retag", required=True, type=Path)
    args = ap.parse_args()
    samples = read_inputs(args.sensors, args.retag)
    folds = components(samples)
    h = sha256("".join(f"{d},{a},{b},{int(flag)}\n"
                       for d, a, b, flag, *_ in samples).encode("ascii")).hexdigest()
    summary = np.stack([losses(samples, i, folds) for i in range(2)])
    gains = 1-summary[:, 2]/summary[:, 1]
    gap = gains[0]-gains[1]
    print("nominal", len(samples), sum(v[3] for v in samples), len(folds))
    print("nominal row SHA-256", h)
    print("mean MSE euler then axial (persistence baseline flag)", *[f"{x:.9f}" for x in summary.flat])
    print("G", *[f"{x:.9f}" for x in gains], "D", f"{gap:.9f}")


if __name__ == "__main__":
    main()
