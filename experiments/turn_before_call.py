"""Forecast which tag receives the next caller credit, conditional on a shared opening."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

NS = 10**9
STEP = NS // 10
PAIRS = [
    ("2014-04-29", "sw119a", "sw119b", -1870160400000, "TBB"),
    ("2015-03-19", "sw078a", "sw078c", -2466838300000, "FORK"),
    ("2015-03-31", "sw090a", "sw090b", -1449754300000, "FORK"),
    ("2015-04-01", "sw091a", "sw091b", -2000202000000, "TBB"),
]
RELEASE = {"sw078a": 35600, "sw090b": 32485, "sw119a": 33470, "sw119b": 31620}
RETAGS = "dswp-2014-2016-retagged-maor-2025.csv"


class Call(NamedTuple):
    row: int
    tag: str
    rec: str
    start: int
    end: int
    gaps: tuple
    wearer: bool

    @property
    def fifth(self):
        return self.start + sum(self.gaps[:4])


class Event(NamedTuple):
    day: str
    group: str
    rows: tuple
    time: int
    left: bool
    full: bool
    clear: bool
    level: bool
    inputs: np.ndarray
    turns: tuple


def calls(path):
    def ns(t):
        return round(Decimal(t or "0")*NS)

    table = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if not any(tag[:5] == left[:5] for _, left, *_ in PAIRS):
                continue
            start = ns(row["TsTo"])
            gaps = tuple(ns(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"])))
            wearer = row["Focal"] == "1.0" if "Focal" in row else row["Whale"] == "1"
            table[tag].append(Call(i, tag, row["REC"], start, start+ns(row["Duration"]), gaps, wearer))
    return table


def matches(a, b, full=False):
    x, y = (a.gaps, b.gaps) if full else (a.gaps[:4], b.gaps[:4])
    return (len(x) == len(y) and (full or (len(x) == 4 and min(x+y) > 0))
            and all(abs(i-j) < 2_000_000 for i, j in zip(x, y)))


def links(table, left, right, offset):
    pairs = [(a, b) for a in table[left] for b in table[right]
             if abs(b.start-a.start-offset) <= NS//2 and matches(a, b)]
    counts = Counter(mark.row for pair in pairs for mark in pair)
    return [(a, b) for a, b in pairs if counts[a.row] == counts[b.row] == 1]


def counterpart(a, other):
    found = [b for b in other[a.tag] if b.rec == a.rec and abs(b.start-a.start) <= 5_000_000 and matches(a, b)]
    return found[0] if len(found) == 1 else None


def disputed(mark, table):
    return any(b.wearer and matches(mark, b, full=True) for tag, rows in table.items()
               if tag != mark.tag and tag[:5] == mark.tag[:5] for b in rows)


def history(table, motion, tag, t):
    depth, pitch, head, _ = motion[tag]
    i = (t-1)//STEP
    prior = [c for c in table[tag] if c.start < t]
    ages = [(t-c.start)/NS for c in prior if c.wearer and c.start >= t-30*NS]
    clear = all(c.end <= t-3*STEP for c in prior)
    level = max(abs(pitch[i-14:i+1])) < np.pi/3
    grid = i + np.arange(-60, 1, 10)[:, None] + np.arange(-4, 1)
    axis = (np.cos(pitch[grid])*np.exp(1j*head[grid])).mean(axis=1)
    turns = 100*abs((axis[:-1].conj()*axis[1:]).imag)
    z, old = (np.median(depth[j-4:j+1]) for j in (i, i-20))
    x = [sum(a <= 5 for a in ages), len(ages), min(ages, default=30), z, pitch[i],
         z-old, pitch[i]-pitch[i-20], turns[:-1].mean()]
    return x, turns[::-1], clear, level


def events(root):
    hashes = dict(line.split()[::-1] for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines())

    def checked(name, key=None):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[key or name]:
            raise ValueError(f"Check the release of {name}")
        return path

    table = calls(checked("S01/sperm-whale-dialogues.csv"))
    other = calls(checked("S22/"+RETAGS, "retagged/"+RETAGS))
    result = []
    for day, left, right, offset, group in PAIRS:
        motion = {}
        for tag in (left, right):
            path = checked(f"S06/sw{day[2:4]}_{tag[2:]}prh10.mat")
            fields = ["p", "pitch", "head", "roll", "A"]
            data = loadmat(path, squeeze_me=True, variable_names=fields+["fs"])
            if data["fs"] != 10:
                raise ValueError(f"Expected 10 Hz for {tag}")
            valid = np.isfinite(np.column_stack([data[k] for k in fields])).all(axis=1)
            if tag in RELEASE:
                valid[(RELEASE[tag]-30)*10:] = False
            motion[tag] = data["p"], data["pitch"], data["head"], valid
        primary = links(table, left, right, offset)
        second = links(other, left, right, offset)
        cuts = Counter()
        for a, b in primary:
            if a.wearer == b.wearer:
                cuts["both" if a.wearer else "neither"] += 1
                continue
            u, v = counterpart(a, other), counterpart(b, other)
            if (u, v) not in second or u.wearer != a.wearer or v.wearer != b.wearer:
                cuts["assignment"] += 1
                continue
            records = [(a, table), (b, table), (u, other), (v, other)]
            if any(c != m and m.start <= c.start <= m.fifth for m, source in records for c in source[m.tag]):
                cuts["competing"] += 1
                continue
            if any(disputed(m, source) for m, source in records if m.wearer):
                cuts["disputed"] += 1
                continue
            t = (min(a.start, b.start-offset)-NS//4)//(NS//2)*(NS//2)
            issue = {left: t, right: t+offset}
            if any(m.start <= issue[m.tag] or any(issue[m.tag] <= c.start < m.start for c in source[m.tag])
                   for m, source in records):
                cuts["intervening"] += 1
                continue
            covered = True
            for m in (a, b):
                valid = motion[m.tag][-1]
                lo, hi = (issue[m.tag]-1)//STEP-100, m.fifth//STEP+600
                covered &= lo >= 4 and hi < len(valid) and valid[lo:hi+1].all()
            if not covered:
                cuts["coverage"] += 1
                continue
            x, first, free_a, flat_a = history(table, motion, left, t)
            y, last, free_b, flat_b = history(table, motion, right, t+offset)
            full = matches(a, b, True) and matches(u, v, True)
            result.append(Event(day, group, (a.row, b.row, u.row, v.row), t, a.wearer, full,
                                free_a and free_b, flat_a and flat_b, np.array([x, y]), (first, last)))
            cuts["kept"] += 1
        print("selection", day, len(primary), dict(cuts))
    return sorted(result, key=lambda e: (e.day, e.time))


def predict(x, y, groups):
    p = np.empty(len(y))
    for group in np.unique(groups):
        test = groups == group
        scale = np.sqrt(np.mean(x[~test]**2, axis=0))
        z = x / np.where(scale > 0, scale, 1)
        train = z[~test]
        beta = np.linalg.solve(train.T @ train + 5*np.eye(x.shape[1]), train.T @ (y[~test]-0.5))
        p[test] = np.clip(0.5 + z[test] @ beta, 0.05, 0.95)
    return p


def recent_credit(counts, ages):
    observed = np.where(counts > 0, ages, np.inf)
    return (observed[:, 0] < observed[:, 1]) + 0.5*(observed[:, 0] == observed[:, 1])


def curve(d, p, y, weight, test):
    """Pool adjacent blocks until the fitted response to absolute contrast is monotone."""
    scale = np.sign(d)*p*(1-p)
    x, group = np.unique(abs(d), return_inverse=True)
    numerator = np.bincount(group, weights=weight*scale*(y-p))
    denominator = np.bincount(group, weights=weight*scale**2)
    blocks = []
    for level, n, z in zip(x, numerator, denominator):
        if not z:
            continue
        while blocks and blocks[-1][1]*z > n*blocks[-1][2]:
            level, add_n, add_z = blocks.pop()
            n += add_n
            z += add_z
        blocks.append((level, n, z))
    edges = [level for level, _, _ in blocks]
    fitted = np.clip([0.] + [n/z for _, n, z in blocks], 0, 1)
    return fitted[np.searchsorted(edges, abs(test), side="right")]


def share_check(label, share, y, groups, days, delta, old, weight):
    scale = share*(1-share)
    step = scale*delta
    linear = weight @ ((y-share)*step)
    square = weight @ step**2
    best = np.clip(linear/square, 0, 1) if square else 0
    optimum = curve(delta, share, y, weight, delta)
    held = np.empty_like(share)
    for group in np.unique(groups):
        test = groups == group
        held[test] = curve(delta[~test], share[~test], y[~test], weight[~test], delta[test])
    update = share+0.5*step
    predictions = np.column_stack((share, update, share-0.5*step, share+0.5*scale*old,
                                   share+best*step, share+np.sign(delta)*scale*optimum,
                                   share+np.sign(delta)*scale*held))
    errors = (predictions-y[:, None])**2
    loss = weight @ errors
    print("share check", label, len(y), "Brier", *loss, "best weight", best,
          "percent fixed, ceiling, held", *(100*(loss[0]-loss[[1, 5, 6]])/loss[0]))
    if label == "primary":
        for field in (days, groups):
            for name in np.unique(field):
                mask = field == name
                print("share breakdown", name, *np.average(errors[mask], weights=weight[mask], axis=0))
        for name, mask in (("tied", share == 0.5), ("switched", (share-0.5)*(update-0.5) < 0)):
            print(name, mask.sum(), "correct", ((update[mask]-0.5)*(y[mask]-0.5) > 0).sum())
        for name, mask in (("tied", share == 0.5), ("strict", share != 0.5)):
            print("contribution", name, weight[mask] @ (errors[mask, 0]-errors[mask, 1]))


def score(label, rows, details=False, by_date=False):
    days = np.array([e.day for e in rows])
    groups = days if by_date else np.array([e.group for e in rows])
    if len(set(groups)) < 2:
        print(label, len(rows), "insufficient groups")
        return
    y = np.array([e.left for e in rows], dtype=float)
    x = np.array([e.inputs for e in rows])
    contrast = x[:, 0]-x[:, 1]
    p = predict(contrast, y, groups)
    np.testing.assert_allclose(p, 1-predict(-contrast, 1-y, groups), atol=1e-12)
    counts = x[:, :, 1]
    share = (counts[:, 0]+1)/(counts.sum(axis=1)+2)
    recent = recent_credit(counts, x[:, :, 2])
    turns = np.array([e.turns for e in rows])
    q = turns/(10+turns)
    delta, old = (q[:, 1]-q[:, 0])[:, [0, -1]].T
    step = p*(1-p)*delta
    updated = p+0.5*step
    errors = (np.column_stack((np.full(len(rows), 0.5), share, recent, p, updated, p-0.5*step,
                               p+0.5*p*(1-p)*old))-y[:, None])**2
    masks = [days == day for day in np.unique(days)]
    weight = sum(mask/mask.sum() for mask in masks)/len(masks)
    gain = errors[:, 3]-errors[:, 4]
    base = weight @ errors[:, 3]
    linear, quadratic = weight @ ((y-p)*step), weight @ (step**2)
    best = np.clip(linear/quadratic, 0, 1) if quadratic else 0
    ceiling = 2*best*linear-best**2*quadratic
    print(label, len(rows), "Brier", *(weight @ errors), "saving", weight @ gain,
          "percent", 100*(weight @ gain)/base, "best weight", best, "best percent", 100*ceiling/base)
    if not by_date:
        share_check(label, share, y, groups, days, delta, old, weight)
    if label != "primary":
        return
    oracle = np.minimum((p-y)**2, (p+step-y)**2)
    print("hindsight per call", weight @ oracle, "best percent", 100*(base-weight @ oracle)/base)
    for m in masks:
        times = [r.time for r in rows if r.day == days[m][0]]
        print("date", days[m][0], m.sum(), "left", int(y[m].sum()), "adjacent under 1 s", sum(np.diff(times) < NS),
              "adjacent under 1.4 s", sum(np.diff(times) < 14*STEP),
              "Brier", *errors[m].mean(axis=0), "saving", gain[m].mean())
    print("wins losses ties", (gain > 0).sum(), (gain < 0).sum(), (gain == 0).sum())
    for i, row in enumerate(rows):
        if details or i in (gain.argmin(), gain.argmax()):
            print("case", *row.rows, row.time/NS, int(y[i]), p[i], delta[i], updated[i], gain[i])
    rng = np.random.default_rng(0)
    count = 0
    for _ in range(999):
        shifted = np.empty_like(delta)
        for m in masks:
            shifted[m] = np.roll(delta[m], rng.integers(m.sum()))
        error = (p+0.5*p*(1-p)*shifted-y)**2
        count += weight @ error <= base-weight @ gain+1e-14
    print("rotations at least as good", count, "of 999 fraction", (count+1)/1000)


def check_ties(rows, clean_rows):
    seen = set()
    run = 0
    ties, first = [], []
    for i, e in enumerate(rows):
        if not i or rows[i-1].day != e.day or e.time-rows[i-1].time > 60*NS:
            run += 1
        if e.inputs[0, 1] == e.inputs[1, 1]:
            ties.append(e)
            first.append(run not in seen)
            seen.add(run)
    if not ties:
        return
    x = np.array([e.inputs for e in ties])
    turns = np.array([e.turns for e in ties])
    actual = np.array([e.left for e in ties], int)
    choices = (1+np.sign(turns[:, 1]-turns[:, 0]))/2
    hits = 1-abs(choices-actual[:, None])
    for i, e in enumerate(ties):
        print("tie", e.day, *e.rows[:2], "L" if e.left else "R", int(x[i, 0, 1]), *turns[i, :, 0], hits[i, 0])
    print("tie hits at lags 0 to 5", *hits.sum(axis=0))
    average = (1+np.sign(x[:, 1, -1]-x[:, 0, -1]))/2
    recent = recent_credit(x[:, :, 1], x[:, :, 2])
    print("tie earlier mean, recent", *(sum(1-abs(a-actual)) for a in (average, recent)))
    clean = {e.rows for e in clean_rows}
    checks = {"empty": x[:, 0, 1] == 0, "positive": x[:, 0, 1] > 0, "first": first,
              "clean": [e.rows in clean for e in ties]}
    for attr in ("full", "clear", "level"):
        checks[attr] = [getattr(e, attr) for e in ties]
    for field in ("day", "group"):
        names = np.array([getattr(e, field) for e in ties])
        for name in np.unique(names):
            checks[name] = names == name
    for label, mask in checks.items():
        print("tie check", label, hits[mask, 0].sum(), "of", sum(mask))
    constant, rotations = 0, []
    for day, *_ in PAIRS:
        mask = np.array([e.day == day for e in ties])
        if mask.any():
            y = actual[mask]
            constant += max(y.sum(), len(y)-y.sum())
            rotations.append([sum(1-abs(np.roll(choices[mask, 0], k)-y)) for k in range(len(y))])
    scores = [sum(parts) for parts in product(*rotations)]
    print("tie constant by date", constant, "as good rotations", sum(s >= hits[:, 0].sum() for s in scores),
          "of", len(scores))


def main(root, details):
    rows = events(root)
    print("Brier order: half, share, recent, baseline, partner, self, earlier")
    print("Share order: share, partner, self, earlier, best weight, fitted curve, held curve")
    score("primary", rows, details)
    for day, *_ in PAIRS:
        score("omit "+day, [e for e in rows if e.day != day])
    for key in ("full", "clear", "level"):
        score(key, [e for e in rows if getattr(e, key)])
    score("omit example", [e for e in rows if e.rows[:2] != (1350, 1501)])
    apart = []
    for e in rows:
        if not apart or e.day != apart[-1].day or e.time-apart[-1].time >= 6*NS:
            apart.append(e)
    score("six seconds", apart)
    table = calls(root / "S01/sperm-whale-dialogues.csv")
    history_disputes = defaultdict(list)
    for day, left, right, offset, _ in PAIRS:
        for tag, lag in ((left, 0), (right, offset)):
            history_disputes[day].extend(c.start-lag for c in table[tag] if c.wearer and disputed(c, table))
    clean = [e for e in rows if not any(e.time-30*NS <= t < e.time for t in history_disputes[e.day])]
    score("clean history", clean)
    score("date holdout", rows, by_date=True)
    check_ties(rows, clean)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
