"""Merged tests that deal a whale's dives out again over its own starts, with one more rule: a dealt dive must end before the next one begins.

fits.py CLALL.TXT S06_FOLDER      needs numpy and scipy. The programs of T-1229, T-1434 and T-1642 run unchanged, only the dealing is replaced.
Chance  any     as merged
        fits    a dealt dive ends before the whale's next start
        rests   and leaves the shortest pause that this whale made on that day (too strict: the next start depends on the end)
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
for name in ("companion-stop", "company-below", "end-together"):
    sys.path.insert(0, str(HERE / name))
import company_below as cb  # noqa: E402
import companion_stop as cs  # noqa: E402
import end_together as et  # noqa: E402
import other_sea as os_  # noqa: E402

spec = importlib.util.spec_from_file_location("stop_checks", HERE / "companion-stop" / "checks.py")
ks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ks)

DRAWS, THIN, BURN = 4999, 5, 40
ROOM = ("any", "fits", "rests")


def space(starts, own_start, length, how):
    """how long a dive may last at each of own_start, when the whale also begins dives at starts"""
    starts, own_start = np.sort(np.asarray(starts, float)), np.asarray(own_start, float)
    if how == "any" or not len(own_start):
        return np.full(len(own_start), np.inf)
    k = np.searchsorted(starts, own_start + 1e-6)
    to_next = np.append(starts, np.inf)[k] - own_start
    pause = to_next - length
    rest = max(0., pause[np.isfinite(pause)].min()) if how == "rests" and np.isfinite(pause).any() else 0.
    return np.maximum(to_next - rest, length)          # the real order is always allowed


def orders(length, room, n, rng):
    """n orders (index of the dive that comes at each start), swapping two dives at a time where both still fit"""
    m = len(length)
    if m < 2:
        return np.tile(np.arange(m), (n, 1))
    if np.isinf(room).all():
        return rng.permuted(np.tile(np.arange(m), (n, 1)), axis=1)
    now, out = np.arange(m), np.empty((n, m), int)
    for step in range(-BURN, n):
        for i, j in rng.integers(m, size=(THIN * m, 2)):
            if length[now[i]] <= room[j] and length[now[j]] <= room[i]:
                now[i], now[j] = now[j], now[i]
        if step >= 0:
            out[step] = now
    return out


def line(name, real, null, sooner):
    p = (1 + ((null <= real + 1e-9) if sooner else (null >= real - 1e-9)).sum()) / (1 + len(null))
    return f"{real - null.mean():+6.2f}  p {p:.4f}"


def below(clicks, how, rng):
    """T-1642, planned score and its check from ten minutes before"""
    days, deals, out = [cb.Date(d, g, clicks) for d, g in (cb.GROUPS | cs.NOMINAL).items()], [], []
    for x in days:
        o = {t: orders(v, space(cs.Whale(*clicks[t]).start, x.start[t], v, how), DRAWS, rng) for t, v in x.length.items()}
        deals.append({t: x.length[t][o[t]] for t in o})
    for move in (0, -600):
        real = cb.mean(days, [d.length for d in days], move)
        null = np.array([cb.mean(days, [{t: v[k] for t, v in x.items()} for x in deals], move) for k in range(DRAWS)])
        out.append(line("", real, null, False))
    return out


def sea(how, rng):
    """T-1642 on the whales of another sea: hunts that end after a companion's start, less expected"""
    g = os_.Group(os_.load(HERE / "company-below" / "dives.csv"))
    d = os_.load(HERE / "company-below" / "dives.csv")
    start = {w: v[(v[:, 0] >= 60 * os_.FROM) & (v[:, 0] < 60 * (os_.FOURTH if w == "4405843" else 99))][:, 0] + os_.DOWN for w, v in d.items()}
    own = {}
    for w, v in d.items():
        h = v[(v[:, 0] >= 60 * os_.FROM) & (v[:, 0] < 60 * (os_.FOURTH if w == "4405843" else 99))] + [os_.DOWN, -os_.UP]
        own[w] = h[h[:, 1] - h[:, 0] >= os_.YOUNG][:, 0]
    o = {w: orders(v, space(start[w], own[w], v, how), DRAWS, rng) for w, v in g.length.items()}
    real = g.gains(g.length)
    null = np.array([g.gains({w: v[o[w][k]] for w, v in g.length.items()})[2:] for k in range(DRAWS)])
    return [line("", real[2 + j], null[:, j], True) for j in (0, 1)]


def stop(clicks, how, rng):
    """T-1229 against dealt dives, all and the lead of 3 to 15 minutes, measured clocks and both sets"""
    pool, bias, groups, tables = ks.build(clicks)
    out = []
    deck = {d: ks.Deals(d, groups[d], pool, bias) for d in ks.SETS["both sets"]}
    order = {}
    for d, x in deck.items():
        order[d] = {k: np.tile(v, (DRAWS, 1)) for k, v in x.start.items()}
        for t, free in x.free.items():
            w = cs.Whale(*clicks[t])
            L = (w.end - w.start)[free]
            order[d][t][:, free] = free[orders(L, space(w.start, w.start[free], L, how), DRAWS, rng)]
    for name, label, least in (("measured clocks", "all", 3), ("measured clocks", "  3 to 15 min apart", 1)):
        real, null, cs.LEAST = [], [], least                           # checks.py takes every date with a case for the lead
        for d in ks.SETS[name]:
            s = deck[d].true(deck[d].real(), **ks.APART[label])[0]
            if not np.isnan(s):
                m = deck[d].true(order[d], **ks.APART[label])
                m = m[~np.isnan(m)]                                    # as merged: only worlds that keep enough cases
                real.append(s), null.append(rng.choice(m, DRAWS))
        out.append(line("", np.mean(real), np.mean(null, 0), True))
    cs.LEAST = 3
    return out


def together(tags, how, rng):
    """T-1434: median minutes between the ends of dives begun within one minute (planned) and five"""
    ds = {t: et.dives(t, *v) for t, v in tags.items()}
    own = {t: v[:, 2] - v[:, 0] for t, v in ds.items()}
    o = {t: orders(own[t], space(v[:, 0], v[:, 0], own[t], how), DRAWS, rng) for t, v in ds.items()}
    out = []
    for within in (et.TOGETHER, 300):
        rows = et.joint(ds, within)
        null = np.array([np.median(et.lags(rows, ds, 2, [[own[t][o[t][k, i]] for t, i in zip(tg, ij)] for _, tg, ij in rows])) for k in range(DRAWS)])
        out.append(line("", np.median(et.lags(rows, ds, 2)), null, True))
    return out


def main():
    clicks, tags = cs.read(sys.argv[1]), et.load(sys.argv[2])
    share = []
    for d, g in (cb.GROUPS | cs.NOMINAL).items():
        x = cb.Date(d, g, clicks)
        for t, v in x.length.items():
            if len(v) > 1:
                r = space(cs.Whale(*clicks[t]).start, x.start[t], v, "fits")
                share.append((v[:, None] > r[None]).mean())
    print(f"dives dealt to a start where they outlast the next one, T-1642: mean over tags {np.mean(share):.0%}, up to {np.max(share):.0%}")
    names = {"T-1642 a companion starts, the hunt lasts longer (min)": ["planned", "from ten minutes before the start"],
             "T-1642 other sea (hunts ended, seen less expected)": ["fewer after the start", "step from before to after"],
             "T-1229 a companion stops, the hunt ends sooner (min)": ["all, measured clocks", "begun 3 to 15 min apart, measured clocks"],
             "T-1434 dives begun together end together (min apart)": ["within 1 min, planned", "within 5 min, side check"]}
    table = {n: {} for n in names}
    for how in ROOM:
        rng = np.random.default_rng(41)
        for n, r in zip(names, (below(clicks, how, rng), sea(how, rng), stop(clicks, how, rng), together(tags, how, rng))):
            table[n][how] = r
    for n, rows in names.items():
        print(n)
        for k, r in enumerate(rows):
            print(f"  {r:42s}" + "   ".join(f"{how} {table[n][how][k]}" for how in ROOM), flush=True)


if __name__ == "__main__":
    main()
