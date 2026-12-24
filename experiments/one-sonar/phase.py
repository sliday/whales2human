"""Added in review: chance that keeps the phase of the dive. phase.py --selftest | phase.py CLALL

The companion's silences in a joint stretch are replaced by those of its OTHER dives, taken at the same time since its dive
began, or at the same time before it ended. Whales that only dive in step then give 1, which rolling a record does not.
"""
import math, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

DRAWS = 4999


def stretches(clicks, dates):
    """Joint stretches as in score.py, with the dives of both whales: (date, [per whale: list of dives], [index], start, length)."""
    out = []
    from itertools import combinations
    for date, groups in dates.items():
        for number, g in enumerate(groups):
            for a, b in combinations(g, 2):
                dives, time = {}, {}
                for tag in (a, b):
                    t, z = clicks[tag]
                    lo, hi = s.cs.SPAN.get((date, number, tag), (s.LATE.get(tag, 0), np.inf))
                    keep = (t >= lo) & (t <= hi) & (t + g[tag] >= s.cs.QUIET.get(date, -np.inf))
                    w, time[tag] = s.cs.Whale(t[keep], z[keep]), t[keep] + g[tag]
                    dives[tag] = [(u + g[tag], v + g[tag]) for u, v, h in zip(w.start, w.end, w.hunt) if h]
                twice = np.unique(np.r_[s.cs.shared(time[a], time[b]), s.cs.shared(time[b], time[a])])
                quiet = {k: [s.silent(time[k], np.arange(math.ceil(u), math.floor(v))) for u, v in dives[k]] for k in (a, b)}
                for i, (u, v) in enumerate(dives[a]):
                    for j, (u2, v2) in enumerate(dives[b]):
                        lo, hi = math.ceil(max(u, u2)), math.floor(min(v, v2))
                        if hi - lo >= s.SHORTEST:
                            clear = np.ones(hi - lo, bool)
                            for x in twice[(twice > lo - s.BESIDE) & (twice < hi + s.BESIDE)]:
                                clear[max(0, int(x - lo) - s.BESIDE):int(x - lo) + s.BESIDE + 1] = False
                            out.append(dict(date=date, quiet=(quiet[a], quiet[b]), at=(i, j), clear=clear,
                                            begin=(lo - math.ceil(u), lo - math.ceil(u2)), end=(math.floor(v) - hi, math.floor(v2) - hi)))
    return out


def options(w, side, how):
    """Seconds with both silent, and seconds compared, for every other dive of one whale put in place of the real one."""
    other, i = w["quiet"][side], w["at"][side]
    mine = w["quiet"][1 - side][w["at"][1 - side]][w["begin"][1 - side]:][:len(w["clear"])] & w["clear"]
    out = []
    for k, d in enumerate(other):
        if k == i:
            continue
        first = w["begin"][side] if how == "start" else len(d) - w["end"][side] - len(w["clear"])
        lo, hi = max(0, -first), min(len(w["clear"]), len(d) - first)      # the part of the stretch this dive covers
        if hi - lo >= 0.8 * len(w["clear"]) and w["clear"][lo:hi].sum() >= 300:
            out.append(((mine[lo:hi] & d[first + lo:first + hi]).sum() / w["clear"][lo:hi].sum() * w["clear"].sum()))
    return np.array(out)


def test(wins, how, rng):
    dates, seen, null, used = sorted({w["date"] for w in wins}), [], [], []
    for w in wins:
        real = w["quiet"][0][w["at"][0]][w["begin"][0]:][:len(w["clear"])] & w["quiet"][1][w["at"][1]][w["begin"][1]:][:len(w["clear"])] & w["clear"]
        pool = [o for o in (options(w, 0, how), options(w, 1, how)) if len(o)]
        if pool:
            pool = np.concatenate(pool)
            seen.append(real.sum())
            null.append((pool.mean(), pool[rng.integers(len(pool), size=DRAWS)]))
            used.append(dates.index(w["date"]))
    used, seen = np.array(used), np.array(seen, float)
    have = np.unique(used)
    group = lambda v: np.array([v[used == d].sum(0) for d in have])
    expect = group(np.array([m for m, _ in null]))
    draws = np.log((group(np.array([d for _, d in null])) + 60) / (expect[:, None] + 60)).mean(0)
    each = np.log((group(seen) + 60) / (expect + 60))
    got = each.mean()
    return dict(ratio=math.exp(got), lo=math.exp(got - 1.96 * draws.std()), hi=math.exp(got + 1.96 * draws.std()), low=(1 + (draws <= got).sum()) / (DRAWS + 1),
                high=(1 + (draws >= got).sum()) / (DRAWS + 1), n=len(seen), dates=len(have), seen=seen.sum(), expected=expect.sum(),
                each={dates[d]: round(math.exp(x), 2) for d, x in zip(have, each)}, out=[math.exp(np.delete(each, k).mean()) for k in range(len(each))])


def show(name, r):
    print(f"{name:30s} {r['n']:3d} stretches on {r['dates']} dates | both silent {r['seen']:5.0f} s vs {r['expected']:5.0f} s | ratio {r['ratio']:.2f} "
          f"({r['lo']:.2f}-{r['hi']:.2f}), p low {r['low']:.3f}, high {r['high']:.3f} | without one date {min(r['out']):.2f} to {max(r['out']):.2f}", flush=True)


def made_up(rng, turns=0.0, step=True):
    """Nine dates, two whales, eight dives each, silent mostly at the ends of a dive. In step they dive together."""
    wins = []
    for d in range(9):
        q = ([], [])
        for _ in range(8):
            for side in (0, 1):
                t = np.arange(2400)
                p = 0.004 + 0.03 * np.exp(-(2400 - t) / 120) + 0.01 * np.exp(-t / 120)
                q[side].append(np.convolve(rng.random(2400) < p, np.ones(9))[:2400] > 0)
        for i in range(8):
            shift = 0 if step else int(rng.integers(200, 900))
            n = 2400 - shift
            if turns:
                x, y = q[0][i][shift:], q[1][i][:n]
                edge = np.flatnonzero(np.diff(np.r_[False, y, False].astype(int)))
                for a, b in zip(edge[::2], edge[1::2]):
                    if x[a:b].any() and rng.random() < turns:
                        y[a:b] = False
            wins.append(dict(date=f"d{d}", quiet=q, at=(i, i), clear=np.ones(n, bool), begin=(shift, 0), end=(0, shift)))
    return wins


def selftest():
    for name, kw in (("dive in step, no reaction", {}), ("not in step, no reaction", dict(step=False)), ("in step, a fifth of meeting silences moved", dict(turns=0.2)), ("in step, two fifths", dict(turns=0.4))):
        got = [test(made_up(np.random.default_rng((8, k)), **kw), "start", np.random.default_rng(k)) for k in range(100)]
        print(f"{name:44s} median ratio {np.median([g['ratio'] for g in got]):.2f}, called low {np.mean([g['low'] <= .025 for g in got]):.0%}, called high {np.mean([g['high'] <= .025 for g in got]):.0%}", flush=True)


def main():
    if "--selftest" in sys.argv:
        return selftest()
    clicks = s.cs.read(sys.argv[1])
    wins = stretches(clicks, s.ht.NEAR)
    assert len(wins) == 86
    for how in ("start", "end"):
        r = test(wins, how, np.random.default_rng(s.SEED))
        show(f"same time from the {how}", r)
        print("   ", r["each"])
        some = [w for w in wins if w["date"] in s.BUZZES]
        show("   dates with buzzes", test(some, how, np.random.default_rng(s.SEED)))
        show("   the other dates", test([w for w in wins if w["date"] not in s.BUZZES], how, np.random.default_rng(s.SEED)))


if __name__ == "__main__":
    main()
