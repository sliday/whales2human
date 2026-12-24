"""T02 exploratory forecast of the next marked role, conditional on a mark."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
from statistics import median

import numpy as np


DIGESTS = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
)
EPS = 1e-9


def read(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Release checksum mismatch: {Path(path).name}")
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def iso(value):
    day, month, year = value.replace("/", "-").split("-")
    return f"{year}-{int(month):02d}-{int(day):02d}"


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    bout: str
    start: float
    n: int
    gaps: tuple
    ipis: tuple
    wearer: bool
    role: int
    idn: str
    disputed: bool = False

    @property
    def clicks(self):
        times = [self.start]
        for gap in self.gaps[:self.n - 1]:
            if gap <= 0:
                break
            times.append(times[-1] + gap)
        return times

    @property
    def end(self):
        clicks = self.clicks
        return clicks[-1] if len(clicks) == self.n else math.inf


def calls(paths):
    retag, historic, dialogues = (read(p, d) for p, d in zip(paths, DIGESTS, strict=True))
    historic_dates = {r["codaNUM2018"]: iso(r["Date"]) for r in historic}
    sections = defaultdict(set)
    for r in dialogues:
        if r["REC"].startswith("sw061b"):
            sections[r["REC"][:6], Fraction(r["TsTo"])].add(r["REC"])
    all_calls, votes = [], defaultdict(Counter)
    for line, r in enumerate(retag, 2):
        tag, rec = r["Tag"], r["REC"]
        if rec == "sw061b00":
            rec, = sections[tag, Fraction(r["TsTo"])]
        n = int(r["nClicks"])
        focal = r["Focal"]
        role = int(float(r["Whale"] or 0))
        if focal not in ("0", "0.0", "1", "1.0") or (role == 1) != (focal in ("1", "1.0")):
            role = 0
        wearer = focal in ("1", "1.0")
        all_calls.append(Call(line, tag, rec, r["Bout"], float(r["TsTo"]), n,
                              tuple(float(r[f"ICI{k}"] or 0) for k in range(1, 41)),
                              tuple(float(r[f"IPI{k}"] or 0) for k in range(1, min(n, 40) + 1)),
                              wearer, role, r["IDN"]))
        d = historic_dates.get(r["codaNUM2018"])
        if d:
            votes[tag][d] += 1
    dates = {}
    for tag, by_date in votes.items():
        choices = by_date.most_common()
        if len(choices) > 1 and choices[0][1] == choices[1][1]:
            raise ValueError(f"No modal date for {tag}")
        dates[tag] = choices[0][0]
    inventory = {c.tag for c in all_calls}
    if inventory != dates.keys():
        raise ValueError("Date inventory differs from S19A inventory")
    focal_groups = defaultdict(list)
    for c in all_calls:
        if c.wearer:
            focal_groups[dates[c.tag], c.n].append(c)
    for same_day in focal_groups.values():
        for i, a in enumerate(same_day):
            for b in same_day[i + 1:]:
                if a.tag != b.tag and all(abs(x - y) <= .002 + EPS for x, y in zip(a.gaps, b.gaps)):
                    a.disputed = b.disputed = True
    return all_calls, dates


def competing(a, times, marks):
    """Only compare click marks that the recorder could already have received."""
    return any(abs(p - q) <= .002 + EPS
               for c in marks if c.row != a.row
               for q in c.clicks if q <= times[-1] + .002 + EPS
               for p in times)


def issue(a, front, wearers):
    """Issue from the prefix of the recording through the decision time."""
    if not a.bout or a.role <= 1 or not wearers:
        return "source", None
    if a.disputed or len(a.clicks) < 3:
        return "prefix", None
    t = a.clicks[2] + .100
    if any(c.row != a.row and a.start <= c.start <= t + EPS for c in front):
        return "start by issue", None
    past = [c for c in front if c.start < a.start and c.bout == a.bout]
    earlier_a = next((c for c in reversed(past) if c.role == a.role), None)
    earlier_b = [c for c in past if c.role == 1 and t - c.start <= 60 + EPS]
    if not earlier_a or len(earlier_b) < 2 or earlier_b[-1].end >= a.start - EPS:
        return "insufficient history", None
    b0, b1 = earlier_b[-2:]
    if (any(c.disputed or not c.role for c in past if t - c.start <= 30 + EPS)
            or any(c.disputed for c in (earlier_a, b0, b1))
            or b1.start - b0.start <= EPS):
        return "ambiguous history", None
    if len(earlier_a.clicks) < 3 or earlier_a.clicks[2] >= a.start - EPS:
        return "unavailable earlier prefix", None
    if competing(a, a.clicks[:3], front) or competing(earlier_a, earlier_a.clicks[:3], front):
        return "competing prefix", None
    ag, ap = a.gaps[:2], earlier_a.gaps[:2]
    repeat = all(.8 * p - EPS <= g <= 1.25 * p + EPS for g, p in zip(ag, ap))
    recency = t - b1.start
    period = b1.start - b0.start
    windows = [[c for c in (*past, a) if t - c.start <= width + EPS] for width in (10, 30)]
    counts = [sum(c.role == role if role == 1 else c.role > 1 for c in w)
              for w in windows for role in (1, 2)]
    run = 1
    for c in reversed(past):
        if c.role != a.role:
            break
        run += 1
    features = [*map(math.log, (*ag, *ap)),
                *map(math.log1p, (t - earlier_a.start, recency, period, abs(recency - period),
                                  *counts, run, len(past) + 1, t - past[0].start)),
                past[-1].role == a.role, past[-1].role == 1]
    ipi_a = [i for i in a.ipis[:3] if i > 0]
    ipi_b = [i for i in b1.ipis if i > 0]
    far = len(ipi_a) >= 2 and len(ipi_b) >= 2 and abs(median(ipi_a) - median(ipi_b)) > .10 + EPS
    return "issued", (features, int(repeat), bool(far), earlier_a.row, b0.row, b1.row)


def extract(paths):
    all_calls, dates = calls(paths)
    by_rec, wearers = defaultdict(list), defaultdict(set)
    for c in all_calls:
        by_rec[c.tag, c.rec].append(c)
        if c.wearer and c.idn:
            wearers[c.tag].add(c.idn)
    tally, issued, inventory = Counter(), [], []
    for (tag, rec), stream in sorted(by_rec.items()):
        stream.sort(key=lambda c: (c.start, c.row))
        inventory.append((dates[tag], tag, rec, len(stream), len({c.bout for c in stream})))
        for a in stream:
            if a.wearer:
                continue
            t = a.clicks[2] + .100 if len(a.clicks) >= 3 else a.start
            front = [c for c in stream if c.start <= t + EPS]
            reason, fields = issue(a, front, len(wearers[tag]) == 1)
            tally[reason] += 1
            if fields is None:
                continue
            # Zero out every gap whose click had not arrived at the decision.
            after = [c for c in stream if c.start > t + EPS]
            masked = {}
            for c in front:
                seen = sum(p <= t + EPS for p in c.clicks)
                masked[c.row] = replace(c, gaps=c.gaps[:seen - 1], ipis=c.ipis[:seen])
            # The original reported length is preserved so truncation cannot
            # make a prior coda appear complete when it was still clicking.
            assert issue(masked[a.row], list(masked.values()),
                         len(wearers[tag]) == 1) == (reason, fields)
            next_call = after[0] if after else None
            target = None
            if not next_call or next_call.start > t + 4 + EPS or next_call.bout != a.bout:
                unknown = "no next mark in episode and horizon"
            elif len(after) > 1 and after[1].start - next_call.start <= EPS:
                unknown = "next mark tied"
            elif next_call.disputed or not next_call.role:
                unknown = "next mark ambiguous"
            else:
                unknown = ""
                target = int(next_call.role == 1)
            key = (tag, rec, a.bout, a.role)
            issued.append(dict(day=dates[tag], key=key, cue=a.row, at=t, x=fields[0],
                               repeat=fields[1], far=fields[2], history=fields[3:],
                               target=target, next=next_call.row if next_call else None,
                               unknown=unknown))
    return issued, tally, inventory, len(all_calls), sum(c.disputed for c in all_calls)


def predict(train_x, train_y, train_days, test_x):
    days, index, n = np.unique(train_days, return_inverse=True, return_counts=True)
    weights = 1 / n[index]
    center = np.average(train_x, weights=weights, axis=0)
    spread = np.sqrt(np.average(np.square(train_x - center), weights=weights, axis=0))
    spread[spread < 1e-12] = 1
    x = np.column_stack((np.ones(len(train_x)), (train_x - center) / spread))
    penalty = np.diag([0.] + [1.] * train_x.shape[1])
    b = np.zeros(x.shape[1])
    for _ in range(40):
        p = 1 / (1 + np.exp(-np.clip(x @ b, -30, 30)))
        step = np.linalg.solve(x.T @ ((weights * p * (1 - p))[:, None] * x) + penalty,
                               x.T @ (weights * (train_y - p)) - penalty @ b)
        b += step
        if abs(step).max() < 1e-10:
            break
    z = b[0] + ((test_x - center) / spread) @ b[1:]
    return 1 / (1 + np.exp(-np.clip(z, -30, 30))), b[-1]


def score(rows, values=None):
    days = np.array([r["day"] for r in rows])
    x = np.array([r["x"] for r in rows])
    y = np.array([r["target"] for r in rows])
    cue = [r["repeat"] for r in rows] if values is None else values
    aug = np.column_stack((x, cue))
    contrasts, predictions = {}, {}
    if len(set(days)) < 2:
        return contrasts, predictions
    for day in sorted(set(days)):
        test = days == day
        if len(set(y[~test])) != 2:
            continue
        base, _ = predict(x[~test], y[~test], days[~test], x[test])
        full, slope = predict(aug[~test], y[~test], days[~test], aug[test])
        contrasts[day] = (float(np.mean((base - y[test]) ** 2)),
                          float(np.mean((full - y[test]) ** 2)), float(slope))
        predictions.update((r["cue"], (float(p), float(q)))
                           for r, p, q in zip(np.array(rows, dtype=object)[test], base, full))
    return contrasts, predictions


def gain(scores):
    return float(np.mean([a - b for a, b, _ in scores.values()])) if scores else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("retag", "historical", "dialogues"):
        parser.add_argument(path)
    parser.add_argument("--dump", help="Write an audit file to a private path")
    args = parser.parse_args()
    issued, tally, inventory, total, disputed = extract((args.retag, args.historical, args.dialogues))
    groups = defaultdict(list)
    for r in issued:
        groups[r["key"]].append(r)
    scored = [r for r in issued if r["target"] is not None]
    scores, predictions = score(scored)
    support = Counter((r["day"], r["repeat"], r["target"]) for r in issued)
    print("rows, tags, dates, REC views, disputed:", total, len({v[1] for v in inventory}),
          len({v[0] for v in inventory}), len(inventory), disputed)
    print("issue dispositions:", dict(sorted(tally.items())))
    print("unknown:", dict(sorted(Counter((r["repeat"], r["unknown"]) for r in issued if r["unknown"]).items())))
    print("date: nonrepeat other/wearer/unknown; repeat other/wearer/unknown; Brier and slope")
    for day in sorted({v[0] for v in inventory}):
        print(day, [[support[day, cue, y] for y in (0, 1, None)] for cue in (0, 1)], scores.get(day))
    largest_day = max(Counter(r["day"] for r in scored).items(), key=lambda kv: (kv[1], kv[0]))[0]
    drop = gain(score([r for r in scored if r["day"] != largest_day])[0])
    far_rows = [r for r in scored if r["far"]]
    far_gain = gain(score(far_rows)[0]) if far_rows else None
    print("gain, without largest date, IPI-separated count/gain:", gain(scores), largest_day, drop,
          len(far_rows), far_gain)
    deltas = np.array([a - b for a, b, _ in scores.values()])
    if len(deltas):
        sims = np.random.default_rng(1498).choice(deltas, size=(10000, len(deltas))).mean(axis=1)
        print("fixed-date contrast resampling 95%:", np.quantile(sims, (.025, .975)).tolist())
    rotated = [{}, {}]
    for group in groups.values():
        if len({r["repeat"] for r in group}) < 2:
            continue
        for mapping, k in zip(rotated, (-1, 1)):
            for i, r in enumerate(group):
                mapping[r["cue"]] = group[(i + k) % len(group)]["repeat"]
    movable = [r for r in scored if r["cue"] in rotated[0]]
    print("movable count, real / earlier / later gain:", len(movable), gain(score(movable)[0]),
          *(gain(score(movable, [m[r["cue"]] for r in movable])[0]) for m in rotated))
    if args.dump:
        with Path(args.dump).open("w", encoding="utf-8", newline="\n") as file:
            json.dump(dict(views=inventory, issued=issued, probabilities=predictions), file, indent=2)
            file.write("\n")


if __name__ == "__main__":
    main()
