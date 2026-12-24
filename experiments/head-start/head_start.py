"""Does a companion's head start in clicking predict how long a whale will hunt?

head_start.py clall.txt --plan   coverage and planted effects on dealt hunts, no true score
head_start.py clall.txt          the score, its two chance comparisons and the planned checks
head_start.py clall.txt --shift 5000   the same on a wrong clock, to test the code

Dates, rules and thresholds: plan.md. Times are seconds, results are minutes.
"""
import hashlib
import sys
from collections import defaultdict

import numpy as np

SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SILENCE = 480        # a run of usual clicks ends at a gap this long
SHORTEST = 600       # a hunt lasts at least this long
DEEP = 200           # median depth of a hunt, m
STILL = 60           # the companion's latest usual click is at most this old
LONGEST_LEAD = 3600  # longer runs are two dives joined by clicks near the surface
REST = 300           # a dealt hunt leaves at least this much before the next run
BESIDE = 60          # a start or end this close to a click listed on both tags is doubtful
HALF = -.08          # slope if half of the listeners stopped with their companion (from --plan)
PRIOR = 4            # hunts of average spread added to a whale's own when its weight is set


def hms(h, m, s=0):
    return 3600 * h + 60 * m + s


# date: (seconds to add to each tag's own time, clock error allowed when looking for clicks listed twice)
FINE, COARSE = 2.5, 90.0
NEAR = {
    "2002-09-11": ({"sw02_254a": hms(11, 9, 24), "sw02_254b": hms(10, 28, 51), "sw02_254c": hms(10, 34, 15)}, COARSE),
    "2003-07-16": ({"sw03_197a": 0, "sw03_197b": 4644}, COARSE),
    "2003-07-25": ({"sw03_206a": 0, "sw03_206c": 4423}, COARSE),
    "2003-09-10": ({"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91}, FINE),
    "2010-08-10": ({"pm10_222a": hms(12, 20), "pm10_222b": hms(12, 36)}, COARSE),
    "2010-08-16": ({"pm10_228a": hms(10, 16), "pm10_228b": hms(12, 6)}, COARSE),
    "2014-04-16": ({"sw14_106a": 0, "sw14_106b": 12898}, COARSE),
    "2014-04-24": ({"sw14_114a": 0, "sw14_114b": 4286}, COARSE),
    "2014-04-29": ({"sw14_119a": 0, "sw14_119b": 1870.17}, FINE),
    "2015-03-02": ({"sw15_061b": 0, "sw15_061c": 3833.84}, FINE),
    "2015-03-19": ({"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39}, FINE),
    "2015-03-31": ({"sw15_090a": 0, "sw15_090b": 1449.72}, FINE),
    "2015-04-01": ({"sw15_091a": 0, "sw15_091b": 2011.47}, FINE),
    "2015-04-10": ({"sw15_100a": 0, "sw15_100b": 2751}, COARSE),
    "2018-05-20": ({"sw18_140a": 0, "sw18_140b": 2093.46}, FINE),
    "2021-08-03": ({"sw21_215a": 0, "sw21_215b": 13570.05}, FINE),
}
SILENCE_TEST = ("2002-09-11", "2010-08-10", "2010-08-16", "2014-04-29", "2015-03-02", "2015-03-19", "2015-04-01",
                "2018-05-20", "2021-08-03")
AIR_GUNS_UNTIL = {"sw02_254": hms(15, 20)}  # an hour after the last shot, on the clock of the date
FAR = {
    "2017-07-01": ({"sw17_182a": 0, "sw17_182b": 1283}, COARSE),
    "2017-07-05": ({"sw17_186a": 0, "sw17_186b": 21907}, COARSE),
}


def read(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA256, "a different clall.txt"
    wanted = {t for group in (NEAR, FAR) for tags, _ in group.values() for t in tags}
    rows = defaultdict(list)
    with open(path) as f:
        next(f)
        for line in f:
            _, second, tag, depth = line.split()
            tag = tag.strip('"')
            if tag in wanted:
                rows[tag].append((float(second), float("nan") if depth == "NA" else float(depth)))
    out = {}
    for tag, r in rows.items():
        t, z = np.array(r).T
        t, first = np.unique(t, return_index=True)
        out[tag] = t, z[first]
    return out


class Whale:
    """Runs of usual clicks of one tag, on the clock of its date."""

    def __init__(self, t, z, offset):
        gap = np.r_[9, np.diff(t), 9]
        usual = (gap[:-1] > .2) & (gap[1:] > .2)
        own, z = t[usual], z[usual]
        cut = np.flatnonzero(np.diff(own) >= SILENCE)
        first, last = np.r_[0, cut + 1], np.r_[cut, len(own) - 1]
        self.t = own + offset
        self.start, self.end = self.t[first], self.t[last]
        self.seen = np.r_[own[0] >= SILENCE, np.ones(len(cut), bool)]
        deep = np.array([np.nanmedian(z[a:b + 1]) >= DEEP if np.isfinite(z[a:b + 1]).any() else False
                         for a, b in zip(first, last)])
        whole = self.seen & np.r_[np.ones(len(cut), bool), False]
        self.hunt = whole & deep & (self.end - self.start >= SHORTEST)
        self.room = np.r_[self.start[1:], np.inf] - self.start - REST  # longest hunt that fits here
        self.length = self.end - self.start


def listed_twice(x, y, error):
    """Clicks of x in a run of four gaps that y repeats to 2 ms within the clock error."""
    gx, gy, hit = np.diff(x), np.diff(y), np.zeros(len(x), bool)
    if len(gx) < 4 or len(gy) < 4:
        return x[hit]
    i = np.arange(len(gx) - 3)
    low, high = np.searchsorted(y, x[i] - error), np.searchsorted(y, x[i] + error, "right")
    for step in range(int((high - low).max()) if len(i) else 0):
        j = low + step
        ok = (j < high) & (j + 4 <= len(gy))
        a, b = i[ok], j[ok]
        same = np.ones(len(a), bool)
        for q in range(4):
            same &= np.abs(gx[a + q] - gy[b + q]) < .002
        for q in range(5):
            hit[a[same] + q] = True
    return x[hit]


def close_to(when, marks):
    if not len(marks):
        return np.zeros(len(when), bool)
    edge = np.r_[-np.inf, np.sort(marks), np.inf]
    k = np.searchsorted(edge[1:-1], when)
    return np.minimum(when - edge[k], edge[k + 1] - when) < BESIDE


class Date:
    def __init__(self, clicks, offsets, error):
        self.tags = [t for t in offsets if t in clicks]
        self.whales = [Whale(*clicks[t], offsets[t]) for t in self.tags]
        n = len(self.tags)
        self.twice = {(i, j): listed_twice(self.whales[i].t, self.whales[j].t, error)
                      for i in range(n) for j in range(n) if i != j}
        for tag, w in zip(self.tags, self.whales):
            late = w.start >= AIR_GUNS_UNTIL.get(tag[:8], -np.inf)
            w.hunt, w.seen = w.hunt & late, w.seen & late
        for i, w in enumerate(self.whales):
            marks = np.concatenate([self.twice[i, j] for j in range(n) if j != i])
            w.doubt = close_to(w.start, marks)
            w.late_doubt = close_to(w.end, marks)
            w.every_hunt = w.hunt
            w.hunt = w.hunt & ~w.doubt & ~w.late_doubt

    def keep_doubtful(self):
        for w in self.whales:
            w.hunt, w.doubt = w.every_hunt, np.zeros(len(w.start), bool)

    def rows(self, shift=None, every=False):
        """(listener, its hunt, companion, companion's run, head start) known at the listener's first click."""
        out = []
        for i, w in enumerate(self.whales):
            for h in np.flatnonzero(w.hunt):
                found = []
                for j, c in enumerate(self.whales):
                    if j == i:
                        continue
                    now = w.start[h] - (0 if shift is None else shift[j] - shift[i])
                    r = np.searchsorted(c.start, now, "right") - 1
                    if r < 0 or not c.seen[r] or c.doubt[r]:
                        continue
                    k = np.searchsorted(c.t, now, "right") - 1
                    lead = now - c.start[r]
                    if now - c.t[k] <= STILL and k >= np.searchsorted(c.t, c.start[r]) and lead <= LONGEST_LEAD:
                        found.append((lead, i, h, j, r))
                if every:
                    out += found
                elif found:
                    out.append(min(found))  # the companion that began last
        return out


def weights(dates):
    """One over the variance of a whale's hunt lengths, drawn towards the average whale. Blind to head starts."""
    groups = [(d, i, w.length[w.hunt]) for d, D in dates.items() for i, w in enumerate(D.whales)]
    ss = {(d, i): ((x - x.mean()) ** 2).sum() if len(x) else 0.0 for d, i, x in groups}
    free = {(d, i): max(len(x) - 1, 0) for d, i, x in groups}
    pooled = sum(ss.values()) / sum(free.values())
    return {k: pooled * (free[k] + PRIOR) / (ss[k] + PRIOR * pooled) for k in ss}


def by_whale(listed):
    by = defaultdict(list)
    for r in listed:
        by[r[1]].append(r)
    return by


def moments(d, listed, lengths, weight):
    top = bottom = 0.0
    for i, v in by_whale(listed).items():
        x = np.array([r[0] for r in v])
        y = np.array([lengths[i][r[2]] for r in v])
        x = x - x.mean()
        top, bottom = top + weight[d, i] * (x * y).sum(), bottom + weight[d, i] * (x * x).sum()
    return top, bottom


def slope(rows, lengths, weight):
    """Pooled slope within whales: minutes of hunt per minute of head start. lengths[date][whale][run]."""
    parts = [moments(d, v, lengths[d], weight) for d, v in rows.items()]
    return sum(p[0] for p in parts) / sum(p[1] for p in parts)


def deal(whale, rng):
    """The whale's own hunts in another order over its own starts, each fitting before its next run."""
    at = np.flatnonzero(whale.hunt)
    out = whale.length.copy()
    room, order = whale.room[at].tolist(), whale.length[at].tolist()
    move = [k for k in range(len(at)) if order[k] <= room[k]]  # a hunt with a shorter real rest stays put
    if len(move) < 2:
        return out
    # random swaps keep every hunt within its room and reach every order that swaps can reach
    for a, b in rng.integers(0, len(move), (30 * len(move), 2)).tolist():
        a, b = move[a], move[b]
        if order[a] <= room[b] and order[b] <= room[a]:
            order[a], order[b] = order[b], order[a]
    out[at] = order
    return out


def p_low(true, drawn):
    return (1 + np.sum(np.array(drawn) <= true)) / (1 + len(drawn))


def dealt(dates, rows, weight, rng, n):
    return [slope(rows, {d: [deal(w, rng) for w in dates[d].whales] for d in rows}, weight) for _ in range(n)]


def moved(dates, real, weight, rng, n, least=20):
    """Whole records moved against each other by 10 to 120 min, each companion's own cycle kept."""
    out = []
    while len(out) < n:
        rows = {}
        for d, D in dates.items():
            while True:
                s = rng.choice([-1, 1], len(D.whales)) * rng.uniform(600, 7200, len(D.whales))
                s[0] = 0
                gaps = np.abs(s[:, None] - s)[np.triu_indices(len(s), 1)]
                if ((gaps >= 600) & (gaps <= 7200)).all():
                    break
            rows[d] = D.rows(shift=s)
        if sum(map(len, rows.values())) >= least:
            out.append(slope(rows, real, weight))
    return out


def coverage(dates, rows):
    print("date         hunts  doubtful  scored  whales  head start min: median (range)")
    for d, D in dates.items():
        lead = np.array([r[0] for r in rows[d]]) / 60
        hunts, kept = sum(w.every_hunt.sum() for w in D.whales), sum(w.hunt.sum() for w in D.whales)
        spread = f"{np.median(lead):5.1f} ({lead.min():.1f} to {lead.max():.1f})" if len(lead) else "-"
        print(f"{d}   {hunts:4d}      {hunts - kept:4d}    {len(lead):4d}    {len({r[1] for r in rows[d]}):4d}      {spread}")
    groups = {(d, i): len(v) for d in rows for i, v in by_whale(rows[d]).items()}
    many = {k: n for k, n in groups.items() if n > 1}
    print(f"all: {sum(groups.values())} rows, {sum(many.values())} from the {len(many)} whales with at least two, "
          f"on {len({d for d, _ in many})} dates")


# Superseded: uses the companion's real end, not its end in the dealt world. See amendment.md, fault 1.
def plant(dates, rows, lengths, share, extend, rng):
    """In dealt hunts, a share of listeners ends 0 to 5 min after the companion's run ends."""
    out = {d: [x.copy() for x in lengths[d]] for d in lengths}
    for d, listed in rows.items():
        W = dates[d].whales
        for _, i, h, j, r in listed:
            if rng.random() < share:
                goal = W[j].end[r] + rng.uniform(0, 300) - W[i].start[h]
                if goal >= SHORTEST and goal <= W[i].room[h] and (extend or goal < out[d][i][h]):
                    out[d][i][h] = goal
    return out


def lengths_of(dates):
    return {d: [w.length for w in D.whales] for d, D in dates.items()}


def spread(x):
    return f"mean {np.mean(x):+.3f}, 5 to 95% {np.quantile(x, .05):+.3f} to {np.quantile(x, .95):+.3f}"


def plan(near, clicks, rows, weight):
    """What the test could see. Uses dealt hunts only, so no real hunt meets its own head start."""
    rng = np.random.default_rng(1)
    print("\nhunts with a doubtful start or end, at the true clock and with each next tag 1,000 s off")
    for d, (tags, error) in NEAR.items():
        off = Date(clicks, {t: s + 1000 * k for k, (t, s) in enumerate(tags.items())}, error)
        print(f"  {d}  {sum((w.every_hunt & ~w.hunt).sum() for w in near[d].whales):3d}  "
              f"{sum((w.every_hunt & ~w.hunt).sum() for w in off.whales):3d}")
    size = np.concatenate([w.length[w.hunt] - w.length[w.hunt].mean() for D in near.values()
                           for w in D.whales if w.hunt.sum() > 1]) / 60
    print(f"\nhunt length about each whale's mean: sd {size.std():.1f} min, {len(size)} hunts")
    print(f"weights of whales: {min(weight.values()):.2f} to {max(weight.values()):.2f}")
    null = np.array(dealt(near, rows, weight, rng, 1999))
    cut = np.quantile(null, .05)
    print(f"dealt hunts: slope {spread(null)}, sd {null.std():.3f}")
    print("planted in dealt hunts: listeners that end 0 to 5 min after the companion")
    for extend in (False, True):
        for share in (0, .25, .5, .75, 1):
            got = []
            for _ in range(500):
                world = {d: [deal(w, rng) for w in near[d].whales] for d in rows}
                got.append(slope(rows, plant(near, rows, world, share, extend, rng), weight))
            print(f"  {'stop sooner or go on' if extend else 'stop sooner only    '} {share:4.0%}: "
                  f"slope {np.mean(got):+.3f}, below the 5% point in {np.mean(np.array(got) <= cut):.0%}")
    print("dealt p at most .05 and moved p at most .05 or .10")
    for extend in (False, True):
        for share in (0, .5, 1):
            seen = []
            for _ in range(100):
                world = {d: [deal(w, rng) for w in near[d].whales] for d in rows}
                world = plant(near, rows, world, share, extend, rng)
                b = slope(rows, world, weight)
                seen.append(p_low(b, moved(near, world, weight, rng, 99)) if b <= cut else 1)
            print(f"  {'stop sooner or go on' if extend else 'stop sooner only    '} {share:4.0%}: "
                  f"{np.mean(np.array(seen) <= .05):.0%} or {np.mean(np.array(seen) <= .10):.0%}")


def main():
    clicks = read(sys.argv[1])
    if "--shift" in sys.argv:  # rehearsal: the k-th tag of a date moved by k times this many seconds
        by = float(sys.argv[sys.argv.index("--shift") + 1])
        for d, (tags, error) in NEAR.items():
            NEAR[d] = {t: s + by * k for k, (t, s) in enumerate(tags.items())}, error
    near = {d: Date(clicks, *v) for d, v in NEAR.items()}
    far = {d: Date(clicks, *v) for d, v in FAR.items()}
    rows, far_rows = ({d: D.rows() for d, D in group.items()} for group in (near, far))
    weight, far_weight = weights(near), weights(far)
    print("NEAR PAIRS")
    coverage(near, rows)
    print("\nFAR PAIRS, tens of km apart")
    coverage(far, far_rows)
    if "--plan" in sys.argv:
        return plan(near, clicks, rows, weight)

    rng = np.random.default_rng(20261224)
    real = lengths_of(near)
    b = slope(rows, real, weight)
    null, wrong = dealt(near, rows, weight, rng, 9999), moved(near, real, weight, rng, 1999)
    p1, p2 = p_low(b, null), p_low(b, wrong)
    print("\nSCORE, minutes of hunt per minute of head start")
    print(f"slope {b:+.3f}")
    print(f"dealt hunts   {spread(null)}, p {p1:.4f}")
    print(f"moved clocks  {spread(wrong)}, p {p2:.4f}")
    part = {d: moments(d, rows[d], real[d], weight) for d in rows}
    names = [d for d in part if part[d][1] > 0]
    boot = []
    for _ in range(9999):
        pick = [part[names[k]] for k in rng.integers(0, len(names), len(names))]
        boot.append(sum(p[0] for p in pick) / sum(p[1] for p in pick))
    low, high = np.quantile(boot, [.025, .975])
    print(f"95% range, dates drawn again: {low:+.3f} to {high:+.3f}")
    left = {d: slope({k: v for k, v in rows.items() if k != d}, real, weight) for d in names}
    print("\neach date alone and the score without it")
    for d in names:
        t, u = part[d]
        print(f"  {d}  weight {u / sum(p[1] for p in part.values()):4.0%}  alone {t / u:+.2f}  without {left[d]:+.3f}")

    print("\nforecast of a held-out date, squared error in square minutes")
    forecast(rows, real, names, weight)
    print("\nplanned checks, no decision")
    checks(near, clicks, rows, real, weight, rng)
    s = slope(far_rows, lengths_of(far), far_weight)
    print(f"  {'far pair, 2017-07-05':52s} {sum(map(len, far_rows.values())):4d} rows  {s:+.3f}  "
          f"dealt p {p_low(s, dealt(far, far_rows, far_weight, rng, 1999)):.3f}")

    if p1 <= .05 and p2 <= .10 and max(left.values()) < 0:
        word = "SUPPORTED on reused recordings"
    elif low > HALF:
        word = f"NOT SUPPORTED, and a slope of {HALF} or steeper is outside the 95% range"
    else:
        word = "INCONCLUSIVE"
    print(f"\nby the frozen rule: {word}")


# Superseded: uses later hunts of the day and weights that saw the left-out date. See amendment.md, faults 2 and 3.
def forecast(rows, real, names, weight):
    """Mean of the whale's other scored hunts, with and without the head start. Slope from the other dates."""
    base, cue, gain = [], [], []
    for d in names:
        b = slope({k: v for k, v in rows.items() if k != d}, real, weight)
        one, two = [], []
        for i, v in by_whale(rows[d]).items():
            if len(v) < 2:
                continue
            x, y = np.array([(r[0], real[d][i][r[2]]) for r in v]).T / 60
            ex, ey = ((q * len(v) - q.sum()) / (len(v) - 1) for q in (x, y))  # own value less the mean of the others
            one += list(ey ** 2)
            two += list((ey - b * ex) ** 2)
        gain.append(np.mean(one) - np.mean(two))
        base, cue = base + one, cue + two
    print(f"  own history {np.mean(base):.2f}, with the head start {np.mean(cue):.2f}, {len(base)} hunts; "
          f"better on {sum(g > 0 for g in gain)} of {len(gain)} dates, equal-date gain {np.mean(gain):+.2f}")


def checks(near, clicks, rows, real, weight, rng):
    def line(name, dates, r, w, n=1999):
        s = slope(r, lengths_of(dates), w)
        p = p_low(s, dealt(dates, r, w, rng, n))
        print(f"  {name:52s} {sum(map(len, r.values())):4d} rows  {s:+.3f}  dealt p {p:.3f}")

    line("every whale the same weight", near, rows, {k: 1.0 for k in weight})
    line("every companion a row", near, {d: D.rows(every=True) for d, D in near.items()}, weight)
    line("clocks from clicks on both tags only", near, {d: rows[d] for d in rows if NEAR[d][1] == FINE}, weight)
    line("dates the silence test scored", near, {d: rows[d] for d in rows if d in SILENCE_TEST}, weight)
    line("the other dates", near, {d: rows[d] for d in rows if d not in SILENCE_TEST}, weight)
    for low, high in ((0, 15), (15, 61)):
        part = {d: [r for r in v if 60 * low <= r[0] < 60 * high] for d, v in rows.items()}
        line(f"head start {low} to {min(high, 60)} min", near, part, weight)
    loose = {d: Date(clicks, *v) for d, v in NEAR.items()}
    for D in loose.values():
        D.keep_doubtful()
    line("doubtful starts and ends kept", loose, {d: D.rows() for d, D in loose.items()}, weights(loose))

    # nothing that happens after the first click can change the hunt before it
    back = {d: [np.array([w.length[:h][w.hunt[:h]][-1] if w.hunt[:h].any() else np.nan for h in range(len(w.length))])
                for w in D.whales] for d, D in near.items()}
    keep = {d: [r for r in v if np.isfinite(back[d][r[1]][r[2]])] for d, v in rows.items()}
    print(f"  {'the hunt BEFORE, which the head start cannot change':52s} {sum(map(len, keep.values())):4d} rows  "
          f"{slope(keep, back, weight):+.3f}")
    A, Y = [], []
    for d, v in keep.items():
        for i, g in by_whale(v).items():
            w = near[d].whales[i]
            q = np.array([(r[0], back[d][i][r[2]], w.start[r[2]], real[d][i][r[2]]) for r in g])
            q = (q - q.mean(0)) * weight[d, i] ** .5
            A, Y = A + list(q[:, :3]), Y + list(q[:, 3])
    A = np.array(A)
    fit = np.linalg.lstsq(A / A.std(0), np.array(Y), rcond=None)[0] / A.std(0)
    print(f"  {'own last hunt and time of day held fixed':52s} {len(Y):4d} rows  {fit[0]:+.3f}")


if __name__ == "__main__":
    main()
