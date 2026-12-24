"""Audit of the CI -> CB result in the public notebook of Assayag et al. (2026). See plan.md.

python -I experiments/coda-delay/score.py gate1  TABLE.csv
python -I experiments/coda-delay/score.py gate2
python -I experiments/coda-delay/score.py score  TABLE.csv
python -I experiments/coda-delay/score.py attack TABLE.csv
python -I experiments/coda-delay/score.py describe TABLE.csv
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import hashlib
import sys
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.mixture import GaussianMixture
from sklearn.model_selection import KFold

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LIMIT = 7.0          # seconds between onsets, as in the notebook
WIDTH = 1.2733       # largest CI - CB in published cluster 1
NEAR = 1.0           # S2 window
PAST = (-0.5, 1.5)   # S3 window
DRAWS = 1000
SEED = 20261224
BIG = "2015-061"
ONE_TAG = ("sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b "
           "sw103a sw115b sw133a sw134a").split()


# ---------------------------------------------------------------- table

def load(path):
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest != SHA:
        sys.exit("wrong input file")
    raw = pd.read_csv(path, low_memory=False)
    d = raw[raw.Tag != "sw133b"].reset_index(drop=True)
    assert len(raw) == 3933 and len(d) == 3776 and d.Focal.notna().all()
    names = sorted(d.Tag.unique())
    tag = d.Tag.map({n: i for i, n in enumerate(names)}).to_numpy()
    day = d.Date.astype(str).str.strip().str[-4:] + "-" + d.Tag.str[2:5]
    dates = sorted(day.unique())
    of_tag = np.array([dates.index(day[d.Tag == n].iloc[0]) for n in names])
    t = dict(tag=tag, on=d.TsTo.to_numpy(float), dur=d.Duration.to_numpy(float),
             cls=d.Focal.to_numpy(int), who=d.Whale.to_numpy(int), row=np.arange(len(d)))
    return d, t, names, dates, of_tag


def arrange(t):
    o = np.lexsort((t["on"], t["tag"]))
    return {k: v[o] for k, v in t.items()}


def gaps(t):
    """CI, CB and a1 for every row of a table sorted by tag and time."""
    tag, on, cls = t["tag"], t["on"], t["cls"]
    end, n = on + t["dur"], len(on)
    ci, cb, a1 = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    pair = (tag[1:] == tag[:-1]) & (cls[1:] != cls[:-1]) & (on[1:] - on[:-1] <= LIMIT)
    cb[:-1][pair] = on[1:][pair] - end[:-1][pair]
    caller = tag * 100000 + cls * 1000 + t["who"]
    o = np.lexsort((on, caller))
    here, after = o[:-1], o[1:]
    ok = (caller[here] == caller[after]) & (on[after] - on[here] <= LIMIT)
    here, after = here[ok], after[ok]
    ci[here] = on[after] - end[here]
    a1[after] = on[after] - end[here]
    follow = np.full(n, -1)
    follow[here] = after
    return ci, cb, a1, follow


def pearson(x, y):
    return np.corrcoef(x, y)[0, 1] if len(x) > 2 else np.nan


def mixture(ci, cb):
    x = np.c_[ci, cb]
    x = (x - x.mean(0)) / x.std(0)
    return GaussianMixture(2, covariance_type="full", random_state=42).fit(x).predict(x)


# ---------------------------------------------------------------- null

def shift(t, rng, lo=3.0, hi=23.0, move=0):
    on = t["on"].copy()
    for g in np.unique(t["tag"]):
        by = rng.uniform(lo, hi) * rng.choice([-1, 1])
        on[(t["tag"] == g) & (t["cls"] == move)] += by
    return arrange({**t, "on": on})


def bouts(t):
    """Number bouts: a new one where the tag changes or starts are more than 20 s apart."""
    new = np.r_[True, (np.diff(t["tag"]) != 0) | (np.diff(t["on"]) > 20)]
    return np.cumsum(new) - 1


def shift_bouts(t, rng):
    b = bouts(t)
    by = rng.uniform(3, 23, b.max() + 1) * rng.choice([-1, 1], b.max() + 1)
    return arrange({**t, "on": np.where(t["cls"] == 0, t["on"] + by[b], t["on"])})


def swap_bouts(t, rng):
    b = bouts(t)
    start = np.array([t["on"][b == k][0] for k in range(b.max() + 1)])
    home = np.array([t["tag"][b == k][0] for k in range(b.max() + 1)])
    to = np.arange(len(start))
    for g in np.unique(home):
        k = np.flatnonzero(home == g)
        if len(k) > 1:                      # a cyclic move over a random order: no bout stays
            k = rng.permutation(k)
            to[k] = np.roll(k, 1)
    on = np.where(t["cls"] == 0, t["on"] - start[b] + start[to[b]], t["on"])
    return arrange({**t, "on": on})


# ---------------------------------------------------------------- scores

def tally(t, of_tag, nd, near=NEAR, past=PAST, keep=None):
    """Rows and hits per date for S2 and S3, and r inside the band."""
    ci, cb, a1, _ = gaps(t)
    ok = np.ones(len(ci), bool) if keep is None else keep(t)
    s = ~np.isnan(ci) & (cb > 0) & ok
    p = ~np.isnan(a1) & (cb > 0) & ok
    g, h = ci[s] - cb[s], a1[p] - cb[p]
    ds, dp = of_tag[t["tag"][s]], of_tag[t["tag"][p]]
    count = lambda d, w=None: np.bincount(d, w, nd)
    band = [pearson(ci[s][g <= w], cb[s][g <= w]) for w in (0.5, 1.0, WIDTH, 2.0)]
    return (count(ds), count(ds, g <= near), count(dp), count(dp, (h >= past[0]) & (h <= past[1])), band)


def judge(n, hit, N, H, big, seed=1, resamples=10000):
    share = lambda m: (hit[m].sum() / max(n[m].sum(), 1), H[:, m].sum(1) / np.maximum(N[:, m].sum(1), 1))
    every = np.ones(len(n), bool)
    obs, null = share(every)
    p = (1 + (null >= obs).sum()) / (len(null) + 1)
    rest = every.copy()
    if big is not None:
        rest[big] = False
    o2, n2 = share(rest)
    p2 = (1 + (n2 >= o2).sum()) / (len(n2) + 1)
    q = n >= 10
    each = hit[q] / n[q] - H[:, q].sum(0) / np.maximum(N[:, q].sum(0), 1)
    rng = np.random.default_rng(seed)
    means = each[rng.integers(0, len(each), (resamples, len(each)))].mean(1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    if p <= 0.01 and (each > 0).sum() >= 2 * len(each) / 3 and p2 <= 0.05 and lo > 0:
        word = "excess"
    elif p > 0.10 and hi < 0.08:
        word = "none"
    else:
        word = "unclear"
    return dict(n=int(n.sum()), share=obs, null=null.mean(), excess=obs - null.mean(), p=p, p_rest=p2,
                up=int((each > 0).sum()), dates=len(each), mean=each.mean(), lo=lo, hi=hi, word=word)


def run(t, of_tag, nd, big, draws=DRAWS, seed=SEED, null=shift, resamples=10000, **kw):
    obs = tally(t, of_tag, nd, **kw)
    rng = np.random.default_rng(seed)
    sur = [tally(null(t, rng), of_tag, nd, **kw) for _ in range(draws)]
    N2, H2, N3, H3, R = (np.array([s[k] for s in sur]) for k in range(5))
    return (judge(obs[0], obs[1], N2, H2, big, resamples=resamples),
            judge(obs[2], obs[3], N3, H3, big, resamples=resamples), obs[4], R)


def line(name, j):
    print(f"{name:34s} n {j['n']:4d}  share {j['share']:.3f}  decoupled {j['null']:.3f}  excess {j['excess']:+.3f}"
          f"  p {j['p']:.3f}  without 2 March {j['p_rest']:.3f}  dates up {j['up']}/{j['dates']}"
          f"  mean {j['mean']:+.3f} [{j['lo']:+.3f}, {j['hi']:+.3f}]  {j['word']}")


# ---------------------------------------------------------------- gate 1

def gate1(d, t):
    ci, cb, a1, _ = gaps(t)
    seen = lambda a, c: np.allclose(a, pd.to_numeric(d[c]), atol=1e-6, equal_nan=True)
    assert seen(ci, "CI") and seen(cb, "CB")
    pair = ~np.isnan(cb)
    kinds = [int((pair & (t["cls"] == c) & ((cb < 0) == o)).sum()) for c, o in ((1, 1), (1, 0), (0, 1), (0, 0))]
    both = pair & ~np.isnan(ci)
    s = both & (cb > 0)
    lab = mixture(ci[s], cb[s])
    if (lab == 1).sum() < (lab == 0).sum():
        lab = 1 - lab
    x, y = ci[s][lab == 1], cb[s][lab == 1]
    vec = vectors(d, ci, cb, np.flatnonzero(s)[lab == 1])
    got = dict(kinds=kinds, ci=int((~np.isnan(ci)).sum()), both=int(both.sum()), r_both=round(pearson(ci[both], cb[both]), 5),
               S=int(s.sum()), r_S=round(pearson(ci[s], cb[s]), 5), clusters=[len(x), int((lab == 0).sum())],
               r1=round(pearson(x, y), 5), rho1=round(spearmanr(x, y)[0], 5), late=int((y > 2).sum()),
               lengths=[sum(len(v) >= k for v in vec) for k in (2, 3, 4, 5)], var=round(np.concatenate(vec).var(), 3),
               future=int((ci[both] >= cb[both]).sum()))
    want = dict(kinds=[340, 412, 316, 440], ci=2801, both=1145, r_both=.2277, S=623, r_S=.25252, clusters=[400, 223],
                r1=.93764, rho1=.91732, late=354, lengths=[381, 283, 218, 170], var=.825, future=1145)
    for k in want:
        print(f"{k:9s} {got[k]}  {'ok' if got[k] == want[k] else 'WANT ' + str(want[k])}")
    print("largest gap in cluster 1", (x - y).max().round(4), " smallest in cluster 0",
          (ci[s] - cb[s])[lab == 0].min().round(4), " S' rows", int((~np.isnan(a1) & (cb > 0)).sum()))
    assert got == want
    return s, lab, vec


def vectors(d, ci, cb, rows):
    """Earlier CIs of the same Focal class (the notebook's past_codas), then CI and CB. Rows with a missing gap go."""
    out = []
    past = d.past_codas.map(lambda v: [int(k) for k in v.strip("[]").split(",") if k.strip()])
    raw = d["_raw"].to_numpy()
    where = {r: i for i, r in enumerate(raw)}
    for i in rows:
        v = [ci[where[k]] for k in reversed(past[i])] + [ci[i], cb[i]]
        if not np.isnan(v).any():
            out.append(np.array(v))
    return out


# ---------------------------------------------------------------- gate 2

def invent(rng, plant):
    tag, on, dur, cls = [], [], [], []
    for day, nb in enumerate((21, 4, 8, 6, 7, 2, 4, 1, 2, 2, 1, 2, 1, 1)):
        clock = 0.0
        for _ in range(nb):
            clock += 300.0
            stop = clock + 10 + rng.gamma(2, 15)
            two = []
            for _ in range(2):
                period = max(2.5, rng.normal(4.25, 0.5))
                x, v = [], clock + rng.uniform(0, period)
                while v < stop:
                    x.append(v)
                    v += max(1.5, rng.normal(period, 0.6))
                two.append((np.array(x), rng.choice([.31, .64, 1.0, 1.25, 1.43], len(x))))
            (a, da), (b, db) = two
            if plant == "join":
                for i in range(len(a)):
                    k = np.searchsorted(b, a[i]) - 1
                    if rng.random() < .3 and k >= 0:
                        a[i] = b[k] + rng.uniform(0, .8)
            if plant == "past lock":
                for i in range(len(b)):
                    k = np.searchsorted(a, b[i]) - 1
                    if rng.random() < .3 and k >= 1:
                        b[i] = a[k] + da[k] + (a[k] - a[k - 1] - da[k - 1]) - rng.uniform(.2, .7)
            for x, w, c in ((a, da, 1), (b, db, 0)):
                on += list(x); dur += list(w); cls += [c] * len(x); tag += [day] * len(x)
            clock = stop
    t = dict(tag=np.array(tag), on=np.array(on), dur=np.array(dur), cls=np.array(cls))
    return arrange({**t, "who": t["cls"].copy(), "row": np.arange(len(tag))})


def one_world(job):
    plant, k = job
    t = invent(np.random.default_rng([SEED, k]), plant)
    s2, s3, _, R = run(t, np.arange(14), 14, 0, draws=99, seed=[SEED, k, 1], resamples=2000)
    return plant, s2["word"], s3["word"], np.median(R[:, 2]), s2["n"]


def gate2():
    with Pool(4) as pool:
        got = pool.map(one_world, [(p, k) for p in ("no link", "join", "past lock") for k in range(20)])
    ok = True
    for plant, a, b in (("no link", (0, 1), (0, 1)), ("join", (17, 20), (0, 1)), ("past lock", (0, 1), (11, 20))):
        w = [g for g in got if g[0] == plant]
        e2, e3 = sum(g[1] == "excess" for g in w), sum(g[2] == "excess" for g in w)
        fine = a[0] <= e2 <= a[1] and b[0] <= e3 <= b[1] and (plant != "no link" or min(g[3] for g in w) >= .85)
        ok &= fine
        print(f"{plant:10s} S2 excess {e2}/20 (none {sum(g[1] == 'none' for g in w)})  S3 excess {e3}/20 "
              f"(none {sum(g[2] == 'none' for g in w)})  lowest r {min(g[3] for g in w):.3f}  pairs {np.mean([g[4] for g in w]):.0f}"
              f"  {'pass' if fine else 'FAIL'}")
    print("gate 2", "passed" if ok else "FAILED")


# ---------------------------------------------------------------- real scores

def refit(job):
    t, seed = job
    out, rng = [], np.random.default_rng(seed)
    for _ in range(250):
        ci, cb, _, _ = gaps(shift(t, rng))
        s = ~np.isnan(ci) & (cb > 0)
        lab = mixture(ci[s], cb[s])
        g = ci[s] - cb[s]
        k = min((0, 1), key=lambda c: g[lab == c].mean() if (lab == c).any() else np.inf)
        out.append((pearson(ci[s][lab == k], cb[s][lab == k]), (lab == k).mean(), g[lab == k].max()))
    return out


def score(t, dates, of_tag):
    s2, s3, r, R = run(t, of_tag, len(dates), dates.index(BIG))
    print("S1  r inside a band of CI - CB, real and decoupled whales")
    for k, w in enumerate((0.5, 1.0, WIDTH, 2.0)):
        print(f"    up to {w:6.4f} s   real {r[k]:.3f}   decoupled {np.median(R[:, k]):.3f}"
              f"  [{np.quantile(R[:, k], .025):.3f}, {np.quantile(R[:, k], .975):.3f}]")
    m, lo = np.median(R[:, 2]), np.quantile(R[:, 2], .025)
    print("    S1", "reproduced" if m >= .85 and lo >= .80 else "not reproduced" if m <= .70 else "unclear")
    with Pool(4) as pool:
        f = np.array(sum(pool.map(refit, [(t, [SEED, k]) for k in range(4)]), []))
    print("    mixture refitted on each draw: r", np.quantile(f[:, 0], [.025, .25, .5, .75, .975]).round(3),
          " at or above .938:", (f[:, 0] >= .938).mean().round(3))
    line("S2  starts together (g <= 1 s)", s2)
    line("S3  from A's previous gap", s3)


def attack_job(job):
    name, t, of_tag, nd, big, kw = job
    s2, s3, _, _ = run(t, of_tag, nd, big, **kw)
    return name, s2, s3


def only(cls):
    return lambda t: t["cls"] == cls


class Keep:
    """A row filter that can be sent to another process."""
    def __init__(self, cls=None, drop=None):
        self.cls, self.drop = cls, drop

    def __call__(self, t):
        ok = np.ones(len(t["on"]), bool)
        if self.cls is not None:
            ok &= t["cls"] == self.cls
        if self.drop is not None:
            ok &= ~np.isin(t["row"], self.drop)
        return ok


class Range:
    def __init__(self, move=0, lo=3.0, hi=23.0):
        self.a = dict(move=move, lo=lo, hi=hi)

    def __call__(self, t, rng):
        return shift(t, rng, **self.a)


def twice_marked(d, t):
    """Rows whose partner coda shares two click times (1 ms) with A's current or next coda."""
    ci, cb, _, follow = gaps(t)
    ici = d[[f"ICI{k}" for k in range(1, 41)]].fillna(0).to_numpy(float)
    clicks = lambda i: t["on"][i] + np.r_[0, np.cumsum(ici[i][ici[i] > 0])]
    same = lambda x, y: (np.abs(x[:, None] - y[None]).min(1) <= .001).sum()
    s = np.flatnonzero(~np.isnan(ci) & (cb > 0))
    return [i for i in s if max(same(clicks(i + 1), clicks(i)), same(clicks(i + 1), clicks(follow[i]))) >= 2], s


def attack(d, t, names, dates, of_tag):
    nd, big = len(dates), dates.index(BIG)
    bad, s = twice_marked(d, t)
    print("S pairs with one coda marked twice:", len(bad), "of", len(s))
    pick = lambda m: {k: v[m] for k, v in t.items()}
    one = np.isin(t["tag"], [names.index(n) for n in ONE_TAG])
    jobs = [("one tag per date", pick(one), {}),
            ("one tag per date, no double marks", pick(one), dict(keep=Keep(drop=bad))),
            ("shifts of 8 to 40 s", t, dict(null=Range(lo=8., hi=40.))),
            ("the wearer shifted instead", t, dict(null=Range(move=1))),
            ("a shift for each bout", t, dict(null=shift_bouts)),
            ("bouts swapped", t, dict(null=swap_bouts)),
            ("A = wearer only", t, dict(keep=Keep(cls=1))),
            ("A = other only", t, dict(keep=Keep(cls=0))),
            ("windows .5 s and 0 to 1 s", t, dict(near=.5, past=(0., 1.))),
            ("window 1.2733 s", t, dict(near=WIDTH))]
    jobs += [("without " + x, pick(of_tag[t["tag"]] != k), {}) for k, x in enumerate(dates)]
    with Pool(4) as pool:
        for name, s2, s3 in pool.imap(attack_job, [(n, x, of_tag, nd, big, k) for n, x, k in jobs]):
            line("S2  " + name, s2)
            line("S3  " + name, s3)
    ci, cb, a1, _ = gaps(t)
    b = bouts(t)
    near = ~np.isnan(ci) & (cb > 0) & (ci - cb <= NEAR)
    top = np.sort(np.bincount(b[near]))[::-1]
    print(f"band pairs {near.sum()} in {(top > 0).sum()} bouts, five largest hold {top[:5].sum() / near.sum():.2f}")
    p = np.flatnonzero(~np.isnan(a1) & (cb > 0))
    hit = lambda a: ((a - cb[p] >= PAST[0]) & (a - cb[p] <= PAST[1])).mean()
    rng = np.random.default_rng(SEED)
    mixed = []
    for _ in range(DRAWS):
        o, u = np.lexsort((rng.random(len(p)), b[p])), np.lexsort((np.arange(len(p)), b[p]))
        a = np.empty(len(p)); a[u] = a1[p][o]
        mixed.append(hit(a))
    print(f"S3 with a1 shuffled inside bouts: real {hit(a1[p]):.3f}, shuffled {np.mean(mixed):.3f}, "
          f"p {(1 + (np.array(mixed) >= hit(a1[p])).sum()) / (DRAWS + 1):.3f}")


def describe(d, t, dates, of_tag):
    s, lab, vec = gate1(d, t)
    fit = lambda X, y, Z: np.c_[np.ones(len(Z)), Z] @ np.linalg.lstsq(np.c_[np.ones(len(X)), X], y, rcond=None)[0]

    def cv(X, y):
        e = np.empty(len(y))
        for a, b in KFold(5, shuffle=True, random_state=42).split(X):
            e[b] = (y[b] - fit(X[a], y[a], X[b])) ** 2
        return e.mean()
    print("\nerror in cluster 1, least squares, shuffled folds; printed transformer .128 .115 .067 .058 .145")
    for k in range(2, 7):
        v = np.array([x[-k:] for x in vec if len(x) >= k])
        print(f"  length {k}  rows {len(v):3d}  CI alone {cv(v[:, -2:-1], v[:, -1]):.4f}  all gaps {cv(v[:, :-1], v[:, -1]):.4f}"
              f"  CI minus a constant {((v[:, -2] - v[:, -1]).var()):.4f}  spread of CB {v[:, -1].var():.3f}")
    v = np.array([x[-5:] for x in vec if len(x) >= 5])
    print("  fixed rows of length 5+:", len(v), " inputs 1..4 gaps:",
          [round(cv(v[:, 4 - k:4], v[:, 4]), 4) for k in (1, 2, 3, 4)])

    ci, cb, a1, _ = gaps(t)
    caller = t["tag"] * 100000 + t["cls"] * 1000 + t["who"]
    rows = []
    for i in np.flatnonzero(~np.isnan(a1) & (cb > 0)):
        own = np.flatnonzero(caller[:i] == caller[i + 1])
        end = t["on"][i] + t["dur"][i]
        if len(own) > 1 and end - t["on"][own[-1]] <= LIMIT and t["on"][own[-1]] - t["on"][own[-2]] <= LIMIT:
            beat = t["on"][own[-1]] - t["on"][own[-2]]
            rows.append((of_tag[t["tag"][i]], cb[i], a1[i] - .5, max(0, beat - (end - t["on"][own[-1]])), ci[i] - .5))
    f = np.array(rows)
    mid = np.array([np.median(f[f[:, 0] != k, 1]) for k in f[:, 0]])
    print(f"\nforecast of CB, {len(f)} rows, mean absolute error (s), rows and dates equal")
    for name, guess in (("median of other dates", mid), ("A's previous gap - .5", f[:, 2]), ("B's own beat", f[:, 3]),
                        ("A's next gap - .5 (hindsight)", f[:, 4])):
        m = ~np.isnan(guess)
        e = np.abs(f[:, 1] - guess)
        print(f"  {name:30s} {e[m].mean():.3f}  {np.mean([e[m & (f[:, 0] == k)].mean() for k in np.unique(f[m, 0])]):.3f}  ({m.sum()})")


def main():
    warnings.filterwarnings("ignore")
    what = sys.argv[1]
    if what == "gate2":
        return gate2()
    d, t, names, dates, of_tag = load(sys.argv[2])
    d["_raw"] = d.index if len(d) == 0 else raw_index(sys.argv[2])
    if what == "gate1":
        gate1(d, t)
    elif what == "score":
        score(t, dates, of_tag)
    elif what == "attack":
        attack(d, t, names, dates, of_tag)
    elif what == "describe":
        describe(d, t, dates, of_tag)


def raw_index(path):
    tag = pd.read_csv(path, usecols=["Tag"]).Tag
    return np.flatnonzero(tag != "sw133b")


if __name__ == "__main__":
    main()
