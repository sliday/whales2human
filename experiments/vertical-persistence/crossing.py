"""Check crossing trajectories without shifting annotations relative to their recorder."""

from collections import Counter
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import result, future, lm


def measure(d, repo, r):
    t, u = r["t"], r["t"] + r["off"]
    a = future(lm.sensor(d, repo, r["a"]), u)
    b = future(lm.sensor(d, repo, r["b"]), t)
    x, y = r["x"], r["y"]
    early = x[5] - y[5]
    late = a[-1] - b[-1]
    now = x[0] - y[0]
    estimate = now + 60 * (x[1] - y[1])
    assert (abs(late) >= 30) == r["out"]["near"]
    return early, now, late, x[1], y[1], estimate


def fixed(d, repo):
    R, _ = result(d, repo)
    for primary in [True, False]:
        for mark in [1, 0]:
            sub = [r for r in R if r["near"] and r["primary"] == primary and r["mark"] == mark]
            early, now, late, x, y, est = np.array([measure(d, repo, r) for r in sub]).T
            yes = abs(late) >= 30
            pred = abs(est) >= 30
            print(
                "primary, mark",
                primary,
                mark,
                len(sub),
                "positive",
                sum(yes),
                "linear TP FP FN TN",
                sum(pred & yes),
                sum(pred & ~yes),
                sum(~pred & yes),
                sum(~pred & ~yes),
                "MAE persistence, linear",
                np.mean(abs(abs(now) - abs(late))),
                np.mean(abs(abs(est) - abs(late))),
            )
            if not primary and mark:
                print("100a signs", early, now, late, "speeds", x, y, "linear", est)


def scan(d, repo, key):
    a, b = "100a", "100b"
    marks, _ = lm.listing(d, key)
    A, B = lm.sensor(d, repo, a), lm.sensor(d, repo, b)
    # Only visit integer t with at least one eligible mark on A.
    for slip in range(-10, 11):
        delta = lm.D(lm.clocks[a][1]) + slip
        candidates = set()
        for tm, _, end, *_ in marks[a]:
            candidates.update(range(int(end - delta) + 1, int(tm - delta) + 32))
        c = Counter()
        for t in sorted(candidates):
            u = t + delta
            s = lm.coda(marks[a], u - 30, u - 1, set())
            if not s:
                continue
            x, y = lm.features(A, u), lm.features(B, t)
            if x is None or y is None or abs(x[0] - y[0]) > 10:
                continue
            i, j = future(A, u), future(B, t)
            if i is None or j is None:
                continue
            later = i[-1] - j[-1]
            c["usable"] += 1
            c["separate"] += int(abs(later) >= 30)
            c["cross"] += int((x[5] - y[5]) * later < 0)
            c["opposite"] += int(x[1] * y[1] < 0)
            c["both roles"] += int(lm.context(s)[3] >= 0)
            c["wearer"] += lm.context(s)[0]
            c["B mark"] += int(bool(lm.coda(marks[b], t - 30, t - 1, set())))
        print(key, slip, dict(c))


if __name__ == "__main__":
    d, repo = map(Path, sys.argv[1:3])
    fixed(d, repo)
    for name in ("roles.csv", "dialogues.csv"):
        scan(d, repo, name)
