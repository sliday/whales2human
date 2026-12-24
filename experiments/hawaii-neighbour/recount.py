"""Independent primary check. Standard library, explicit quantiles and exhaustive copy scan."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations
from math import log
from pathlib import Path
from statistics import mean, median

BIN, MS = 1_000_000, 20_000


def gaps(ts):
    return [b - a for a, b in zip(ts, ts[1:])]


def spread(ts):
    values = sorted(log(d / 100000) for d in gaps(ts) if 30000 <= d <= 200000)
    if len(values) < 8:
        return None

    def q(j):
        i, r = divmod((len(values) - 1) * j, 4)
        return (values[i] * (4 - r) + values[i + 1] * r) / 4

    return q(3) - q(1)


class Track:
    def __init__(self, ts, delays):
        self.delays = delays
        self.bins = defaultdict(list)
        for t in ts:
            self.bins[t // BIN].append(t)
        self.x = {b: spread(arr) for b, arr in self.bins.items()}
        g = gaps(ts)
        count = Counter()
        self.first = float("inf")
        for k in range(len(g) - 5):
            m = median(g[max(k - 5, 0):k + 6])
            if 30000 < m < 200000 and abs(g[k] - m) * 4 < m:
                count[ts[k] // BIN] += 1
                if count[ts[k] // BIN] >= 5 and len(ts) >= 18:
                    self.first = max(ts[k + 6], ts[17]) // BIN + 1
                    break

    def ready(self, j):
        return j >= self.first and all(self.x.get(i) is not None and i in self.delays for i in (j - 2, j - 1))

    def past(self, j):
        return gaps(self.bins[j - 2] + self.bins[j - 1])


def matching(a, b, j):
    x, y = a.past(j), b.past(j)
    for i in range(len(x) - 11):
        for k in range(len(y) - 11):
            misses = 0
            for t in range(12):
                misses += abs(x[i + t] - y[k + t]) >= 150
                if misses > 2:
                    break
            else:
                return True
    return False


def measure(day, tracks):
    n, errors = Counter(), []
    for j in range(2, 2 + max(max(x.bins) for x in tracks)):
        ready = [w for w in tracks if w.ready(j)]

        def apart(x, y):
            return min(abs(x.delays[i] - y.delays[i]) for i in (j - 2, j - 1)) >= MS

        for b in ready:
            ranked = defaultdict(list)
            for w in ready:
                if apart(b, w):
                    ranked[abs(w.delays[j - 1] - b.delays[j - 1])].append(w)
            if len(ranked) < 2 or max(ranked) - min(ranked) < MS:
                continue
            lo, hi = ranked[min(ranked)], ranked[max(ranked)]
            if len(lo) != 1 or len(hi) != 1 or not apart(lo[0], hi[0]):
                continue
            a, c = lo[0], hi[0]
            if any(matching(u, v, j) for u, v in combinations((a, b, c), 2)):
                continue
            n["attempt"] += 1
            if b.x.get(j) is None:
                continue
            own = b.x[j - 1]
            near = .9 * own + .1 * a.x[j - 1]
            far = .9 * own + .1 * c.x[j - 1]
            forecast = own, (own + b.x[j - 2]) / 2, near, far, (near + far) / 2
            err = tuple(abs(p - b.x[j]) for p in forecast)
            errors.append(err)
            n["win" if err[2] < err[4] else "loss" if err[2] > err[4] else "tie"] += 1
    scores = list(map(mean, zip(*errors)))
    print(day, len(errors), n, scores)
    return scores


if __name__ == "__main__":
    src = Path(__file__).resolve().parents[1] / "beat-pace-trains.txt"
    if sha256(src.read_bytes()).hexdigest() != "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398":
        raise SystemExit("Track table changed")
    tables = defaultdict(list)
    for line in src.read_text().splitlines():
        left, right = line.split("|")
        date, ident, *tokens = left.split()
        b0, *delays = right.split()
        delay = {i: int(z) for i, z in enumerate(delays, int(b0)) if z != "-"}
        tables[date].append(Track(list(accumulate(map(int, tokens))), delay))
    results = [measure(d, v) for d, v in sorted(tables.items())]
    print("Equal-date MAE", list(map(mean, zip(*results))))
