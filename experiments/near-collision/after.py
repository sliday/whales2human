"""Checks chosen AFTER the score. python3 -I after.py clall.txt [tries] [--more | --wrong | --sooner]

1. The neighbour is in earshot, and answered, for only part of the time.
2. A dodge away from the arrival on either side, and a dodge in half of the cases, read from the step score alone.
3. The closest minutes let back in: 5 s instead of 30 s left out beside clicks that both lists hold.
4. (--more) A dodge ahead of time, and a dodge by only some of the listeners.
5. (--wrong) Added after review: a dodge of 30 ms when T-429's clocks are wrong, or when the neighbour is seldom heard.
6. (--sooner) Added after @DenisSergeevitch's review: the next click comes sooner, not later, after a near-collision.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S  # noqa: E402


def mixed(t, sent, shift, rng, part, **how):
    """Dodges only in `part` of the 20-minute blocks. The rest of the train keeps its own gaps."""
    own = np.diff(t)
    block = (t[:-1] // 1200).astype(int)
    on = rng.random(block.max() + 1) < part
    out = [t[:1]]
    x = t[0]
    for b in np.unique(block):
        g = own[block == b]
        piece = np.r_[x, x + np.cumsum(g)]
        if on[b]:
            piece, _ = S.plant(piece, sent, shift, rng, **how)
        out.append(piece[1:])
        x = piece[-1]
    return np.concatenate(out)


def step_scores(study, base, tries, part=1., **how):
    v, mu, sd = base
    got = []
    for r in range(tries):
        rng, true = np.random.default_rng([23, r]), []
        for d, (b, a, off) in enumerate(study.pairs):
            s = rng.choice([-1, 1]) * rng.uniform(130, 1100)
            true.append(study.value(d, s, "step", mixed(study.clicks[b], study.sent[a], off + s, rng, part, **how)))
        got.append(study.pool((np.array(true)[:, None] - mu) / sd)[0])
    return np.array(got)


def ahead(t, sent, shift, rng, size, half=.015):
    """The whale foresees that a click at its usual gap would nearly collide, and puts it later."""
    x, out, start, usual = t[0], [t[0]], rng.uniform(0, 6.28), np.diff(t)
    for i, gap in enumerate(usual):
        if i and .25 < gap < 1.5:
            u = x + usual[i - 1] - shift - .85 - .65 * np.sin(start + x / 380)
            k = np.searchsorted(sent, u)
            if min((abs(u - sent[q]) for q in (k - 1, k) if 0 <= q < len(sent)), default=9) < half:
                gap += size
        x += gap
        out.append(x)
    return np.array(out)


def more(path, tries=60):
    source, trains = S.load(path)
    trains = {k: trains[k] for p in source for k in p}
    study = S.Study(source, trains, S.doubtful(source, trains))
    v, mu, sd = study.fit("step")
    seen = study.pool((np.array([[study.value(d, 0., "step")] for d in range(len(study.pairs))]) - mu) / sd)[0]
    tags = sorted(trains)
    for name, size, share, early in [("30 ms ahead of time", .03, 1., True), ("50 ms ahead of time", .05, 1., True),
                                     ("30 ms, each tag dodges with chance one half", .03, .5, False),
                                     ("50 ms, each tag dodges with chance one half", .05, .5, False),
                                     ("50 ms, each tag dodges with chance one quarter", .05, .25, False)]:
        got = []
        for r in range(tries):
            rng, true = np.random.default_rng([29, r]), []
            who = {k: rng.random() < share for k in tags}
            for d, (b, a, off) in enumerate(study.pairs):
                s = rng.choice([-1, 1]) * rng.uniform(130, 1100)
                t = study.clicks[b]
                if early:
                    t = ahead(t, study.sent[a], off + s, rng, size)
                elif who[b]:
                    t = S.plant(t, study.sent[a], off + s, rng, size=size)[0]
                true.append(study.value(d, s, "step", t))
            got.append(study.pool((np.array(true)[:, None] - mu) / sd)[0])
        print(f"{name}: as low as the real pairs in {sum(g <= seen for g in got)} of {tries}, mean {np.mean(got):+.2f}", flush=True)


def wrong(path, tries=60):
    source, trains = S.load(path)
    trains = {k: trains[k] for p in source for k in p}
    study = S.Study(source, trains, S.doubtful(source, trains))
    base = study.fit("step")
    v, mu, sd = base
    top = np.quantile(study.pool((v - mu) / sd), .975)
    seen = study.pool((np.array([[study.value(d, 0., "step")] for d in range(len(study.pairs))]) - mu) / sd)[0]
    half = len(study.pairs) // 2        # the second half are the same pairs with listener and partner exchanged
    once = np.array([p[0][:8] in ("sw18_140", "sw21_215") or "sw15_078d" in p[:2] for p in study.pairs])
    north = np.array([p[0][:8] == "sw19_241" for p in study.pairs])
    every = np.ones(len(study.pairs), bool)
    for name, slip, who, part in [("every clock off by 1 s", 1, every, 1.), ("every clock off by 2 s", 2, every, 1.),
                                  ("every clock off by 3 s", 3, every, 1.),
                                  ("only the three pairs checked at one time of day off by 11 s", 11, once, 1.),
                                  ("those three and Norway off by 11 s", 11, once | north, 1.),
                                  ("heard a quarter of the time", 0, every, .25), ("heard a tenth of the time", 0, every, .1)]:
        got = []
        for r in range(tries):
            rng, true = np.random.default_rng([31, r]), []
            for d, (b, a, off) in enumerate(study.pairs):
                s = rng.choice([-1, 1]) * rng.uniform(130, 1100)
                t = mixed(study.clicks[b], study.sent[a], off + s, rng, part, size=.03)
                true.append(study.value(d, s + who[d] * (slip if d < half else -slip), "step", t))
            got.append(study.pool((np.array(true)[:, None] - mu) / sd)[0])
        got = np.array(got)
        print(f"30 ms later, {name}: as low as the real pairs in {(got <= seen).sum()} of {tries}, above the 97.5% limit in "
              f"{(got > top).sum()}, mean {got.mean():+.2f}", flush=True)


def sooner(path, tries=100):
    source, trains = S.load(path)
    trains = {k: trains[k] for p in source for k in p}
    study = S.Study(source, trains, S.doubtful(source, trains))
    base = {k: study.fit(k) for k in S.KINDS}
    v, mu, sd = base["step"]
    seen = study.pool((np.array([[study.value(d, 0., "step")] for d in range(len(study.pairs))]) - mu) / sd)[0]
    for size in (.015, .02, .03):
        got = [S.trial(study, base, np.random.default_rng([37, r, int(size * 1e3)]), size=-size) for r in range(tries)]
        print(f"{size * 1e3:.0f} ms sooner: the whole rule says yes in {sum(g[0] for g in got)} of {tries}, as low as the real pairs in "
              f"{sum(g[3] <= seen for g in got)}, mean {np.mean([g[3] for g in got]):+.2f}", flush=True)


def main(path, tries=60):
    source, trains = S.load(path)
    trains = {k: trains[k] for p in source for k in p}
    bad = S.doubtful(source, trains)
    study = S.Study(source, trains, bad)
    base = study.fit("step")
    v, mu, sd = base
    seen = study.pool((np.array([[study.value(d, 0., "step")] for d in range(len(study.pairs))]) - mu) / sd)[0]
    print(f"real step score {seen:+.3f}")
    for name, part, how in [("30 ms later, heard half of the time", .5, dict(size=.03)),
                            ("50 ms later, heard half of the time", .5, dict(size=.05)),
                            ("50 ms later, heard a quarter of the time", .25, dict(size=.05)),
                            ("80 ms within 40 ms as in bats, heard a quarter of the time", .25, dict(size=.08, half=.04)),
                            ("80 ms within 40 ms as in bats, heard a tenth of the time", .1, dict(size=.08, half=.04)),
                            ("30 ms away from the arrival", 1., dict(size=.03, sign="away")),
                            ("50 ms away from the arrival", 1., dict(size=.05, sign="away")),
                            ("50 ms later in half of the cases", 1., dict(size=.05, share=.5))]:
        got = step_scores(study, base, tries, part, **how)
        print(f"{name}: as low as the real pairs in {(got <= seen).sum()} of {tries}, mean {got.mean():+.2f}", flush=True)
    beside = S.nc.beside
    S.nc.beside = lambda t, bad, margin=5: beside(t, bad, margin)
    print("5 s instead of 30 s left out beside shared clicks:")
    S.score(S.Study(source, trains, bad))


if __name__ == "__main__":
    run = more if "--more" in sys.argv else wrong if "--wrong" in sys.argv else sooner if "--sooner" in sys.argv else main
    run(sys.argv[1], *(int(x) for x in sys.argv[2:] if not x.startswith("--")))
