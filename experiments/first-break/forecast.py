"""Forecast which detection list retains a shared pace. See plan.md."""
import argparse
import hashlib
import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clock_ceiling

SOURCE = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


class Seed(NamedTuple):
    time: float
    start: float
    lag: float
    depth: float
    pace: float


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Check S429C clall.txt")
    times = {f"sw19_{day}{tag}": {} for day in (241, 248) for tag in "ab"}
    with path.open() as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            tag = tag.strip('"')
            if tag in times:
                times[tag].setdefault(float(t), float(z))
    return {k: np.array(sorted(v.items())) for k, v in times.items()}


def windows(side):
    gaps = np.diff(side[:, 0])
    if len(gaps) < 4:
        return np.empty(0, int)
    ok = (gaps > .2) & (gaps <= 2)
    return np.flatnonzero(ok[:-3] & ok[1:-2] & ok[2:-1] & ok[3:])


def matches(a, b):
    """Output start indices ordered by nominal availability, then A and B."""
    ia, ib = windows(a), windows(b)
    ta, tb = a[:, 0], b[:, 0]
    left, right = (np.searchsorted(tb[ib], ta[ia]+sign*3) for sign in (-1, 1))
    sizes = right-left
    i = np.repeat(ia, sizes)
    j = ib[np.repeat(left-(sizes.cumsum()-sizes), sizes)+np.arange(len(i))]
    k = np.arange(4)
    ga = np.diff(ta)[i[:, None]+k]
    gb = np.diff(tb)[j[:, None]+k]
    same = (abs(ga-gb) < .002).all(axis=1)
    i, j = i[same], j[same]
    gaps = np.column_stack((ga[same], gb[same]))
    pace = np.median(gaps, axis=1)
    regular = (abs(gaps-pace[:, None]) <= .25*pace[:, None]).all(axis=1)
    t = np.maximum(ta[i+4], tb[j+4])
    return [(i[q], j[q], pace[q]) for q in np.lexsort((j, i, t)) if regular[q]]


def triggers(a, b, lock=60, previous=-np.inf):
    out = []
    for i, j, m in matches(a, b):
        ta, za = a[i+4]
        tb, zb = b[j+4]
        t = max(ta, tb)
        if not 50 <= t <= 90000 or t-(out[-1].time if out else previous) < lock:
            continue
        if not np.isfinite(za-zb):
            raise ValueError("missing depth")
        out.append(Seed(t, min(a[i, 0], b[j, 0]), tb-ta, abs(za-zb), m))
    return out


def first_free(left, right, bound):
    """Merge intervals that cover the lower edge. Keep open endpoints."""
    order = np.argsort(left, axis=1)
    starts = np.take_along_axis(left, order, axis=1)
    ends = np.take_along_axis(right, order, axis=1)
    edge = np.maximum.accumulate(np.column_stack((np.full(len(left), -bound), ends)), axis=1)
    gaps = np.column_stack((starts >= edge[:, :-1], np.ones(len(left), bool)))
    return edge[np.arange(len(left)), gaps.argmax(axis=1)]


def clock(seed, history, wide=1):
    """Signs: +1 for A first, -1 for B first, 0 for no robust ordering."""
    past = [s for s in history if s.time <= seed.start-600 and s.depth > 30]
    if not past:
        limit = wide*(1+50e-6*abs(seed.time-42000))+.02+.05e-6*abs(seed.time-42000)+1e-9
        return int(np.sign(seed.lag)) if abs(seed.lag) > limit else 0
    drift = np.arange(-500*wide, 500*wide+1)*1e-7
    t, _, lag, z, _ = np.array(past).T
    h = t-42000
    centers = lag-drift[:, None]*h
    radius = (z-30)/1500
    witness = first_free(centers-radius, centers+radius, wide)
    valid = np.flatnonzero(witness <= wide)
    if not any((abs(centers[k]-witness[k])*1500+30+1e-7 >= z).all() for k in valid):
        return 0
    r = np.maximum(0, radius-abs(h)*.05e-6-1e-9)
    lo = first_free(centers-r, centers+r, wide)
    hi = -first_free(-centers-r, -centers+r, wide)
    ok = lo <= hi
    dt = seed.time-42000
    delta = abs(dt)*.05e-6+1e-9
    current = seed.lag-drift[ok]*dt
    if np.min(current-hi[ok])-delta > .02:
        return 1
    if np.max(current-lo[ok])+delta < -.02:
        return -1
    return 0


def count(a, b, start, end, pace, mask=False):
    pieces = [tag[np.searchsorted(tag[:, 0], start):np.searchsorted(tag[:, 0], end)] for tag in (a, b)]
    skip = [np.zeros(len(s), bool) for s in pieces]
    if mask:
        for i, j, _ in matches(*pieces):
            skip[0][i:i+5] = skip[1][j:j+5] = True
    result = []
    for piece, omit in zip(pieces, skip):
        gaps = np.diff(piece[:, 0])
        ok = (gaps >= .75*pace) & (gaps <= 1.25*pace)
        result.append(int(sum(ok & ~omit[:-1] & ~omit[1:])))
    return result


def trials(a, b, lock=60, wide=1, mask=False, truncate=False):
    seeds = triggers(a, b, lock)
    block, last = 0, -np.inf
    for n, s in enumerate(seeds):
        block += int(s.time-last > 600)
        last = s.time
        vote = clock(s, seeds[:n], wide)
        if truncate:
            # The fifth marks span at most 11.008 seconds from the first.
            earlier = [x[(x[:, 0] >= last-12) & (x[:, 0] <= last)] for x in (a, b)]
            replay = triggers(*earlier, lock, seeds[n-1].time if n else -np.inf)
            if not replay or replay[0] != s or clock(replay[0], seeds[:n], wide) != vote:
                raise ValueError(f"prefix disagreement at {n+1}")
        lo = s.time+(8 if wide == 2 else 6)
        pre = count(a, b, s.start-30, s.start, s.pace, mask)
        post = count(a, b, lo, lo+30, s.pace, mask)
        complete = all(x[0, 0] <= s.start-30 and x[-1, 0] >= lo+30 for x in (a, b))
        yield [n+1, block, *pre, *post, int(complete), int(np.sign(s.lag)), vote, clock(s, [], wide)]


def report(day, mode, rows, details):
    table = np.array(rows, int).reshape(-1, 10)
    _, block, a, b, c, d, complete, raw, vote, naive = table.T
    if mode == "prior":
        vote = naive
    pre, post = np.sign(a-b), np.sign(c-d)
    decisive = complete.astype(bool) & (post != 0)
    use = decisive & (vote != 0)
    print(day, mode, "issued/incomplete/ties/both-zero", len(rows), sum(complete == 0),
          sum((complete == 1) & (post == 0)), sum((complete == 1) & (c+d == 0)))
    print("all decisive", sum(decisive), "wins A,B", sum(decisive & (post == 1)),
          sum(decisive & (post == -1)), "correct history/raw (ties half)",
          *[sum((1+p[decisive]*post[decisive])/2) for p in (pre, raw)])
    if details:
        for row in table:
            print("trial", day, mode, *row)
    print("coverage A,B,abstain", *(sum(decisive & (vote == v)) for v in (1, -1, 0)))
    if not use.any():
        return
    ids = np.unique(block[use])
    scores = (1+np.column_stack([vote, pre, raw, np.ones(len(rows)), -np.ones(len(rows))])*post[:, None])/2
    means = np.array([scores[use & (block == i)].mean(0) for i in ids])
    opposed = use & (vote*pre < 0)
    print("correct order/history/raw/A/B", *scores[use].sum(0), "opposed order wins/total",
          sum(opposed & (vote == post)), sum(opposed), "miss IDs", *table[use & (vote != post), 0])
    print("blocks", len(ids), "accuracy", *means.mean(0))
    # Opposite votes can gain at most one point. A prior tie can gain half.
    possible = clock_ceiling.fixed_votes(block[use], vote[use], pre[use])
    print("fixed vote cap", possible, "percentage points", float(possible*100))
    if len(ids) > 1:
        gain = means[:, 0]-means[:, 1]
        drop = (gain.sum()-gain)/(len(gain)-1)
        print("drop range", min(drop), max(drop), "worst omitted", ids[drop.argmin()])


def main(path, details):
    tags = read(path)
    for day, shift in [(241, 4230), (248, 6586)]:
        a = tags[f"sw19_{day}a"]
        b = tags[f"sw19_{day}b"]+[shift, 0]
        print(day, "marks A/B", len(a), len(b), "regular seeds", len(matches(a, b)))
        rows = list(trials(a, b, truncate=True))
        report(day, "main", rows, details)
        report(day, "prior", rows, False)
        for mode, kw in [("wide", {"wide": 2}), ("separate", {"lock": 90}), ("mask", {"mask": True})]:
            extra = list(trials(a, b, truncate=True, **kw))
            report(day, mode, extra, details)
            if mode == "mask":
                seeds = triggers(a, b)
                clock_ceiling.analyze(day, "main", rows, seeds)
                clock_ceiling.analyze(day, "mask", extra, seeds)
        for move in (-1200, -600, 600, 1200):
            print("decoy", day, move, len(triggers(a, b+[move, 0])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.input, args.details)
