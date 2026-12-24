"""Independent recount of plan.md: seconds with both whales silent against rolled records.

recount.py cache    read in/clall.txt once and keep the 25 tags in tags.npz
recount.py test     synthetic whales only
recount.py score    the score, once, and its splits
recount.py check    lag profile (artefact check) and the other readings of the plan
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "in"))
from companion_stop import DEPTH, QUIET, SHARED_CLICKS, SPAN, Whale, read, shared  # noqa: E402,F401
from hunt_together import FAR, NEAR  # noqa: E402

BUZZ = ("sw18_140", "sw19_241", "sw21_215")
OWN_FROM = {"sw15_091a": 6432.0}
ROLLS = np.r_[-300:-59, 60:301]
DRAWS = 19999
DEFAULT = dict(gap=5.0, margin=10.0, silence_from="all", shared_from="cut", dives="cut", all_partners=False)


def cut(t, z, date, number, tag, offset):
    keep = np.ones(len(t), bool)
    if (date, number, tag) in SPAN:
        low, high = SPAN[date, number, tag]
        keep &= (t >= low) & (t <= high)
    if date in QUIET:
        keep &= t + offset >= QUIET[date]
    if tag in OWN_FROM:
        keep &= t >= OWN_FROM[tag]
    return t[keep], z[keep]


def silent_at(when, clicks, gap):
    """True where a time lies between two consecutive clicks at least `gap` apart."""
    k = np.searchsorted(clicks, when, "right")
    inside = (k > 0) & (k < len(clicks))
    k = np.clip(k, 1, len(clicks) - 1)
    return inside & (clicks[k] - clicks[k - 1] >= gap)


def far_from(when, marks, margin):
    """True where a time is more than `margin` from every mark."""
    if not len(marks):
        return np.ones(len(when), bool)
    marks = np.sort(marks)
    return np.searchsorted(marks, when + margin, "right") == np.searchsorted(marks, when - margin, "left")


def stretches(clicks, group, date, number, opt):
    """Every joint stretch of every pair in one group, as (pair, begin, silent a, silent b, counts)."""
    own = {}
    for tag, offset in group.items():
        t, z = clicks[tag]
        ct, cz = cut(t, z, date, number, tag, offset)
        if opt["dives"] == "cut":
            w = Whale(ct, cz)
            hunt = w.hunt
        else:   # dives of the whole record, kept only if they lie inside the allowed span
            w = Whale(t, z)
            hunt = w.hunt & (w.start >= ct[0] - 1e-9) & (w.end <= ct[-1] + 1e-9)
        own[tag] = dict(start=w.start[hunt] + offset, end=w.end[hunt] + offset, cut=ct + offset, raw=t + offset,
                        usual=w.t + offset)
    twice = {}
    for a, b in combinations(group, 2):
        x, y = own[a][opt["shared_from"]], own[b][opt["shared_from"]]
        twice[a, b] = np.r_[shared(x, y), shared(y, x)]
    out = []
    for a, b in combinations(group, 2):
        marks = np.concatenate(list(twice.values())) if opt["all_partners"] else twice[a, b]
        for sa, ea in zip(own[a]["start"], own[a]["end"]):
            for sb, eb in zip(own[b]["start"], own[b]["end"]):
                begin, stop = int(np.ceil(max(sa, sb))), int(np.floor(min(ea, eb)))
                if stop - begin < 600:
                    continue
                when = np.arange(begin, stop) + .5
                source = "cut" if opt["silence_from"] == "all" else "usual"
                out.append(((a, b), begin, silent_at(when, own[a][source], opt["gap"]),
                            silent_at(when, own[b][source], opt["gap"]), far_from(when, marks, opt["margin"])))
    return out


def prepare(clicks, dates, **change):
    opt = {**DEFAULT, **change}
    return {d: [s for n, g in enumerate(groups) for s in stretches(clicks, g, d, n, opt)]
            for d, groups in dates.items()}


def at_roll(stretch, k):
    """Both-silent seconds with the second record rolled by k, scaled to the seconds that count unrolled."""
    _, _, a, b, ok = stretch
    valid = ok & np.roll(ok, k)
    return (a & np.roll(b, k) & valid).sum() * ok.sum() / max(valid.sum(), 1)


def all_rolls(stretch, rolls):
    """at_roll for many rolls at once, by circular correlation."""
    _, _, a, b, ok = stretch
    n = len(ok)

    def turn(x, y):
        return np.rint(np.fft.irfft(np.fft.rfft(x.astype(float)) * np.conj(np.fft.rfft(y.astype(float))), n))[rolls % n]
    return turn(a & ok, b & ok) * ok.sum() / np.maximum(turn(ok, ok), 1)


def tables(prepared, rolls=ROLLS):
    """Date -> (seen per stretch, stretches x rolls)."""
    return {d: (np.array([at_roll(s, 0) for s in v]), np.array([all_rolls(s, rolls) for s in v]))
            for d, v in prepared.items() if v}


def evaluate(tab, rng, draws=DRAWS, only=None):
    """Log ratio per date, their mean, and the same for draws with one roll per stretch."""
    keys = [d for d in tab if only is None or d in only]
    seen, expected, null = [], [], []
    for d in keys:
        s, v = tab[d]
        e = v.mean(1).sum()
        pick = rng.integers(v.shape[1], size=(draws, len(v)))
        n = v[np.arange(len(v)), pick].sum(1)
        seen.append(s.sum()), expected.append(e), null.append(np.log((n + 60) / (e + 60)))
    seen, expected, null = np.array(seen), np.array(expected), np.array(null)
    log = np.log((seen + 60) / (expected + 60))
    score, chance = log.mean(), null.mean(0)
    sd = chance.std(ddof=1)
    return dict(dates=keys, seen=seen, expected=expected, log=log, score=score, sd=sd, ratio=np.exp(score),
                low=np.exp(score - 1.96 * sd), high=np.exp(score + 1.96 * sd), null_mean=chance.mean(),
                p_low=(1 + (chance <= score + 1e-12).sum()) / (draws + 1),
                p_high=(1 + (chance >= score - 1e-12).sum()) / (draws + 1),
                without={d: float(np.exp(np.delete(log, i).mean())) for i, d in enumerate(keys)} if len(keys) > 1 else {})


def reading(r, buzz):
    others = list(r["without"].values())
    if r["p_low"] <= .025 and max(others) < 1 and buzz["ratio"] < 1:
        return "One listens while the other clicks"
    if r["p_high"] <= .025 and min(others) > 1 and buzz["ratio"] > 1:
        return "Silent together"
    return "No turn-taking of 20% or more" if r["low"] > .8 else "Undetermined"


def line(name, r):
    print(f"{name:34s} seen {r['seen'].sum():7.0f}  expected {r['expected'].sum():8.1f}  ratio {r['ratio']:.4f}  "
          f"sd {r['sd']:.4f}  95% {r['low']:.4f}-{r['high']:.4f}  p low {r['p_low']:.4f}  p high {r['p_high']:.4f}")


def describe(prepared):
    n = sum(map(len, prepared.values()))
    count = sum(s[4].sum() for v in prepared.values() for s in v)
    full = sum(len(s[4]) for v in prepared.values() for s in v)
    print(f"{n} stretches, {full / 3600:.2f} h joint, {count / 3600:.2f} h that count, "
          f"{sum(map(bool, prepared.values()))} dates, {len({s[0] for v in prepared.values() for s in v})} pairs")


# Synthetic whales ---------------------------------------------------------------------------------------------

def dive_silences(rng, length, rate=1 / 90):
    """Non-overlapping silences of 5 to 30 s: (begin, duration)."""
    out, t = [], rng.uniform(20, 60)
    while t < length - 60:
        d = rng.uniform(6, 30)
        out.append((t, d))
        t += d + 8 + rng.exponential(1 / rate)
    return out


def clicks_from(rng, begin, length, silences):
    t = begin + np.cumsum(rng.uniform(.7, 1.3, int(length)))
    t = t[t < begin + length]
    for s, d in silences:
        t = t[(t <= begin + s) | (t >= begin + s + d)]
    return t


def meets(x, others):
    return any(x[0] < o[0] + o[1] and o[0] < x[0] + x[1] for o in others)


def world(rng, take_turns=0., together=0., dates=9, dives=6, leak=0, aligned=False):
    """Clicks and groups. The second clock is 100.3 s off. Silences are placed on a line longer than either dive;
    each whale dives in its own part of it, or, if aligned, both start and end together with quiet-free edges."""
    clicks, groups = {}, {}
    for d in range(dates):
        ta, tb = [], []
        for k in range(dives):
            begin, length = 3600. * k + 100, 2400.
            sa, sb = dive_silences(rng, length), dive_silences(rng, length)
            part = [(0, length)] * 2 if aligned else [(x, x + 1500) for x in rng.uniform(100, 800, 2)]
            if take_turns:
                for i, x in enumerate(sb):
                    if meets(x, sa) and rng.random() < take_turns:
                        for _ in range(200):
                            y = (float(np.clip(x[0] + rng.uniform(-120, 120), 10, length - 50)), x[1])
                            if not meets(y, sa) and not meets(y, sb[:i] + sb[i + 1:]):
                                sb[i] = y
                                break
            if together:
                for x in sa:
                    if rng.random() < together:
                        sb = [y for y in sb if not meets(y, [x])] + [x]
            a, b = (t[(t >= begin + lo) & (t <= begin + hi)] for t, (lo, hi) in
                    zip((clicks_from(rng, begin, length, sa), clicks_from(rng, begin, length, sb)), part))
            if leak:   # a run of the first whale's clicks also listed on the second tag
                b = np.unique(np.r_[b[(b < a[300]) | (b > a[320])], a[300:321] + .4])
            ta.append(a), tb.append(b)
        for tag, t, o in ((f"d{d}a", np.concatenate(ta), 0), (f"d{d}b", np.concatenate(tb), 100.3)):
            clicks[tag] = t - o, np.full(len(t), 500.)
        groups[f"d{d}"] = [{f"d{d}a": 0, f"d{d}b": 100.3}]
    return clicks, groups


def test():
    # by hand: gaps, margins, one roll
    c = np.array([0., 1, 2, 7, 8, 12.9, 14])
    assert silent_at(np.arange(-1, 15) + .5, c, 5).nonzero()[0].tolist() == [3, 4, 5, 6, 7]
    assert far_from(np.arange(0, 40) + .5, np.array([20.]), 10).sum() == 20
    a, b, ok = np.zeros(700, bool), np.zeros(700, bool), np.ones(700, bool)
    a[100:120], b[40:50], ok[300:330] = True, True, False
    s = (None, 0, a, b, ok)
    assert at_roll(s, 0) == 0 and np.isclose(at_roll(s, 65), 10 * 670 / 640) and np.isclose(at_roll(s, 55), 5 * 670 / 640)
    x = b.copy()
    slow = sum(a[i] and b[(i - 65) % 700] and ok[i] and ok[(i - 65) % 700] for i in range(700))
    assert np.isclose(at_roll(s, 65) * 640 / 670, slow) and (x == b).all()
    assert len(ROLLS) == 482 and set(np.abs(ROLLS)) == set(range(60, 301))
    for n in (601, 1500):   # the fast rolls equal the plain ones
        g = np.random.default_rng(n)
        s = (None, 0, g.random(n) < .2, g.random(n) < .3, g.random(n) < .9)
        assert np.allclose(all_rolls(s, ROLLS), [at_roll(s, k) for k in ROLLS])
    # a leaked run of clicks is left out, for both whales, about 20 s + 2 x 10 s in each dive
    clicks, groups = world(np.random.default_rng(5), dates=1, leak=1, aligned=True)
    p = prepare(clicks, groups)
    print("leaked run: seconds left out per stretch", [int((~s[4]).sum()) for s in p["d0"]])
    for name, how in (("independent", {}), ("ind., aligned", dict(aligned=True)), ("turns 0.4", dict(take_turns=.4)), ("turns 1.0", dict(take_turns=1.)),
                      ("together 0.2", dict(together=.2)), ("together 0.5", dict(together=.5))):
        ratio, low, high, cover = [], [], [], []
        for seed in range(int(sys.argv[2]) if len(sys.argv) > 2 else 25):
            rng = np.random.default_rng([7, seed])
            clicks, groups = world(rng, **how)
            r = evaluate(tables(prepare(clicks, groups)), rng, 999)
            ratio.append(r["ratio"]), low.append(r["p_low"]), high.append(r["p_high"])
        print(f"{name:14s} median ratio {np.median(ratio):.3f} (sd {np.std(ratio):.3f})  "
              f"p low <= .025 in {np.mean(np.array(low) <= .025):.0%}  p high <= .025 in {np.mean(np.array(high) <= .025):.0%}")


# Real records --------------------------------------------------------------------------------------------------

def cache():
    need = sorted({t for d in (NEAR, FAR) for g in d.values() for x in g for t in x})
    clicks = read(HERE / "in" / "clall.txt")
    np.savez(HERE / "tags.npz", **{f"{t}_{k}": v for t in need for k, v in zip("tz", clicks[t])})
    print(len(need), "tags saved")


def load():
    f = np.load(HERE / "tags.npz")
    return {k[:-2]: (f[k], f[k[:-2] + "_z"]) for k in f.files if k.endswith("_t")}


def score():
    clicks, rng = load(), np.random.default_rng(20261222)
    near, far = prepare(clicks, NEAR), prepare(clicks, FAR)
    describe(near)
    tab = tables(near)
    r = evaluate(tab, rng)
    line("NEAR, nine dates", r)
    print("mean of the null log ratio", round(float(r["null_mean"]), 4), " score", round(float(r["score"]), 4))
    for i, d in enumerate(r["dates"]):
        v = near[d]
        n = sum(len(s[4]) for s in v)
        c = sum(s[4].sum() for s in v)
        a, b = (sum((s[k] & s[4]).sum() for s in v) for k in (2, 3))
        print(f"  {d}: {len(v):2d} stretches {c / 3600:5.2f} h, left out {1 - c / n:5.1%}, silent {a / c:.1%} and {b / c:.1%}, "
              f"seen {r['seen'][i]:5.0f} expected {r['expected'][i]:7.1f} ratio {np.exp(r['log'][i]):.3f}  "
              f"without this date {r['without'][d]:.4f}")
    buzz = evaluate(tab, rng, only=BUZZ)
    line("three dates with buzzes", buzz)
    line("the other six", evaluate(tab, rng, only=[d for d in tab if d not in BUZZ]))
    describe(far)
    f = evaluate(tables(far), rng)
    line("FAR pairs", f)
    for i, d in enumerate(f["dates"]):
        print(f"  {d}: {len(far[d])} stretches, seen {f['seen'][i]:.0f} expected {f['expected'][i]:.1f} ratio {np.exp(f['log'][i]):.3f}")
    print("reading:", reading(r, buzz))


def trimmed(prepared, edge):
    """The same stretches without the first and last `edge` seconds of each, which hold every dive edge."""
    return {d: [(p, t, a, b, ok & (np.arange(len(ok)) >= edge) & (np.arange(len(ok)) < len(ok) - edge))
                for p, t, a, b, ok in v if len(ok) >= 2 * edge + 300] for d, v in prepared.items()}


def edges(near):
    """0. do both whales keep silent, or click, in the same part of a dive?"""
    print("share of seconds silent, by time from the nearer end of the stretch (both whales), and both-silent seconds seen")
    bins = (0, 60, 120, 180, 300, 600, 900, 1e9)
    for name, keys in (("buzz dates", BUZZ), ("other six", [d for d in near if d not in BUZZ]), *((d, [d]) for d in BUZZ)):
        n, one, both = np.zeros((3, 7))
        for d in keys:
            for _, _, a, b, ok in near[d]:
                i = np.arange(len(ok))
                k = np.digitize(np.minimum(i, len(ok) - 1 - i), bins) - 1
                n += np.bincount(k[ok], minlength=7)
                one += np.bincount(k[ok], (a[ok] * 1. + b[ok]) / 2, minlength=7)
                both += np.bincount(k[ok & a & b], minlength=7)
        print(f"  {name:10s}", "  ".join(f"{lo}+ {x:.1%} ({y:.0f})" for lo, x, y in zip(bins, one / np.maximum(n, 1), both)))
    for edge in (0, 60, 120, 180, 300):
        q = trimmed(near, edge)
        t, rng = tables(q), np.random.default_rng(20261222)
        r, z = evaluate(t, rng), evaluate(t, rng, only=BUZZ)
        line(f"without {edge} s at each end", r)
        print(f"{'':34s} {sum(map(len, q.values()))} stretches, buzz dates {z['ratio']:.3f} (p high {z['p_high']:.4f}), "
              f"without sw21_215 {r['without']['sw21_215']:.3f}, lowest without a date {min(r['without'].values()):.3f}, reading: {reading(r, z)}")
    print("stretches of the buzz dates: begin, length, seen, expected")
    t = tables(near)
    for d in BUZZ:
        print(" ", d, "; ".join(f"{s[1]} {len(s[4])} {x:.0f} {e:.0f}" for s, x, e in zip(near[d], t[d][0], t[d][1].mean(1))))


def check():
    clicks = load()
    near = prepare(clicks, NEAR)
    edges(near)
    # 1. lag profile: is lag 0 special, or part of a slow trend or a shifted clock?
    lags = np.arange(-300, 301)
    tab = tables(near, lags)
    base = {d: v[:, np.abs(lags) >= 60].mean(1).sum() for d, (_, v) in tab.items()}
    prof = {d: np.log((v.sum(0) + 60) / (base[d] + 60)) for d, (_, v) in tab.items()}
    for name, keys in (("nine dates", list(prof)), ("buzz dates", BUZZ), ("other six", [d for d in prof if d not in BUZZ])):
        m = np.mean([prof[d] for d in keys], 0)
        print(f"lag profile, {name}: ratio by lag of the second record")
        for lo, hi in ((-300, -200), (-200, -100), (-100, -60), (-60, -30), (-30, -15), (-15, -5), (-5, -1), (0, 0), (1, 5), (5, 15),
                       (15, 30), (30, 60), (60, 100), (100, 200), (200, 300)):
            k = (lags >= lo) & (lags <= hi)
            print(f"   {lo:5d}..{hi:<4d} {np.exp(m[k].mean()):.3f}", end="")
        print()
        inner = np.abs(lags) <= 60
        print(f"   lowest within 60 s: {np.exp(m[inner].min()):.3f} at {lags[inner][m[inner].argmin()]} s, "
              f"highest {np.exp(m[inner].max()):.3f} at {lags[inner][m[inner].argmax()]} s; "
              f"share of the 482 rolls below lag 0: {(m[np.abs(lags) >= 60] < m[300]).mean():.3f}")
    # 2. other readings of the plan
    for name, how in (("as scored", {}), ("silence from usual clicks only", dict(silence_from="usual")),
                      ("shared() on uncut lists", dict(shared_from="raw")), ("shared() on usual clicks", dict(shared_from="usual")),
                      ("left out near any partner's", dict(all_partners=True)), ("dives of the whole record", dict(dives="whole")),
                      ("nothing left out", dict(margin=-1.)), ("left out 60 s", dict(margin=60.)),
                      ("gaps of 10 s or more", dict(gap=10.)), ("gaps of 3 s or more", dict(gap=3.))):
        p = prepare(clicks, NEAR, **how)
        t, rng = tables(p), np.random.default_rng(20261222)
        r = evaluate(t, rng)
        z = evaluate(t, rng, only=BUZZ)
        line(name, r)
        print(f"{'':34s} {sum(map(len, p.values()))} stretches, buzz dates {z['ratio']:.3f}, reading: {reading(r, z)}")


if __name__ == "__main__":
    dict(cache=cache, test=test, score=score, check=check)[sys.argv[1]]()
