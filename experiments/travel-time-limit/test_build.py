"""Usage: python3 -I test_build.py

Tests on made-up tracks only. Each check that can stop a verdict is also shown a version broken on purpose.
"""

import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat as bt
import kept
import limit
import second
import verdict
from receipt import receipt

Cell = limit.Cell


def made_up(seed, whales=7, minutes=35, missed=0.1):
    """Tracks like the real ones, in whole numbers: a pace that wanders, missed clicks, bins without a direction."""
    rng, out = np.random.default_rng(seed), []
    for i in range(whales):
        x = rng.uniform(0.45, 0.8) * np.exp(np.cumsum(0.004 * rng.normal(size=60 * minutes)))
        t = rng.uniform(0, 300) + np.cumsum(x * np.exp(0.015 * rng.normal(size=len(x))))
        t = np.rint(t[(t < 60 * minutes) & (rng.random(len(t)) > missed)] * 1e5).astype(int)
        bins = np.arange(t[0] // 10**6, t[-1] // 10**6 + 1)
        way = 20000 * (0.8 * i + 0.3 * np.sin(bins / 40 + i))
        out.append((t, int(bins[0]), [None if rng.random() < 0.1 else round(w) for w in way]))
    return out


RAW = [made_up(s) for s in (1, 2, 3)]
MADE = [bt.encounter(x) for x in RAW]


# ---------------------------------------------------------------- rules and ties


def test_intervals_and_filling():
    t = np.cumsum([0] + [60000] * 12 + [120000] + [60000] * 12 + [186000] + [60000] * 12) / 1e5  # n = 2, and 3.1
    e = bt.Track(t, np.array([0, len(t)]), bt.regular(t, np.array([0, len(t)]), bt.EPS))
    assert (~e.ok).sum() == 3 and not e.ok[-1]
    new = bt.Track(*bt.fill(*e, bt.EPS))
    assert len(new.t) == len(t) + 1 + 2 and new.ok[:-1].all()
    assert [bt.parts(x, bt.EPS) for x in (2.5, 2.5 + 5e-10, 3.5, 3.5 - 5e-10, 2.51)] == [2, 2, 4, 4, 3]
    # an interval of exactly 1.25 or 0.75 times the median is not regular, a hair inside is
    for x, good in ((75000, False), (45000, False), (74999, True), (45001, True)):
        t = np.cumsum([0] + [60000] * 12 + [x] + [60000] * 12) / 1e5
        assert bt.regular(t, np.array([0, len(t)]), bt.EPS)[12] == good
    # 2.3 times the median misses 15% by a tie and is not filled, 2.29999 is
    for x, n in ((138000, 0), (137999, 1)):
        t = np.cumsum([0] + [60000] * 12 + [x] + [60000] * 12) / 1e5
        off = np.array([0, len(t)])
        assert len(bt.fill(t, off, bt.regular(t, off, bt.EPS), bt.EPS)[0]) == len(t) + n


def test_ties():
    A = bt.Track(np.array([1.0, 1.6, 2.2]), np.array([0, 3]), np.array([True, True, False]))
    assert bt.phase(A, 0, 1.6 - 5e-10, bt.EPS) < 1e-6 and np.isnan(bt.phase(A, 0, 2.2 - 5e-10, bt.EPS))
    assert np.isnan(bt.phase(A, 0, 0.99, bt.EPS)) and abs(bt.phase(A, 0, 1.3, bt.EPS) - np.pi) < 1e-9
    assert abs(bt.distance(A, 0, 1.61) - 0.01) < 1e-12 and abs(bt.distance(A, 0, 0.9) - 0.1) < 1e-12
    # two tracks that only touch are no pair
    t, off = np.array([0.0, 100.0, 220.0, 300.0]), np.array([0, 2, 4])
    assert not len(bt.hearing(t, off, 12, bt.EPS)[1]) and len(bt.hearing(t, off, 13, bt.EPS)[1]) == 1
    # of equal gaps the first in the file, also when rounding favours the second
    rows = np.zeros((3, 14))
    rows[:, 2], rows[:, 3] = (5, 7, 9), (0.7 + 4e-10, 0.7, 0.9)
    assert bt.nearest(rows)[0, 2] == 5
    ways = bt.Ways(np.array([0.0, 0.5, -0.5, 0.49999]), np.arange(5), np.zeros(4, int))
    assert limit.closest(ways, np.array([1, 2]), 0, 0, 0, bt.EPS) == 1  # 0.5 ms counts, and the first wins
    assert limit.closest(ways, np.array([3]), 0, 0, 0, bt.EPS) == -2


def test_minute_boundary():
    t = np.cumsum([0] + [60000] * 210) / 1e5
    t[1:] += 0.02 * np.random.default_rng(0).normal(size=210)
    t[100] = 60.0 - 5e-10  # counts as 60 s
    m = bt.minutes_of(t, np.array([0, len(t)]))
    assert 100 in m.k[m.lo[1] : m.hi[1]] and 99 in m.k[m.lo[0] : m.hi[0]]


# ---------------------------------------------------------------- the score and the kept share


def test_effect_found_and_none_without():
    """12 ms gives a large beat, no push next to none. Not exactly 0: T-1171's score has a small mean of its own (+4.25 on the
    recorded tracks). New tracks for every set: moves of one set are not independent."""
    fresh = [[bt.encounter(made_up(100 + 3 * i + j)) for j in range(3)] for i in range(12)]
    got = {size: [limit.one_set(x, Cell(990, 1, size), i)[12] for i, x in enumerate(fresh)] for size in (0, 6, 12)}
    mean = {size: np.mean(x) for size, x in got.items()}
    error = np.std(got[0]) / 12**0.5
    print(f"    mean beat with 0, 6 and 12 ms: {mean[0]:+.2f} (error {error:.2f}), {mean[6]:+.1f}, {mean[12]:+.1f}")
    assert abs(mean[0]) < 0.02 * mean[6] and mean[6] < mean[12]


def test_kept_by_hand():
    """Section 5 again in plain Python, for three moves."""
    e, moves = MADE[0], (-31, 14)
    want = {0: [], 1: [], 2: []}
    for m in moves:
        hear = bt.heard(e, m)
        for b in range(len(hear.off) - 1):
            for a in hear.who[hear.off[b] : hear.off[b + 1]]:
                for j in range(e.minutes.off[b], e.minutes.off[b + 1]):
                    if bt.gap(e.ways, a, b, e.minutes.w[j], m) < 0.5:
                        continue
                    near = lambda s, a=a: np.abs(e.clicks.t[e.clicks.off[a] : e.clicks.off[a + 1]] - s).min()
                    f = lambda x, s, a=a: bt.phase(x, a, s, bt.EPS)
                    at = []
                    for k in e.minutes.k[e.minutes.lo[j] : e.minutes.hi[j]]:
                        s = e.clicks.t[k - 1 : k + 2] - 10 * m
                        if not np.isnan(f(e.clicks, s[1])) and min(map(near, s)) > 0.015:
                            at.append(k)
                    here = lambda k, L: e.clicks.t[k] - 10 * m - L
                    whole = [k for k in at if not np.isnan(
                        [f(e.clicks, here(q, L)) for L in kept.DELAYS for q in (k, k - 1)]).any()]  # fmt: skip
                    for v, x, ks in ((0, e.filled, at), (1, e.clicks, at), (2, e.clicks, whole)):
                        if len(ks) < 15:
                            continue
                        z = np.exp(1j * np.array([f(e.clicks, here(k, 0)) for k in ks]))
                        X = np.column_stack([(z - z.mean()).real, (z - z.mean()).imag])
                        N = []
                        for L in kept.DELAYS:
                            y = [np.nan_to_num(np.exp(1j * f(x, here(k, L)))) for k in ks]
                            y = np.array(y) - [np.nan_to_num(np.exp(1j * f(x, here(k - 1, L)))) for k in ks]
                            N.append(((X.T @ np.column_stack([y.real, y.imag])) ** 2).sum())
                        want[v].append([len(ks), ((X @ X.T) ** 2).sum() / e.minutes.u[j] ** 4,
                                        *(np.array(N) / e.minutes.u[j] ** 4)])  # fmt: skip
    got = kept.tables([e], moves=moves)[0]
    for v in range(3):
        assert len(want[v]) > 20 and np.allclose(got[got[:, 0] == v, 1:], want[v], rtol=1e-9)


def test_made_up_whale():
    moves = range(12, 61, 12)
    good = kept.summary(kept.tables(MADE, True, moves))
    print("    steady whale, main:", np.round(good["filled"]["pooled"], 3), "complete:", good["complete"]["pooled"][-1])
    assert verdict.steady_holds(good)
    # broken on purpose: the recorded whales instead, whose pace wanders
    wander = kept.summary(kept.tables(MADE, False, moves))
    print("    wandering whales instead (broken on purpose):", np.round(wander["complete"]["pooled"], 3))
    assert not verdict.steady_holds(wander)


# ---------------------------------------------------------------- the planting


def by_hand(e, cell, i, place):
    """The pushed clicks of one encounter in plain Python, for every variant. place: number of the encounter."""
    rng = np.random.default_rng(1_000_000_000 + 10_000_000 * cell.number + i)
    moves = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in range(3)]
    for n, x in enumerate(MADE):
        move, new = -moves[n] if cell.who == "wrong" else moves[n], []
        tracks = [x.clicks.t[lo:hi] for lo, hi in zip(x.clicks.off, x.clicks.off[1:], strict=False)]
        source = getattr(x, cell.source)
        way = [dict(enumerate(x.ways.way[x.ways.off[a] : x.ways.off[a + 1]], x.ways.first[a])) for a in range(len(tracks))]

        def apart(a, b, w):
            d = [way[a].get(q - move, np.nan) - way[b].get(q, np.nan) for q in range(6 * w, 6 * w + 6)]
            d = [z for z in d if z == z]
            return abs(sum(d) / len(d)) if d else 0

        def cosine(a, s, turn, slide, late):
            t, ok = (z[source.off[a] : source.off[a + 1]] for z in (source.t, source.ok))
            now = s - 10 * move - late
            j = np.flatnonzero(t <= now + 1e-9)
            if not len(j) or not ok[j[-1]]:
                return 0
            j = j[-1]
            return np.cos(2 * np.pi * (now - t[j]) / (t[j + 1] - t[j]) + turn + slide * s)

        for b, t in enumerate(tracks):
            hears = [a for a, z in enumerate(tracks)
                     if a != b and z[0] + 10 * move < t[-1] and z[-1] + 10 * move > t[0]]  # fmt: skip
            waves = 2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (len(hears), 2))
            late = rng.uniform(0, 2 * cell.delay, len(hears)) if cell.who == "mixed" else [cell.delay] * len(hears)
            if n != place:
                continue
            counted = x.minutes.w[x.minutes.off[b] : x.minutes.off[b + 1]]
            often = [sum(apart(a, b, w) >= 0.5 for w in counted) for a in hears]
            s = [t[0]]
            for k in range(len(t) - 1):
                mine = list(range(len(hears)))
                if cell.who == "nearest":
                    g = [apart(a, b, int(t[k] // 60)) for a in hears]
                    fit = [h for h in mine if g[h] >= 0.5]
                    mine = [min(fit, key=lambda h: g[h])] if fit else []
                elif cell.who == "partner":
                    mine = [often.index(max(often))] if often and max(often) else []
                total = sum(cosine(hears[h], s[-1], *waves[h], late[h]) for h in mine)
                s.append(s[-1] + (t[k + 1] - t[k]) + cell.size / 1000 * total)
            new += s
        if n == place:
            return np.array(new)


def test_every_variant_by_hand():
    cells = [Cell(990, 1, 5, L, who) for who, L in
             (("every", 0), ("every", 2), ("nearest", 0), ("nearest", 1), ("partner", 0), ("mixed", 1), ("wrong", 2))]  # fmt: skip
    cells.append(Cell(990, 1, 4.5, 1, source="clicks"))
    for i, cell in enumerate(cells):
        _, pushed, _ = limit.plant(MADE, cell, i)
        off = np.abs(pushed[i % 3] - by_hand(MADE[i % 3], cell, i, i % 3)).max()
        moved = np.abs(pushed[i % 3] - MADE[i % 3].clicks.t).max()
        print(f"    {cell.who}, {cell.delay:g} s, {cell.source}: differs by {off:.0e} s; largest shift {moved:.3f} s")
        assert off < 1e-9 and moved > 0.01


def test_second_program():
    raw = [second.prepare(x) for x in RAW]
    for cell in (Cell(990, 1, 4.5, 1), Cell(991, 1, 5, who="nearest"), Cell(992, 1, 5)):
        row = limit.one_set(MADE, cell, 0)
        moves, pooled, near = second.one_set(raw, limit.seed(cell, 0), cell.size, cell.delay, cell.who == "nearest")
        assert moves == row[1:4] and abs(pooled - row[12]) < 1e-6 and abs(near - row[16]) < 1e-6


def test_push_uses_only_the_past():
    """A later click of B changes nothing before it, and planting leaves its inputs alone."""
    e, hear = MADE[0], bt.heard(MADE[0], 15)
    before = [x.tobytes() for x in (*e.clicks, *e.filled, e.ways.way)]
    waves, late = limit.draw_waves(np.random.default_rng(5), hear, 1, False)
    by = np.full(len(e.clicks.t), -1)
    full = limit.rebuild(e.clicks.t, e.clicks.off, e.filled, hear, waves, late, by, 5, 15, bt.EPS)
    changed, last = e.clicks.t.copy(), e.clicks.off[1] - 1
    changed[last - 200 : last + 1] += np.linspace(0, 3, 201)
    again = limit.rebuild(changed, e.clicks.off, e.filled, hear, waves, late, by, 5, 15, bt.EPS)
    assert (full[: last - 200] == again[: last - 200]).all() and (full[last - 100 : last] != again[last - 100 : last]).all()
    assert all(x == y.tobytes() for x, y in zip(before, (*e.clicks, *e.filled, e.ways.way), strict=True))


def test_receipt():
    """The receipt accepts the right planting and rejects a wrong delay, sign, order, unit or pusher."""
    right = limit.rebuild
    every, near = Cell(990, 1, 5, 1), Cell(991, 1, 5, who="nearest")

    def ask(cell, planter=right, who=None):
        limit.rebuild, keep = planter, limit.nearest_whales
        limit.nearest_whales = who or keep
        try:
            _, pushed, by = limit.plant(MADE, cell, 0)
        finally:
            limit.rebuild, limit.nearest_whales = right, keep
        return receipt(MADE, pushed, limit.seed(cell, 0), cell.size, cell.delay, cell.who == "nearest", by)

    def broken(**change):
        def planter(t, off, source, hear, waves, late, by, size, move, eps):
            now = dict(source=source, waves=waves, late=late, size=size)
            now.update({name: f(now[name]) for name, f in change.items()})
            return right(t, off, now["source"], hear, now["waves"], now["late"], by, now["size"], move, eps)

        return planter

    def second_best(t, off, ways, hear, move, eps):
        by = keep_nearest(t, off, ways, hear, move, eps)
        for b in range(len(off) - 1):
            who = hear.who[hear.off[b] : hear.off[b + 1]]
            if len(who):
                by[off[b] : off[b + 1]] = np.where(by[off[b] : off[b + 1]] >= 0, who[-1], -2)
        return by

    keep_nearest = limit.nearest_whales
    for cell in (every, near):
        worst, wrong = ask(cell)
        assert worst < verdict.RECEIPT and wrong == 0
    faults = {"delay off by 10 ms": dict(late=lambda x: x + 0.01), "sign": dict(size=lambda x: -x),
              "unit": dict(size=lambda x: x / 1000), "whales in another order": dict(waves=lambda x: x[::-1].copy())}  # fmt: skip
    for name, change in faults.items():
        worst, _ = ask(every, broken(**change))
        print(f"    {name} (broken on purpose): off by {worst:.1e} s")
        assert worst > verdict.RECEIPT
    worst, wrong = ask(near, who=second_best)
    print(f"    wrong pusher (broken on purpose): off by {worst:.1e} s, {wrong} clicks with another pusher")
    assert worst > verdict.RECEIPT and wrong > 0


# ---------------------------------------------------------------- verdicts, limits, resuming


def test_open_and_closed():
    """The table of section 6."""
    for n, opened, closed in ((1500, 51, 25), (600, 24, 7), (400, 18, 3), (150, 9, 0), (50, 5, None)):
        states = [verdict.state(k, n) for k in range(n + 1)]
        assert states.index("open") == opened and (states.count("closed") or None) == (None if closed is None else closed + 1)


def test_limit_words():
    words = verdict.limit_words
    assert words({4: "open", 5: "unclear", 6: "closed", 8: "closed"}) == "open up to 4 ms, closed from 6 ms"
    assert words({4: "closed", 5: "open", 6: "unclear"}) == "open up to 5 ms, no limit found up to 6 ms"
    assert words({4: "closed", 5: "closed"}) == "no size open, closed from 4 ms"


def test_verdicts():
    good, low, high = {"a": True, "b": True}, {1: [0.5] * 4, 2: [0.4] * 4}, {1: [0.85] * 4, 2: [0.8] * 4}
    one_date = {1: [0.5, 0.5, 0.5, 0.81], 2: [0.4] * 4}
    states = {4: "open", 5: "open", 7: "closed"}
    one = verdict.verdict_1
    assert one(good, low, low, states) == "supported" and one(dict(good, b=False), low, low, states) == "no verdict"
    assert one(good, low, high, states) == "not supported"
    assert one(good, low, low, {4: "closed", 5: "closed", 7: "closed"}) == "not supported"
    assert one(good, low, one_date, states) == one(good, one_date, low, states) == "inconclusive"
    for c in states:
        assert one(good, low, low, {**states, c: "unclear"}) == "inconclusive"
    two, states = verdict.verdict_2, {23: "open", 24: "open", 8: "closed"}
    assert two(good, states) == "supported" and two(dict(good, a=False), states) == "no verdict"
    assert two(good, {**states, 24: "closed"}) == "not supported"
    for c in states:
        assert two(good, {**states, c: "unclear"}) == "inconclusive"


def outcome(fault=None):
    """Made-up results of a whole run in which both questions are supported, or with one fault."""
    x = {}
    for c in limit.CELLS:
        x[c.number] = {name: np.full(c.sets, 100.0) for name in limit.HEAD}
        x[c.number].update(receipt_s=np.zeros(c.sets), other_pusher=np.zeros(c.sets), told=np.full(c.sets, 90.0))
    for c, low in ((1, 41), (2, 12), (3, 5)):
        x[c]["published_pooled"][:low] = 0
    for c, low in ((4, 60), (5, 90), (23, 90), (24, 200)):
        x[c]["recomputed_pooled"][:low] = x[c]["recomputed_nearest_pooled"][:low] = 0
    x[21]["published_pooled"][:], x[21]["published_nearest_pooled"][:] = 4.3, 6.2
    flat = {"pooled": [1.0] * 8}
    drop = {"pooled": [1, 0.9, 0.8, 0.6, 0.5, 0.4, 0.3, 0.3], "pair_minutes": 9, "clicks": 99}
    drop["by_encounter"] = {d: drop["pooled"] for d in bt.DATES}
    share = {"recorded": dict.fromkeys(kept.VERSIONS, drop), "made_up_whale": dict.fromkeys(kept.VERSIONS, flat)}
    other = {"counts": dict.fromkeys(kept.VERSIONS, [9, 99]), "relative": {"1": [0.61] * 4, "2": [0.39] * 4}}
    if fault:
        fault(x, share, other)
    return tuple(word for word, _ in verdict.judge(share, x, other, ["agrees", "agrees"]).values())


def test_each_check_stops_its_question():
    def cell(number, name, value, rows=slice(None)):
        return lambda x, *_: x[number][name].__setitem__(rows, value)

    none, yes = "no verdict", "supported"
    assert outcome() == (yes, yes)
    for name, fault, want in (
        ("anchor", cell(1, "published_pooled", 0, slice(62)), (none, none)),
        ("no push, pooled", cell(21, "published_pooled", 5.2), (none, none)),
        ("no push, nearest only", cell(21, "published_nearest_pooled", 7.9), (yes, none)),
        ("made-up whale", lambda x, s, o: s.update(made_up_whale=s["recorded"]), (none, yes)),
        ("receipt of cell 12", cell(12, "receipt_s", 2e-7, 5), (none, yes)),
        ("receipt of cell 25", cell(25, "receipt_s", 2e-7, 5), (yes, none)),
        ("pusher of cell 23", cell(23, "other_pusher", 1, 5), (yes, none)),
        ("told the delay", cell(20, "told", 71), (none, yes)),
        ("told the whale", cell(24, "told", 79), (yes, none)),
        ("outside counts", lambda x, s, o: o["counts"].update(gaps=[9, 98]), (none, yes)),
        ("outside share", lambda x, s, o: o["relative"].update({"2": [0.4, 0.4, 0.4, 0.43]}), (none, yes)),
        ("cell 7 not closed", cell(7, "recomputed_pooled", 0, slice(8)), ("inconclusive", yes)),
        ("cell 8 not closed by one beat alone", cell(8, "recomputed_pooled", 0, slice(300)), (yes, yes)),
    ):
        got = outcome(fault)
        print(f"    {name}: {got[0]}; {got[1]}")
        assert got == want, name


def test_resume():
    cells = [Cell(990, 6, 5, 1, receipt=True), Cell(991, 3, 0)]
    with tempfile.TemporaryDirectory() as folder:
        whole, cut = Path(folder) / "whole", Path(folder) / "cut"
        limit.run(MADE, cells, whole, 2)
        cut.mkdir()
        text = (whole / "cell-990.csv").read_text()
        (cut / "cell-990.csv").write_text(text[: len(text) // 2])  # stopped in the middle of a row
        limit.run(MADE, cells, cut, 2)
        for name in ("cell-990.csv", "cell-991.csv"):
            assert (whole / name).read_text() == (cut / name).read_text()
        assert len(verdict.table(whole / "cell-990.csv")["set"]) == 6


def test_cells():
    assert [c.number for c in limit.CELLS] == list(range(1, 43)) and sum(c.sets for c in limit.CELLS) == 7300
    assert tuple(c.number for c in limit.CELLS if c.receipt) == tuple(sorted(verdict.RECEIPT_1 + verdict.RECEIPT_2))
    assert {c.number: c.told for c in limit.CELLS if c.told} == {20: "delay", 22: "delay", 24: "whale"}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            print(name, flush=True)
            test()
    print("PASS")
