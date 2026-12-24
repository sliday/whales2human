"""Independent scalar reconstruction at the nominal clocks. See check-plan.md."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import file_digest
from math import copysign, isfinite, log, nan
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
import rdata


def load(folder):
    for row in (Path(__file__).parents[1] / "pressure-time.sha256").read_text().splitlines():
        digest, name = row.split()
        with (folder / name.split("/")[-1]).open("rb") as handle:
            if file_digest(handle, "sha256").hexdigest() != digest:
                raise ValueError(name)
    base = rdata.read_rda(folder / "Supplementary_data.Rdata")
    minutes, good = base["mtab"], base["fitBool_baseline"]
    offsets = {"sw18_140a": 0, "sw18_140b": 2093.46,
               "sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2}
    obs = defaultdict(list)
    with (folder / "clall.txt").open() as f:
        next(f)
        for row in f:
            _, s, tag, z = row.split()
            tag = tag.strip('"')
            if tag in offsets:
                obs[tag].append((float(s), float(z)))
    for tag, delay in offsets.items():
        mask = {float(t): bool(flag) for k, t, flag in zip(minutes.ind, minutes.datetime, good)
                if str(k) == tag}
        yield Series(sorted(obs[tag]), delay, mask)


class Series:
    def __init__(self, obs, delay, mask):
        self.mask = mask
        self.minutes = sorted(mask)
        self.times = [t+delay for t, _ in obs]
        self.z = [z for _, z in obs]
        self.slow, self.intervals, self.fast = [], [], {}
        self.blocks = [self.times[0]]
        self.middle = median(z for z in self.z if z >= 200)
        begin = rapid = 0
        for i, (s, z) in enumerate(obs):
            if (not i or s-obs[i-1][0] > .2) and (i+1 == len(obs) or obs[i+1][0]-s > .2):
                self.slow.append(self.times[i])
            done = i+1 == len(obs)
            if done or self.times[i+1] - self.times[i] >= .1:
                if i-rapid >= 10:
                    first = self.times[rapid]
                    if self.fast and first-next(reversed(self.fast)) <= 1:
                        first = self.fast.popitem()[1]
                    self.fast[self.times[i]] = first
                rapid = i+1
            if done or self.times[i+1] - self.times[i] >= 480:
                if self.times[i]-self.times[begin] >= 600 and median(self.z[begin:i+1]) >= 200:
                    self.intervals.append((self.times[begin], self.times[i]))
                begin = i+1
                if not done:
                    self.blocks.append(self.times[begin])
        self.ends = list(self.fast)

    def ok(self, t):
        if not self.minutes:
            return True
        k = bisect_right(self.minutes, t)-1
        return k >= 0 and self.mask[self.minutes[k]] and t-self.minutes[k] < 60

    def hunt(self, t):
        if self.ok(t):
            for start, end in self.intervals:
                if start <= t <= end:
                    return start
        return nan

    def depth(self, t, smooth=False):
        j = bisect_right(self.times, t)
        if not smooth:
            return self.z[j-1] if j and t-self.times[j-1] <= 10 else nan
        if not j:
            return self.z[0] if self.times[0]-t <= 10 else nan
        if j == len(self.times):
            return self.depth(t)
        l, r = self.times[j-1:j+1]
        if min(t-l, r-t) > 10:
            return nan
        return ((t-l)*self.z[j] + (r-t)*self.z[j-1]) / (r-l)

    def row(self, t):
        z = self.depth(t, True)
        d = (z-self.middle)/100
        age = log((t-self.hunt(t))/60)
        return [1, z-self.depth(t-60, True), z-self.depth(t-20, True), d, d*d, age, age*age]

    def fit(self):
        train = []
        for start, end in self.intervals:
            t = start+60
            while t < end-60:
                z = self.depth(t, True)
                row = self.row(t) + [self.depth(t+60, True)-z]
                if z >= 200 and all(map(isfinite, row)):
                    train.append(row)
                t += 5
        return solve(np.array(train))


def solve(data):
    x, y = data[:, :-1], data[:, -1]
    return np.linalg.solve(x.T @ x, x.T @ y)


def windows(a, b, shift=0):
    """All time-near starts, testing each pair of gaps in order, in both streams at once."""
    x, y = a.slow, [t+shift for t in b.slow]
    for i, start in enumerate(x):
        for j in range(bisect_right(y, start-2.5), bisect_left(y, start+2.5)):
            for k in range(1, min(9, len(x)-i, len(y)-j)):
                delta = (x[i+k]-x[i+k-1]) - (y[j+k]-y[j+k-1])
                if abs(delta) >= .002:
                    break
                if k in (4, 8):
                    yield k, x[i:i+k+1]+y[j:j+k+1], max(x[i+k], y[j+k])+.2


def lookups(a, b, shift=0):
    index = defaultdict(dict)
    for k, times, ready in windows(a, b, shift):
        for s in times:
            index[k][s] = min(ready, index[k].get(s, float("inf")))
    return {k: (sorted(index[k]), index[k]) for k in (4, 8)}


def evidence(lookup, t, k=4):
    times, ready = lookup[k]
    a, b = bisect_left(times, t-300), bisect_right(times, t+300)
    return min((ready[s] for s in times[a:b]), default=float("inf"))


def recount(a, b, link, decoys):
    fit = b.fit()
    scores = []
    cases = []
    t = max(a.times[0], b.times[0])+70
    while t < min(a.times[-1], b.times[-1])-130:
        z, w = a.depth(t-5, True), b.depth(t, True)
        if (isfinite(a.hunt(t-5)) and b.hunt(t) == b.hunt(t+60) and t-b.hunt(t) >= 60
                and min(z, w) >= 200 and abs(z-w) >= 30 and isfinite(evidence(link, t))):
            r = (b.depth(t+60, True)-w - b.row(t) @ fit) * copysign(1, z-w)
            if isfinite(r):
                for end in a.ends[bisect_right(a.ends, t-10):bisect_right(a.ends, t-5)]:
                    cases.append((len(scores), t, a.fast[end]))
                scores.append(r)
        t += 5
    total = sum(scores)
    early, late, wrong = [], [], np.zeros(len(decoys), int)
    for k, g, start in cases:
        # Complement of the 48 shifts omitted by T-2061.
        kept = total - sum(scores[j % len(scores)] for j in range(k-24, k+24))
        dest = early if evidence(link, g) < start else late
        dest.append(scores[k] - kept/(len(scores)-48))
        wrong += [evidence(d, g, 8) < start for d in decoys]
    print("cases/earlier/earlier mean/rest mean/8-gap wrong", len(cases), len(early),
          mean(early), mean(late), wrong)
    return early


def stream(a, b, link):
    train, tests = [], []
    t = max(a.times[0], b.times[0])+70
    while t <= min(a.times[-1], b.times[-1]):
        av, bv = a.depth(t-5), b.depth(t)
        row = [1, av, bv, av-a.depth(t-65), bv-b.depth(t-60),
               bv-b.depth(t-20), copysign(1, av-bv), b.depth(t+60)-bv]
        if (all(map(isfinite, row)) and min(av, bv) >= 200 and abs(av-bv) >= 30
                and a.ok(t-5) and b.ok(t) and b.ok(t+60)):
            train.append(row)
            if evidence(link, t) < t:
                j = bisect_right(a.ends, t-5)-1
                start = a.fast[a.ends[j]] if j >= 0 and t-a.ends[j] < 10 else -float("inf")
                tests.append(row+[bisect_right(b.blocks, t), evidence(link, t) < start,
                                  evidence(link, t, 8) < start])
        t += 5
    return train, np.array(tests)


def rotations(gain, fired):
    return mean(float(gain[np.roll(fired, k)].mean()) for k in range(1, len(gain)))


def check(streams, fit):
    costs = []
    distances = []
    within, first, long = [], [], []
    for v in streams:
        x, y, blocks = v[:, :7], v[:, 7], v[:, 8]
        fired = v[:, 9].astype(bool)
        updates = 5*x[:, 6]
        # Forecast absolute end depths, without residual sign changes.
        goal = x[:, 2]+y
        errors = []
        for delta in (x @ fit, np.zeros(len(y)), x[:, 4]):
            estimate = x[:, 2]+delta
            errors.extend([abs(goal-estimate), abs(goal-(estimate-updates))])
        gain = errors[0]-errors[1]
        distances.extend(((x[:, 4]-y)*x[:, 6])[fired])
        costs.extend(np.array(errors).T[fired])
        long.extend(gain[v[:, 10].astype(bool)])
        print("forecasts, rotated gain", fired.sum(), rotations(gain, fired))
        for block in np.unique(blocks[fired]):
            here = blocks == block
            n = (fired & here).sum()
            first.append(gain[fired & here][0])
            if here.sum() > 1:
                decoy = rotations(gain[here], fired[here])
                within.extend((actual, decoy) for actual in gain[fired & here])
    print("context, hold, repeat (each without / with update)", np.mean(costs, 0))
    print("within-block n/actual/decoy", len(within), np.mean(within, 0))
    print("first n/gain", len(first), mean(first), "8-gap n/gain", len(long), mean(long) if long else None)
    best = max(0, median(distances))
    saved = mean(abs(d)-abs(d-best) for d in distances)
    print("repeat forecast, hindsight best distance / maximum saving", best, saved)


def main(folder):
    a, b, c, d = load(folder)
    models, tests, early = [], [], []
    for label, x, y in [("140", a, b), ("241", c, d)]:
        print(label, "a then b")
        link = lookups(x, y)
        decoys = [lookups(x, y, h) for h in (61, -61, 307, -307, 911, -911)]
        train, pair = [], []
        for sender, other in ((x, y), (y, x)):
            early.extend(recount(sender, other, link, decoys))
            cases, held = stream(sender, other, link)
            train.extend(cases)
            pair.append(held)
        models.append(solve(np.array(train)))
        tests.append(pair)
    print("pre-buzz n/mean", len(early), mean(early))
    for label, streams, model in zip(("140", "241"), tests, reversed(models)):
        print(label)
        check(streams, model)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
