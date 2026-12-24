"""Would the next-click test (T-429) notice animals that time their calls on each other? See plan.md.

  score.py FROGS gate                 is the known answer there (own code)
  score.py FROGS frozen [stitch]      next_click.py unchanged, as it was run on whales
  score.py FROGS fair SET [WHALES]    both kinds of chance. SET is stitched, asis, whales or whales13
                                      stitched adds the dose and the plants, whales the plants
  score.py FROGS more                 other time scales, delays, clock errors
  score.py FROGS near [WHALES]        the small clock errors alone, one error for both directions
  score.py FROGS part WHALES          after the score: an answer in some dives only, wrong clocks as chance
FROGS is the folder with the four zips of inputs.sha256, WHALES the file clall.txt of S429C.
"""
import multiprocessing
import pathlib
import sys
import tempfile
import warnings
import zipfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import next_click as nc  # noqa: E402

warnings.filterwarnings("ignore", message="Mean of empty slice")
warnings.filterwarnings("ignore", message="Degrees of freedom")
FILES = {"fg080526": "rsos191693supp2.zip", "fg080616": "rsos191693supp3.zip",
         "fg080617": "rsos191693supp4.zip", "fg090529": "rsos191693supp5.zip"}
PAIRS = {(n + x, n + y): 0. for n in FILES for x, y in ("ab", "ac", "bc")}
LAGS = np.arange(-2., 5)
MEASURES = "timing", "position"
RUNS, DRAWS = 2000, 100
NEAR = [s * k for k in (10, 15, 20, 30, 45, 60) for s in (1, -1)]


# ---------- input ----------

def frogs(folder):
    """Call times in seconds as published, repeated time stamps dropped."""
    out = {}
    for night, name in FILES.items():
        with zipfile.ZipFile(pathlib.Path(folder) / name) as z:
            for member in z.namelist():
                if "__MACOSX" not in member and member.endswith(".dat"):
                    out[night + "abc"[int(member[-5]) - 1]] = np.unique([float(x) for x in z.read(member).split()])
    assert len(out) == 12
    return out


def scale(raw):
    """One factor for all: the median frog then has the median gap of the whales, 0.5 s."""
    return .5 / np.median([np.median(g[g < 1]) for g in map(np.diff, raw.values())])


def stitch(clicks, rest=3.):
    """Shorten every silence of a whole trio to `rest` seconds, on one clock for its three frogs."""
    out = {}
    for n in FILES:
        every = np.unique(np.concatenate([clicks[n + x] for x in "abc"]))
        lost = np.r_[0, np.cumsum(np.maximum(np.diff(every) - rest, 0))]
        for x in "abc":
            out[n + x] = clicks[n + x] - lost[np.searchsorted(every, clicks[n + x])]
    return out


_work = None


def _call(job):
    return _work(job)


def spread(work, jobs, chunk=8):
    """map() over all cores. Every job carries its own seed, so the number of cores changes nothing."""
    global _work
    _work = work
    with multiprocessing.get_context("fork").Pool() as pool:
        return pool.map(_call, jobs, chunk)


class Set:
    """Clicks, directions and the original program's view of them. `gap` and `least` define a stretch,
    `beside` how many stretches either side may stand in for one (None: all)."""

    def __init__(self, source, clicks, gap, least, lags=LAGS, beside=3):
        self.clicks = {k: nc.usual(t) for k, t in clicks.items()}
        self.pairs, self.ear = nc.setup(source, self.clicks, True)
        self.lags, self.days = lags, np.array([p[0][:8] for p in self.pairs])
        self.parts, self.beside, half = {}, beside, len(self.pairs) // 2
        self.sign = np.repeat([1, -1], half)
        for k, t in self.clicks.items():
            cut = np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > gap) + 1)
            self.parts[k] = [x for x in cut if len(x) >= least]

    def sent(self, a, rng=None, share=0.):
        """The partner's train of (time, gap, usable). Without rng its real stretches. With rng each stretch
        stays with chance `share`, or its span is filled with other stretches of the same animal, one after
        another from their first click. One that reaches the end of the span is preferred."""
        t, gap, ok = self.ear[a][3]
        parts, time, gaps, good = self.parts[a], [], [], []
        length = np.array([t[p[-1]] - t[p[0]] for p in parts])
        for i, part in enumerate(parts):
            start, end = t[part[0]], t[part[-1]]
            if rng is None or rng.random() < share:
                time.append(t[part]), gaps.append(gap[part]), good.append(ok[part])
                continue
            others = np.array([j for j in range(len(parts)) if j != i and (self.beside is None or abs(j - i) <= self.beside)])
            while start < end:
                enough = others[length[others] >= end - start]
                d = parts[rng.choice(enough if len(enough) else others)]
                now = t[d] - t[d[0]] + start
                keep = now <= end
                time.append(now[keep]), gaps.append(gap[d][keep]), good.append(ok[d][keep] & (np.arange(keep.sum()) > 0))
                start = now[-1] + 1
        time, gaps, good = map(np.concatenate, (time, gaps, good))
        return time, gaps, good & ~nc.beside(time, self.ear[a][4])

    def values(self, trains, error=0., heard=None):
        """Both measures for every direction at the true clock plus `error`. The second direction of a pair gets
        the opposite error, so that both see one and the same wrong alignment."""
        return {n: np.array([nc.timing(heard[d] if heard else self.ear[b][0], trains[d], off + error * self.sign[d], self.lags, n == "position")
                             for d, (b, a, off) in enumerate(self.pairs)]) for n in MEASURES}

    def real(self):
        return [self.sent(a) for _, a, _ in self.pairs]

    def full(self):
        return [self.ear[a][3] for _, a, _ in self.pairs]

    def _world(self, job):
        seed, share, error = job
        rng = np.random.default_rng([429, *seed])
        return self.values([self.sent(a, rng, share) for _, a, _ in self.pairs], error)

    def worlds(self, seed, runs=RUNS, share=0.):
        got = spread(self._world, [((seed, i), share, 0.) for i in range(runs)])
        return {n: np.stack([g[n] for g in got], 1) for n in MEASURES}

    def _level(self, error):
        """Mean and spread of DRAWS worlds at this clock error, and the real partner at the same error."""
        seed = (5, int(round(10 * error)) + 100000)
        got = [self._world(((*seed, i), 0., error)) for i in range(DRAWS)]
        real = self.values(self.real(), error)
        out = {}
        for n in MEASURES:
            v = np.stack([g[n] for g in got], 1)
            spread_, enough = np.nanstd(v, 1), np.isfinite(v).sum(1) >= .9 * DRAWS
            out[n] = np.nanmean(v, 1), np.where(enough & (spread_ > 1e-6), spread_, np.nan), real[n]
        return out

    def levels(self, errors):
        """name -> (mean, spread, real), each directions x errors."""
        got = spread(self._level, list(errors), 1)
        return {n: [np.stack([g[n][i] for g in got], 1) for i in range(3)] for n in MEASURES}

    def eligible(self, trains, error=0.):
        """Listener clicks that can be scored with these partner trains, without assumed delay."""
        total = 0
        for (b, _, off), (a, _, ok), sign in zip(self.pairs, trains, self.sign):
            t = self.ear[b][0][0] - off - error * sign
            k = np.searchsorted(a, t, "right") - 1
            total += ((k > 0) & ok[k] & (t - a[k] < 1.5)).sum()
        return total


class Chance:
    """The frozen rule against a chance matrix (directions x draws). `scaled`: values are in units of spread already."""

    def __init__(self, v, days, scaled=False):
        one = np.ones(len(v))
        self.mu, self.sd, self.days = (0 * one, one, days) if scaled else (np.nanmean(v, 1), np.nanstd(v, 1), days)
        self.names = sorted(set(days))
        z = self.dates((v - self.mu[:, None]) / self.sd[:, None])
        self.leaves = [np.array([n != x for n in self.names]) for x in (None, *self.names)]
        self.sorted = [np.sort(w[np.isfinite(w)]) for w in (z[m].mean(0) for m in self.leaves)]
        self.pooled = z.mean(0)

    def dates(self, z):
        return np.array([np.nanmean(z[self.days == n], 0) for n in self.names])

    def judge(self, true):
        """Score, p, p with the worst date left out, verdict, dates. Many draws at once. An empty date means no."""
        true = np.asarray(true).reshape(len(self.days), -1)
        z = self.dates((true - self.mu[:, None]) / self.sd[:, None])
        p = []
        for m, w in zip(self.leaves, self.sorted):
            x = z[m].mean(0)
            p.append(np.where(np.isfinite(x), (1 + len(w) - np.searchsorted(w, x - 1e-9)) / (1 + len(w)), 1.))
        p = np.array(p)
        return z.mean(0), p[0], p[1:].max(0), (p[0] <= .01) & (p[1:].max(0) <= .05), z


class TwoLevels:
    """Each clock, true or wrong, in units of the worlds built at that clock. Then ranked among the wrong clocks."""

    def __init__(self, s):
        self.zero = {n: [x[:, 0] for x in v] for n, v in s.levels([0.]).items()}
        far, near = s.levels(nc.WRONG), s.levels(NEAR)
        z = {n: (v[2] - v[0]) / v[1] for n, v in far.items()}
        self.near = {n: (v[2] - v[0]) / v[1] for n, v in near.items()}
        self.wrong, self.chance = z, {n: Chance(z[n], s.days, True) for n in MEASURES}

    def unit(self, v):
        """Values at the true clock in units of the worlds there."""
        return {n: (np.asarray(x).reshape(len(x), -1) - self.zero[n][0][:, None]) / self.zero[n][1][:, None] for n, x in v.items()}

    def yes(self, v):
        """The whole rule for draws at the true clock. Position must also lie above every small clock error."""
        out = {}
        for n, z in self.unit(v).items():
            score, _, _, ok, _ = self.chance[n].judge(z)
            out[n] = ok & (score > self.chance[n].judge(self.near[n])[0].max()) if n == "position" else ok
        return out


def show(label, chance, true):
    for n in MEASURES:
        s, p, worst, yes, z = chance[n].judge(true[n])
        print(f"{label} {n}: score {s[0]:.2f}, p {p[0]:.4f}, one date left out at worst {worst[0]:.4f}, "
              f"{'YES' if yes[0] else 'no'}; dates " + " ".join(f"{x:+.2f}" for x in z[:, 0]), flush=True)


def rate(yes):
    return ", ".join(f"{n} {100 * np.mean(yes[n]):.1f}%" for n in MEASURES)


def clocks(s):
    """The chance of T-429. There both directions got the same error, which is one alignment more."""
    keep, s.sign = s.sign, np.ones(len(s.pairs))
    got = spread(lambda e: s.values(s.full(), e), nc.WRONG)
    s.sign = keep
    return {n: Chance(np.stack([x[n] for x in got], 1), s.days) for n in MEASURES}


# ---------- steps ----------

def gate(raw):
    """Own code, seconds as published: do the calls of one frog gather in the gaps of the other?"""
    def gather(t, a):
        k = np.searchsorted(a, t, "right") - 1
        m = (k >= 0) & (k < len(a) - 1)
        t, k = t[m], k[m]
        g = a[k + 1] - a[k]
        return ((t - a[k]) / g)[g < 1]

    def length(x):
        return abs(np.exp(2j * np.pi * x).mean()) if len(x) >= 200 else np.nan
    held = 0
    for n in FILES:
        true, false = [], []
        for x, y in ("ab", "ba", "ac", "ca", "bc", "cb"):
            t, a = raw[n + x], raw[n + y]
            phase = gather(t, a)
            true.append(length(phase))
            false.append([length(gather(t, a + s)) for s in nc.WRONG])
            print(f"  {n} {x} among {y}: calls {len(phase)}, R {true[-1]:.3f}, wrong clocks at most {np.nanmax(false[-1]):.3f}, "
                  f"mean position {np.angle(np.exp(2j * np.pi * phase).mean()) / 2 / np.pi % 1:.2f}, "
                  f"in the middle half {np.mean((phase > .25) & (phase < .75)):.2f}")
        w = np.nanmean(false, 0)
        held += np.mean(true) > np.nanmax(w)
        print(f"{n}: mean R {np.mean(true):.3f}, wrong clocks {np.nanmean(w):.3f}, highest {np.nanmax(w):.3f}, "
              f"clocks with no direction of 200 calls {np.isnan(w).sum()}")
    print(f"gate: above every wrong clock on {held} of 4 nights,", "PASSED" if held >= 3 else "FAILED, the try is void")


def frozen(clicks):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "frogs.txt"
        path.write_text("n t tag x\n" + "".join(
            f'{i} {float(x)!r} "{n}" 0\n' for n, t in clicks.items() for i, x in enumerate(t)))
        nc.EXACT, nc.NEW = PAIRS, tuple(FILES)
        nc.main(str(path), "--score", "exact", *MEASURES)


def same_error(s, old):
    """The small errors again, with one error for both directions of a pair as in T-429."""
    keep, s.sign = s.sign, np.ones(len(s.pairs))
    v = [s.values(s.full(), e) for e in NEAR]
    s.sign = keep
    for n in MEASURES:
        q = old[n].judge(np.stack([x[n] for x in v], 1))
        print(f"  the same error for both directions, wrong clocks, {n}: yes {q[3].sum()} of {len(NEAR)}, scores "
              + " ".join(f"{e:+d}:{x:+.2f}" for e, x in zip(NEAR, q[0])) + f"; highest wrong clock {old[n].sorted[0][-1]:.2f}", flush=True)


def fair(s, name):
    old, two = clocks(s), TwoLevels(s)
    size = [s.eligible(s.full(), e) for e in nc.WRONG]
    rngs = [np.random.default_rng([429, 9, i]) for i in range(20)]
    print(f"{name}: {len(s.pairs)} directions, {len(set(s.days))} dates. Clicks that can be scored: true clock {s.eligible(s.full())}, "
          f"in stretches {s.eligible(s.real())}, worlds {np.mean([s.eligible([s.sent(a, r) for _, a, _ in s.pairs]) for r in rngs]):.0f}, "
          f"wrong clocks {np.mean(size):.0f}")
    base = s.worlds(1)
    print(f"NOBODY ANSWERS, worlds at the true clock ({RUNS}). Wrong clocks say yes: {rate({n: old[n].judge(base[n])[3] for n in MEASURES})}")
    for n in MEASURES:
        z = old[n].judge(base[n])[0]
        print(f"  {n}: mean score {z.mean():+.2f}, sd {z.std():.2f}, 99th percentile of wrong clocks {np.quantile(old[n].sorted[0], .99):.2f}")
    print(f"NOBODY ANSWERS, real partner {min(map(abs, NEAR))} to {max(map(abs, NEAR))} s off ({len(NEAR)} clocks)")
    v = [s.values(s.full(), e) for e in NEAR]
    print("  wrong clocks say yes:", rate({n: old[n].judge(np.stack([x[n] for x in v], 1))[3] for n in MEASURES}))
    for n in MEASURES:
        q = two.chance[n].judge(two.near[n])
        print(f"  two levels, {n}: yes {q[3].sum()} of {len(NEAR)}, scores " + " ".join(f"{e:+d}:{x:+.2f}" for e, x in zip(NEAR, q[0])))
        far, e = two.chance[n].judge(two.wrong[n])[0], np.abs(nc.WRONG)
        print("    wrong clocks, mean score by error: " + ", ".join(
            f"{a}-{b} s {np.nanmean(far[(e >= a) & (e < b)]):+.2f}" for a, b in ((120, 300), (300, 600), (600, 900), (900, 1200)))
            + f"; sd {np.nanstd(far):.2f}, 99th {np.quantile(two.chance[n].sorted[0], .99):.2f}, empty {np.isnan(two.wrong[n]).sum()}")
    show("TRUE CLOCK, wrong clocks as in T-429,", old, s.values(s.full()))
    real = {n: two.zero[n][2] for n in MEASURES}
    show("TRUE CLOCK, two levels,", two.chance, two.unit(real))
    print("  the whole rule:", rate(two.yes(real)), flush=True)
    return old, two


def dose(s, two):
    half, real = len(s.pairs) // 2, two.unit({n: two.zero[n][2] for n in MEASURES})
    limit = two.chance["position"].judge(two.near["position"])[0].max()
    for m in range(half + 1):
        rng, draws = np.random.default_rng([429, 2, m]), {n: [] for n in MEASURES}
        for _ in range(10000):
            on, i = np.tile(np.isin(np.arange(half), rng.permutation(half)[:m]), 2), np.tile(rng.integers(len(nc.WRONG), size=half), 2)
            for n in MEASURES:
                draws[n].append(np.where(on, real[n][:, 0], two.wrong[n][np.arange(2 * half), i]))
        got = {n: two.chance[n].judge(np.array(x).T) for n, x in draws.items()}
        print(f"{m} of {half} pairs coupled: yes in", rate({"timing": got["timing"][3], "position": got["position"][3] & (got["position"][0] > limit)}), flush=True)
    for share in .02, .05, .1, .25, .5:
        print(f"{share:.0%} of stretches coupled: yes in", rate(two.yes(s.worlds(1000 + int(1000 * share), RUNS, share))), flush=True)


def more(raw):
    clicks = {n: t * scale(raw) for n, t in raw.items()}

    def one(label, s):
        show(label, clocks(s), s.values(s.full()))
    for factor in 1.4, 2.:
        one(f"times x {factor},", Set(PAIRS, stitch({n: t * factor for n, t in raw.items()}), 2.5, 20))
    clicks = stitch(clicks)
    one("only the true delay,", Set(PAIRS, clicks, 2.5, 20, np.zeros(1)))
    for label, some in ("neighbours, 0.5 m,", ("ab", "bc")), ("ends of the row, 1 m,", ("ac",)):
        one(label, Set({p: 0. for p in PAIRS if p[0][-1] + p[1][-1] in some}, clicks, 2.5, 20))
    for (b, a) in PAIRS:
        t = raw[a][np.clip(np.searchsorted(raw[a], raw[b])[:, None] + [-1, 0], 0, len(raw[a]) - 1)]
        print(f"  {b}/{a[-1]}: calls less than 1 ms apart {(np.abs(raw[b][:, None] - t).min(1) < .001).sum()}")
    alone, gone = {}, 0
    for n in raw:
        others = np.unique(np.concatenate([raw[n[:-1] + x] for x in "abc" if x != n[-1]]))
        near = nc.beside(raw[n], others, .005)
        alone[n], gone = near, gone + near.sum()
    whole = {n: t * scale(raw) for n, t in raw.items()}
    one(f"without {gone} calls within 5 ms (as published) of another frog's, taken out after the silences are cut,",
        Set(PAIRS, {n: t[~alone[n]] for n, t in clicks.items()}, 2.5, 20))
    one("the same, taken out before the silences are cut,",
        Set(PAIRS, stitch({n: t[~alone[n]] for n, t in whole.items()}), 2.5, 20))
    s = Set(PAIRS, clicks, 2.5, 20)
    print("  left out as shared:", {k: len(e[4]) for k, e in s.ear.items() if len(e[4])})
    old = clocks(s)
    for e in 0, .5, 1, 2, 5, 11:
        v = [s.values(s.full(), x) for x in (e, -e)]
        print(f"clock wrong by {e} s, score against wrong clocks: " + ", ".join(
            f"{n} {np.mean([old[n].judge(x[n])[0] for x in v]):.2f}" for n in MEASURES))


def plants(s, old, two, ms, name, runs=200):
    """A shift of `ms` thousandths of a second planted in every gap of the listener."""

    def one(i):
        rng = np.random.default_rng([429, 3, int(10 * ms), i])
        trains, heard = [s.sent(a, rng) for _, a, _ in s.pairs], []
        for (b, _, off), sent in zip(s.pairs, trains):
            at, change = nc.listener(nc.plant(s.clicks[b], sent, off, ms / 1000, rng.uniform(0, 6.28), rng))
            keep = ~nc.beside(at, s.ear[b][4])
            heard.append((at[keep], change[keep]))
        return s.values(trains, 0., heard)
    got = spread(one, range(runs))
    got = {n: np.stack([g[n] for g in got], 1) for n in MEASURES}
    print(f"{name}, {ms:g} ms planted in every gap, {runs} worlds: two levels yes in {rate(two.yes(got))}; "
          f"wrong clocks {rate({n: old[n].judge(got[n])[3] for n in MEASURES})}; "
          f"mean timing score {two.chance['timing'].judge(two.unit(got)['timing'])[0].mean():.2f}", flush=True)


def part(s, runs=200):
    """The planted shift only in some of the partner's stretches, each chosen with chance `share`."""
    old = clocks(s)

    def one(job):
        i, ms, share = job
        rng = np.random.default_rng([429, 4, int(10 * ms), int(1000 * share), i])
        trains, heard = [s.sent(a, rng) for _, a, _ in s.pairs], []
        for (b, a, off), (t, gap, ok) in zip(s.pairs, trains):
            first = s.clicks[a][[p[0] for p in s.parts[a]]]
            on = (rng.random(len(first)) < share)[np.maximum(np.searchsorted(first, t, "right") - 1, 0)]
            at, change = nc.listener(nc.plant(s.clicks[b], (t, gap, ok & on), off, ms / 1000, rng.uniform(0, 6.28), rng))
            keep = ~nc.beside(at, s.ear[b][4])
            heard.append((at[keep], change[keep]))
        return s.values(trains, 0., heard)
    for ms, share in (5, .25), (5, .5), (10, .1), (10, .25), (20, .05), (20, .1), (40, .05), (40, .1):
        got = spread(one, [(i, ms, share) for i in range(runs)])
        got = {n: np.stack([g[n] for g in got], 1) for n in MEASURES}
        print(f"{ms} ms in {share:.0%} of the partner's stretches: wrong clocks yes in {rate({n: old[n].judge(got[n])[3] for n in MEASURES})}", flush=True)


def whales(path, known=True):
    clicks = {k: nc.usual(t) for k, t in nc.read(path, {x for p in nc.EXACT for x in p}).items()}
    source, clicks = nc.known(clicks) if known else (nc.EXACT, clicks)
    return Set(source, clicks, 60, 100, beside=None)


def main(folder, what, *rest):
    raw = frogs(folder)
    clicks = {n: t * scale(raw) for n, t in raw.items()}
    if what == "gate":
        gate(raw)
    elif what == "frozen":
        print(f"scale {scale(raw):.4f}, calls {sum(map(len, raw.values()))}, silences {'shortened' if rest else 'as they are'}")
        frozen(stitch(clicks) if rest else clicks)
    elif what == "fair":
        s = whales(rest[1], rest[0] == "whales") if rest[0].startswith("whales") else Set(
            PAIRS, stitch(clicks) if rest[0] == "stitched" else clicks, 2.5, 20)
        old, two = fair(s, rest[0])
        if rest[0] == "stitched":
            dose(s, two)
        for ms in {"stitched": (3, 10, 20, 40), "whales": (1, 2, 3, 5)}.get(rest[0], ()):
            plants(s, old, two, ms, rest[0])
    elif what == "near":
        same_error(*(lambda x: (x, clocks(x)))(whales(rest[0]) if rest else Set(PAIRS, stitch(clicks), 2.5, 20)))
    elif what == "part":
        part(whales(rest[0]))
    elif what == "more":
        more(raw)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
