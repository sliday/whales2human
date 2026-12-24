"""Usage: python3 -I test_nearest.py

Tests on made-up tracks and made-up results only. Every check that can stop the verdict is also shown a version broken on
purpose.
"""

import csv
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judge
import nearest
import recheck
from nearest import A, B, C, MUTED, Cell, bt, limit
from test_build import made_up


def short_tracks(seed, whales=9):
    """Made-up whales whose tracks break off and go on later, as real tracks do: often the nearest one has no clicks."""
    rng, out = np.random.default_rng(seed), []
    for n, first_bin, way in made_up(seed, whales):
        start = 0
        while start < len(n):
            stop = start + int(rng.integers(40, 500))
            part = n[start:stop]
            if len(part) > 20:
                bins = np.arange(part[0] // 10**6, part[-1] // 10**6 + 1)
                out.append((part, int(bins[0]), way[bins[0] - first_bin : bins[-1] - first_bin + 1]))
            start = stop + int(rng.integers(10, 200))
    return out


MADE = [bt.encounter(short_tracks(s)) for s in (11, 12, 13)]
BOOKS = [recheck.book(e) for e in MADE]
MEANINGS = (A, B, C, MUTED)


def cell(who, size=5, delay=0, number=990, told="half", sets=1):
    return Cell(number, sets, size, delay, who, receipt=True, told=told)


def sets(what, n=12, made=MADE, books=BOOKS):
    rows = [nearest.one_set(made, books, what, i) for i in range(n)]
    return {name: np.array([float(x if x != "" else "nan") for x in y])
            for name, y in zip(nearest.HEAD, zip(*rows, strict=True), strict=True)}  # fmt: skip


class Swapped:
    """Puts something else in place of a function, and puts it back afterwards."""

    def __init__(self, module, name, other):
        self.all = module, name, getattr(module, name), other

    def __enter__(self):
        setattr(self.all[0], self.all[1], self.all[3])

    def __exit__(self, *_):
        setattr(*self.all[:3])


# ---------------------------------------------------------------- the rules, by hand


def few_tracks(whales, minutes=2, seed=0):
    """B at direction 0 and other whales as (direction in ms, clicks that are there from .. to in s)."""
    rng, out = np.random.default_rng(seed), []
    for direction, start, stop, pace in ((0.0, 0, 60 * minutes, 0.61), *whales):
        n = np.rint((start + np.cumsum(pace * np.exp(0.02 * rng.normal(size=2000)))) * 1e5).astype(int)
        n = n[n < stop * 10**5]
        bins = np.arange(n[0] // 10**6, n[-1] // 10**6 + 1)
        out.append((n, int(bins[0]), [round(20000 * direction)] * len(bins)))
    return bt.encounter(out)


def chosen(e, who, move=0):
    """The whale chosen at every click of track 0 (B), and whether it pushed. Nothing here is a real pair."""
    hear = bt.heard(e, move)
    at, gaps = nearest.choosable(
        e.clicks, e.ways, e.minutes, hear, np.zeros(len(e.clicks.t), bool), who in (C, MUTED), move, bt.EPS
    )
    waves, late = limit.draw_waves(np.random.default_rng(3), hear, 0, False)
    new, by = nearest.rebuild(*e.clicks[:2], e.filled, hear, waves, late, at, gaps, who == B, 5, move, bt.EPS)
    n = e.clicks.off[1] - 1
    pushed = [a >= 0 and not np.isnan(bt.phase(e.filled, a, s, bt.EPS)) for a, s in zip(by[:n], new[:n], strict=True)]
    return by[:n], np.array(pushed), e.clicks.t[:n]


def test_nearest_whale_without_clicks():
    """Track 1 is nearest and stops after 20 s. Track 2 clicks on. In the first minute A stays with 1, B goes on to 2."""
    e = few_tracks([(1.0, 0, 20, 0.7), (2.0, 0, 120, 0.8)])
    by, pushed, t = chosen(e, A)
    late = (t > 21) & (t < 60)
    assert (by[late] == 1).all() and not pushed[late].any()
    by, pushed, t = chosen(e, B)
    assert (by[(t > 2) & (t < 19)] == 1).all() and (by[late] == 2).all() and pushed[late].all()


def test_usable_whale_behind_one_that_is_not():
    """Track 1 is nearest and has 8 s of clicks, too few to be scored. C takes track 2, also while 1 is clicking."""
    e = few_tracks([(1.0, 0, 8, 0.7), (2.0, 0, 120, 0.8)])
    by, _, t = chosen(e, C)
    assert (by[t < 59] == 2).all() and (chosen(e, B)[0][(t > 2) & (t < 7)] == 1).all()
    # nobody can be scored: nobody pushes, although B still finds a whale
    e = few_tracks([(1.0, 0, 8, 0.7)])
    assert (chosen(e, C)[0] == -2).all() and (chosen(e, B)[0] == 1).any()


def test_c_does_not_pass_on():
    """The usable whale stops after 40 s. Another clicks on, but takes its place only under B."""
    e = few_tracks([(1.0, 0, 40, 0.7), (2.0, 0, 120, 0.8)])
    by, pushed, t = chosen(e, C)
    late = (t > 41) & (t < 60)
    assert (by[late] == 1).all() and not pushed[late].any()
    assert (chosen(e, B)[0][late] == 2).all()


def test_ties():
    """Gaps of 1 ms on both sides are equal: the first in the file wins, under B only among those that click."""
    e = few_tracks([(1.0, 0, 30, 0.7), (-1.0, 0, 120, 0.8)])
    for who in (A, C):
        by, _, t = chosen(e, who)
        assert (by[t < 59] == 1).all()
    by, _, t = chosen(e, B)
    assert (by[(t > 2) & (t < 29)] == 1).all() and (by[(t > 31) & (t < 59)] == 2).all()
    assert nearest.first_of_least(np.array([0.7 + 4e-10, 0.7, 0.9]), bt.EPS) == 0
    assert nearest.first_of_least(np.array([0.7 + 4e-9, 0.7, 0.9]), bt.EPS) == 1
    assert nearest.first_of_least(np.array([np.inf, np.inf]), bt.EPS) == nearest.first_of_least(np.zeros(0), bt.EPS) == -1
    # 0.5 ms is good, a hair less is not
    assert (chosen(few_tracks([(0.5, 0, 120, 0.7)]), A)[0] == 1).all()
    assert (chosen(few_tracks([(0.49995, 0, 120, 0.7)]), A)[0] == -2).all()


def by_hand(what, i):
    """One planted set in plain Python from plan-outside.md: pushed clicks and pushers of all encounters, and the ten sums."""
    rng = np.random.default_rng(1_000_000_000 + 10_000_000 * what.number + i)
    mute = np.random.default_rng(2_000_000_000 + 10_000_000 * what.number + i)
    moves, result, sums = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in MADE], [], np.zeros(10)
    for x, M in zip(MADE, moves, strict=True):
        cut = list(zip(x.clicks.off, x.clicks.off[1:], strict=False))
        tracks = [x.clicks.t[lo:hi] for lo, hi in cut]
        way = [dict(enumerate(x.ways.way[x.ways.off[a] : x.ways.off[a + 1]], x.ways.first[a])) for a in range(len(tracks))]

        def phase(source, a, s):
            t, ok = (z[source.off[a] : source.off[a + 1]] for z in (source.t, source.ok))
            j = np.flatnonzero(t <= s + 1e-9)
            return (s - t[j[-1]]) / (t[j[-1] + 1] - t[j[-1]]) if len(j) and ok[j[-1]] else None

        def apart(a, b, w):
            d = [way[a].get(q - M, np.nan) - way[b].get(q, np.nan) for q in range(6 * w, 6 * w + 6)]
            d = [z for z in d if z == z]
            return abs(sum(d) / len(d)) if d else 0

        def keeps(a, s, k):
            near = min(np.abs(tracks[a] - (s[q] - 10 * M)).min() for q in (k - 1, k, k + 1))
            return near > 0.015 + 1e-9 and phase(x.clicks, a, s[k] - 10 * M) is not None

        def least(gaps):
            """Of {whale: gap} the first within 1e-9 of the smallest."""
            return next((a for a in sorted(gaps) if gaps[a] <= min(gaps.values()) + 1e-9), None)

        def counted(b, times, w):
            m = bt.minutes_of(times, np.array([0, len(times)]))
            j = np.flatnonzero(m.w == w)
            return (m.k[m.lo[j[0]] : m.hi[j[0]]], m.u[j[0]]) if len(j) else ([], 0)

        everything, pushers = [], []
        for b, t in enumerate(tracks):
            hears = [a for a, z in enumerate(tracks) if a != b and z[0] + 10 * M < t[-1] and z[-1] + 10 * M > t[0]]
            waves = dict(zip(hears, 2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (len(hears), 2)), strict=True))
            w0 = int(t[0] // 60)
            quiet = mute.random(int(t[-1] // 60) - w0 + 1) < 0.43
            can = {}
            for w in range(w0, int(t[-1] // 60) + 1):
                can[w] = {a: apart(a, b, w) for a in hears if apart(a, b, w) >= 0.5 - 1e-9}
                if what.who in (C, MUTED):
                    ks, _ = counted(b, t, w)
                    can[w] = {a: g for a, g in can[w].items() if sum(keeps(a, t, k) for k in ks) >= 15}
                if what.who == MUTED and quiet[w - w0]:
                    can[w] = {}
            s, who = [t[0]], []
            for k in range(len(t) - 1):
                then = s[-1] - 10 * M - what.delay
                now = can[int(t[k] // 60)]
                if what.who == B:
                    now = {a: g for a, g in now.items() if phase(x.filled, a, then) is not None}
                a = least(now)
                p = None if a is None else phase(x.filled, a, then)
                push = 0 if p is None else np.cos(2 * np.pi * p + waves[a][0] + waves[a][1] * s[-1])
                who.append((a, p is not None))
                s.append(s[-1] + (t[k + 1] - t[k]) + what.size / 1000 * push)
            s = np.array(s)
            everything += list(s)
            pushers += [-2 if a is None else a for a, _ in who] + [-2]
            for w in range(int(s[0] // 60), int(s[-1] // 60) + 2):
                ks, u = counted(b, s, w)
                kept = {a: [k for k in ks if keeps(a, s, k)] for a in hears if apart(a, b, w) >= 0.5 - 1e-9}
                row = least({a: apart(a, b, w) for a in kept if len(kept[a]) >= 15})
                if row is None:
                    continue
                z = np.exp(2j * np.pi * np.array([phase(x.clicks, row, s[k] - 10 * M) for k in kept[row]]))
                X = np.column_stack([(z - z.mean()).real, (z - z.mean()).imag])
                weight = ((X @ X.T) ** 2).sum() / u**4
                n = sum(who[k][1] for k in ks)
                mine = sum(who[k] == (row, True) for k in kept[row])
                sums += [1, 10 * n < len(ks), n == 0, len(ks), n, len(kept[row]), mine,
                         weight, weight * n / len(ks), weight * mine / len(kept[row])]  # fmt: skip
        result.append((np.array(everything), np.array(pushers)))
    return result, sums


def test_every_meaning_by_hand():
    """Pushed clicks, pushers, R and S, all equal to a second reading of the text in plain Python."""
    for i, (who, delay) in enumerate(((A, 0), (B, 0), (C, 0), (MUTED, 0), (B, 2), (C, 1))):
        what = cell(who, delay=delay)
        _, pushed, pushers = nearest.plant(MADE, what, i)
        want, sums = by_hand(what, i)
        off = max(np.abs(x - y).max() for x, (y, _) in zip(pushed, want, strict=True))
        got = np.array(nearest.one_set(MADE, BOOKS, what, i)[-10:], float)
        print(f"    {who}, {delay} s: clicks differ by {off:.0e} s; R {sums[4] / sums[3]:.3f}, S {sums[6] / sums[5]:.3f}")
        assert off < 1e-9 and all((x == y).all() for x, (_, y) in zip(pushers, want, strict=True))
        assert (got[:7] == sums[:7]).all() and np.allclose(got[7:], sums[7:], rtol=1e-9)


# ---------------------------------------------------------------- the planting as a whole


def test_effect_found_and_none_without():
    """12 ms gives a large beat under every meaning, no push next to none. New tracks for every set."""
    fresh = [[bt.encounter(short_tracks(200 + 3 * i + j)) for j in range(3)] for i in range(12)]
    books = [[recheck.book(e) for e in x] for x in fresh]
    for who in (A, B, C):
        beat = {size: np.array([nearest.one_set(x, y, cell(who, size), i)[16] for i, (x, y) in enumerate(zip(fresh, books, strict=True))])
                for size in (0, 12)}  # fmt: skip
        error = beat[0].std() / 12**0.5
        print(f"    {who}: nearest-only beat {beat[0].mean():+.2f} (error {error:.2f}) without, {beat[12].mean():+.1f} with 12 ms")
        assert abs(beat[0].mean()) < 4 * error and beat[12].mean() > 10 * error


def test_a_is_the_published_planting():
    """Meaning A through the new code gives every published number, to the last bit. A small change is seen."""
    old = cell(A, told="whale", number=24)
    want = limit.one_set(MADE, old, 3)
    same = nearest.one_set(MADE, BOOKS, old, 3)[: len(want)]
    assert same[:20] == want[:20] and same[22] == want[22] and same[21] == want[21] == 0

    def last_of_ties(gaps, eps):
        return -1 if not len(gaps) or gaps.min() == np.inf else int(np.flatnonzero(gaps <= gaps.min() + 0.3)[-1])

    with Swapped(nearest, "rebuild", nearest.rebuild.py_func), Swapped(nearest, "first_of_least", last_of_ties):
        broken = nearest.one_set(MADE, BOOKS, old, 3)
    print(f"    beat {same[12]:.4f}, published code {want[12]:.4f}, broken on purpose {broken[12]:.4f}")
    assert abs(broken[12] - want[12]) > 1e-6


def test_push_uses_only_the_past():
    """Under B a later click of B changes neither pusher nor push before it, and planting leaves its inputs alone."""
    e, hear = MADE[0], bt.heard(MADE[0], 15)
    before = [x.tobytes() for x in (*e.clicks, *e.filled, e.ways.way)]
    waves, late = limit.draw_waves(np.random.default_rng(5), hear, 1, False)
    b = int(np.argmax(np.diff(e.clicks.off)))
    middle, end = (e.clicks.off[b] + e.clicks.off[b + 1]) // 2, e.clicks.off[b + 1]
    changed = e.clicks.t.copy()
    changed[middle:end] += np.linspace(0, 3, end - middle)
    got = []
    for t in (e.clicks.t, changed):
        at, gaps = nearest.choosable(e.clicks._replace(t=t), e.ways, e.minutes, hear, np.zeros(len(t), bool), False, 15, bt.EPS)
        got.append(nearest.rebuild(t, e.clicks.off, e.filled, hear, waves, late, at, gaps, True, 5, 15, bt.EPS))
    (one, by_one), (two, by_two) = got
    assert (one[:middle] == two[:middle]).all() and (by_one[: middle - 1] == by_two[: middle - 1]).all()
    assert (one[middle:end] != two[middle:end]).any()
    assert all(x == y.tobytes() for x, y in zip(before, (*e.clicks, *e.filled, e.ways.way), strict=True))


# ---------------------------------------------------------------- the checks, each with a fault


def nobody(t, off, *_):
    """A whale is chosen, but no push is made and it has no clicks: the fault of PR 2549 driven to its end."""
    return t.copy(), np.full(len(t), -2)


def test_bars_on_the_shares():
    """R refuses a planting without pushes. S refuses one in which only whales that are not scored push, while R passes."""
    good = sets(cell(C))
    r, s = (judge.pooled(good)[name] for name in "RS")
    print(f"    C: R {r:.2f}, S {s:.2f}")
    assert s >= judge.ENOUGH
    with Swapped(nearest, "rebuild", nobody):
        none = judge.pooled(sets(cell(C)))
    print(f"    no pushes (broken on purpose): R {none['R']:.2f}")
    assert none["R"] == none["S"] == 0 and none["unreached"] == 1

    def wrong(e_clicks, ways, minutes, hear, muted, usable, move, eps):
        """Gaps under B, but the whale that will be scored can never be chosen."""
        at, gaps = right(e_clicks, ways, minutes, hear, muted, False, move, eps)
        _, best = right(e_clicks, ways, minutes, hear, muted, True, move, eps)
        for b in range(len(hear.off) - 1):
            n = hear.off[b + 1] - hear.off[b]
            for start in np.unique(at[e_clicks.off[b] : e_clicks.off[b + 1]]):
                h = nearest.first_of_least(best[start : start + n], eps)
                if h >= 0:
                    gaps[start + h] = np.inf
        return at, gaps

    right = nearest.choosable
    with Swapped(nearest, "choosable", wrong):
        other = judge.pooled(sets(cell(B)))
    print(f"    only whales that are not scored push (broken on purpose): R {other['R']:.2f}, S {other['S']:.2f}")
    assert other["R"] >= judge.ENOUGH > other["S"]


def test_shares_are_ratios_of_sums():
    x = {name: np.array([1.0, 3.0]) for name in nearest.SHARES}
    x.update(changes=np.array([10.0, 90.0]), reached=np.array([10.0, 0.0]), kept=np.array([5.0, 15.0]), kept_reached=np.array([5.0, 5.0]))
    assert judge.pooled(x)["R"] == 0.1 and judge.pooled(x)["S"] == 0.5  # means over sets would be 0.5 and 0.67


def test_one_in_ten_exactly():
    """One reached change in ten is not fewer than one in ten; one in eleven is."""
    source = bt.Track(np.array([0.0, 1.0, 100.0, 101.0]), np.array([0, 2, 4]), np.array([True, False, True, False]))
    # B's changes at clicks 0 to n - 1, only the first at a time at which A (track 0) has a phase
    for n, few in ((10, 0), (11, 1)):
        t = np.append(0.5, 10 + np.arange(n))
        minutes = bt.Minutes(np.array([0, 0, 1]), np.array([0]), np.array([0]), np.array([n]), np.array([1.0]), np.arange(n), np.zeros(n))
        hear, by = bt.Heard(np.array([0, 0, 1]), np.array([0])), np.zeros(n + 1, int)
        row = np.array([[1.0, 0, 0, 1, 15, 0, 1]])
        with Swapped(bt, "used", lambda *_: np.arange(1)):
            got = nearest.shares.py_func(source, source, hear, minutes, row, t, by, 0.0, 0, bt.EPS)
        assert got[1] == few and got[2] == 0 and got[4] == 1


def test_receipt():
    """The receipt accepts every meaning, and rejects a wrong whale, sign, size, time and mute."""
    right, choose = nearest.rebuild, nearest.choosable

    def changed(**change):
        def planter(t, off, source, hear, waves, late, at, gaps, now, size, move, eps):
            x = dict(late=late, size=size, now=now, waves=waves)
            x.update({name: f(x[name]) for name, f in change.items()})
            return right(t, off, source, hear, x["waves"], x["late"], at, gaps, x["now"], x["size"], move, eps)

        return planter

    def recorded_moment(t, off, source, hear, waves, late, at, gaps, now, size, move, eps):
        """B decided at the recorded instead of the rebuilt click."""
        by = right(t, off, source, hear, waves, late, at, gaps, now, 0, move, eps)[1]
        return right(t, off, source, hear, waves, late, at, gaps, now, size, move, eps)[0], by

    def without(position, value):
        def chooser(*args):
            args = list(args)
            args[position] = value(args[position])
            return choose(*args)

        return chooser

    def ask(what, *swap):
        with Swapped(nearest, *swap) if swap else Swapped(nearest, "rebuild", right):
            _, pushed, by = nearest.plant(MADE, what, 1)
        return recheck.receipt(BOOKS, pushed, by, what, 1)

    for who in MEANINGS:
        for delay in (0, 2):
            worst, wrong = ask(cell(who, delay=delay))
            assert worst < 1e-10 and wrong == 0, (who, delay)
    for name, what, *swap in (
        ("sign", cell(C), "rebuild", changed(size=lambda x: -x)),
        ("size 1% too large", cell(C), "rebuild", changed(size=lambda x: 1.01 * x)),
        ("10 ms late", cell(C), "rebuild", changed(late=lambda x: x + 0.01)),
        ("waves in another order", cell(C), "rebuild", changed(waves=lambda x: x[::-1].copy())),
        ("A planted as B", cell(B), "rebuild", changed(now=lambda _: False)),
        ("B planted as A", cell(A), "rebuild", changed(now=lambda _: True)),
        ("B decided at the recorded click", cell(B), "rebuild", recorded_moment),
        ("C without the test for usable", cell(C), "choosable", without(5, lambda _: False)),
        ("no minute muted", cell(MUTED), "choosable", without(4, np.zeros_like)),
    ):  # fmt: skip
        worst, wrong = ask(what, *swap)
        print(f"    {name} (broken on purpose): off by {worst:.1e} s, {wrong} clicks with another pusher")
        assert worst > 1e-7 or wrong
        x = {c: dict(receipt_s=np.zeros(3), other_pusher=np.zeros(3)) for c in judge.RECEIPT}
        assert judge.published.receipt_holds(x, judge.RECEIPT)
        x[44].update(receipt_s=np.array([0, worst, 0]), other_pusher=np.array([0, wrong, 0]))
        assert not judge.published.receipt_holds(x, judge.RECEIPT)


def test_told_the_whale():
    """Told who pushes, the beat is that of 5 ms from every whale. Printed for each fault: what this check sees and what not."""
    right = nearest.rebuild

    def changed(late=0.0, times=1.0):
        return lambda *x: right(*x[:5], x[5] + late, *x[6:9], times * x[9], *x[10:])

    everybody = np.median([limit.one_set(MADE, Cell(988, 1, 5), i)[12] for i in range(24)])
    told = {"right": sets(cell(C), 24)["told"]}
    for name, fault in (("no push", changed(times=0.0)), ("half the size", changed(times=0.5)), ("wrong sign", changed(times=-1.0)),
                        ("twice the size", changed(times=2.0)), ("2 s late", changed(late=2.0))):  # fmt: skip
        with Swapped(nearest, "rebuild", fault):
            told[name] = sets(cell(C), 24)["told"]
    passed = {name: judge.told_holds(x, everybody) for name, x in told.items()}
    for name, x in told.items():
        print(f"    {name}: median {np.median(x):+.1f}, every whale {everybody:+.1f}: {'passes' if passed[name] else 'fails'}")
    assert passed["right"] and not passed["no push"] and not passed["half the size"]


# ---------------------------------------------------------------- the verdict on made-up results


def made_up_cell(c, low, reached=0.9, scored=0.9):
    """Results of one cell in which so many sets are missed by both beats."""
    x = {name: np.full(c.sets, 100.0) for name in nearest.HEAD}
    x.update(set=np.arange(c.sets), receipt_s=np.zeros(c.sets), other_pusher=np.zeros(c.sets), told=np.full(c.sets, 26.0))
    for name in judge.BEATS:
        x[name][:low] = 0.0
    x.update(reached=np.full(c.sets, 100 * reached), kept_reached=np.full(c.sets, 100 * scored), minutes=np.full(c.sets, 10.0))
    x.update(weight_reached=np.full(c.sets, 100 * reached), weight_kept_reached=np.full(c.sets, 100 * scored))
    return x


OPEN, SHUT = {43: 240, 44: 300, 45: 80, 46: 300}, {43: 0, 44: 0, 45: 0, 46: 0}
UNCLEAR = {43: 15, 44: 38, 45: 25, 46: 75}


def results(**low):
    """A whole made-up run. low: misses by cell, as c44=300."""
    misses = {23: 98, 24: 212, **OPEN, **{int(name[1:]): k for name, k in low.items()}}
    out = {n: made_up_cell(c, misses.get(n, 0)) for n, c in judge.CELLS.items()}
    out[23], out[24] = (made_up_cell(judge.CELLS[n], misses[n], 0.43, 0.29) for n in (23, 24))
    return out


def outside_rows(x):
    return {c: {i: {name: x[c][name][i] for name in judge.OUTSIDE[1:]} for i in range(100)} for c in judge.OUTSIDE_CELLS}


def cells_of(state_b4, state_b5, state_c4, state_c5):
    of = {"open": OPEN, "closed": SHUT, "unclear": UNCLEAR}
    return results(c43=of[state_b4][43], c44=of[state_b5][44], c45=of[state_c4][45], c46=of[state_c5][46])


def test_open_and_closed():
    """The table of section 4."""
    for n, opened, closed in ((3000, 93, 58), (1500, 51, 25), (1000, 36, 15), (600, 24, 7), (400, 18, 3), (300, 14, 2)):
        states = [judge.published.state(k, n) for k in range(n + 1)]
        assert states.index("open") == opened and states.count("closed") == closed + 1


def test_every_branch():
    """All 81 combinations of states: the verdict by a table written from the text, and a sentence that fits."""
    seen = {}
    for b4, b5, c4, c5 in np.ndindex(3, 3, 3, 3):
        names = [("open", "closed", "unclear")[i] for i in (b4, b5, c4, c5)]
        kinds = ["caught" if y == "closed" else "escapes" if (x, y) == ("open", "open") else "unsettled" for x, y in (names[:2], names[2:])]
        want = {("caught", "caught"): "the answer falls", ("escapes", "escapes"): "it holds for all three meanings",
                ("escapes", "caught"): "it depends on the meaning", ("caught", "escapes"): "it depends on the meaning"}.get(tuple(kinds), "inconclusive")  # fmt: skip
        x = cells_of(*names)
        final, good, words, text = judge.judge(x, dict.fromkeys(judge.OUTSIDE_CELLS, True), True)
        assert final == want and all(good.values()) and list(words.values()) == kinds
        text = " ".join(text)
        start = {"the answer falls": "Our second answer does not", "it holds for all three meanings": "If only the nearest",
                 "it depends on the meaning": "Whether a push", "inconclusive": "This run does not settle"}[final]  # fmt: skip
        assert text.startswith(start)
        bracket = {"escapes": "escapes under both", "caught": "is excluded under the second", "unsettled": "is not settled under"}[kinds[0]]
        assert bracket in text and ("At 4 ms a push" in text) == (names[0] == names[2] == "open")
        if final == "it depends on the meaning":
            order = ["(open)" if k == "escapes" else "(excluded by the 2.5% rule)" for k in kinds]
            assert f"{order[0]} if it is the nearest whale clicking" in text and f"{order[1]} if it is the nearest whale that" in text
        if final == "inconclusive":
            assert text.count("the rule gives no answer") == kinds.count("unsettled")
        seen.setdefault(final, text)
    assert len(seen) == 4
    for final, text in seen.items():
        print(f"    {final}: {text[:150]}")


def test_corrections():
    word = judge.correction
    assert "later run" in word("it holds for all three meanings", results())
    assert "stays as it stands" in word("no verdict", results())
    assert "no evidence" in word("it holds for all three meanings", results(c44=900))  # 60% is more than 53%
    # 12 ms that is not caught is said, and changes nothing
    x = results(c51=300)
    final, *_, text = judge.judge(x)
    assert final == "it holds for all three meanings" and "even 12 ms from one whale, if that is the nearest whale clicking" in " ".join(text)


def test_limit_of_each_meaning():
    x = results(c47=300, c48=200)
    assert judge.limit(x, B) == "open up to 6 ms, excluded from 8 ms"
    assert judge.limit(results(c51=300), B) == "open up to 12 ms, none found up to 12 ms"
    assert judge.limit(results(c46=0, c53=0, c52=300), C) == "open up to 4 ms, excluded from 4.5 ms"
    # a delayed or muted cell never enters
    assert judge.limit(results(c57=300, c61=300, c65=300, c46=0, c53=0, c52=300), C) == "open up to 4 ms, excluded from 4.5 ms"


def test_each_check_stops_the_verdict():
    def put(c, name, value, rows=slice(None)):
        def fault(x, theirs):
            x[c][name][rows] = value
            theirs.update(outside_rows(x))  # the outside program sees the same, so that only the check in question can fail

        return fault

    def outside(c, name, change, rows=(7,)):
        def fault(_, theirs):
            for i in rows:
                theirs[c][i][name] += change

        return fault

    stopped, held = "no verdict", "it holds for all three meanings"
    for name, fault, want in (
        ("nothing", lambda *_: None, held),
        ("S of cell 45 under 2/3", put(45, "kept_reached", 66), stopped),
        ("S of cell 46 under 2/3", put(46, "kept_reached", 66), stopped),
        ("S of cell 44 low, no bar", put(44, "kept_reached", 30), held),
        *((f"R of cell {c} under 2/3", put(c, "reached", 66), stopped) for c in judge.DECIDE),
        ("R of cell 24 not under 2/3", put(24, "reached", 67), stopped),
        ("S of cell 24 not under 2/3", put(24, "kept_reached", 67), stopped),
        *((f"receipt of cell {c}", put(c, "receipt_s", 2e-7, 5), stopped) for c in judge.RECEIPT),
        *((f"pusher of cell {c}", put(c, "other_pusher", 1, 5), stopped) for c in judge.RECEIPT),
        ("told the whale, cell 46", put(46, "told", 22.4), stopped),
        ("told the whale, cell 44, reported only", put(44, "told", 5), held),
        *((f"outside {name}, cell {c}", outside(c, name, 1), stopped) for c in (24, *judge.DECIDE) for name in judge.WHOLE),
        *((f"outside {name}, cell 44", outside(44, name, 2e-6), stopped) for name in judge.BEATS),
        *((f"outside {name}, cell 44", outside(44, name, 2e-4), stopped) for name in judge.WEIGHTS),
        ("outside beat within 1e-6", outside(44, "recomputed_pooled", 9e-7), held),
        ("outside, cell 65 only", outside(65, "kept", 1), held),
        ("outside set missing", lambda _, theirs: theirs[45].pop(3), stopped),
        ("outside, shown set", outside(43, "kept", 1, (13,)), held),
        ("outside, shown set and another", outside(43, "kept", 1, (13, 14)), stopped),
        ("outside, shown set across the line", outside(43, "recomputed_pooled", 50, (13,)), stopped),
    ):  # fmt: skip
        x = results()
        theirs = outside_rows(x)
        fault(x, theirs)
        with redirect_stdout(io.StringIO()):
            agrees = judge.outside_agrees(x, theirs, {(43, 13)})
        final, good, _, text = judge.judge(x, agrees, True)
        assert final == want, name
        if want == stopped:
            assert list(good.values()).count(False) == 1 and "The 53% should not be used" in text[1], name
    assert judge.judge(results(), None, False)[0] == stopped  # the outside count of our rows
    print("    every fault stops the verdict, and only those that should")


def test_cannot_change_the_verdict():
    """Muted, delayed and other sizes, the published r, one beat alone, dates."""
    x = results(**{f"c{n}": 300 for n in (*range(47, 66),)})
    for c in x.values():
        for name in nearest.HEAD:
            if name.startswith("published") or "2017" in name:
                c[name][:] = 0
    x[44]["recomputed_pooled"][:] = 0  # one beat alone
    assert judge.judge(x)[0] == "it holds for all three meanings"


def write_results(x, folder):
    for n, c in x.items():
        with (folder / f"cell-{n:02d}.csv").open("w", newline="") as f:
            write = csv.writer(f, lineterminator="\n")
            write.writerow(nearest.HEAD)
            write.writerows(zip(*(c[name] for name in nearest.HEAD), strict=True))


def test_from_files():
    """The whole program on made-up files: a verdict, a disagreement in cell 65, a missing row, and old cells that differ."""
    x = cells_of("open", "open", "open", "closed")
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        write_results(x, folder)
        theirs = outside_rows(x)
        theirs[65][4]["kept"] += 1
        with (folder / "outside.csv").open("w", newline="") as f:
            csv.writer(f).writerows([judge.OUTSIDE, *([c, *row.values()] for c, rows in theirs.items() for row in rows.values())])
        counts = [[c, judge.missed(x[c])[0], *(int(x[c][n].sum()) for n in judge.COUNTED[3:])] for c in judge.DECIDE]

        def say(*more):
            old, sys.argv = sys.argv, ["judge.py", str(folder), *more]
            try:
                with redirect_stdout(io.StringIO()) as out:
                    judge.main()
            finally:
                sys.argv = old
            return out.getvalue()

        both = ["--outside", str(folder / "outside.csv"), "--recount", str(folder / "counts.csv")]
        for change, want in ((0, "VERDICT: it depends on the meaning\n"), (1, "VERDICT: no verdict\n")):
            counts[2][1] += change
            with (folder / "counts.csv").open("w", newline="") as f:
                csv.writer(f).writerows([["cell", "missed", "changes", "reached", "kept", "kept_reached"], *counts])
            text = say(*both)
            assert want in text and "cell 65 is removed" in text and "\ncell 65:" not in text
        assert "VERDICT: it depends on the meaning (provisional)" in say()
        with (folder / "table.csv").open() as f:
            assert len(list(csv.reader(f))) == 1 + len(judge.CELLS)
        path = folder / "cell-45.csv"
        path.write_text("".join(path.read_text().splitlines(keepends=True)[:-1]))
        for number, message in ((45, "not complete"), (24, "not the published")):
            y = {**x, 24: made_up_cell(judge.CELLS[24], 211, 0.43, 0.29)} if number == 24 else None
            if y:
                write_results(y, folder)
            try:
                say()
                raise AssertionError("accepted")
            except SystemExit as stop:
                assert message in str(stop)


def test_power():
    """The table of section 8 again, from the planner's counts and this program's rules."""
    rng = np.random.default_rng(1)

    states = {n: np.array([judge.published.state(k, n) for k in range(n + 1)]) for n in (600, 1500, 1000, 3000)}
    a, b, c, coin = ((412, 600), (312, 600)), ((240, 600), (119, 600)), ((44, 600), (22, 2000)), ((208, 600), (74, 600))
    order = ("it holds for all three meanings", "it depends on the meaning", "the answer falls", "inconclusive")
    for name, (b4, b5), (c4, c5), want in (
        ("full", b, c, (0.00, 0.99, 0.00, 0.01)),
        ("half", b, coin, (1.00, 0.00, 0.00, 0.00)),
        ("none", a, a, (1.00, 0.00, 0.00, 0.00)),
        ("both like C", c, c, (0.00, 0.00, 0.93, 0.07)),
    ):
        true = {x: rng.beta(x[0] + 0.5, x[1] - x[0] + 0.5, 20000) for x in (b4, b5, c4, c5)}  # equal cells share one truth
        got = [states[m][rng.binomial(m, true[x])] for x, m in ((b4, 600), (b5, 1500), (c4, 1000), (c5, 3000))]
        final = [judge.verdict(True, judge.word(*x[:2]), judge.word(*x[2:])) for x in zip(*got, strict=True)]
        share = [final.count(v) / len(final) for v in order]
        print(f"    {name}: {[round(x, 3) for x in share]}, plan {want}")
        assert np.allclose(share, want, atol=0.01)


# ---------------------------------------------------------------- the run


def test_cells():
    """The table of cells in section 4."""
    new = {c.number: c for c in (*nearest.DECIDE, *nearest.REST)}
    assert sorted(new) == list(range(43, 66)) and sum(c.sets for c in new.values()) == 14600
    want = {43: (B, 4, 0, 600), 44: (B, 5, 0, 1500), 45: (C, 4, 0, 1000), 46: (C, 5, 0, 3000), 65: (MUTED, 5, 0, 400)}
    want.update(zip(range(47, 52), ((B, x, 0, n) for x, n in ((3, 400), (6, 600), (8, 600), (10, 400), (12, 400))), strict=True))
    want.update(zip(range(52, 57), ((C, x, 0, n) for x, n in ((3, 400), (4.5, 1500), (6, 600), (8, 400), (12, 400))), strict=True))
    want.update(zip(range(57, 61), ((B, x, L, 300) for x, L in ((5, 1), (8, 1), (5, 2), (8, 2))), strict=True))
    want.update(zip(range(61, 65), ((C, x, L, 300) for x, L in ((5, 1), (8, 1), (5, 2), (8, 2))), strict=True))
    assert {n: (c.who, c.size, c.delay, c.sets) for n, c in new.items()} == want
    assert sorted(n for n, c in new.items() if c.receipt) == list(judge.RECEIPT)
    assert {n: c.told for n, c in new.items() if c.told} == {44: "half", 46: "half"}
    assert limit.seed(new[46], 7) == 1_460_000_007 and nearest.mute_seed(new[65], 7) == 2_650_000_007
    assert [(c.number, c.sets) for c in nearest.COUNTS] == [(n, 50) for n in (8, *range(25, 35))]


def test_resume_and_counts():
    """A stopped run ends with the same file. The counting mode writes no beat."""
    what = [cell(B, sets=5), cell(MUTED, number=991, sets=3)]
    with tempfile.TemporaryDirectory() as folder:
        whole, cut, bare = (Path(folder) / name for name in ("whole", "cut", "bare"))
        with redirect_stdout(io.StringIO()):
            nearest.run(MADE, what, whole, 2)
            cut.mkdir()
            text = (whole / "cell-990.csv").read_text()
            (cut / "cell-990.csv").write_text(text[: len(text) // 2])  # stopped in the middle of a row
            nearest.run(MADE, what, cut, 2)
            nearest.run(MADE, what[:1], bare, 2, count_only=True)
        for name in ("cell-990.csv", "cell-991.csv"):
            assert (whole / name).read_text() == (cut / name).read_text()
        full, few = judge.table(whole / "cell-990.csv"), judge.table(bare / "cell-990.csv")
        for name in nearest.HEAD:
            counted = name in ("set", "move1", "move2", "move3", *nearest.SHARES)
            assert (few[name] == full[name]).all() if counted else np.isnan(few[name]).all()


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            print(name, flush=True)
            test()
    print("PASS")
