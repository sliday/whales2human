"""What the grouping test finds in made-up series. No sound. Pace, pauses, clicks per voice and the share of lone clicks are
those of the Norway development week (16 to 22 December 2023), typed in below. Usage: slow_groups_power.py [SETS] [PROCESSES]
Prints, over made-up studies, D (and its 5% to 95% range), sure D and its dates, the share that pass the main rule, the share read as one
preferred size, and the same share as the sure test was before: with one usual deviation for the whole voice (before 24 December 2026) and
with one pace for the whole file (before 23 December 2026). Rows whose name ends in "(x5)" have five times SETS studies.
drift: SD of the slow change of pace inside a file. jitter: SD of single gaps. Both in beats. Last rows: one date as rich as 14 July 2023."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import slow_groups as G

BEATS = [3.72, 4.26, 3.24, 4.09, 5.67, 4.12, 3.03, 6.21, 3.92, 4.26, 4.15, 4.25, 6.3, 4.47, 3.09, 3.96, 4.17, 2.57, 4.09, 4.19, 3.91,
         3.98, 4.2, 3.77, 2.56, 3.02, 3.98, 3.81, 4.72, 4.77, 4.0]
CLICKS = [22, 39, 22, 9, 10, 15, 34, 13, 17, 16, 13, 10, 12, 16, 17, 17, 22, 16, 13, 31, 25, 31, 22, 13, 8, 52, 18, 31, 13, 11, 34]
PAUSES = [1.23, 1.3, 1.37, 1.44, 1.49, 1.57, 1.65, 1.8, 1.89, 1.94, 1.98, 2.02, 2.03, 2.05, 2.18, 2.44, 2.72, 2.9, 3.11, 3.3, 3.68, 3.93,
          4.65, 5.39]   # in beats
JULY = [15, 72, 29, 34, 46, 27, 54, 36, 52, 37, 72, 15, 31, 22, 52, 57, 56, 49, 30, 19, 33, 40]   # clicks of the voices of 14 July 2023
LONG = [6, 7, 8, 12]                                                                                               # ends of trains
# drift and jitter of each development voice with a trusted beat that can vary, in % of a beat, see slow_groups_drift.py. A drift estimated below 0 is 0
NORWAY = [(1.6, 0.7), (4.5, 0.8), (1.9, 1.0), (2.1, 1.1), (0.0, 1.6), (3.4, 1.6), (0.0, 3.7), (3.4, 4.2), (5.7, 5.8), (6.9, 6.5), (0.0,
          7.2), (6.3, 7.2), (7.6, 8.3), (1.9, 8.7), (0.0, 9.1), (0.0, 9.5), (0.0, 9.7), (0.0, 10.2), (0.0, 11.0), (0.0, 11.8), (0.0,
          12.9), (0.0, 15.7), (0.0, 16.3)]
NORTHEAST = [(8.4, 1.4), (2.3, 1.4), (1.4, 1.7), (2.8, 2.1), (2.9, 2.1), (6.6, 2.6), (0.4, 2.6), (9.7, 2.8), (6.0, 3.0), (0.9, 3.7), (0.0,
             5.2), (5.0, 5.5), (0.0, 6.0), (0.0, 6.8), (0.0, 7.9), (0.0, 8.1), (1.0, 8.3), (0.0, 8.4), (0.0, 8.9), (0.0, 9.1), (0.0, 9.3)]
VOICES = {"Norway": NORWAY, "14 July": NORTHEAST}
FORMS = (False, True, "voice", "file")          # all pauses, the sure test, and its two earlier forms
END, SPREAD, LONE = 600., .05, .45          # file length (s), spread of gaps (share of a beat), share of lone clicks


def series(rng, clicks, share=0., missed=0., false=0., kind="renewal", spread=SPREAD):
    """One voice in one file. share: groups of its own preferred size; the others have chance sizes."""
    m = rng.choice(BEATS); best = rng.choice([2, 3, 4], p=[.15, .7, .15]); t = [rng.uniform(5, 200)]
    if kind == "renewal":
        while len(t) < clicks:
            n = best if rng.random() < share else 1 if rng.random() < LONE else 1 + rng.geometric(.28)
            for _ in range(n - 1): t.append(t[-1] + m * (1 + spread * rng.normal()))
            t.append(t[-1] + m * rng.choice(LONG if rng.random() < .085 else PAUSES))
        t = np.array(t[:-1])
    else:
        n = int(clicks * 1.6); t = t[0] + m * np.cumsum(1 + spread * rng.normal(size=n))
        if kind == "even, 35% missed": t = t[rng.random(n) > .35]
        if kind == "even, fading":
            a = np.zeros(n); e = rng.normal(size=n)
            for i in range(n): a[i] = .7 * a[i - 1] + e[i] if i else e[i]
            t = t[a > np.quantile(a, .35)]
        if kind == "unsteady clock": t = np.sort(t[0] + m * (np.arange(n) + .12 * rng.normal(size=n)))
        if "every" in kind: t = t[np.cos(2 * np.pi * (np.arange(n) / int(kind[-1]) + rng.random()) + .5 * rng.normal(size=n)) > -.7]
    t = t[rng.random(len(t)) >= missed]
    if false: t = np.sort(np.r_[t, rng.uniform(t[0], t[-1], rng.poisson(false * len(t)))])
    return t[t < END]


def pace(rng, shape, first, length):
    """The slow change of pace as a function of time, SD about 1: a straight line, a wave of 100 to 300 s, one jump, or a random walk in steps of 20 s."""
    side, start, wave = rng.choice([-1, 1]), rng.uniform(0, 2 * np.pi), rng.uniform(100, 300)
    if shape == "jump": return lambda t: side * np.sign(t - first - length * (.25 + start / (4 * np.pi)))
    if shape == "walk":
        w = np.cumsum(rng.normal(size=int(length / 20) + 2)); return lambda t: np.interp(t, first + 20 * np.arange(len(w)), (w - w.mean()) / w.std())
    return (lambda t: side * 12 ** .5 * ((t - first) / length - .5)) if shape == "ramp" else lambda t: 2 ** .5 * np.sin(2 * np.pi * (t - first) / wave + start)


def fading(rng, every, drift, jitter, shape, gone=1, loose=None, span=(120, 420), part=3):
    """An even series of 2 to 7 minutes (span, in s), one click every 4 to 6 s, the last `gone` of every `every` clicks lost.
    loose: the jitter in one unbroken third of the series (one part in `part`), at a random place. Other forms of part: "blocks", blocks of
    ten clicks that are each loose with a chance of 30%; "scattered", single gaps with a chance of 1 in 3; "gradual", from jitter to loose."""
    m, length = rng.uniform(4, 6), rng.uniform(*span); t = [rng.uniform(5, 590 - length)]; u = pace(rng, shape, t[0], length)
    if isinstance(part, int):
        a = t[0] + length * rng.uniform(0, (part - 1) / part) if loose else 0; spread = lambda x: loose if loose and a <= x < a + length / part else jitter
    elif part == "gradual": spread = lambda x: jitter + (loose - jitter) * (x - t[0]) / length
    else:
        far = rng.random(400) < 1 / 3 if part == "scattered" else np.repeat(rng.random(40) < .3, 10); spread = lambda x: loose if far[len(t) - 1] else jitter
    while t[-1] < t[0] + length: t.append(t[-1] + m * max(.3, (1 + drift * u(t[-1])) * (1 + spread(t[-1]) * rng.normal())))
    return np.array([x for i, x in enumerate(t[:-1]) if i % every < every - gone])


def drifting(rng, drift, jitter, shape, **how):
    """A voice of series() whose gaps are all stretched by the slow pace."""
    t = series(rng, rng.choice(CLICKS), spread=jitter, **how)
    if len(t) < 2: return t
    u = pace(rng, shape, t[0], t[-1] - t[0]); t = t[0] + np.r_[0, np.cumsum(np.diff(t) * np.maximum(.3, 1 + drift * u(t[:-1])))]
    return t[t < END]


def made(rng, like=None, shape=None, drift=0., jitter=.03, every=0, gone=1, loose=None, span=(120, 420), part=3, **how):
    """One voice. like: take drift and jitter of one development voice of that place."""
    if like: drift, jitter = (x / 100 for x in VOICES[like][rng.integers(len(VOICES[like]))])
    if every: return fading(rng, every, drift, jitter, shape, gone, loose, span, part)
    return drifting(rng, drift, jitter, shape, **how) if shape else series(rng, rng.choice(CLICKS), **how)


def study(rng, dates, voices, draws=299, strong=0, rich=0, random=0, **how):
    """strong: that many dates hold `rich` voices with 80% of groups in one size. random: that many voices of every other date have chance groups."""
    E = []
    for i in range(dates):
        kinds = [dict(share=.8)] * rich if i < strong else [dict()] * random + [how] * (voices - random)
        v = [made(rng, **k) for k in kinds]; E.append([[G.voice(t, END, sure=s) for t in v] for s in FORMS])
    seed = int(rng.integers(1 << 31)); return [G.test([e[i] for e in E], seed, draws) for i in range(len(FORMS))]


def passes(a, b): return G.verdict(a, b) == "one preferred size"


def day(job):
    """One date as rich as 14 July 2023: D and sure D (10%, median, 90% of 200 dates) for a planted share."""
    share, missed = job; rng = np.random.default_rng([20230714, int(100 * share), int(100 * missed)]); r = []
    for _ in range(200):
        T = [series(rng, n, share=share, missed=missed) for n in JULY]
        r.append([e[0] if (e := G.encounter([v for t in T if (v := G.voice(t, END, sure=s))], rng, 299)) else 0 for s in (False, True)])
    a, b = np.quantile(r, [.1, .5, .9], 0).T
    return f"one date, 22 voices, {share:.0%} in one size, missed {missed:.0%}:  D " + " / ".join(f"{x:+.1f}" for x in a) + "   sure " + " / ".join(f"{x:+.1f}" for x in b)


ROWS = [("no preferred size: " + k, 8, dict(kind=k)) for k in ("renewal", "even, 35% missed", "even, fading", "unsteady clock", "even, fading every 4", "even, fading every 3")]
ROWS += [(f"{p:.0%} in one size; {v} voices a date", v, dict(share=p)) for v in (4, 8) for p in (.1, .2, .3)]
ROWS += [(f"{p:.0%}; 8 voices; missed {m:.0%}, false {f:.0%}", 8, dict(share=p, missed=m, false=f)) for m, f in ((.1, 0), (.2, 0), (.1, .1)) for p in (.2, .3, .5)]
ROWS += [(f"40% in one size; {v} voices a date", v, dict(share=.4)) for v in (4, 8)]
ROWS += [(f"40%; 8 voices; missed {m:.0%}, false {f:.0%}", 8, dict(share=.4, missed=m, false=f)) for m, f in ((.1, 0), (.2, 0), (.1, .1))]
ROWS += [(f"{s} strong dates of {r} voices; else {8 - c} fading, {c} random", 8, dict(kind="even, fading every 4", strong=s, rich=r, random=c))
         for c in (1, 2, 3, 4) for s, r in ((0, 0), (1, 8), (1, 24), (1, 48), (2, 24), (3, 24))]


FIRST = len(ROWS)          # rows from here on were added on 23 December 2026 and have a seed never used before
SHAPES = ("ramp", "wave")
ROWS += [(f"1 click in {n} lost evenly; steady pace", 8, dict(every=n, shape="ramp")) for n in (3, 4, 5)]
ROWS += [(f"1 click in {n} lost evenly; drift {d:.0%}, {s}", 8, dict(every=n, drift=d, shape=s)) for n in (3, 4, 5) for d in (.04, .06, .08, .1) for s in SHAPES]
ROWS += [(f"1 click in {n} lost evenly; voices of {w}, {s}", 8, dict(every=n, like=w, shape=s)) for n in (3, 4, 5) for w in VOICES for s in SHAPES]
ROWS += [(f"1 click in {n} lost evenly; voices of Norway, ramp; {v} a date", v, dict(every=n, like="Norway", shape="ramp")) for n in (4, 5) for v in (16, 24)]
HOW = [("drift 8%, jitter 3%", dict(drift=.08, jitter=.03)), ("voices of Norway", dict(like="Norway")), ("voices of 14 July", dict(like="14 July"))]
ROWS += [(f"no preferred size; {h}, ramp", 8, dict(shape="ramp", **q)) for h, q in HOW]
ROWS += [(f"{p:.0%} in one size, missed {m:.0%}; {h}, ramp", 8, dict(share=p, missed=m, shape="ramp", **q)) for m in (0, .1) for p in (.2, .3, .4, .5) for h, q in HOW]
ROWS += [(f"60% in one size, missed 10%; {h}, ramp", 8, dict(share=.6, missed=.1, shape="ramp", **q)) for h, q in HOW]

ROWS += [(f"1 click in {n} lost evenly; drift 10%, {s}", 8, dict(every=n, drift=.1, shape=s)) for n in (4, 5) for s in ("jump", "walk")]      # shapes not used when the rule was chosen
ROWS += [(f"2 clicks in {n} lost together; voices of Norway, ramp", 8, dict(every=n, gone=2, like="Norway", shape="ramp")) for n in (5, 6, 7)]
ROWS += [(f"2 clicks in {n} lost together; voices of Norway, ramp; 24 a date", 24, dict(every=n, gone=2, like="Norway", shape="ramp")) for n in (5, 6)]
ROWS += [(f"{p:.0%}; 8 voices; missed {m:.0%}, false {f:.0%}", 8, dict(share=p, missed=m, false=f)) for m, f in ((.1, 0), (.2, 0), (.1, .1)) for p in (.6, .7)]
ROWS += [(f"1 click in {n} lost evenly; drift 5%, {s}; jitter {j:.0%}, {k:.0%} in a third", 8, dict(every=n, drift=.05, jitter=j, loose=k, shape=s))
         for n in (4, 5) for j, k in ((.02, .1), (.03, .14), (.03, .18)) for s in SHAPES]                                                  # uneven jitter, asked for in review
ROWS += [(f"1 click in 4 lost evenly; same, {s}; 3%, {k:.0%} in a third; 2-3.5 min", 8, dict(every=4, drift=.05, loose=k, shape=s, span=(120, 210))) for k in (.14, .18) for s in SHAPES]
# added on 24 December 2026 with the amended sure test: loose jitter in other forms than a third of the voice, and 1,000 studies where SETS is 200
def uneven(n, k, where, voices=8, gone=1, drift=.05, shape="ramp", **q):
    return f"{gone} in {n} lost evenly; drift {drift:.0%}, {shape}; 3%, {k:.0%} in {where}", voices, dict(every=n, gone=gone, drift=drift, loose=k, shape=shape, **q)


ROWS += [uneven(n, k, "blocks of ten", part="blocks", shape=s) for n in (4, 5) for k in (.14, .18) for s in SHAPES]
ROWS += [uneven(n, k, "single gaps", part="scattered") for n in (4, 5) for k in (.14, .18)]
ROWS += [uneven(n, .18, w, part=p) for n in (4, 5) for w, p in (("a half", 2), ("a sixth", 6), ("the end, growing", "gradual"))]
ROWS += [uneven(n, .25, "a third") for n in (4, 5)] + [uneven(n, .18, "a third", drift=.1) for n in (4, 5)] + [uneven(6, .18, "a third")]
ROWS += [uneven(n, .18, "a third", gone=2) for n in (5, 6)]
ROWS += [uneven(n, k, f"{w}; 24 a date", 24, part=p) for n in (4, 5) for k in (.14, .18) for w, p in (("a third", 3), ("blocks", "blocks"))]
ROWS += [uneven(n, .18, "a third (x5)") for n in (4, 5)]
ROWS += [(f"{p:.0%} in one size, missed {m:.0%}; {h} (x5)", 8, dict(share=p, missed=m, **q)) for h, q in (("steady pace", {}), ("voices of Norway, ramp", dict(like="Norway", shape="ramp")))
         for p, m in ((.3, 0), (.4, 0), (.4, .1), (.5, .1))]


def row(i, sets):
    name, voices, how = ROWS[i]; sets *= 5 if name.endswith("(x5)") else 1; rng = np.random.default_rng([20261222 if i < FIRST else 20261224, i]); r = [study(rng, 29, voices, **how) for _ in range(sets)]
    v = np.array([(a["n"], a.get("mean", 0), b.get("mean", 0), G.main(a), passes(a, b), b["n"], passes(a, c), passes(a, e)) for a, b, c, e in r], float); m = v.mean(0)
    return f"{name:62s} dates {m[0]:4.1f}  D {m[1]:+.2f} ({np.quantile(v[:, 1], .05):+.2f} to {np.quantile(v[:, 1], .95):+.2f})  sure {m[2]:+.2f} on {m[5]:4.1f}  main {m[3]:.3f}  one size {m[4]:.3f}  (one deviation per voice {m[6]:.3f}, pace per file {m[7]:.3f})"


if __name__ == "__main__":
    sets, cores = (int(x) for x in (sys.argv[1:] + ["100", "1"][len(sys.argv) - 1:]))
    with ProcessPoolExecutor(cores) as pool:
        for line in pool.map(row, range(len(ROWS)), [sets] * len(ROWS)): print(line, flush=True)
        for line in pool.map(day, [(p, m) for m in (0, .1) for p in (.2, .3, .4, .5, .6, .7)]): print(line, flush=True)
