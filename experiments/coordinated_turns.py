"""Compare five simultaneous turns with the same turns paired at unequal times."""
import argparse
from collections import defaultdict
from math import log
from pathlib import Path
from runpy import run_path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

paired = run_path(str(Path(__file__).with_name("paired_motion.py")))
NS, STEP = paired["NS"], paired["STEP"]
Case = paired["Case"]


class Event(NamedTuple):
    case: Case
    time: int
    inputs: tuple
    same: float
    other: float
    steep: bool


def turns(head, pitch, start, count=5):
    samples = start + 10*np.arange(count+1)[:, None] + np.arange(-4, 1)
    axis = (np.cos(pitch[samples])*np.exp(1j*head[samples])).mean(axis=1)
    return 100*(axis[:-1].conj()*axis[1:]).imag


def matches(a, b):
    x, y = a[:, None], b[None, :]
    return np.sign(x*y)*np.minimum(abs(x), abs(y))


def compare(a, b):
    matched = matches(a, b)
    return matched.trace()/5, (matched.sum()-matched.trace())/20


EXAMPLE = (1350, 1501)


def chronology(call, t, shift, head, pitch):
    decision, first = (t-1)//STEP, (call.start-1)//STEP

    def ending(i):
        return turns(head, pitch, i-10, count=1)[0]

    if shift == 0:
        # Plot the selected example against the local first click on each tag.
        for i in range(first-19, decision+21):
            print("plot", call.tag, (i*STEP-call.start)/NS, ending(i))
    end = decision+20
    if ending(end) >= 0:
        print("no negative stretch", call.tag, shift)
        return
    while end > decision-80 and ending(end-1) < 0:
        end -= 1
    print("chronology", call.tag, shift, "censored", end == decision-80,
          "seconds from first and decision", (end*STEP-call.start)/NS, (end*STEP-t)/NS,
          "scores before first and decision", ending(first), ending(decision))


def example(a, b, time, motion, heads):
    for shift in range(-5, 6):
        chronology(a, time+shift*STEP, shift, heads[a.tag], motion[a.tag][1])
        if shift == 0:
            chronology(b, b.fifth, 0, heads[b.tag], motion[b.tag][1])
        scores = []
        for start in (-80, 10):
            pair = []
            for call, t in ((a, time+shift*STEP), (b, b.fifth)):
                pitch, head = motion[call.tag][1], heads[call.tag]
                i = (t-1)//STEP+start
                if start < 0 and (i+50)*STEP >= call.start:
                    raise ValueError("Earlier window includes the opening")
                pair.append(turns(head, pitch, i))
                if shift == 0:
                    window = slice(i-4, i+51)
                    step = (np.diff(head[window])+np.pi) % (2*np.pi)-np.pi
                    print("sequence", start, call.tag, *pair[-1], "peak pitch and step (degrees)",
                          np.degrees(abs(pitch[window]).max()), np.degrees(abs(step).max()))
            if shift == 0:
                table = matches(*pair)
                print("contributions", start, *(table.diagonal()-table.mean(axis=1))/4)
            same, other = compare(*pair)
            scores.extend((same, other, same-other))
        print("example shift", shift, "before and after", *scores)


def observations(root):
    calls, other, motion = paired["inputs"](root)
    cases = paired["select"](calls, other, motion)
    by_row = {c.row: c for rows in calls.values() for c in rows}
    heads = {}
    for day, left, right, _ in paired["PAIRS"]:
        for tag in (left, right):
            path = root / "S06" / f"sw{day[2:4]}_{tag[2:]}prh10.mat"
            heads[tag] = loadmat(path, squeeze_me=True, variable_names=["head"])["head"]

    def measure(case, shift, anchor):
        x, y = (by_row[i] for i in case.rows[:2])
        a, b = (x, y) if x.tag == case.caller else (y, x)
        time = a.start+case.lead+shift*STEP
        if case.rows[:2] == EXAMPLE and shift == anchor == 0:
            example(a, b, time, motion, heads)
        past, future, inputs, depths = [], [], [], []
        steep = False
        jumped = set()
        for call, t in ((a, time), (b, b.fifth)):
            depth, pitch, finite = motion[call.tag]
            head = heads[call.tag]
            i = (t-1)//STEP
            if i < 154 or i+70 >= len(finite) or not finite[i-150:i+71].all():
                return None, set()
            delta = np.diff(head[i-150:i+71])
            for step in np.flatnonzero(abs((delta+np.pi) % (2*np.pi)-np.pi) > np.pi/2):
                jumped.add((call.tag, i-150+step))
            j = i + anchor*10
            starts = sum(c.role == "W" and c.row != call.row and t+(anchor-10)*NS <= c.start < t+anchor*NS
                         for c in calls[call.tag])
            past.append(turns(head, pitch, j-50))
            future.append(turns(head, pitch, j+10))
            inputs.extend((*past[-1], abs(past[-1]).mean(), depth[j], pitch[j],
                           depth[j]-depth[j-50], pitch[j]-pitch[j-50], starts))
            depths.append(depth[j])
            steep |= bool((abs(pitch[j+6:j+61]) >= np.pi/3).any())
        same, other = compare(*past)
        inputs.extend((same-other, abs(depths[0]-depths[1]), log((b.fifth-b.start)/NS)))
        # Express the decision on the first tag's clock, even when roles switch.
        first = time-shift*STEP if x == a else b.fifth
        return Event(case, first, tuple(inputs), *compare(*future), steep), jumped

    def sample(shift=0, anchor=0):
        rows, jumps = [], set()
        for case in cases:
            row, found = measure(case, shift, anchor)
            if row:
                rows.append(row)
                jumps.update(found)
            else:
                print("missing", case.date, *case.rows)
        print("sample", shift, anchor, "kept", len(rows), "unique jumps", len(jumps),
              "steep", sum(r.steep for r in rows))
        return rows

    return sample


def standardize(a, train):
    spread = a[train].std(axis=0)
    return (a-a[train].mean(axis=0)) / np.where(spread > 0, spread, 1)


def influence(rows):
    dates = np.array([r.case.date for r in rows])
    x = np.array([r.inputs for r in rows])
    both = np.column_stack((x, [r.case.h for r in rows]))
    y = np.array([r.same-r.other for r in rows])
    full = np.array([r.case.full for r in rows])
    all_rows = np.ones(len(rows), dtype=bool)
    folds = [dates == d for d in np.unique(dates)]
    if full.all() or any((held & full).sum() < 2 for held in folds):
        raise ValueError("Check partial matches and coverage before deleting observations")

    def errors(keep):
        losses = np.empty((len(rows), 2))
        for held in folds:
            use = keep | held
            for k, design in enumerate((x, both)):
                prediction = paired["ridge"](design[use], y[use], held[use])
                losses[held, k] = (prediction-y[held])**2
        return losses

    def saving(losses, keep):
        base, cue = np.mean([losses[held & keep].mean(axis=0) for held in folds], axis=0)
        return base-cue

    original, restricted = errors(all_rows), errors(full)
    a, b = saving(original, all_rows), saving(original, full)
    c, d = saving(restricted, all_rows), saving(restricted, full)
    print("saving all, exclude score, exclude fit, exclude both", a, b, c, d)
    print("loss from score, fit", (a-b+c-d)/2, (a-c+b-d)/2)
    gain = original[:, 0]-original[:, 1]
    print("wins losses ties", (gain > 0).sum(), (gain < 0).sum(), (gain == 0).sum())
    changes = []
    for i, row in enumerate(rows):
        keep = np.arange(len(rows)) != i
        fitted = errors(keep)
        after = saving(fitted, keep)
        changes.append(after-a)
        if not full[i]:
            print("partial", *row.case.rows[:2], "squared errors", *original[i], "saving without", after)
        if row.case.rows[:2] == EXAMPLE:
            scored = saving(original, keep)
            trained = saving(fitted, all_rows)
            print("example loss from score, fit", (a-scored+trained-after)/2, (a-trained+scored-after)/2)
            for held in folds:
                print("example train omission", dates[held][0], gain[held].mean(),
                      (fitted[held, 0]-fitted[held, 1]).mean())
    for flag in (False, True):
        i = max(np.flatnonzero(full == flag), key=lambda j: abs(changes[j]))
        print("largest absolute influence", "full" if flag else "partial", *rows[i].case.rows[:2], changes[i])
    print("range without one full match", a+min(np.array(changes)[full]), a+max(np.array(changes)[full]))
    print("single omissions reversing gain", [rows[i].case.rows[:2] for i, v in enumerate(changes) if a*(a+v) < 0])


def score(label, rows, details=False, rotations=0):
    if len({r.case.date for r in rows}) < 2:
        print(label, "insufficient dates")
        return
    dates = np.array([r.case.date for r in rows])
    masks = {d: dates == d for d in np.unique(dates)}
    x = np.array([r.inputs for r in rows])
    h = np.array([r.case.h for r in rows])
    same, other = np.array([(r.same, r.other) for r in rows]).T
    y = same-other
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.case.date, r.case.caller].append(i)
    cues = np.tile(h, (1+rotations, 1))
    rng = np.random.default_rng(0)
    for rotated in cues[1:]:
        for key in sorted(groups):
            idx = groups[key]
            rotated[idx] = np.roll(h[idx], rng.integers(len(idx)))

    base, update = np.empty_like(y), np.empty_like(y)
    losses, means, slopes = [], [], []
    for date, held in masks.items():
        base[held] = paired["ridge"](x, y, held)
        train = ~held

        # Solve the ridge equations for the extra column in each rotation.
        z, u = standardize(x, train), standardize(cues.T, train)
        gram = z[train].T @ z[train] + 5*np.eye(z.shape[1])
        residual = u - z @ np.linalg.solve(gram, z[train].T @ u[train])
        slope = (y[train]-y[train].mean()) @ residual[train] / (5+(u[train]*residual[train]).sum(axis=0))
        predicted = base[held, None] + residual[held]*slope
        update[held] = predicted[:, 0]
        slopes.append(slope[0])
        forecasts = np.column_stack((np.zeros(held.sum()), x[held, -3], base[held], predicted))
        errors = ((y[held, None]-forecasts)**2).mean(axis=0)
        losses.append(errors)
        means.append([a[held].mean() for a in (same, other, y)])
        if rotations or label == "prior":
            times = sorted(r.time for r in rows if r.case.date == date)
            overlaps = sum(t-s < 5*NS for i, t in enumerate(times) for s in times[:i])
            print("date", label, date, held.sum(), "overlaps adjacent/all", sum(np.diff(times) < 5*NS), overlaps,
                  "means", *means[-1], "MSE", *errors[:4], "slope", slope[0])

    errors = np.mean(losses, axis=0)
    savings = errors[2]-errors[3:]
    print(label, len(rows), "means", *np.mean(means, axis=0), "MSE", *errors[:4],
          "saving", savings[0], "percent", 100*savings[0]/errors[2] if errors[2] else None,
          "positive slopes", sum(np.array(slopes) > 0), "of", len(masks))
    if rotations:
        count = (savings[1:] >= savings[0]-1e-12).sum()
        print("rotations at least as good", count, "of", rotations, "fraction", (1+count)/(1+rotations))
        gain = (base-y)**2 - (update-y)**2
        for i, r in enumerate(rows):
            if details or i in (gain.argmin(), gain.argmax()):
                print("case", r.case.date, r.case.caller, *r.case.rows, r.case.h,
                      r.same, r.other, y[i], base[i], update[i], gain[i])


def main(root, details):
    sample = observations(root)
    rows = sample()
    score("primary", rows, details, 999)
    for date, *_ in paired["PAIRS"]:
        score("omit "+date, [r for r in rows if r.case.date != date])
    first = [r for i, r in enumerate(rows) if not i or r.case.date != rows[i-1].case.date
             or r.case.start-rows[i-1].case.start > 60*NS]
    score("first in run", first)
    score("full match", [r for r in rows if r.case.full])
    score("low pitch", [r for r in rows if not r.steep])
    for shift in (-5, 5):
        score(f"shift {shift}", sample(shift=shift))
    score("prior", sample(anchor=-9))
    influence(rows)
    separated = []
    for row in sorted(rows, key=lambda r: (r.case.date, r.time)):
        if not separated or row.case.date != separated[-1].case.date or row.time-separated[-1].time >= 6*NS:
            separated.append(row)
    score("six seconds apart", separated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
