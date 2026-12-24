"""Does a hunting whale fall silent more often while a companion clicks than while it is silent too? See plan.md.

  score.py --selftest
  score.py CLALL --describe   hunting time, silences and shared clicks for each whale, nothing about pairs of silences
  score.py CLALL --power      planted turn-taking after the companion's record was moved
  score.py CLALL --score      the one planned score
CLALL is clall.txt, kept outside the repository. Its digest is checked by ../companion-stop/companion_stop.py, whose
clocks, dives and rule for shared clicks (@Danikanik, #1229) are used here unchanged.
"""
import math, os, sys
from itertools import combinations
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "companion-stop"), str(HERE.parent / "hunt-together")]
sys.dont_write_bytecode = True
import companion_stop as cs  # noqa: E402
import hunt_together as ht  # noqa: E402

SILENT, BESIDE, SHORTEST = 5.0, 10, 600                 # s without a click; s left out around a shared click; s of joint hunting
LAGS, DRAWS, SEED = (60, 300), 19999, 20261224          # s by which one record is moved
BUZZES = ("sw18_140", "sw19_241", "sw21_215")           # lists that hold the fast clicks of feeding buzzes
LATE = {"sw15_091a": 6432.0}                            # its clock skips 11.23 s here (#429); only later times fit the offset


def windows(clicks, dates):
    """For every stretch of joint hunting: date, pair, and per second whether each whale is silent and whether it counts."""
    out = []
    for date, groups in dates.items():
        for number, g in enumerate(groups):
            for a, b in combinations(g, 2):
                whale, time, hunts = {}, {}, {}
                for tag in (a, b):
                    t, z = clicks[tag]
                    lo, hi = cs.SPAN.get((date, number, tag), (LATE.get(tag, 0), np.inf))
                    keep = (t >= lo) & (t <= hi) & (t + g[tag] >= cs.QUIET.get(date, -np.inf))
                    w = cs.Whale(t[keep], z[keep])
                    time[tag] = t[keep] + g[tag]
                    hunts[tag] = [(s + g[tag], e + g[tag]) for s, e, h in zip(w.start, w.end, w.hunt) if h]
                twice = np.unique(np.r_[cs.shared(time[a], time[b]), cs.shared(time[b], time[a])])
                for s, e in hunts[a]:
                    for s2, e2 in hunts[b]:
                        lo, hi = math.ceil(max(s, s2)), math.floor(min(e, e2))
                        if hi - lo >= SHORTEST:
                            when = np.arange(lo, hi)
                            clear = np.ones(len(when), bool)
                            for x in twice[(twice > lo - BESIDE) & (twice < hi + BESIDE)]:
                                clear[max(0, int(x - lo) - BESIDE):int(x - lo) + BESIDE + 1] = False
                            out.append((date, a + b[-1], [silent(time[t], when) for t in (a, b)], clear))
    return out


def silent(t, when):
    """Seconds whose middle lies in a gap of at least SILENT seconds between two of the whale's own clicks."""
    k = np.clip(np.searchsorted(t, when + 0.5), 1, len(t) - 1)
    return t[k] - t[k - 1] >= SILENT


def slide(window):
    """Seconds with both silent when the second record is rolled by every lag, scaled to the seconds that count at lag 0."""
    _, _, (x, y), clear = window
    f = lambda v: np.fft.rfft(v.astype(float))
    cross = lambda p, q: np.fft.irfft(np.conj(f(q)) * f(p), len(clear)).round(6)
    both, valid = cross(x & clear, y & clear), cross(clear, clear)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(valid > 0, both / np.maximum(valid, 1), 0) * clear.sum()


class Test:
    def __init__(self, wins):
        self.wins, self.dates = wins, sorted({w[0] for w in wins})
        self.date = np.array([self.dates.index(w[0]) for w in wins])
        self.slides = [slide(w) for w in wins]
        lags = np.r_[-np.arange(LAGS[0], LAGS[1] + 1), np.arange(LAGS[0], LAGS[1] + 1)]
        self.near = [s[lags % len(s)] for s in self.slides]
        self.seen = np.array([s[0] for s in self.slides])
        self.mean = np.array([n.mean() for n in self.near])

    def total(self, per_window):
        """Mean over dates of the log ratio of seen to expected seconds with both silent, a minute added to each."""
        add = np.zeros((len(self.dates),) + per_window.shape[1:])
        np.add.at(add, self.date, per_window)
        expect = np.bincount(self.date, self.mean)
        return np.log((add + 60) / (expect.reshape((-1,) + (1,) * (add.ndim - 1)) + 60)).mean(0)

    def run(self, draws=DRAWS, seed=SEED):
        rng = np.random.default_rng(seed)
        null = self.total(np.array([n[rng.integers(len(n), size=draws)] for n in self.near]))
        got = float(self.total(self.seen))
        return dict(ratio=math.exp(got), log=got, sd=null.std(ddof=1), low=(1 + (null <= got).sum()) / (draws + 1),
                    high=(1 + (null >= got).sum()) / (draws + 1), seen=self.seen.sum(), expected=self.mean.sum(),
                    hours=sum(w[3].sum() for w in self.wins) / 3600, windows=len(self.wins), dates=len(self.dates))


def limits(r):
    return math.exp(r["log"] - 1.96 * r["sd"]), math.exp(r["log"] + 1.96 * r["sd"])


def without(wins):
    dates = sorted({w[0] for w in wins})
    return {d: float(np.exp((t := Test([w for w in wins if w[0] != d])).total(t.seen))) for d in dates}


def reading(r, left, buzz):
    lo, hi = limits(r)
    if r["low"] <= 0.025 and max(left.values()) < 1 and buzz < 1:
        return "ONE LISTENS WHILE THE OTHER CLICKS"
    if r["high"] <= 0.025 and min(left.values()) > 1 and buzz > 1:
        return "SILENT TOGETHER"
    return "NO TURN-TAKING OF 20% OR MORE" if lo > 0.8 else "UNDETERMINED"


def show(name, r):
    lo, hi = limits(r)
    print(f"{name:40s} {r['hours']:5.1f} h in {r['windows']:3d} stretches on {r['dates']} dates | both silent {r['seen']:6.0f} s vs {r['expected']:6.0f} s | "
          f"ratio {r['ratio']:.2f} ({lo:.2f}-{hi:.2f}), p low {r['low']:.4f}, high {r['high']:.4f}", flush=True)


def planted(wins, share, rng):
    """Roll the second record away, then move that share of its silences that meet one of the companion's to a free place."""
    out = []
    for date, name, (x, y), clear in wins:
        n = len(clear)
        y = np.roll(y, rng.choice((-1, 1)) * rng.integers(LAGS[0], LAGS[1] + 1)).copy()
        edge = np.flatnonzero(np.diff(np.r_[False, y, False].astype(int)))
        for s, e in zip(edge[::2], edge[1::2]):
            if x[s:e].any() and rng.random() < share:
                y[s:e] = False
                free = [k for k in range(max(0, s - 120), min(n - (e - s), s + 120)) if not x[k:k + e - s].any() and not y[max(0, k - 1):k + e - s + 1].any()]
                k = rng.choice(free) if free else s
                y[k:k + e - s] = True
        out.append((date, name, [x, y], clear))
    return out


def power(wins, worlds=100):
    for share in (0, 0.2, 0.4):
        said, got = [], []
        for k in range(worlds):
            w = planted(wins, share, np.random.default_rng((SEED, k)))
            r = Test(w).run(1999, k)
            b = Test([q for q in w if q[0] in BUZZES])
            said.append(reading(r, without(w), float(np.exp(b.total(b.seen)))))
            got.append(r["ratio"])
        print(f"planted {share:.0%}: median ratio {np.median(got):.2f} | " + ", ".join(f"{s.lower()} {said.count(s) / worlds:.0%}" for s in sorted(set(said))), flush=True)


def selftest():
    rng = np.random.default_rng(1)
    wins = []
    for d in range(6):
        for _ in range(6):
            x, y = (np.convolve(rng.random(2400) < 0.012, np.ones(9))[:2400] > 0 for _ in (0, 1))
            wins.append((f"d{d}", "ab", [x, y], np.ones(2400, bool)))
    t = Test(wins)
    x, y = wins[0][2]
    assert abs(t.slides[0][0] - (x & y).sum()) < 1e-3 and abs(t.slides[0][7] - (x & np.roll(y, 7)).sum()) < 1e-3
    r = t.run(1999)
    assert 0.75 < r["ratio"] < 1.3 and r["low"] > 0.01 and r["high"] > 0.01
    turns = Test(planted(wins, 1.0, rng)).run(1999)
    same = Test([(d, n, [x, x | y], c) for d, n, (x, y), c in wins]).run(1999)
    assert turns["ratio"] < 0.6 and turns["low"] < 0.01 and same["ratio"] > 2 and same["high"] < 0.01
    assert list(silent(np.array([0., 1, 7, 8]), np.arange(8))) == [False] + [True] * 6 + [False]
    print("selftest passed")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    clicks = cs.read(sys.argv[1])
    near, far = windows(clicks, ht.NEAR), windows(clicks, ht.FAR)
    for d in sorted({w[0] for w in near + far}):
        some = [w for w in near + far if w[0] == d]
        time = sum(w[3].sum() for w in some)
        print(f"{d}: pairs {sorted({w[1] for w in some})}, {len(some)} stretches, {time / 3600:.1f} h counted, "
              f"{1 - time / sum(len(w[3]) for w in some):.0%} left out beside shared clicks, silent {np.mean([np.r_[w[2][0], w[2][1]].mean() for w in some]):.0%}")
    if "--power" in sys.argv:
        return power(near)
    if "--score" not in sys.argv:
        return
    r, left = Test(near).run(), without(near)
    buzz = Test([w for w in near if w[0] in BUZZES]).run()
    show("NEAR PAIRS", r)
    print("   without one date:", {k: round(v, 2) for k, v in left.items()})
    print("READING:", reading(r, left, buzz["ratio"]))
    print("\nReported. Only the first row takes part in a reading, by its side of 1")
    show("dates whose lists hold buzzes", buzz)
    show("the other dates", Test([w for w in near if w[0] not in BUZZES]).run())
    show("pairs 5 to 54 km apart", Test(far).run())
    for d in sorted({w[0] for w in near}):
        show("   " + d, Test([w for w in near if w[0] == d]).run())


if __name__ == "__main__":
    main()
