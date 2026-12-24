"""Reviewer's recount of plan.md, written from the plan's text by a second agent. Imports nothing from score.py, check.py or next_click.py.

python3 -I review_check.py clall.txt            counts and the planned scores
python3 -I review_check.py clall.txt --attack N  chosen after the results were known: N made-up data sets a row
review_check.txt holds the output of --attack 100, about twelve minutes; without it half a minute.
Prints totals only, never a click time.
"""
import sys

import numpy as np

SPLIT = 16346.25        # 078c counts only before this second with 078a and b, only after it with 078d
CLOCKS = """119a 119b 1870.17 sw14|061b 061c 3833.84 sw15|078a 078b 1224.22 sw15|078a 078c- 2466.84 sw15|078b 078c- 1242.62 sw15
078c+ 078d 586.55 sw15|090a 090b 1449.72 sw15|091a 091b 2011.47 sw15|140a 140b 2093.46 sw18|241a 241b 4230.11 sw19|215a 215b 13570.05 sw21"""
FAR = [sign * s for s in range(120, 1191, 10) for sign in (1, -1)]
NEAR = [sign * s for s in range(10, 111, 5) for sign in (1, -1)]
NAMES = "step", "skip", "before", "sides"


def spans(lo, hi):
    """Index pairs (i, j) for j in lo[i]..hi[i]-1."""
    n = np.maximum(hi - lo, 0)
    i = np.repeat(np.arange(len(lo)), n)
    return i, np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + lo[i]


def load(path):
    pairs = []
    for item in CLOCKS.replace("\n", "|").split("|"):
        a, b, off, year = item.split()
        pairs.append((f"{year}_{a}", f"{year}_{b}", float(off)))
    want = {n.rstrip("+-") for p in pairs for n in p[:2]}
    times = {n: [] for n in want}
    with open(path) as f:
        f.readline()
        for line in f:
            part = line.split()
            name = part[2][1:-1]
            if name in times:
                times[name].append(float(part[1]))
    train = {}
    for name, t in times.items():
        t = np.unique(t)
        gap = np.concatenate([[np.inf], np.diff(t), [np.inf]])
        train[name] = t[(gap[:-1] > .2) & (gap[1:] > .2)]
    c = train.pop("sw15_078c")
    train["sw15_078c-"], train["sw15_078c+"] = c[c <= SPLIT], c[c > SPLIT]
    return pairs, train


def copied(x, y):
    """Which clicks of x are in five whose four gaps y repeats to 2 ms, first clicks within 2.5 s."""
    x5, y5 = (np.stack([np.diff(t)[k:len(t) - 4 + k] for k in range(4)], 1) for t in (x, y))
    i, j = spans(np.searchsorted(y[:-4], x[:-4] - 2.5, "right"), np.searchsorted(y[:-4], x[:-4] + 2.5))
    first = np.unique(i[(np.abs(x5[i] - y5[j]) < .002).all(1)])
    return x[np.unique(first[:, None] + np.arange(5))]


def far_from(t, marks, margin=30):
    if not len(marks):
        return np.ones(len(t), bool)
    return np.searchsorted(marks, t - margin, "right") == np.searchsorted(marks, t + margin)


def scored(t, marks):
    """Times of clicks that count and their step, skip and before, cut at 50 ms (plan, points 4 and 5)."""
    p3, p2, p1, p0, n1 = (t[k:len(t) - 4 + k] for k in range(5))
    last = np.stack([p0 - p1, p1 - p2, p2 - p3])
    mid = np.median(last, 0)
    ok = (mid > .25) & (mid < 1.5) & (np.abs(last - mid) < .3 * mid).all(0) & (n1 - p0 < 1.5 * mid) & far_from(p0, marks)
    out = np.stack([(n1 - p0) - (p0 - p1), (n1 - p1) - (p1 - p3), (p0 - p1) - (p1 - p2)])
    return p0[ok], np.clip(out[:, ok], -.05, .05)


def agree(at, out, heard):
    """Plan, point 6. heard = partner clicks on the listener's clock. Fourth value, not in the plan: 'sides', the step summed
    over 20 ms just after an arrival minus 20 ms just before, squared the same way. It sees a dodge away to either side."""
    minute = np.unique(np.floor(at / 60), return_inverse=True)[1]
    m = minute.max() + 1
    out = out - np.stack([np.bincount(minute, o) for o in out])[:, minute] / np.bincount(minute)[minute]
    i, j = spans(np.searchsorted(heard, at - 3, "right"), np.searchsorted(heard, at + 1))
    cell = minute[i] * 400 + np.clip(np.floor((at[i] - heard[j] + 1) * 100).astype(int), 0, 399)
    res = []
    for o in out:
        s = np.bincount(cell, o[i], m * 400).reshape(m, 400)
        q = np.bincount(cell, o[i] ** 2, m * 400).reshape(m, 400)
        s2, q2 = s[:, :-1] + s[:, 1:], q[:, :-1] + q[:, 1:]
        res.append(((s2 ** 2 - q2).sum()) / np.sqrt((q2.sum(1) ** 2).sum()))
        if len(res) == 1:
            d, w = s2[:, 2:] - s2[:, :-2], q2[:, 2:] + q2[:, :-2]
            sides = (d ** 2 - w).sum() / np.sqrt((w.sum(1) ** 2).sum())
    return np.array(res + [sides])


class Data:
    def __init__(self, path):
        pairs, self.train = load(path)
        marks = {k: [np.array([])] for k in self.train}
        for a, b, off in pairs:
            for x, y, o in (a, b, off), (b, a, -off):
                hit = copied(self.train[x], self.train[y] + o)
                marks[x].append(hit)
                marks[y].append(hit - o)
        self.marks = {k: np.unique(np.concatenate(v)) for k, v in marks.items()}
        self.ways = [w for a, b, o in pairs for w in ((a, b, o), (b, a, -o))]
        self.date = np.array([w[0][:8] for w in self.ways])
        self.ear = {k: scored(t, self.marks[k]) for k, t in self.train.items()}
        self.voice = {k: t[far_from(t, self.marks[k])] for k, t in self.train.items()}
        v = np.array([[self.at(d, s) for s in FAR] for d in range(len(self.ways))])
        self.mu, self.sd = v.mean(1), v.std(1)
        self.far = self.pool(np.moveaxis(v, 1, 0))

    def at(self, d, wrong, train=None):
        a, b, off = self.ways[d]
        ear = self.ear[a] if train is None else scored(train, self.marks[a])
        return agree(*ear, self.voice[b] + off + wrong)

    def by_date(self, v):
        z = (v - self.mu) / self.sd
        return {x: z[..., self.date == x, :].mean(-2) for x in np.unique(self.date)}

    def pool(self, v):
        return np.mean(list(self.by_date(v).values()), 0)

    def p(self, value, null=None):
        null = self.far if null is None else null
        return (1 + (null >= value).sum(0)) / (1 + len(null))


def plan(data):
    total = np.zeros(3, int)
    for x in np.unique(data.date):
        row = np.zeros(3, int)
        for d in np.flatnonzero(data.date == x):
            a, b, off = data.ways[d]
            at, come = data.ear[a][0], np.sort(data.voice[b] + off + 200.5)
            k = np.searchsorted(come, at).clip(1, len(come) - 1)
            miss = np.minimum(np.abs(at - come[k - 1]), np.abs(at - come[k]))
            row += [(miss < 1.5).sum(), len(np.unique(np.floor(at[miss < 1.5] / 60))), (miss < .015).sum()]
        total += row
        print(f"{x}: scored {row[0]:,}, minutes {row[1]:,}, within 15 ms {row[2]:,}")
    print(f"all: scored {total[0]:,}, within 15 ms {total[2]:,} ({total[2] / total[0]:.1%})")
    true = np.array([data.at(d, 0) for d in range(len(data.ways))])
    near = np.array([data.pool(np.array([data.at(d, s) for d in range(len(data.ways))])) for s in NEAR])
    seen, day = data.pool(true), data.by_date(true)
    for k, name in enumerate(NAMES):
        print(f"{name}{' (not in the plan)' if k == 3 else ''}: {seen[k]:+.3f}, p {data.p(seen)[k]:.4f}, p at clocks wrong by 10 to 110 s "
              f"{data.p(seen, near)[k]:.3f}; those clocks average {near[:, k].mean():+.2f} | "
              + ", ".join(f"{x[2:]} {v[k]:+.2f}" for x, v in day.items()))
    return seen


def planted(t, heard, rng, size, way="later", half=.015, part=1.):
    """Own planting. heard: partner clicks on the listener's clock, no travel time. Delay 0.2 to 1.5 s, drifting.
    part: chance that the neighbour is heard at all in a stretch of 20 minutes."""
    turn, out, push = rng.uniform(0, 2 * np.pi), t.copy(), 0.
    gaps = np.diff(t).tolist()
    come = np.sort(heard + .85 + .65 * np.sin(turn + heard / 380)).tolist()
    k, last = 0, len(come) - 1
    ears = (rng.random(int(t[-1] // 1200) + 1) < part).tolist() if part < 1 else None
    for n, g in enumerate(gaps):
        x = out[n] = t[n] + push
        while k < last and come[k + 1] <= x:
            k += 1
        if .25 < g < 1.5 and (ears is None or ears[int(t[n] // 1200)]):
            after, before = x - come[k], (come[k + 1] if k < last else 1e9) - x
            if 0 <= after < half or before < half:
                push += size if way == "later" or 0 <= after < half else -size
    out[-1] = t[-1] + push
    return out


def attack(data, seen, tries):
    def run(name, k, size, clocks, way="later", slip=0., part=1.):
        got = []
        for r in range(tries):
            rng, v = np.random.default_rng([2655, r, int(size * 1e3)]), []
            for d, (a, b, off) in enumerate(data.ways):
                s = rng.choice([-1, 1]) * rng.uniform(*clocks)
                t = planted(data.train[a], data.voice[b] + off + s, rng, size, way, part=part)
                v.append(data.at(d, s + (slip if d % 2 else -slip), t))
            got.append(data.pool(np.array(v))[k])
        got = np.array(got)
        top = np.quantile(data.far[:, k], .975)
        print(f"{name}: as low as the real {seen[k]:+.2f} in {(got <= seen[k]).sum()} of {tries}, above the 97.5% limit in "
              f"{(got > top).sum()}, mean {got.mean():+.2f}, sd {got.std():.2f}", flush=True)

    far, near = (130, 1100), (10, 110)
    for size in (0, .015, .02, .03):
        run(f"step, {size * 1e3:.0f} ms later, clocks wrong by 130 to 1100 s as in the study", 0, size, far)
        run(f"step, {size * 1e3:.0f} ms later, clocks wrong by 10 to 110 s, pace and dive still match", 0, size, near)
    for slip in (1, 2, 3):
        run(f"step, 30 ms later, T-429's clock off by {slip} s", 0, .03, far, slip=slip)
    for part, words in (.5, "half"), (.25, "a quarter"), (.1, "a tenth"):
        run(f"step, 30 ms later, neighbour heard {words} of the time", 0, .03, far, part=part)
    run("sides, 30 ms away from the arrival", 3, .03, far, "away")
    run("sides, 20 ms away from the arrival", 3, .02, far, "away")


if __name__ == "__main__":
    study = Data(sys.argv[1])
    found = plan(study)
    if "--attack" in sys.argv:
        attack(study, found, int(sys.argv[3]))
