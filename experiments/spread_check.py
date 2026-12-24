"""Recount directly from T-736 peak lists without the primary track builder."""
from bisect import bisect_left, bisect_right
from itertools import product, pairwise
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spread import load, FILES


def near(series, t, radius):
    return series[bisect_left(series, t-radius):bisect_right(series, t+radius)]


def recount(bounds, channels):
    ref, c, d, check = channels
    bc, bd, cd, ba = bounds

    def matches(t, x=None, y=None):
        if x is None:
            left, right = near(c, t, bc), near(d, t, bd)
        else:
            left, right = near(c, t+x, 400), near(d, t+y, 400)
        return [(t, u, v) for u, v in product(left, right)
                if abs(u-v) <= cd and abs(t-u) <= bc and abs(t-v) <= bd]

    def step(p, past):
        t, u, v = p
        times = (reversed(near(ref, t-70000, 70000)) if past
                 else iter(near(ref, t+90000, 90000)))
        for s in times:
            if s == t:
                continue
            options = [q for q in matches(s, u-t, v-t)
                       if not past or max(q)-s <= 28000]
            if options:
                return options
        return []

    paths = {3: {}, 4: {}}
    for t in ref:
        options = {3: [], 4: []}
        for p in matches(t):
            if max(p)-t > 28000:
                continue
            seq = [p]
            for size in (2, 3, 4):
                prev = step(seq[0], True)
                if len(prev) != 1:
                    break
                seq = prev + seq
                gaps = [v[0]-u[0] for u, v in pairwise(seq)]
                if min(gaps) < 40000 or max(gaps) > 130000:
                    break
                if size >= 3 and all(17*median(gaps) <= 20*g <= 23*median(gaps) for g in gaps):
                    options[size].append(seq)
        for k, values in options.items():
            if len(values) == 1:
                paths[k][t] = values[0]

    def separate(a, b):
        offsets = []
        for p, q in product(a, b):
            diff = [u-v for u, v in zip(p, q)]
            if 0 in diff or max(abs(d-diff[0]) for d in diff) < 1200:
                return False
            offsets.append(diff[0])
        return all(sum(s <= r <= s+800 for r in offsets) < 3 for s in offsets)

    def fourth(seq, extra=None):
        end = seq[-1][0]
        valid = []
        for mark in near(check, end, ba):
            hits = [near(check, p[0]+mark-end, 400) for p in seq]
            if all(len(hit) == 1 for hit in hits):
                valid.append([hit[0] for hit in hits])
        if len(valid) != 1:
            return []
        if extra is None:
            return valid[0]
        more = near(check, extra+valid[0][-1]-end, 400)
        return valid[0]+more if len(more) == 1 else []

    trials, supported = [], 0
    for t, b in paths[4].items():
        if t > 11750000:
            continue
        supported += bool(fourth(b))
        candidates = [a for s, a in paths[3].items() if 1000 <= t-s <= 130000
                      and all(i < j for i, j in zip(a[-1], b[-1])) and separate(a, b)]
        if not candidates:
            continue
        tail = step(b[-1], False)
        if len(tail) != 1:
            continue
        gaps = [q[0]-p[0] for p, q in pairwise(b)]
        m = median(gaps)
        actual = tail[0][0]-t
        if actual <= 30000 or 9*m <= 5*actual <= 11*m:
            continue
        i, j, k = [p[0] for p in candidates[-1]]
        error = 4*actual-2*(m+gaps[-1])
        u, v = fourth(candidates[-1]), fourth(b, tail[0][0])
        good = len(set(u+v)) == 8 and u[-1] < v[-2]
        trials.append((i, j, k, *(p[0] for p in b), tail[0][0],
                       abs(error)/400, abs(error-(k-j)+(j-i))/400, int(good)))
    return supported, trials


if __name__ == "__main__":
    for file in FILES:
        day = file[:10]
        _, bounds, channels = load(Path(sys.argv[1]), day)
        count, rows = recount(bounds, channels)
        print(day, "supported", count, "scored", len(rows))
        for row in rows:
            print("trial", day, *row)
