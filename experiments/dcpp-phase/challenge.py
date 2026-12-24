"""Exploratory challenges to the secondary delayed result. See challenge.md."""
import argparse
from pathlib import Path

import numpy as np

from audit import DAYS, SHIFTS, avg, build, counts, exposure, read, score, summary


def skill(x):
    base, full = avg(x[:, 0], score(x)[0])
    return 100 * (1 - full/base)


def deletion(x, span):
    trials = []
    for day, sec in x[:, :2]:
        excluded = (x[:, 0] == day) & (np.abs(x[:, 1] - sec) < span)
        if all(counts(x[~excluded, 0])):
            trials.append((skill(x[~excluded]), int(day), int(sec), int(excluded.sum())))
    print("deletions", span, "s, valid", len(trials), "abstain", len(x)-len(trials),
          "negative", sum(r[0] < 0 for r in trials))
    if trials:
        for label, (s, day, sec, n) in (("min", min(trials)), ("max", max(trials))):
            print(f"{label} {s:+.4f}% removing {n} near Dec {day} t={sec}")


def main(folder):
    _, _, x = build(folder)
    skills = []
    print("Delayed model, refit outside each phase. Date order 11, 12, 14.")
    for p in SHIFTS:
        y = x[~exposure(x[:, 1], p, history=30)]
        print(p, counts(y[:, 0]), summary(y))
        if all(counts(y[:, 0])):
            skills.append(skill(y))
    print("At least nominal:", sum(s >= skills[0] for s in skills), "of", len(skills))
    out = x[~exposure(x[:, 1], history=30)]
    loss, beta = score(out)
    for d, w in zip(DAYS, beta):
        b, f = loss[out[:, 0] == d].mean(axis=0)
        print(f"Dec {d}: {b:.8f} {f:.8f} gain={b-f:+.8f} beta={w:+.8f}")
        print("refit without", d, summary(out[out[:, 0] != d], 1, 2))
    print("ten-row minimum", summary(out, 10, 2))
    deletion(out, 1)  # integer multiples of ten seconds, exactly one decision
    deletion(out, 40)

    # Post hoc decomposition of the sole sign-reversing single omission.
    retain = ~((out[:, 0] == 12) & (out[:, 1] == 1340))
    assert (~retain).sum() == 1
    print("Dec 12 t=1340: squared errors", *[f"{v:.8f}" for v in loss[~retain][0]])
    b, f = avg(out[retain, 0], loss[retain])
    print(f"remove score only {b:.8f} {f:.8f} {100*(1-f/b):+.4f}%")
    print("remove and refit", summary(out[retain]))
    print("refit slopes", *[f"{v:+.8f}" for v in score(out[retain])[1]])

    a = {(d, int(r["bin_k"])): float(r["r_a"] or "nan") for d, r in read("bins", folder)}
    future = np.array([a.get((d, t/10+2), np.nan) - a.get((d, t/10+1), np.nan)
                       for d, t in x[:, :2]])
    # [t-30,t+30) is the union of two adjacent 30 s windows.
    hit = exposure(x[:, 1]-10) | exposure(x[:, 1]+20)
    keep = ~hit & np.isfinite(future)
    matched = x[keep].copy()
    print("Matched direction test", counts(matched[:, 0]), "delayed", summary(matched, 1, 2))
    matched[:, 4] = future[keep]
    print("Future placebo", summary(matched, 1, 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", type=Path)
    main(parser.parse_args().offline)
