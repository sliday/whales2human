"""T-2712. Fixed S01 starts, simulated tempos. See plan.md. No network."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np
np.seterr(divide="raise", over="raise", invalid="raise")


TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
BASE = math.log(.16)
DRAWS = 1000
# Name, common sign, state size, direct coefficient, baseline variants.
DESIGNS = [
    ("private", False, .14, 0, ["published"]),
    ("shared", True, .14, 0, ["published", "oracle", "history", "omit061b"]),
    ("weak", True, .07, 0, ["published"]),
    ("copy125", False, .14, .125, ["published"]),
    ("copy250", False, .14, .25, ["published"]),
    ("both", True, .14, .25, ["published", "oracle", "history"]),
]


def generator(i, stream):
    return np.random.Generator(np.random.PCG64([20261224, i, stream]))


def signs(i, stream, keys):
    labels = sorted(set(keys))
    lookup = dict(zip(labels, generator(i, stream).integers(2, size=len(labels))*2 - 1))
    return np.array([lookup[k] for k in keys])


class Schedule:
    """Precompute only quantities that do not depend on simulated gaps."""

    def __init__(self, path):
        if sha256(path.read_bytes()).hexdigest() != DIGEST:
            raise ValueError("Check the S01 CSV version")
        with path.open(encoding="utf-8-sig", newline="") as src:
            rows = sorted((r["REC"], float(r["TsTo"]), n, r["Whale"])
                          for n, r in enumerate(csv.DictReader(src), 2)
                          if r["REC"][:6] in TAGS)
        rec, start, ids, role = zip(*rows)
        self.t, self.ids = np.array(start), np.array(ids)
        self.rec, self.role = rec, role
        self.days = np.array([TAGS.index(r[:6]) for r in rec])
        if list(np.bincount(self.days)) != [107, 50, 95, 1284, 185, 436, 334]:
            raise ValueError("Unexpected S01 schedule")
        self.starts = {}
        self.candidates = []
        self.predecessors = []
        for k, (r, t, _, who) in enumerate(rows):
            self.starts.setdefault(r, k)
            # All simulated durations < 2 s. The last possible source
            # of a planted response therefore started less than 12 s ago.
            lo = k
            while lo > self.starts[r] and start[lo-1] >= t-60:
                lo -= 1
            prev = [j for j in range(lo, k) if start[j] < t]
            other = [j for j in prev if role[j] != who]
            self.predecessors.append([j for j in reversed(other) if start[j] >= t-12])
            # If the first different role from t onward intersects the
            # cue, the cue is excluded. Its successor cannot substitute.
            j = k + 1
            while j < len(rows) and rec[j] == r and role[j] == who:
                j += 1
            if j == len(rows) or rec[j] != r or start[j] > t+12:
                continue
            if any(start[h] == t and role[h] != who for h in range(lo, k)):
                continue
            p = next((h for h in reversed(other) if role[h] == role[j]), None)
            if p is None:
                continue
            recent = [h for h in prev if start[h] >= t-30]
            n = sum(role[h] != who for h in recent)
            self.candidates.append((k, j, p, math.log1p(t - start[other[-1]]),
                                    n, len(recent)-n, recent))
        self.files = np.array([self.starts[r] for r in rec])

    def random_inputs(self, i):
        width = .22 * math.sqrt(3)
        u = generator(i, 3).uniform(-width, width, len(self.t))
        offsets = dict(zip(self.starts, generator(i, 0).uniform(0, 30, len(self.starts))))
        bins = np.floor((self.t - self.t[self.files]
                         + np.array([offsets[r] for r in self.rec])) / 30).astype(int)
        common = signs(i, 1, list(zip(self.rec, bins)))
        private = signs(i, 2, list(zip(self.rec, bins, self.role)))
        return u, common, private

    def simulate(self, u, state, a, b):
        loggap = BASE + a*state + u
        end = self.t + 4*np.exp(loggap)
        if b:
            for k, choices in enumerate(self.predecessors):
                for h in choices:
                    if self.t[k]-10 <= end[h] < self.t[k]:
                        loggap[k] += b*u[h]
                        end[k] = self.t[k] + 4*math.exp(loggap[k])
                        break
        assert np.all(end - self.t < 2)
        return loggap, end

    def pairs(self, z, end, state):
        out = []
        for k, j, p, since, other, own, recent in self.candidates:
            if not end[k] < self.t[j] <= end[k]+10:
                continue
            if any(end[h] > self.t[k] for h in self.predecessors[k]):
                continue
            earlier = [z[h] for h in recent if end[h] <= self.t[k]]
            mean = sum(earlier)/len(earlier) if earlier else BASE
            out.append((k, j, z[k], z[j], z[p], since, other, own,
                        math.log(self.t[j]-end[k]), state[j], mean))
        return np.array(out, float).reshape(-1, 11)


def matrices(schedule, data, variant):
    if variant == "omit061b":
        data = data[schedule.days[data[:, 0].astype(int)] != TAGS.index("sw061b")]
    k = data[:, 0].astype(int)
    day = schedule.days[k]
    groups = [(schedule.rec[h], schedule.role[h]) for h in k]
    base = data[:, 4:9]
    if variant in ("oracle", "history"):
        base = np.column_stack((base, data[:, 9 if variant == "oracle" else 10]))
    return data, day, groups, base, data[:, 2], data[:, 3]


def orders(i, groups, rotate):
    """One row per draw. Preserve the role within file for rotations."""
    rng = generator(i, 5 if rotate else 4)
    indices = defaultdict(list)
    for k, group in enumerate(groups):
        indices[group].append(k)
    out = np.empty((DRAWS, len(groups)), dtype=np.int32)
    for ix in indices.values():
        idx = np.array(ix, dtype=np.int32)
        if rotate:
            shift = rng.integers(len(ix), size=(DRAWS, 1))
            out[:, ix] = idx[(np.arange(len(ix)) - shift) % len(ix)]
        else:
            out[:, ix] = rng.permuted(np.broadcast_to(idx, (DRAWS, len(ix))), axis=1)
    return out

class Fits:
    """Refit a single added predictor by elimination in ridge normal equations.

    Unscaled slopes pay their training variance as penalty. Both randomizers
    stay within dates, hence every fold's cue variance is invariant.
    """

    def __init__(self, base, cue, y, day):
        x = np.column_stack((np.ones(len(day)), base))
        self.rows = []
        self.labels = np.unique(day)
        for tag in [*self.labels, None]:
            train = day != tag if tag is not None else np.ones(len(day), bool)
            test = ~train
            xt, yt = x[train], y[train]
            penalty = xt.var(axis=0)
            penalty[penalty == 0] = 1
            penalty[0] = 0
            proj = np.linalg.solve(xt.T @ xt + np.diag(penalty), xt.T)
            # Work at the original call scale. Centering the cue by a
            # constant changes only the unpenalized intercept.
            fitted = proj @ yt
            resid = yt - xt @ fitted
            if tag is None:
                self.positive = bool((cue[train]-BASE) @ resid > 0)
                break
            self.rows.append((train, test, xt, proj, resid, x[test],
                              y[test] - x[test] @ fitted, cue[train].var() or 1.))

    def gains(self, cues):
        values = []
        centered = np.atleast_2d(cues) - BASE
        for tr, te, xt, proj, resid, xv, err, penalty in self.rows:
            f = centered[:, tr]
            q = f @ proj.T
            var = (f*f).sum(1) + penalty - (q * (f @ xt)).sum(1)
            slope = (f @ resid) / var
            change = slope[:, None] * (centered[:, te] - q @ xv.T)
            values.append((change * (2*err - change)).mean(1))
        ans = np.column_stack(values)
        if not np.isfinite(ans).all():
            raise ArithmeticError("nonfinite gain")
        return ans


def score(schedule, data, i, variant, full=False):
    a, day, groups, base, cue, y = matrices(schedule, data, variant)
    dates = [d for d in range(7) if variant != "omit061b" or d != 3]
    counts = [int(sum(day == d)) for d in dates]
    out = dict(n=len(a), replies=len(set(a[:, 1])), counts=counts, verdict="empty")
    if min(counts) == 0:
        return out
    fits = Fits(base, cue, y, day)
    gains = fits.gains(cue)[0]
    gain = gains.mean()
    can_pass = gain > 0 and fits.positive and (gains > 0).sum() >= 5
    out.update(gains=gains.tolist(), positive=fits.positive, verdict="no")
    for mode, keys in (("shuffle", day), ("rotate", groups)):
        if not can_pass and not full:
            break
        indices = orders(i, keys, mode == "rotate")
        # Ties count against the cue. Avoid accumulating roundoff in the
        # tally by scoring all draws of a control in the same operations.
        better = int((fits.gains(cue[indices]).mean(1) >= gain).sum())
        out[mode] = better
        can_pass = can_pass and better <= 1
    if can_pass:
        out["verdict"] = "support"
    return out


def study(item):
    schedule, i = item
    u, shared, private = schedule.random_inputs(i)
    out = {}
    for name, common, a, b, variants in DESIGNS:
        state = shared if common else private
        z, end = schedule.simulate(u, state, a, b)
        pairs = schedule.pairs(z, end, state)
        for variant in variants:
            key = name if variant == "published" else name + "-" + variant
            out[key] = score(schedule, pairs, i, variant, full=(i == 0))
    return i, out


def wilson(x, n, level=.95):
    z = NormalDist().inv_cdf((1+level)/2)
    mid = x + z*z/2
    radius = z * math.sqrt(x*(1-x/n) + z*z/4)
    return (mid-radius)/(n+z*z), (mid+radius)/(n+z*z)


def summarize(rows):
    n = len(rows)
    print(f"Studies {n}, NumPy {np.__version__}, no numerical errors")
    print("Design          pass   95% Wilson       empty   pairs: min median max    median distinct replies")
    bounds = {}
    for name in rows[0]:
        sample = [r[name] for r in rows]
        cnt = Counter(r["verdict"] for r in sample)
        w = cnt["support"]
        lo, hi = wilson(w, n)
        bounds[name] = wilson(w, n, .975)
        sizes = [r["n"] for r in sample]
        distinct = np.median([r["replies"] for r in sample])
        print(f"{name:16} {w:4}  {lo:.4f} to {hi:.4f}   {cnt['empty']:3}       "
              f"{min(sizes):3} {np.median(sizes):5.1f} {max(sizes):3}            {distinct:5.1f}")
    a, b = bounds["shared"], bounds["private"]
    print(f"Shared minus private, conservative interval: {a[0]-b[1]:.5f} to {a[1]-b[0]:.5f}")
    first = next((i for i, r in enumerate(rows) if r["shared"]["verdict"] == "support"), None)
    print("Order:", *TAGS, "(omit061b skips the fourth)")
    print("Study, design, cases, distinct replies, counts, gains, positive slope, exceedances, verdict")
    for i in dict.fromkeys([0, first]):
        if i is None:
            continue
        for name, r in rows[i].items():
            if i and name != "shared":
                continue
            print(i, name, r["n"], r["replies"], *r["counts"], "/",
                  *(f"{g:+.7f}" for g in r.get("gains", [])), "/",
                  r.get("positive"), r.get("shuffle"), r.get("rotate"), r["verdict"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv", type=Path)
    cli.add_argument("--jobs", type=int, default=1)
    cli.add_argument("--studies", type=int, default=1000)
    args = cli.parse_args()
    schedule = Schedule(args.csv)
    tasks = ((schedule, i) for i in range(args.studies))
    rows = []
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for i, result in pool.map(study, tasks, chunksize=4):
            rows.append(result)
            if (i+1) % 100 == 0:
                print(f"{i+1} completed", flush=True)
    summarize(rows)


if __name__ == "__main__":
    main()
