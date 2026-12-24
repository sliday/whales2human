"""T-644 follow-up. Keep the clicks in each coda and rearrange their positions."""
import argparse
import math
import runpy
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spectral_glide as parent


def partitions(v):
    """Three distinct splits per four indices, each equally likely under shuffling."""
    for a, b, c, d in combinations(v, 4):
        yield abs((a + b) - (c + d)) / 2
        yield abs((a + c) - (b + d)) / 2
        yield abs((a + d) - (b + c)) / 2


def observations(root, rows):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        parent.DIGESTS.setdefault(name, sha)
    calls, meta, clicks = parent.read(root)
    cases = []
    for (x, y), offset in parent.PAIRS.items():
        released = {t: parent.sensors(root, t) for t in (x, y)}
        repaired = released.copy()
        if y == "119b":
            data = loadmat(parent.checked(root, "S06/sw14_119bprh10.mat"))
            repair = runpy.run_path(str(HERE / "compass-repair/repair.py"))["repair"]
            repair(data, "mag")
            repaired[y] = np.array([data[k].ravel()[:parent.CAP[y]*10]
                                    for k in ("p", "pitch", "head")])
        counts = Counter()
        for reason, link in parent.candidates(calls, meta, clicks, x, y, offset, rows):
            if not link:
                counts[reason] += 1
                continue
            a, b, v, overlap = link
            parts = np.array(list(partitions(v)))
            samples = []
            for traces, lag in ((repaired, 0), (repaired, 10), (released, 0)):
                src = parent.movement(a, calls[a.tag], traces[a.tag], lag, False, 0)
                dst = parent.movement(b, calls[b.tag], traces[b.tag], lag, True, 0)
                if src is None or dst is None:
                    break
                xa, xb = src[0], dst[0]
                g = abs(v[:2].mean() - v[-2:].mean())
                u = parts.mean()
                features = xb + xa + [abs(xa[0]-xb[0]), v.mean(), len(v),
                                      sum(a.gaps)/parent.SEC, a.gaps[0]/parent.SEC, u, g-u]
                samples.append((features, dst[1]))
            if len(samples) == 3:
                cases.append((a, b, overlap, parts, samples))
                counts["included"] += 1
            else:
                counts["coverage"] += 1
                if rows:
                    print("skip", a.row, "coverage")
        print("inventory", x, y, counts.total(), dict(counts))
    return sorted(cases, key=lambda c: (c[0].tag, c[0].end))


def forecast(x, y, dates):
    pred, slopes = parent.predict(x, y, dates)
    pred = np.clip(pred, 0, math.log1p(180))
    loss = (pred - y[:, None])**2
    table = parent.averages(dates, loss)
    return table, slopes, pred, loss


def score(cases, label, sample=0, rows=False):
    x, y = map(np.array, zip(*(c[4][sample] for c in cases)))
    dates = np.array([c[0].tag[:3] for c in cases])
    if label == "original":
        x = np.column_stack((x[:, :-2], x[:, -2] + x[:, -1]))
    table, slopes, pred, loss = forecast(x, y, dates)
    print(label, len(cases), "repeat baseline extended", *table.mean(0))
    if label != "primary":
        return
    for d, e, slope in zip(np.unique(dates), table, slopes):
        mask = dates == d
        print("date", d, sum(mask), *e, "slope", slope,
              "wins", sum(loss[mask, 2] < loss[mask, 1]))
    if rows:
        print("columns A B A_tag B_tag overlap G U log_turn repeat baseline extended SE_repeat SE_base SE_ext")
        for (a, b, overlap, _, _), v, target, p, se in zip(cases, x, y, pred, loss):
            print("case", a.row, b.row, a.tag, b.tag, int(overlap),
                  v[-1]+v[-2], v[-2], target, *p, *se)

    # Post hoc: penalizing raw G alongside U changes the ridge penalty.
    raw = x.copy()
    raw[:, -1] += x[:, -2]
    print("raw G given U", forecast(raw, y, dates)[0][:, 2].mean())
    rng = np.random.default_rng(644)
    sizes = np.array([len(c[3]) for c in cases])
    fake = x.copy()
    scores = []
    for _ in range(999):
        choices = rng.integers(sizes)
        fake[:, -1] = [c[3][i] for c, i in zip(cases, choices)] - x[:, -2]
        scores.append(forecast(fake, y, dates)[0][:, 2].mean())
    print("as good", sum(scores <= table[:, 2].mean()), "/ 999",
          "quantiles", *np.quantile(scores, [.025, .5, .975]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    cases = observations(args.data, args.rows)
    score(cases, "original", 2)
    score(cases, "released", 2)
    score(cases, "primary", rows=args.rows)
    score(cases, "before", 1)
    score([c for c in cases if not c[2]], "no_overlap")
    for day in sorted({c[0].tag[:3] for c in cases}):
        score([c for c in cases if c[0].tag[:3] != day], "drop_" + day)


if __name__ == "__main__":
    main()
