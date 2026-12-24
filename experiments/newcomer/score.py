"""When another whale starts to click nearby, do the whales already hunting there leave or change depth? See plan.md.

  score.py --selftest
  score.py --first      2018-2019, the season on which the rules were made
  score.py --power      2019-2020 with the arrivals dealt out again inside each recording, and planted reactions
  score.py --score      2019-2020, the one planned score
Reads four small tables of ../adeon (@abarsegov, #1254 and #1257). No download.
"""
import csv, math, os, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
import numpy as np

ADEON = Path(__file__).resolve().parent.parent / "adeon"
SEASONS = {"first": ("first-minutes.csv", "first-pairs.csv"), "second": ("vertical-minutes.csv", "heading-pairs.csv")}
SEED, BOOT, SHUFFLES = 20261225, 2000, 1999
STEEP = 10.0                                            # m in a minute that count as sinking or rising


def read(season):
    """One row for every minute m in which a whale is heard in m - 1 and m and the recording goes on: a resident-minute."""
    minutes, pairs = SEASONS[season]
    depth, reach, length, day = defaultdict(lambda: defaultdict(dict)), {}, {}, {}
    for r in csv.DictReader(open(ADEON / minutes)):
        k, w = r["recording"], int(r["whale"])
        depth[k][w][int(r["minute"])] = float(r["depth"])
        reach[k, w], length[k], day[k] = float(r["range"]), int(r["minutes"]), r["station_day"]
    apart = {(r["recording"], *sorted((int(r["whale_a"]), int(r["whale_b"])))) for r in csv.DictReader(open(ADEON / pairs))}
    rows = []
    for k, whales in depth.items():
        for w, y in whales.items():
            for m in range(1, length[k] - 1):
                if m - 1 in y and m in y:
                    came = [v for v, x in whales.items() if v != w and min(x) == m]
                    sure = [v for v in came if (k, *sorted((v, w))) in apart]
                    if came and not sure:
                        continue                        # may be the resident's own broken track or an echo
                    rows.append(dict(rec=k, day=day[k], m=m, five=length[k] == 5, came=bool(sure), depth=y[m], last=y[m] - y[m - 1],
                                     range=reach[k, w], others=sum(v != w and m - 1 in x for v, x in whales.items()), age=min(m - min(y), 4),
                                     left=m + 1 not in y, move=y[m + 1] - y[m] if m + 1 in y else math.nan,
                                     near=bool(sure) and float(np.mean([reach[k, v] for v in sure])) < reach[k, w]))
    return rows


class Data:
    def __init__(self, rows):
        col = lambda f, t=float: np.array([f(r) for r in rows], t)
        self.came, self.near = col(lambda r: r["came"], bool), col(lambda r: r["near"], bool)
        self.left, self.move = col(lambda r: r["left"]), col(lambda r: r["move"])
        names, days = sorted({r["rec"] for r in rows}), sorted({r["day"] for r in rows})
        self.rec, self.day, self.days = col(lambda r: names.index(r["rec"]), int), col(lambda r: days.index(r["day"]), int), len(days)
        self.own = np.column_stack([np.ones(len(rows)), col(lambda r: r["last"] > STEEP), col(lambda r: r["last"] < -STEEP),
                                    col(lambda r: (r["depth"] - 400) / 200), col(lambda r: math.log(r["range"] / 1500)), col(lambda r: r["others"]),
                                    col(lambda r: r["age"] - 2), col(lambda r: r["five"])] + [col(lambda r: r["m"] == q) for q in range(2, 8)])
        self.line = np.column_stack([np.ones(len(rows)), col(lambda r: r["last"]), col(lambda r: (r["depth"] - 400) / 200), col(lambda r: r["others"])])


def logistic(X, y, g, w):
    """Weighted logistic regression, a small ridge on all but the first column, one intercept of variance 1 per recording."""
    n, b, u, P = g.max() + 1, np.zeros(X.shape[1]), np.zeros(g.max() + 1), np.r_[0, np.full(X.shape[1] - 1, 0.1)]
    for _ in range(50):
        p = 1 / (1 + np.exp(-(X @ b + u[g])))
        W, r = w * p * (1 - p), w * (y - p)
        inner = np.bincount(g, W, n) + 1
        cross = np.array([np.bincount(g, W * x, n) for x in X.T])
        step = np.linalg.solve((X * W[:, None]).T @ X + np.diag(P) - (cross / inner) @ cross.T, X.T @ r - P * b - (cross / inner) @ (np.bincount(g, r, n) - u))
        u += (np.bincount(g, r, n) - u - cross.T @ step) / inner
        b += step
        if np.abs(step).max() < 1e-7:
            break
    return b


def effects(d, w=None):
    """Log odds of leaving after an arrival farther than the resident, after a nearer one, after any; m a minute in depth."""
    w = np.ones(len(d.left)) if w is None else w
    far, near = d.came & ~d.near, d.near
    split = logistic(np.column_stack([d.own, far, near]), d.left, d.rec, w)[-2:]
    every = logistic(np.column_stack([d.own, d.came]), d.left, d.rec, w)[-1]
    k = np.isfinite(d.move)
    X, v = np.column_stack([d.line, d.came])[k], w[k]
    move = np.linalg.solve((X * v[:, None]).T @ X + 1e-9 * np.eye(X.shape[1]), (X * v[:, None]).T @ d.move[k])[-1]
    return np.array([split[0], split[1], every, move])


def interval(d, draws=BOOT, seed=SEED):
    """Resample station-days."""
    rng = np.random.default_rng(seed)
    got = np.array([effects(d, np.bincount(rng.integers(d.days, size=d.days), minlength=d.days)[d.day].astype(float)) for _ in range(draws)])
    return np.quantile(got, [0.025, 0.05, 0.975], axis=0), got


def chance(d, e, draws=SHUFFLES, seed=SEED):
    """One-sided p, low and high, for every effect when the arrivals are dealt out again inside each recording."""
    rng = np.random.default_rng((seed, 9))
    got = np.array([effects(shuffled(d, rng)) for _ in range(draws)])
    return (1 + (got <= e).sum(0)) / (draws + 1), (1 + (got >= e).sum(0)) / (draws + 1), np.median(got, 0)


def reading(e, q, low, high, cases):
    """Each half needs its interval and its shuffles to agree."""
    if cases < 60:
        return "TOO FEW CASES", ""
    lo, hi = q[0], q[2]
    stay = "THEY LEAVE" if lo[0] > 0 and high[0] <= .025 and e[2] > 0 else "THEY STAY LONGER" if hi[0] < 0 and low[0] <= .025 and e[2] < 0 else \
        "NO TWOFOLD CHANGE IN LEAVING" if lo[0] > -math.log(2) and hi[0] < math.log(2) else "UNDETERMINED"
    deep = "THEY SINK" if lo[3] > 0 and high[3] <= .025 else "THEY RISE" if hi[3] < 0 and low[3] <= .025 else \
        "NO SHIFT OF 10 M A MINUTE" if max(-lo[3], hi[3]) < 10 else "UNDETERMINED"
    return stay, deep


def show(d, e, q, got):
    for j, name in enumerate(("newcomer farther than the resident", "newcomer nearer", "any newcomer")):
        n = int((d.came & ~d.near).sum() if j == 0 else d.near.sum() if j == 1 else d.came.sum())
        print(f"  odds of leaving, {name:35s} {math.exp(e[j]):.2f} ({math.exp(q[0, j]):.2f}-{math.exp(q[2, j]):.2f}), {n} cases")
    gap = got[:, 1] - got[:, 0]
    print(f"  nearer over farther {math.exp(e[1] - e[0]):.2f} ({math.exp(np.quantile(gap, .025)):.2f}-{math.exp(np.quantile(gap, .975)):.2f}), above 1 in {np.mean(gap > 0):.1%} of draws")
    print(f"  move in depth in the next minute, any newcomer {e[3]:+.1f} m ({q[0, 3]:+.1f} to {q[2, 3]:+.1f}), {int((d.came & np.isfinite(d.move)).sum())} cases")


def describe(d, name):
    print(f"{name}: {len(d.left)} resident-minutes in {d.rec.max() + 1} recordings on {d.days} station-days, "
          f"{int(d.came.sum())} with an arrival on {len(set(d.day[d.came]))} station-days, {d.left.mean():.1%} leave in the next minute")


def shuffled(d, rng):
    """Deal the arrivals out again among the resident-minutes of each recording."""
    out = object.__new__(Data)
    out.__dict__.update(d.__dict__)
    order = np.lexsort((rng.random(len(d.rec)), d.rec))
    home = np.lexsort((np.arange(len(d.rec)), d.rec))
    out.came, out.near, out.left, out.move = d.came.copy(), d.near.copy(), d.left.copy(), d.move.copy()
    out.came[home], out.near[home] = d.came[order], d.near[order]
    return out


def one_world(job):
    odds, metres, k = job
    d = Data(read("second"))
    rng = np.random.default_rng((SEED, k))
    s, base = shuffled(d, rng), d.left.mean()
    flip = (odds * base / (1 - base + odds * base) - base) / (1 - base)                 # stayers who now leave
    s.left[s.came & (s.left == 0) & (rng.random(len(s.left)) < flip)] = 1
    s.move[s.left == 1] = np.nan
    s.move[s.came] += metres
    e, (q, _) = effects(s), interval(s, 200, k)
    low, high, _ = chance(s, e, 199, k)
    return reading(e, q, low, high, 999)


def power(worlds=60):
    with ProcessPoolExecutor(8) as pool:
        for odds, metres in ((1, 0), (2, 5), (3, 10)):
            said = defaultdict(int)
            for words in pool.map(one_world, [(odds, metres, k) for k in range(worlds)], chunksize=2):
                for word in words:
                    said[word] += 1
            print(f"planted odds {odds}, {metres:2d} m a minute: " + ", ".join(f"{w.lower()} {n / worlds:.0%}" for w, n in sorted(said.items())), flush=True)


def selftest():
    rng = np.random.default_rng(3)
    rows = []
    for k in range(300):
        for i in range(6):
            came = rng.random() < 0.25
            left = rng.random() < (0.5 if came else 0.2)
            rows.append(dict(rec=f"r{k}", day=f"d{k % 40}", m=1 + i, five=False, came=came, near=came and rng.random() < .5, depth=400 + 100 * rng.normal(), last=20 * rng.normal(),
                             range=1500., others=1, age=2, left=left, move=math.nan if left else 5 * rng.normal() + 8 * came))
    d = Data(rows)
    e, (q, _) = effects(d), interval(d, 200)
    low, high, _ = chance(d, e, 99)
    assert 2.5 < math.exp(e[2]) < 6 and 6 < e[3] < 10 and reading(e, q, low, high, 400) == ("THEY LEAVE", "THEY SINK")
    s = shuffled(d, rng)
    assert s.came.sum() == d.came.sum() and all(s.came[d.rec == r].sum() == d.came[d.rec == r].sum() for r in range(300))
    e, (q, _) = effects(s), interval(s, 200)
    assert 0.6 < math.exp(e[2]) < 1.6 and abs(e[3]) < 2
    print("selftest passed")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if "--first" in sys.argv:
        d = Data(read("first"))
        describe(d, "2018-2019")
        e, (q, got) = effects(d), interval(d)
        show(d, e, q, got)
        low, high, _ = chance(d, e)
        return print("  dealt out again, p low / high:", ", ".join(f"{n} {a:.3f} / {b:.3f}" for n, a, b in zip(("farther", "nearer", "any", "depth"), low, high)))
    d = Data(read("second"))
    describe(d, "2019-2020")
    print(f"  arrivals farther than the resident {int((d.came & ~d.near).sum())}, nearer {int(d.near.sum())}")
    if "--power" in sys.argv:
        return power()
    assert "--score" in sys.argv
    e, (q, got) = effects(d), interval(d)
    show(d, e, q, got)
    low, high, middle = chance(d, e)
    for j, name in enumerate(("leaving, farther", "leaving, nearer", "leaving, any", "depth, any")):
        print(f"  dealt out again: {name:17s} p low {low[j]:.4f}, high {high[j]:.4f}, median " + (f"{middle[j]:+.1f} m" if j == 3 else f"{math.exp(middle[j]):.2f}"))
    print("READING:", " | ".join(reading(e, q, low, high, int((d.came & ~d.near).sum()))))
    print("\nReported, never in a reading: without one of the five days with most arrivals")
    for day in np.argsort(-np.bincount(d.day[d.came], minlength=d.days))[:5]:
        w = (d.day != day).astype(float)
        x = effects(d, w)
        print(f"  odds farther {math.exp(x[0]):.2f}, nearer {math.exp(x[1]):.2f}, any {math.exp(x[2]):.2f}, depth {x[3]:+.1f} m")


if __name__ == "__main__":
    main()
