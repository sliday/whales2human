"""T-837. At an extrapolated coda start, does an actual arrival add information?"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

import numpy as np
import xlrd
from scipy.io import loadmat
from scipy.special import expit

S = 10**9  # integer ns for comparisons, not instrument precision
Q = S // 4
TOL = S // 500
DEV = "106a 114b 119b 061b 078a 085a 090b".split()
LATER = "091b 097a 100b 103a 115b 134a".split()
MAY = ["140", "143"]
# Release buffers as in recipient_pace.py. Each selected S19A tag has its own day.
STOP = dict(zip(DEV, [30655, 23390, 31620, 26830, 35600, 34260, 32485]))


def checked(root, name):
    for inventory in ("inputs.sha256", "recipient-pace.sha256", "sensor-shape.sha256"):
        for line in Path(__file__).with_name(inventory).read_text().splitlines():
            digest, key = line.split()
            if (("S04/" if inventory == "sensor-shape.sha256" else "") + key) == name:
                with (root / name).open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                        raise ValueError(f"Wrong release of {name}")
                return root / name
    raise ValueError(f"No digest for {name}")


def ns(x):
    return round(Decimal(str(x)) * S)


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    tag: str
    wearer: bool
    clicks: tuple
    valid: bool

    @property
    def start(self):
        return self.clicks[0]


def read(root, tags):
    """All views for credit checks, one timeline per selected REC or sheet."""
    days = {tag[:3] for tag in tags}
    calls = defaultdict(list)
    if days - set(MAY):
        with checked(root, "retag.csv").open(encoding="utf-8-sig", newline="") as f:
            for n, r in enumerate(csv.DictReader(f), 2):
                tag = r["Tag"][2:]
                if tag[:3] not in days:
                    continue
                b = float(r["Focal"]) == 1
                if b != (int(r["Whale"]) == 1) or r["REC"][:6] != r["Tag"]:
                    raise ValueError(f"Check roles at line {n}")
                size = int(float(r["nClicks"]))
                gaps = [ns(r[f"ICI{i}"]) for i in range(1, min(size, 41))]
                valid = 2 <= size <= 41 and all(g > 0 for g in gaps)
                clicks = tuple(accumulate(gaps, initial=ns(r["TsTo"])))
                calls[r["REC"]].append(Call(r["REC"], n, tag, b, clicks, valid))

    omit = {"sw140b_Coda_27", "sw143a_Coda_8"}
    if days & set(MAY):
        for inv in ("inputs.sha256", "sensor-shape.sha256"):
            for line in Path(__file__).with_name(inv).read_text().splitlines():
                name = Path(line.split()[1])
                rec = name.stem
                if name.suffix != ".xls" or rec[2:5] not in days or rec in calls:
                    continue
                file = checked(root, "S04/" + name.name)
                sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
                if not set(sheet.col_values(1)[1:]) <= {0, 1}:
                    omit.add(rec)
                    continue
                for j in range(1, sheet.nrows):
                    row = sheet.row_values(j)
                    clicks = tuple(ns(x) for x in row[4:] if x != "")
                    valid = len(clicks) >= 2 and all(np.diff(clicks) > 0)
                    calls[rec].append(Call(rec, j+1, rec[2:6], row[1] == 1, clicks, valid))
        omit.update(f"sw140b_Coda_{i}" for i in (19, 21, 26))
        print("May sheets excluded", *sorted(omit))

    doubles, clashes, invalid = set(), set(), set()
    peers = defaultdict(list)
    for seq in calls.values():
        seq.sort(key=lambda c: (c.start, c.row))
        marks = [(u, c) for c in seq for u in c.clicks]
        for c in seq:
            if not c.valid:
                invalid.add(c)
            if any(other != c and abs(c.start-u) <= TOL for u, other in marks):
                clashes.add(c)
            if c.wearer and len(c.clicks) >= 4 and c.valid:
                group = peers[c.tag[:3], len(c.clicks)]
                gaps = tuple(np.diff(c.clicks))
                for other, old in group:
                    if other.tag != c.tag and max(abs(x-y) for x, y in zip(gaps, old)) <= TOL:
                        doubles.update([c, other])
                group.append((c, gaps))
    print("All views, double credits / clashes / invalid", len(doubles), len(clashes), len(invalid))
    chosen = [seq for rec, seq in sorted(calls.items())
              if rec not in omit and (rec[2:6] in tags or rec[2:5] in tags)]
    return chosen, doubles | clashes | invalid


def sensors(root, tag):
    if tag in MAY:
        return None
    year = "14" if tag in DEV[:3] else ("16" if tag in LATER[3:] else "15")
    rate = 12.5 if tag == "134a" else 10
    path = checked(root, f"S06/sw{year}_{tag}prh{13 if rate == 12.5 else 10}.mat")
    data = loadmat(path, variable_names=["p", "pitch", "A", "fs"], squeeze_me=True)
    if data["fs"] != rate:
        raise ValueError(tag)
    x = np.column_stack((data["p"], data["pitch"], data["A"])).astype(float)
    if tag in STOP:
        x = x[:int(rate*(STOP[tag]-30))]
    return x, int(S/rate)


def motion(stream, t):
    if stream is None:
        return []
    x, step = stream
    i, j = (t-2*S)//step, t//step
    if i < 0 or j >= len(x) or not np.isfinite(x[i:j+1]).all():
        return None
    activity = np.sqrt(np.mean(np.sum(np.diff(x[i:j+1, 2:], axis=0)**2, axis=1)))
    return [np.log1p(max(x[j, 0], 0)), x[j, 1], *(x[j, :2]-x[i, :2]),
            np.log(max(1e-6, activity))]


@dataclass
class Trial:
    day: str
    rec: str
    anchors: tuple
    previous: int
    arrivals: tuple
    target: int
    y: bool
    reported: bool
    availability: tuple
    clean: bool
    history: list
    movement: list


def projections(a, counts):
    # A timer is set at the second start. Do not cancel on a new arrival.
    clocks = []
    for first, second in zip(a, a[1:]):
        counts["pairs"] += 1
        gap = second.start-first.start
        if 6*Q <= gap <= 8*S:
            clocks.append((second.start+gap, first, second))
        else:
            counts["period"] += 1
    last = None
    for p, first, second in sorted(clocks, key=lambda z: (z[0], z[2].row)):
        if last is not None and p-last < 2*Q:
            counts["overlap"] += 1
            continue
        last = p
        yield p, first, second


def features(a, b, gap, cutoff, t):
    """Only earlier marks. No coda lengths, endings or future A timestamps."""
    age = (t-b[-1].start)/S
    prior = (b[-1].start-b[-2].start)/S if len(b) > 1 else 4.
    clicks = [u for c in b for u in c.clicks if u <= t]
    return [gap/S, (cutoff-a[-1].start)/S, sum(c.start > cutoff-8*S for c in a),
            age, age**2, prior, len(b) > 1, abs(age-prior),
            (t-max(clicks))/S, sum(u > t-S for u in clicks),
            sum(c.start > t-8*S for c in b)]


def select(day, seq, bad, stream, counts, mode):
    a = [c for c in seq if not c.wearer]
    b = [c for c in seq if c.wearer]
    counts.update(excerpts=1, calls=len(seq), clicks=sum(len(c.clicks) for c in seq),
                  A=len(a), B=len(b), flagged=sum(c in bad for c in seq))
    for p, first, second in projections(a, counts):
        t = p-S if mode == "before" else p+2*Q
        cutoff = min(t, p-Q)
        past = [c for c in seq if t-16*S <= c.start <= t]
        slot = [c for c in a if p-Q < c.start <= p+Q]
        prev = [c for c in past if c.wearer]
        if not prev or t-prev[-1].start > 8*S:
            counts["no_recent_B"] += 1
            continue
        if t-prev[-1].start < S:
            counts["B_too_recent"] += 1
            continue
        if any(c in bad for c in [first, second, *past, *slot]):
            counts["quality"] += 1
            continue
        m = motion(stream, t)
        if m is None:
            counts["motion"] += 1
            continue
        old = [c for c in past if not c.wearer and c.start <= cutoff]
        x = features(old, prev, second.start-first.start, cutoff, t)
        seen = any(len(c.clicks) >= 3 and c.clicks[2]+S//10 <= t for c in slot)
        target = next((c for c in b if t < c.start <= t+8*S), None)
        if target is None and mode != "terminal":
            counts["no_follow"] += 1
        elif target in bad:
            counts["bad_target"] += 1
        else:
            counts["kept"] += 1
            two, three = (any(len(c.clicks) >= n and c.clicks[n-1] <= t for c in slot)
                          for n in (2, 3))
            before_b = any(len(c.clicks) >= 3 and target and c.clicks[2]+S//10 < target.start
                           for c in slot)
            clean = (not any(second.start < c.start <= p-Q for c in a)
                     and not any(p-Q <= u <= t for c in prev for u in c.clicks))
            yield Trial(day, first.rec, (first.row, second.row), prev[-1].row,
                        tuple(c.row for c in slot), target.row if target else 0,
                        bool(target and target.start <= t+2*Q), seen,
                        (two, three, seen, bool(before_b)), clean, x, m)


def fit(train, test, movement, flag):
    def design(rows):
        return np.array([r.history+(r.movement if movement else []) for r in rows], float)

    x, z = design(train), design(test)
    if flag is not None:
        x = np.column_stack((x, [flag(r) for r in train]))
    mean, sd = x.mean(0), x.std(0)
    sd[sd < 1e-10] = 1
    x = np.column_stack((np.ones(len(x)), (x-mean)/sd))
    y = np.array([r.y for r in train], float)
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0.] + [10.]*(len(beta)-1))
    for _ in range(60):
        p = expit(x @ beta)
        hess = (x.T * (p*(1-p))) @ x + penalty
        delta = np.linalg.solve(hess, x.T @ (p-y) + penalty @ beta)
        beta -= delta
        if max(abs(delta)) < 1e-10:
            break
    else:
        raise ArithmeticError("ridge fit failed to converge")
    slopes = beta[1:] / sd
    offset = beta[0] - mean @ slopes + z @ slopes[:z.shape[1]]
    return offset, slopes[-1] if flag else 0.


def diagnostics(test, x, y, base_loss, gain):
    available = np.array([r.availability for r in test])
    clean = np.array([r.clean for r in test])
    targets = {(r.rec, r.target) for r in test if r.clean}
    print("timing", test[0].day, "2 / 3 / report", *available[:, :3].sum(0),
          "hits incl report before B", *(available.T @ y).astype(int),
          "oracle ceiling", f"{(base_loss * y * available[:, 2]).mean():.8f}")
    print("clean", test[0].day, "n, flags, hits, targets, gain", clean.sum(),
          int(x[clean].sum()), int(y[clean].sum()), len(targets),
          f"{gain[clean].mean():.8f}" if clean.any() else "NA")


def score(train, test, movement, flag, rng, rows, audit):
    control, _ = fit(train, test, movement, None)
    offset, slope = fit(train, test, movement, flag)
    x = np.array([flag(r) for r in test], float)
    y = np.array([r.y for r in test], float)

    def loss(logits):
        return np.logaddexp(0, (1-2*y)*logits)

    update = offset+slope*x
    gain = loss(control)-loss(update)
    if audit:
        diagnostics(test, x, y, loss(control), gain)
    shuffled = np.tile(x, (999, 1))
    groups = defaultdict(list)
    for k, r in enumerate(test):
        groups[r.rec].append(k)
        if rows:
            print("row", r.day, r.rec, *r.anchors, r.previous, ",".join(map(str, r.arrivals)) or "-",
                  r.target, int(x[k]), int(y[k]), f"{expit(control[k]):.10f}",
                  f"{expit(update[k]):.10f}", f"{gain[k]:+.10f}", int(r.clean),
                  *map(int, r.availability))
    # Keep training fixed. Shift the test marks in clock order within each excerpt.
    for ix in groups.values():
        shift = rng.integers(len(ix), size=(999, 1))
        shuffled[:, ix] = x[ix][(np.arange(len(ix))-shift) % len(ix)]
    null = (loss(control)-loss(offset+slope*shuffled)).mean(axis=1)
    result = [len(y), x.sum(), x@y, y.sum(), loss(control).mean(), loss(update).mean(),
              gain.mean(), slope, (gain > 0).sum(), (gain < 0).sum(),
              np.any(shuffled != x, axis=0).sum()]
    return np.array(result), null


def evaluate(data, mode, omit=None, rows=False):
    rng = np.random.default_rng(173)
    print(mode, "omit", omit, "N flags flagged_hits hits base updated saved slope wins losses movable")
    flag = (lambda r: r.reported) if mode == "delayed" else (lambda r: bool(r.arrivals))
    for panel, days in [("dev", DEV), ("later", LATER), ("May", MAY)]:
        stats, shifts = [], []
        for day in days:
            if day == omit or not data.get(day):
                continue
            train = [r for d in DEV if d not in (day, omit) for r in data[d]]
            motion_fit = days != MAY and mode != "timing-only"
            result, null = score(train, data[day], motion_fit, flag, rng, rows,
                                 mode == "primary" and not omit)
            stats.append(result)
            shifts.append(null)
            print(day, *[f"{v:.8f}" if 4 <= i <= 7 else int(v) for i, v in enumerate(result)])
        if not stats:
            continue
        z = np.array(stats)
        gain = z[:, 6].mean()
        delete = (z[:, 6].sum()-z[:, 6])/(len(z)-1) if len(z) > 1 else np.array([np.nan])
        tail = (1 + sum(np.mean(shifts, axis=0) >= gain-1e-12))/1000
        print(panel, "totals", *z[:, :4].sum(0).astype(int),
              "mean", *[f"{v:.8f}" for v in z[:, 4:7].mean(0)],
              "omit range", f"{min(delete):.8f}", f"{max(delete):.8f}", "tail", tail,
              "pooled saving", f"{np.average(z[:, 6], weights=z[:, 0]):.8f}",
              "both arms", sum((z[:, 1] > 0) & (z[:, 1] < z[:, 0])))


def run(root, dev_only, rows):
    tags = DEV if dev_only else DEV+LATER+MAY
    seqs, bad = read(root, tags)
    trials = {}
    for tag in tags:
        stream = sensors(root, tag)
        for mode in ("primary", "before", "terminal"):
            data = trials.setdefault(mode, {})
            counts = Counter()
            data[tag] = [r for seq in seqs if seq[0].tag.startswith(tag)
                         for r in select(tag, seq, bad, stream, counts, mode)]
            print("gate", mode, tag, dict(counts))
            if mode == "primary":
                print("units", tag, "excerpts", len({r.rec for r in data[tag]}),
                      "targets", len({(r.rec, r.target) for r in data[tag]}))
    main = trials["primary"]
    evaluate(main, "primary", rows=rows)
    evaluate(main, "primary", omit=max(DEV, key=lambda d: len(main[d])))
    evaluate(trials["before"], "before")
    evaluate(trials["terminal"], "terminal")
    evaluate(main, "delayed")
    evaluate(main, "timing-only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--dev-only", action="store_true")
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(args.root, args.dev_only, args.rows)
